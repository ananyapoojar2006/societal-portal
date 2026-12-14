from django.urls import path
from . import views
urlpatterns = [
    path("browse/", views.browse, name="industry_browse"),
    path("offer/<int:proposal_id>/", views.offer_create, name="offer_create"),
    path("offers/", views.my_offers, name="my_offers"),
    path("offers/<int:pk>/decide/", views.offer_decide, name="offer_decide"),
]