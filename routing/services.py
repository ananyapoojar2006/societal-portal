import re
from django.utils import timezone
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from challenges.models import Challenge
from .geo import haversine_km
from .ml import predict_category
SEVERE_WORDS = ("urgent", "emergency", "danger", "dangerous", "outbreak", "contaminated",
                "flood", "fire", "accident", "disease", "death", "dengue", "children", "pregnant")
CATEGORY_WEIGHT = {"health": 20, "water": 18, "sanitation": 15, "energy": 12,
                   "agriculture": 10, "livelihood": 8, "other": 5}
PEOPLE_RE = re.compile(
    r"(\d[\d,]*)\s*(people|families|households|villagers|residents|students|children)"
)
DUPLICATE_RADIUS_KM = 0.5
DUPLICATE_SIMILARITY = 0.6
def priority_score(challenge, duplicates=0):
    """0-100. Every part is capped so one factor cannot dominate."""
    text = f"{challenge.title} {challenge.description}".lower()
    category_pts = CATEGORY_WEIGHT.get(challenge.category, 5)                  # max 20
    severity_pts = min(sum(w in text for w in SEVERE_WORDS) * 10, 40)          # max 40
    match = PEOPLE_RE.search(text)
    people = int(match.group(1).replace(",", "")) if match else 0
    people_pts = min(people / 20, 20)                                          # 400 people = 20
    duplicate_pts = min(duplicates * 5, 15)                                    # max 15
    days = (timezone.now() - challenge.created_at).days if challenge.created_at else 0
    age_pts = min(days, 10)                                                    # max 10
    return round(min(category_pts + severity_pts + people_pts + duplicate_pts + age_pts, 100), 1)
def find_duplicate(challenge):
    """Return an earlier challenge within 500 m with very similar text, or None."""
    nearby = [
    c for c in Challenge.objects.exclude(pk=challenge.pk)
    .exclude(status="rejected")
    .filter(duplicate_of__isnull=True)
    if haversine_km(
        challenge.latitude,
        challenge.longitude,
        c.latitude,
        c.longitude
    ) <= DUPLICATE_RADIUS_KM
]
    if not nearby:
        return None
    docs = [f"{challenge.title}. {challenge.description}"] + [f"{c.title}. {c.description}" for c
        in nearby]
    try:
        matrix = TfidfVectorizer(stop_words="english").fit_transform(docs)
    except ValueError:                      # text had no usable words
        return None
    sims = cosine_similarity(matrix[0:1], matrix[1:]).ravel()
    best = int(sims.argmax())
    return nearby[best] if sims[best] >= DUPLICATE_SIMILARITY else None
def refresh_priority(challenge):
    challenge.priority_score = priority_score(challenge, duplicates=challenge.duplicates.count())
    challenge.save(update_fields=["priority_score"])
def process_challenge(challenge):
    """Run the whole AI pipeline for a freshly saved challenge."""
    challenge.category = predict_category(f"{challenge.title}. {challenge.description}")
    original = find_duplicate(challenge)
    challenge.duplicate_of = original
    challenge.priority_score = priority_score(challenge)
    challenge.save(update_fields=["category", "duplicate_of", "priority_score"])
    if original:                            # more reports of the same problem raise its priority
        refresh_priority(original)
    return challenge
