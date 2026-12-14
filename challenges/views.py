from routing.services import process_challenge
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from accounts.decorators import role_required
from .forms import ChallengeForm
from .models import Challenge, Evidence
from .permissions import can_view
from authenticity.services import analyse
from lifecycle.services import change_status, start_log
from django.urls import reverse
from notifications.services import notify_role
# imports to add at the top

@role_required("citizen", "local_body")
def challenge_create(request):
    form = ChallengeForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        challenge = form.save(commit=False)
        challenge.submitted_by = request.user
        challenge.save()
        start_log(challenge, request.user)
        process_challenge(challenge)
        evidence = Evidence.objects.create(
            challenge=challenge,
            image=form.cleaned_data["image"],
            client_lat=form.cleaned_data.get("client_lat"),
            client_lon=form.cleaned_data.get("client_lon"),
        )
        analyse(evidence, challenge.latitude, challenge.longitude)
        if evidence.verdict != "verified":
            change_status(challenge, "review", request.user,f"Photo check: {evidence.get_verdict_display()}({evidence.trust_score}/100)")
            notify_role("admin", f"Evidence flagged on challenge #{challenge.pk}: {challenge.title}", reverse("moderation_queue"))
            messages.warning(request, "Your photo needs a quick manual check. We will update yousoon.")
        else:
            messages.success(request, "Your challenge was submitted and the photo was verified.")
        return redirect("challenge_detail", pk=challenge.pk)
    return render(request, "challenges/form.html", {"form": form})
@login_required
def my_challenges(request):
    items = Challenge.objects.filter(submitted_by=request.user)
    return render(request, "challenges/mine.html", {"items": items})
@login_required
def challenge_detail(request, pk):
    challenge = get_object_or_404(Challenge, pk=pk)
    if not can_view(request.user, challenge):
        raise PermissionDenied
    return render(request, "challenges/detail.html", {"c": challenge})
@login_required
def challenge_map(request):
    return render(request, "challenges/map.html")
@login_required
def map_data(request):
    qs = Challenge.objects.filter(duplicate_of__isnull=True).exclude(status__in=["review",
        "rejected"])
    data = [
        {"id": c.pk, "title": c.title, "category": c.get_category_display(),
         "status": c.get_status_display(), "lat": c.latitude, "lng": c.longitude,
         "priority": round(c.priority_score)}
        for c in qs
    ]
    return JsonResponse({"challenges": data})