from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Subject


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


class AdminUserCreateForm(UserCreationForm):
    ROLE_SELECTION = (
        ('STUDENT', 'Student'),
        ('TEACHER', 'Teacher'),
    )
    role = forms.ChoiceField(choices=ROLE_SELECTION, initial='STUDENT')
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)
    email = forms.EmailField(required=True)
    is_active = forms.BooleanField(required=False, initial=True, label='Account Active')

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'role', 'is_active']


class AdminUserEditForm(forms.ModelForm):
    ROLE_SELECTION = (
        ('STUDENT', 'Student'),
        ('TEACHER', 'Teacher'),
    )
    role = forms.ChoiceField(choices=ROLE_SELECTION)
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'role', 'is_active']


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ['name', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }