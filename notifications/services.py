from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from .models import Notification
def notify(user, message, link="", email=True):
    """Create an in-app notification and, if the user has an email address, send an email."""
    if user is None:
        return None
    note = Notification.objects.create(user=user, message=message[:255], link=link)
    if email and user.email:
        body = message + (f"\n\nOpen: {link}" if link else "")
        send_mail("Societal Portal: " + message[:60], body, None, [user.email], fail_silently=True)
    return note
def notify_role(role, message, link=""):
    for user in get_user_model().objects.filter(role=role):
        notify(user, message, link)