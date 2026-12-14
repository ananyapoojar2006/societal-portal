from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from accounts.decorators import role_required
from universities.models import Proposal
from .forms import OfferForm
from .models import Offer
from django.urls import reverse
from notifications.services import notify
def _partner(user):
    return getattr(user, "partner", None)
@role_required("industry")
def browse(request):
    proposals = (Proposal.objects
                 .filter(status="approved", team__challenge__evidence__verdict="verified")
                 .select_related("team__challenge", "team__university").distinct())
    return render(request, "industry/browse.html", {"proposals": proposals})
@role_required("industry")
def offer_create(request, proposal_id):
    partner = _partner(request.user)
    if not partner:
        raise PermissionDenied
    proposal = get_object_or_404(Proposal, pk=proposal_id, status="approved")
    form = OfferForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        offer = form.save(commit=False)
        offer.proposal, offer.partner = proposal, partner
        offer.save()
        notify(proposal.team.university.coordinator, f"New {offer.get_kind_display().lower()} offer from {partner.org_name} for '{proposal.title}'.",
               reverse("university_dashboard"))
        messages.success(request, "Your offer was sent to the university team.")
        return redirect("my_offers")
    return render(request, "industry/form.html", {"form": form, "proposal": proposal})
@role_required("industry")
def my_offers(request):
    partner = _partner(request.user)
    offers = partner.offers.select_related("proposal__team__challenge") if partner else []
    return render(request, "industry/offers.html", {"offers": offers})
@role_required("university")
@require_POST
def offer_decide(request, pk):
    offer = get_object_or_404(Offer, pk=pk)
    university = getattr(request.user, "university", None)
    if not university or offer.proposal.team.university_id != university.pk:
        raise PermissionDenied
    if offer.status == "offered":
        offer.status = "accepted" if request.POST.get("decision") == "accept" else "declined"
        offer.save()
        notify(offer.partner.user, f"Your offer for '{offer.proposal.title}' was {offer.status}.",reverse("my_offers"))
        messages.success(request, f"Offer {offer.status}.")
    return redirect("university_dashboard")