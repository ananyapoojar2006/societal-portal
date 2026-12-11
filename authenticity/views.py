from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from accounts.decorators import role_required
from challenges.models import Evidence
@role_required("admin")
def queue(request):
    items = (Evidence.objects.filter(verdict__in=["review", "suspicious"],
        moderated_by__isnull=True)
             .select_related("challenge").order_by("trust_score"))
    return render(request, "authenticity/queue.html", {"items": items})
@role_required("admin")
@require_POST
def decide(request, pk):
    evidence = get_object_or_404(Evidence, pk=pk)
    challenge = evidence.challenge
    if request.POST.get("decision") == "approve":
        evidence.verdict = "verified"
        if challenge.status == "review":
            challenge.status = "submitted"
        messages.success(request, f"Challenge #{challenge.pk} approved.")
    else:
        evidence.verdict = "suspicious"
        challenge.status = "rejected"
        messages.info(request, f"Challenge #{challenge.pk} rejected.")
    evidence.moderated_by = request.user
    evidence.moderated_at = timezone.now()
    evidence.save()
    challenge.save(update_fields=["status"])
    return redirect("moderation_queue")
