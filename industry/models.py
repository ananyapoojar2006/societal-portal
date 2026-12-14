from django.conf import settings
from django.db import models
class Partner(models.Model):
    TYPES = [("industry", "Industry"), ("startup", "Startup"), ("msme", "MSME"), ("csr", "CSRfoundation")]
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="partner",
        limit_choices_to={"role": "industry"})
    org_name = models.CharField(max_length=200)
    partner_type = models.CharField(max_length=20, choices=TYPES, default="industry")
    focus = models.TextField(blank=True, help_text="Sectors this partner supports")
    def __str__(self):
        return self.org_name
class Offer(models.Model):
    KINDS = [("mentoring", "Mentoring"), ("funding", "Funding"),
             ("prototyping", "Prototyping support"), ("pilot", "Pilot site")]
    STATUS = [("offered", "Offered"), ("accepted", "Accepted"), ("declined", "Declined")]
    proposal = models.ForeignKey("universities.Proposal", on_delete=models.CASCADE,
        related_name="offers")
    partner = models.ForeignKey(Partner, on_delete=models.CASCADE, related_name="offers")
    kind = models.CharField(max_length=20, choices=KINDS)
    amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True,
                                 help_text="Only for funding offers")
    message = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="offered")
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.get_kind_display()} by {self.partner}"