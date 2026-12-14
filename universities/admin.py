from django.contrib import admin
from .models import Proposal, Team, University
@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ("name", "district", "coordinator")
admin.site.register(Team)
admin.site.register(Proposal)