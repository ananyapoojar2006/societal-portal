import os
import shutil
import tempfile
from datetime import datetime
import numpy as np
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image
from .models import Challenge, Evidence
MEDIA = tempfile.mkdtemp()
def make_photo(name):
    """A small JPEG with a fresh timestamp and GPS next to the reported location."""
    rng = np.random.default_rng(5)
    img = Image.fromarray(rng.integers(0, 255, (240, 320, 3), dtype="uint8"))
    exif = Image.Exif()
    exif[0x8769] = {36867: datetime.now().strftime("%Y:%m:%d %H:%M:%S")}
    exif[0x8825] = {1: "N", 2: (12, 58, 18.0), 3: "E", 4: (77, 35, 40.0)}
    path = os.path.join(MEDIA, name)
    img.save(path, "JPEG", quality=92, exif=exif)
    return path
@override_settings(MEDIA_ROOT=MEDIA)
class SubmissionFlowTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)
    def setUp(self):
        User = get_user_model()
        self.citizen = User.objects.create_user("cit1", "c1@example.com", "pass12345",
            role="citizen")
        self.other = User.objects.create_user("cit2", "c2@example.com", "pass12345", role="citizen")
        self.admin = User.objects.create_superuser("boss", "b@example.com", "pass12345")
    def submit(self, photo):
        with open(photo, "rb") as handle:
            return self.client.post(reverse("challenge_create"), {
                "title": "Broken pipe", "description": "Water is leaking on the main road near the school.",
                "district": "Bengaluru Rural", "latitude": "12.971600", "longitude": "77.594600",
                "image": handle})
    def test_genuine_photo_is_verified_and_categorised(self):
        self.client.login(username="cit1", password="pass12345")
        response = self.submit(make_photo("one.jpg"))
        self.assertEqual(response.status_code, 302)
        challenge = Challenge.objects.get()
        self.assertEqual(Evidence.objects.get().verdict, "verified")
        self.assertEqual(challenge.status, "submitted")
        self.assertTrue(challenge.category)
    def test_same_photo_twice_is_held_for_review(self):
        self.client.login(username="cit1", password="pass12345")
        photo = make_photo("two.jpg")
        self.submit(photo)
        self.submit(photo)
        second = Challenge.objects.order_by("-id").first()
        self.assertEqual(second.status, "review")
        self.assertNotEqual(second.evidence.get().verdict, "verified")
    def test_other_citizen_cannot_open_the_challenge(self):
        self.client.login(username="cit1", password="pass12345")
        self.submit(make_photo("three.jpg"))
        pk = Challenge.objects.get().pk
        self.client.logout()
        self.client.login(username="cit2", password="pass12345")
        self.assertEqual(self.client.get(reverse("challenge_detail", args=[pk])).status_code, 403)
    def test_citizen_cannot_open_moderation_queue(self):
        self.client.login(username="cit1", password="pass12345")
        self.assertEqual(self.client.get(reverse("moderation_queue")).status_code, 403)
    def test_admin_can_open_moderation_queue(self):
        self.client.login(username="boss", password="pass12345")
        self.assertEqual(self.client.get(reverse("moderation_queue")).status_code, 200)
    def test_anonymous_user_is_sent_to_login(self):
        response = self.client.get(reverse("challenge_create"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])
    def test_registration_cannot_create_an_admin(self):
        response = self.client.post(reverse("register"), {
            "username": "sneaky", "email": "s@example.com", "role": "admin", "district": "X",
            "phone": "", "password1": "Str0ng-pass-123", "password2": "Str0ng-pass-123"})
        self.assertEqual(response.status_code, 200)       # form re-shown with an error
        self.assertFalse(get_user_model().objects.filter(username="sneaky").exists())