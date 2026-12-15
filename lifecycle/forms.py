
import os

from django import forms
from django.core.exceptions import ValidationError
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

    def clean_deliverable(self):
        upload = self.cleaned_data.get("deliverable")

        if upload and hasattr(upload, "size"):
            if upload.size > 10 * 1024 * 1024:
                raise ValidationError(
                    "Files must be 10 MB or smaller."
                )

            if os.path.splitext(upload.name)[1].lower() not in (
                ".pdf", ".docx", ".zip", ".png", ".jpg", ".jpeg"
            ):
                raise ValidationError(
                    "Allowed file types: pdf, docx, zip, png, jpg."
                )

        return upload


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
