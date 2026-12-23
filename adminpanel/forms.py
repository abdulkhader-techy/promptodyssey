from django import forms
from challenges.models import Challenge

class AdminChallengeForm(forms.ModelForm):
    class Meta:
        model = Challenge
        fields = [
            "title",
            "difficulty",
            "xp_reward",
            "scenario",
            "goal",
            "constraints",
            "expected_output",
            "is_active",
            "is_today"
        ]

        widgets = {
            "title": forms.TextInput(attrs={"class": "input"}),
            "difficulty": forms.Select(attrs={"class": "input"}),
            "xp_reward": forms.NumberInput(attrs={"class": "input"}),
            "scenario": forms.Textarea(attrs={"class": "textarea", "rows": 4}),
            "goal": forms.Textarea(attrs={"class": "textarea", "rows": 3}),
            "constraints": forms.Textarea(attrs={"class": "textarea", "rows": 3}),
            "expected_output": forms.Textarea(attrs={"class": "textarea", "rows": 3}),
        }
