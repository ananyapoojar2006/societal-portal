from django.contrib.auth import get_user_model
from django.test import TestCase
from challenges.models import Challenge
from universities.models import University
from .matchers import suggest_universities
from.ml import keyword_category
from .services import find_duplicate, priority_score, process_challenge
def make_challenge(user, title, description, lat=12.9716, lon=77.5946, **extra):
    return Challenge.objects.create(
        title=title, description=description, district="Bengaluru Rural",
        latitude=lat, longitude=lon, submitted_by=user, **extra)
class RoutingTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("cit", "c@example.com", "pass12345")
    def test_keyword_fallback_categories(self):
        self.assertEqual(keyword_category("The transformer burnt and there is no electricity"),
            "energy")
        self.assertEqual(keyword_category("Garbage and sewage on the street"), "sanitation")
        self.assertEqual(keyword_category("Lovely weather today"), "other")
    def test_priority_is_higher_for_urgent_health_problems(self):
        calm = Challenge(title="Bench", description="A bench is loose", category="other")
        urgent = Challenge(title="Dengue outbreak", category="health", description="Urgent: dengue outbreak, 500 people affected, many children sick")
        self.assertGreater(priority_score(urgent), priority_score(calm))
        self.assertLessEqual(priority_score(urgent), 100)
    def test_duplicate_report_is_linked_and_raises_priority(self):
        first = make_challenge(self.user, "Water", "No drinking water in our street for four days,the tank is empty.")
        process_challenge(first)
        before = Challenge.objects.get(pk=first.pk).priority_score
        second = make_challenge(self.user, "No drinking water for four days", "Urgent, 300 families in our street have no drinking water for fourdays.")
        process_challenge(second)
        second.refresh_from_db()
        first.refresh_from_db()
        self.assertEqual(second.duplicate_of_id, first.pk)
        self.assertGreater(first.priority_score, before)
    def test_report_far_away_is_not_a_duplicate(self):
        first = make_challenge(self.user, "Water", "No drinking water in our street for four days,the tank is empty.")
        far = make_challenge(self.user, "Water", "No drinking water in our street for four days, the tank is empty.", lat=13.5, lon=77.9)
        self.assertIsNone(find_duplicate(far))
        self.assertIsNotNone(first.pk)
    def test_matcher_ranks_the_water_university_first(self):
        University.objects.create(name="Water Institute", district="Bengaluru Rural",
                                  expertise="drinking water treatment borewell recharge drainage")
        University.objects.create(name="Energy Institute", district="Bengaluru Rural",
                                  expertise="solar electricity power grid transformer")
        challenge = make_challenge(self.user, "Dry borewell", "The borewell is dry and villagers have no drinking water.",category="water")
        best = suggest_universities(challenge)[0][1] 
        self.assertEqual(best.name, "Water Institute")