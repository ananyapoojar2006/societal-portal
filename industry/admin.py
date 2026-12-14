from django.contrib import admin
from .models import Offer, Partner
@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ("org_name", "partner_type", "user")
admin.site.register(Offer)