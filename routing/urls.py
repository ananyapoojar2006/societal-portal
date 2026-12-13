from django.urls import path
from . import views
urlpatterns = [
    path("queue/", views.queue, name="routing_queue"),
    path("assign/<int:pk>/", views.assign, name="routing_assign"),
    
]