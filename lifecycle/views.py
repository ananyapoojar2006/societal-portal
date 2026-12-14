from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from challenges.models import Challenge
from challenges.permissions import can_view
from industry.models import Offer

from .forms import IPRecordForm, MilestoneDoneForm, MilestoneForm, OutcomeForm
from .models import Milestone, Outcome
from .services import change_status
def can_manage(user, challenge):
    """Admin, or the coordinator of the university the challenge is assigned to."""
    if user.is_superuser or user.role == "admin":
        return True
    university = getattr(user, "university", None)
    return bool(university and challenge.assigned_university_id == university.pk)
def advance_options(user, challenge):
    options = []
    if not can_manage(user, challenge):
        return options
    pilot_ok = Offer.objects.filter(
        proposal__team__challenge=challenge, kind="pilot", status="accepted").exists()
    if challenge.status == "in_progress" and pilot_ok:
        options.append(("pilot", "Start pilot"))
    is_admin = user.is_superuser or user.role == "admin"
    if challenge.status == "pilot" and is_admin and not challenge.milestones.filter(done=False).exists():
        options.append(("implemented", "Mark implemented"))
    return options
@login_required
def project(request, pk):
    challenge = get_object_or_404(Challenge, pk=pk)

    if not can_view(request.user, challenge):
        raise PermissionDenied

    return render(request, "lifecycle/project.html", {
        "c": challenge,
        "milestones": challenge.milestones.all(),
        "log": challenge.status_log.select_related("changed_by"),
        "manage": can_manage(request.user, challenge),
        "options": advance_options(request.user, challenge),
        "milestone_form": MilestoneForm(),
        "done_form": MilestoneDoneForm(),

        # New forms
        "ip_form": IPRecordForm(),
        "outcome_form": OutcomeForm(
            instance=getattr(challenge, "outcome", None)
        ),
    })
@login_required
@require_POST
def milestone_add(request, pk):
    challenge = get_object_or_404(Challenge, pk=pk)
    if not can_manage(request.user, challenge):
        raise PermissionDenied
    form = MilestoneForm(request.POST)
    if form.is_valid():
        milestone = form.save(commit=False)
        milestone.challenge = challenge
        milestone.save()
        messages.success(request, "Milestone added.")
    else:
        messages.error(request, "Please enter a title and a valid due date.")
    return redirect("project", pk=pk)
@login_required
@require_POST
def ip_add(request, pk):
    challenge = get_object_or_404(Challenge, pk=pk)
    if not can_manage(request.user, challenge):
        raise PermissionDenied
    form = IPRecordForm(request.POST)
    if form.is_valid():
        record = form.save(commit=False)
        record.challenge = challenge
        record.save()
        messages.success(request, "IP record added.")
    else:
        messages.error(request, "Please check the IP record fields.")
    return redirect("project", pk=pk)
@login_required
@require_POST
def outcome_save(request, pk):
    challenge = get_object_or_404(Challenge, pk=pk)
    if not can_manage(request.user, challenge):
        raise PermissionDenied
    instance = Outcome.objects.filter(challenge=challenge).first()
    form = OutcomeForm(request.POST, instance=instance)
    if form.is_valid():
        outcome = form.save(commit=False)
        outcome.challenge = challenge
        outcome.save()
        messages.success(request, "Impact outcome saved.")
    else:
        messages.error(request, "Please check the outcome fields.")
    return redirect("project", pk=pk)
@login_required
@require_POST
def milestone_done(request, pk):
    milestone = get_object_or_404(Milestone, pk=pk)
    if not can_manage(request.user, milestone.challenge):
        raise PermissionDenied
    form = MilestoneDoneForm(request.POST, request.FILES, instance=milestone)
    if form.is_valid():
        milestone = form.save(commit=False)
        milestone.done = True
        milestone.completed_at = timezone.now()
        milestone.save()
        messages.success(request, "Milestone marked as done.")
    else:
        messages.error(request, "Could not save the deliverable.")
    return redirect("project", pk=milestone.challenge_id)
@login_required
@require_POST
def advance(request, pk):
    challenge = get_object_or_404(Challenge, pk=pk)
    target = request.POST.get("status")
    if target not in [value for value, _ in advance_options(request.user, challenge)]:
        raise PermissionDenied
    try:
        change_status(challenge, target, request.user, request.POST.get("note", ""))
        messages.success(request, f"Status changed to {challenge.get_status_display()}.")
    except ValueError as exc:
        messages.error(request, str(exc))
    return redirect("project", pk=pk)