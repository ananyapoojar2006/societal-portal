
from django.conf import settings
from django.db import models


class Milestone(models.Model):
    challenge = models.ForeignKey(
        "challenges.Challenge",
        on_delete=models.CASCADE,
        related_name="milestones"
    )
    title = models.CharField(max_length=200)
    due_date = models.DateField()
    done = models.BooleanField(default=False)
    deliverable = models.FileField(
        upload_to="deliverables/%Y/%m/",
        blank=True
    )
    testing_notes = models.TextField(blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["due_date"]

    def __str__(self):
        return self.title


class StatusLog(models.Model):
    challenge = models.ForeignKey(
        "challenges.Challenge",
        on_delete=models.CASCADE,
        related_name="status_log"
    )
    from_status = models.CharField(max_length=20, blank=True)
    to_status = models.CharField(max_length=20)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+"
    )
    note = models.TextField(blank=True)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["changed_at"]

    def __str__(self):
        return f"#{self.challenge_id}: {self.from_status or 'new'} -> {self.to_status}"


class IPRecord(models.Model):
    KINDS = [
        ("patent", "Patent"),
        ("copyright", "Copyright"),
        ("startup", "Startup formed"),
        ("publication", "Publication"),
    ]

    challenge = models.ForeignKey(
        "challenges.Challenge",
        on_delete=models.CASCADE,
        related_name="ip_records"
    )
    kind = models.CharField(max_length=20, choices=KINDS)
    title = models.CharField(max_length=200)
    reference_no = models.CharField(
        max_length=80,
        blank=True,
        help_text="Application or registration number"
    )
    filed_on = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.get_kind_display()}: {self.title}"


class Outcome(models.Model):
    challenge = models.OneToOneField(
        "challenges.Challenge",
        on_delete=models.CASCADE,
        related_name="outcome"
    )
    beneficiaries = models.PositiveIntegerField(
        default=0,
        help_text="People who benefit"
    )
    summary = models.TextField(
        help_text="What was implemented and what changed"
    )
    recorded_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Outcome of #{self.challenge_id}"
