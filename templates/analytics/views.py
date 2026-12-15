from django.db.models import Avg, Count, DurationField, ExpressionWrapper, F, Sum
from django.http import JsonResponse
from django.shortcuts import render
from accounts.decorators import role_required
from challenges.models import CATEGORIES, STATUSES, Challenge, Evidence
from industry.models import Offer
from lifecycle.models import Outcome, StatusLog
VIEWERS = ("local_body", "university", "industry", "admin")
CATEGORY_LABELS = dict(CATEGORIES)
STATUS_LABELS = dict(STATUSES)
VERDICT_LABELS = {"verified": "Verified", "review": "Needs review", "suspicious": "Suspicious"}
def _series(queryset, field, labels=None):
    rows = queryset.values(field).annotate(n=Count("id")).order_by("-n")
    labels = labels or {}
    return {
        "labels": [labels.get(r[field], r[field] or "Unknown") for r in rows],
        "values": [r["n"] for r in rows],
    }
@role_required(*VIEWERS)
def dashboard(request):
    districts = (Challenge.objects.order_by("district")
                 .values_list("district", flat=True).distinct())
    return render(request, "analytics/dashboard.html",
                  {"districts": districts, "categories": CATEGORIES})
@role_required(*VIEWERS)
def data(request):
    challenges = Challenge.objects.filter(duplicate_of__isnull=True)
    district = request.GET.get("district")
    category = request.GET.get("category")
    if district:
        challenges = challenges.filter(district=district)
    if category:
        challenges = challenges.filter(category=category)
        evidence = Evidence.objects.filter(challenge__in=challenges)
    routed = (StatusLog.objects.filter(to_status="routed", challenge__in=challenges)
              .annotate(delta=ExpressionWrapper(F("changed_at") - F("challenge__created_at"),
                                                output_field=DurationField()))
              .aggregate(avg=Avg("delta"))["avg"])
    funding = (Offer.objects.filter(status="accepted", kind="funding",
                                    proposal__team__challenge__in=challenges)
               .aggregate(total=Sum("amount"))["total"])
    benefited = Outcome.objects.filter(challenge__in=challenges).aggregate(t=Sum("beneficiaries"))["t"]
    return JsonResponse({
        "stats": {
            "total": challenges.count(),
            "open": challenges.exclude(status__in=["implemented", "rejected"]).count(),
            "implemented": challenges.filter(status="implemented").count(),
            "flagged": evidence.exclude(verdict="verified").count(),
            "avg_days_to_route": round(routed.total_seconds() / 86400, 1) if routed else None,
            "funding": float(funding) if funding else 0,
            "beneficiaries": benefited or 0,
        },
        "by_category": _series(challenges, "category", CATEGORY_LABELS),
        "by_status": _series(challenges, "status", STATUS_LABELS),
        "by_district": _series(challenges, "district"),
        "by_verdict": _series(evidence, "verdict", VERDICT_LABELS),
    })