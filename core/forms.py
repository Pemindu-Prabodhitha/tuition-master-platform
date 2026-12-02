from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, TeacherProfile, LessonVideo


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


class TeacherProfileForm(forms.ModelForm):
    class Meta:
        model = TeacherProfile
        fields = ['qualifications', 'bio', 'phone_number', 'whatsapp_number']
        widgets = {
            'qualifications': forms.TextInput(attrs={'placeholder': 'e.g., BSc in Mathematics, University of Kelaniya'}),
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Tell students about your teaching experience...'}),
            'phone_number': forms.TextInput(attrs={'placeholder': 'e.g., 0771234567'}),
            'whatsapp_number': forms.TextInput(attrs={'placeholder': 'e.g., 94771234567 (with country code, no +)'}),
        }


class LessonVideoForm(forms.ModelForm):
    class Meta:
        model = LessonVideo
        fields = ['subject', 'title', 'description', 'video_file', 'video_url']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g., Introduction to Calculus - Part 1'}),
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Brief overview of what this demo lesson covers...'}),
            'video_url': forms.URLInput(attrs={'placeholder': 'https://www.youtube.com/embed/... (optional if uploading a file)'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        video_file = cleaned_data.get('video_file')
        video_url = cleaned_data.get('video_url')

        if not video_file and not video_url:
            raise forms.ValidationError(
                "Please either upload a video file or provide a video URL."
            )
        return cleaned_data