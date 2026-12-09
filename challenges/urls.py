from django.urls import path
from . import views
urlpatterns = [
    path("new/", views.challenge_create, name="challenge_create"),
    path("mine/", views.my_challenges, name="my_challenges"),
    path("map/", views.challenge_map, name="challenge_map"),
    path("api/map/", views.map_data, name="map_data"),
    path("<int:pk>/", views.challenge_detail, name="challenge_detail"),
]
