from django import forms
from .models import Milestone
class MilestoneForm(forms.ModelForm):
    class Meta:
        model = Milestone
        fields = ["title", "due_date"]
        widgets = {"due_date": forms.DateInput(attrs={"type": "date"})}
class MilestoneDoneForm(forms.ModelForm):
    class Meta:
        model = Milestone
        fields = ["deliverable", "testing_notes"]
        widgets = {"testing_notes": forms.Textarea(attrs={"rows": 2})}
