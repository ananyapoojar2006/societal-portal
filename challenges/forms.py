from django import forms
from .models import Challenge
class ChallengeForm(forms.ModelForm):
    image = forms.ImageField(label="Photo evidence")
    class Meta:
        model = Challenge
        fields = ["title", "description", "district", "latitude", "longitude"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "latitude": forms.HiddenInput(),
            "longitude": forms.HiddenInput(),
        }