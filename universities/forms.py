from django import forms
from .models import Proposal, Team
class TeamForm(forms.ModelForm):
    class Meta:
        model = Team
        fields = ["name", "mentor", "members"]
        widgets = {"members": forms.Textarea(attrs={"rows": 4})}
class ProposalForm(forms.ModelForm):
    class Meta:
        model = Proposal
        fields = ["title", "approach", "timeline", "budget"]
        widgets = {"approach": forms.Textarea(attrs={"rows": 6})}