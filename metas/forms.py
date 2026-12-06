from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Goal, CheckIn, Review, Area, Reminder

D = forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")


class SignupForm(UserCreationForm):
    email = forms.EmailField(label="Correo (aquí llegan tus recordatorios)")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def clean_email(self):
        e = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=e).exists():
            raise forms.ValidationError("Ya existe una cuenta con ese correo.")
        return e


class GoalForm(forms.ModelForm):
    def __init__(self, *a, user=None, **k):
        super().__init__(*a, **k)
        self.fields["area"].queryset = Area.objects.filter(owner=user)

    class Meta:
        model = Goal
        exclude = ["owner", "created"]
        widgets = {"start": D, "due": D, "why": forms.Textarea(attrs={"rows": 2}), "plan": forms.Textarea(attrs={"rows": 3})}


class AreaForm(forms.ModelForm):
    class Meta:
        model = Area
        fields = ["name"]


class CheckInForm(forms.ModelForm):
    class Meta:
        model = CheckIn
        fields = ["date", "amount", "note"]
        widgets = {"date": D}


class ReminderForm(forms.ModelForm):
    class Meta:
        model = Reminder
        fields = ["remind_on", "message", "repeat"]
        widgets = {"remind_on": D}


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        exclude = ["owner"]
        widgets = {"date": D, "wins": forms.Textarea(attrs={"rows": 3}), "fails": forms.Textarea(attrs={"rows": 3}), "adjust": forms.Textarea(attrs={"rows": 3})}
