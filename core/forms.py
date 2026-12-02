from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class UserRegistrationForm(UserCreationForm):
    ROLE_SELECTION = (
        ('STUDENT', 'Student'),
        ('TEACHER', 'Teacher'),
    )
    role = forms.ChoiceField(choices=ROLE_SELECTION, widget=forms.RadioSelect, initial='STUDENT')
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'role']