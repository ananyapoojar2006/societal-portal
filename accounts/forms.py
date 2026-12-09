from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User
SELF_SERVICE_ROLES = [("citizen", "Citizen"), ("local_body", "Panchayat / ULB")]
class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=SELF_SERVICE_ROLES)
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "role", "district", "phone")