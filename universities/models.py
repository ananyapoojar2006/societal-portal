from django.conf import settings
from django.db import models
class University(models.Model):
    name = models.CharField(max_length=200)
    district = models.CharField(max_length=80)
    expertise = models.TextField(
        help_text="Keywords describing what this university can solve, e.g. water treatment, "
                  "borewell recharge, solar energy, rural health, agriculture")
    contact_email = models.EmailField(blank=True)
    coordinator = models.OneToOneField(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="university", limit_choices_to={"role": "university"})
    class Meta:
        verbose_name_plural = "universities"
        ordering = ["name"]
    def __str__(self):
        return self.name
class Team(models.Model):
    challenge = models.ForeignKey("challenges.Challenge", on_delete=models.CASCADE,
    related_name="teams")
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name="teams")
    name = models.CharField(max_length=120)
    mentor = models.CharField(max_length=120, help_text="Faculty mentor")
    members = models.TextField(help_text="One student per line, with branch")
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.name} ({self.university})"
class Proposal(models.Model):
    STATUS = [("submitted", "Submitted"), ("approved", "Approved"), ("returned", "Returned")]
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="proposals")
    title = models.CharField(max_length=200)
    approach = models.TextField()
    timeline = models.CharField(max_length=200, help_text="e.g. 8 weeks")
    budget = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=12, choices=STATUS, default="submitted")
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.title