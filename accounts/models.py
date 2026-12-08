from django.contrib.auth.models import AbstractUser
from django.db import models
class User(AbstractUser):
    class Role(models.TextChoices):
        CITIZEN = "citizen", "Citizen"
        LOCAL_BODY = "local_body", "Panchayat / ULB"
        UNIVERSITY = "university", "University"
        INDUSTRY = "industry", "Industry partner"
        ADMIN = "admin", "Admin"
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CITIZEN)
    phone = models.CharField(max_length=15, blank=True)
    district = models.CharField(max_length=80, blank=True)
    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.role = self.Role.ADMIN
        super().save(*args, **kwargs)