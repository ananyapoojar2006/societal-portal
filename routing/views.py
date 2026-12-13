from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from accounts.decorators import role_required
from challenges.models import Challenge
from universities.models import University
from .matchers import suggest_universities
@role_required("admin")
def queue(request):
    waiting = Challenge.objects.filter(
        status="submitted", duplicate_of__isnull=True, assigned_university__isnull=True)
    rows = [{"challenge": c, "suggestions": suggest_universities(c)} for c in waiting]
    return render(request, "routing/queue.html",
                  {"rows": rows, "universities": University.objects.all()})
@role_required("admin")
@require_POST
def assign(request, pk):
    challenge = get_object_or_404(Challenge, pk=pk)
    university = get_object_or_404(University, pk=request.POST.get("university"))
    challenge.assigned_university = university
    challenge.status = "routed"
    challenge.save(update_fields=["assigned_university", "status"])
    messages.success(request, f"Challenge #{challenge.pk} routed to {university.name}.")
    return redirect("routing_queue")
