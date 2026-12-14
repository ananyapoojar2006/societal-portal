from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from accounts.decorators import role_required
from challenges.models import Evidence
from lifecycle.services import change_status
from django.urls import reverse
from notifications.services import notify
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
            change_status(challenge, "submitted", request.user, "Evidence approved by moderator")
        messages.success(request, f"Challenge #{challenge.pk} approved.")
    else:
        evidence.verdict = "suspicious"
        if challenge.status in ("submitted", "review"):
            change_status(challenge, "rejected", request.user, "Evidence rejected by moderator")
        messages.info(request, f"Challenge #{challenge.pk} rejected.")
    evidence.moderated_by = request.user
    evidence.moderated_at = timezone.now()
    evidence.save()
    verdict_word = "approved" if evidence.verdict == "verified" else "rejected"
    notify(challenge.submitted_by, f"Your challenge '{challenge.title}' was {verdict_word} afterphoto review.",
           reverse("challenge_detail", args=[challenge.pk]))
    return redirect("moderation_queue")