from django import forms
from .models import Offer
class OfferForm(forms.ModelForm):
    class Meta:
        model = Offer
        fields = ["kind", "amount", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 3})}
    def clean(self):
        data = super().clean()
        if data.get("kind") == "funding" and not data.get("amount"):
            self.add_error("amount", "Enter the amount for a funding offer.")
        return data