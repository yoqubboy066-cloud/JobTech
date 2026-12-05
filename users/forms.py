from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class RegisterForm(UserCreationForm):
    role = forms.ChoiceField(
        choices=User.Role.choices,
        widget=forms.RadioSelect,
        initial=User.Role.JOB_SEEKER,
        label="Siz kimsiz?",
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "phone", "role")
        labels = {
            "username": "Login",
            "email": "Email",
            "phone": "Telefon raqam",
        }