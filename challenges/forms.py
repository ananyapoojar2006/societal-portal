
from django import forms
from django.core.exceptions import ValidationError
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

    def clean_image(self):
        image = self.cleaned_data["image"]

        if image.size > 5 * 1024 * 1024:
            raise ValidationError("The photo must be 5 MB or smaller.")

        image_format = getattr(
            getattr(image, "image", None), "format", None
        )

        if image_format not in ("JPEG", "PNG"):
            raise ValidationError(
                "Only JPEG or PNG photos are accepted."
            )

        return image
