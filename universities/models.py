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