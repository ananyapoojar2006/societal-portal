from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from universities.models import University
SAME_DISTRICT_BONUS = 0.10
def suggest_universities(challenge, top_n=3):
    """Return [(score, university)] best first. Score = text similarity + small district bonus."""
    universities = list(University.objects.exclude(expertise=""))
    if not universities:
        return []
    docs = [f"{challenge.title}. {challenge.description} {challenge.get_category_display()}"]
    docs += [u.expertise for u in universities]
    try:
        matrix = TfidfVectorizer(stop_words="english").fit_transform(docs)
    except ValueError:
        return []
    sims = cosine_similarity(matrix[0:1], matrix[1:]).ravel()
    scored = []
    for sim, uni in zip(sims, universities):
        bonus = (
    SAME_DISTRICT_BONUS
    if (uni.district or "").lower() == (challenge.district or "").lower()
    else 0)
        scored.append((round(float(sim) + bonus, 3), uni))
    return sorted(scored, key=lambda t: t[0], reverse=True)[:top_n]