from django.conf import settings
from django.db import models
class Milestone(models.Model):
    challenge = models.ForeignKey("challenges.Challenge", on_delete=models.CASCADE,
        related_name="milestones")
    title = models.CharField(max_length=200)
    due_date = models.DateField()
    done = models.BooleanField(default=False)
    deliverable = models.FileField(upload_to="deliverables/%Y/%m/", blank=True)
    testing_notes = models.TextField(blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        ordering = ["due_date"]
    def __str__(self):
        return self.title
class StatusLog(models.Model):
    challenge = models.ForeignKey("challenges.Challenge", on_delete=models.CASCADE,
        related_name="status_log")
    from_status = models.CharField(max_length=20, blank=True)
    to_status = models.CharField(max_length=20)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
            related_name="+")
    note = models.TextField(blank=True)
    changed_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["changed_at"]
    def __str__(self):
        return f"#{self.challenge_id}: {self.from_status or 'new'} -> {self.to_status}"