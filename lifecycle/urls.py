from django.urls import path
from . import views
urlpatterns = [
    path("<int:pk>/", views.project, name="project"),
    path("<int:pk>/milestone/add/", views.milestone_add, name="milestone_add"),
    path("milestone/<int:pk>/done/", views.milestone_done, name="milestone_done"),
    path("<int:pk>/advance/", views.advance, name="advance"),
      path("<int:pk>/ip/add/", views.ip_add, name="ip_add"),
    path("<int:pk>/outcome/", views.outcome_save, name="outcome_save"),
]
