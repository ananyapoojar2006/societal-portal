from django.contrib import admin
from .models import Challenge, Evidence
@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "category", "district", "priority_score", "status", "created_at")
    list_filter = ("status", "category", "district")
    search_fields = ("title", "description")

@admin.register(Evidence)
class EvidenceAdmin(admin.ModelAdmin):
    list_display = ("id", "challenge", "verdict", "trust_score", "uploaded_at")
    list_filter = ("verdict",)
