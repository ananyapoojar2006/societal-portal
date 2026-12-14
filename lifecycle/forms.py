
from django import forms
from .models import Milestone, IPRecord, Outcome


class MilestoneForm(forms.ModelForm):
    class Meta:
        model = Milestone
        fields = ["title", "due_date"]
        widgets = {
            "due_date": forms.DateInput(attrs={"type": "date"}),
        }


class MilestoneDoneForm(forms.ModelForm):
    class Meta:
        model = Milestone
        fields = ["deliverable", "testing_notes"]
        widgets = {
            "testing_notes": forms.Textarea(attrs={"rows": 3}),
        }


class IPRecordForm(forms.ModelForm):
    class Meta:
        model = IPRecord
        fields = ["kind", "title", "reference_no", "filed_on"]
        widgets = {
            "filed_on": forms.DateInput(attrs={"type": "date"}),
        }


class OutcomeForm(forms.ModelForm):
    class Meta:
        model = Outcome
        fields = ["beneficiaries", "summary"]
        widgets = {
            "summary": forms.Textarea(attrs={"rows": 3}),
        }
