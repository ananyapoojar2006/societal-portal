from django.urls import path
from . import views
urlpatterns = [
    path("dashboard/", views.dashboard, name="university_dashboard"),
    path("challenge/<int:challenge_id>/team/", views.team_create, name="team_create"),
    path("team/<int:team_id>/proposal/", views.proposal_create, name="proposal_create"),
    path("proposals/review/", views.proposals_review, name="proposals_review"),
    path("proposals/<int:pk>/decide/", views.proposal_decide, name="proposal_decide"),
]