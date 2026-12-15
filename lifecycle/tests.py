from django.contrib.auth import get_user_model
from django.test import TestCase
from challenges.models import Challenge
from .models import StatusLog
from .services import change_status
class StatusRuleTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user("cit", "c@example.com", "pass12345")
        self.challenge = Challenge.objects.create(
            title="T", description="D", district="X", latitude=1, longitude=1, submitted_by=user)
    def test_allowed_change_is_saved_and_logged(self):
        change_status(self.challenge, "routed", note="test")
        self.challenge.refresh_from_db()
        self.assertEqual(self.challenge.status, "routed")
        self.assertEqual(StatusLog.objects.filter(challenge=self.challenge,
            to_status="routed").count(), 1)
    def test_impossible_jump_is_blocked(self):
        with self.assertRaises(ValueError):
            change_status(self.challenge, "implemented")
        self.challenge.refresh_from_db()
        self.assertEqual(self.challenge.status, "submitted")
    def test_rejected_is_final(self):
        change_status(self.challenge, "rejected")
        with self.assertRaises(ValueError):
            change_status(self.challenge, "routed")
