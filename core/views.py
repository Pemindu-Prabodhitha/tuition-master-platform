import re
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .forms import UserRegistrationForm
from .models import TeacherProfile, Subject, LessonVideo
from .decorators import admin_required, teacher_required, student_required


def _to_embed_url(url):
    """Converts common YouTube URLs into an embeddable URL if applicable."""
    if not url:
        return None
    yt_match = re.search(r'(?:v=|/embed/|youtu\.be/)([A-Za-z0-9_-]{11})', url)
    if yt_match:
        return f"https://www.youtube.com/embed/{yt_match.group(1)}"
    return url


def home(request):
    return render(request, 'home.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Automatically initialize a TeacherProfile when a Teacher registers
            if user.role == 'TEACHER':
                TeacherProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! Account created successfully.")
            return redirect('dashboard_redirect')
    else:
        form = UserRegistrationForm()
    return render(request, 'auth/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard_redirect')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'auth/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


@login_required
def dashboard_redirect(request):
    if request.user.role == 'ADMIN' or request.user.is_superuser:
        return redirect('admin_dashboard')
    elif request.user.role == 'TEACHER':
        return redirect('teacher_dashboard')
    return redirect('student_dashboard')


# Placeholder Dashboards (to be expanded by Dhananja ,Janaka and Thilina)
@admin_required
def admin_dashboard(request):
    return render(request, 'dashboards/admin_dashboard.html')


@teacher_required
def teacher_dashboard(request):
    return render(request, 'dashboards/teacher_dashboard.html')


@student_required
def student_dashboard(request):
    query = request.GET.get('q', '').strip()
    selected_subject = request.GET.get('subject', '').strip()

    lessons_qs = LessonVideo.objects.filter(
        is_approved=True,
        teacher__is_verified=True
    ).select_related('teacher__user', 'subject').order_by('-created_at')

    if query:
        lessons_qs = lessons_qs.filter(
            Q(title__icontains=query) |
            Q(subject__name__icontains=query) |
            Q(teacher__user__first_name__icontains=query)
        )

    if selected_subject:
        lessons_qs = lessons_qs.filter(subject__id=selected_subject)

    lessons = []
    for lesson in lessons_qs:
        lesson.embed_url = _to_embed_url(lesson.video_url)
        lessons.append(lesson)

    subjects = Subject.objects.order_by('name')

    context = {
        'lessons': lessons,
        'subjects': subjects,
        'query': query,
        'selected_subject': selected_subject,
    }
    return render(request, 'dashboards/student_dashboard.html', context)