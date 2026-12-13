from django.conf import settings
from django.db import models
CATEGORIES = [
    ("water", "Water"), ("sanitation", "Sanitation"), ("energy", "Energy"),
    ("health", "Health"), ("agriculture", "Agriculture"),
    ("livelihood", "Livelihood"), ("other", "Other"),
]
STATUSES = [
    ("submitted", "Submitted"), ("review", "Under review"), ("routed", "Routed"),
    ("in_progress", "In progress"), ("pilot", "Pilot"),
    ("implemented", "Implemented"), ("rejected", "Rejected"),
]
class Challenge(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=30, choices=CATEGORIES, blank=True)
    district = models.CharField(max_length=80)
    latitude = models.FloatField()
    longitude = models.FloatField()
    priority_score = models.FloatField(default=0)
    status = models.CharField(max_length=20, choices=STATUSES, default="submitted")
    duplicate_of = models.ForeignKey(
        "self", null=True, blank=True, on_delete=models.SET_NULL, related_name="duplicates")
    assigned_university = models.ForeignKey(
        "universities.University", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="challenges")
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="challenges")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-priority_score", "-created_at"]
    def __str__(self):
        return f"#{self.pk} {self.title}"
class Evidence(models.Model):
    VERDICTS = [("verified", "Verified"), ("review", "Needs review"), ("suspicious", "Suspicious")]
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE, related_name="evidence")
    image = models.ImageField(upload_to="evidence/%Y/%m/")
    sha256 = models.CharField(max_length=64, blank=True, default="", db_index=True)
    phash = models.CharField(max_length=16, blank=True, default="")
    client_lat = models.FloatField(null=True, blank=True)     # browser GPS at upload time
    client_lon = models.FloatField(null=True, blank=True)
    trust_score = models.IntegerField(default=0)
    verdict = models.CharField(max_length=12, choices=VERDICTS, default="review")
    reasons = models.JSONField(default=list, blank=True)
    moderated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
            related_name="+")
    moderated_at = models.DateTimeField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"Evidence for #{self.challenge_id} ({self.verdict}, {self.trust_score})"
