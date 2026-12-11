from django import forms
from .models import Challenge
class ChallengeForm(forms.ModelForm):
    image = forms.ImageField(label="Photo evidence")
    client_lat = forms.FloatField(required=False, widget=forms.HiddenInput())
    client_lon = forms.FloatField(required=False, widget=forms.HiddenInput())
    class Meta:
        model = Challenge
        fields = ["title", "description", "district", "latitude", "longitude"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "latitude": forms.HiddenInput(),
            "longitude": forms.HiddenInput(),
        }