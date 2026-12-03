from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegistrationForm, TeacherProfileForm, LessonVideoForm
from .models import TeacherProfile, LessonVideo
from .decorators import admin_required, teacher_required, student_required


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


# Admin Dashboard (Dhananja)
@admin_required
def admin_dashboard(request):
    return render(request, 'dashboards/admin_dashboard.html')


# Teacher Module (Janaka - PS/2022/049)
@teacher_required
def teacher_dashboard(request):
    profile = request.user.teacher_profile
    lessons = LessonVideo.objects.filter(teacher=profile).order_by('-created_at')
    return render(request, 'dashboards/teacher_dashboard.html', {
        'profile': profile,
        'lessons': lessons,
    })


@teacher_required
def edit_teacher_profile(request):
    profile = request.user.teacher_profile
    if request.method == 'POST':
        form = TeacherProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your teacher profile has been updated!")
            return redirect('teacher_dashboard')
    else:
        form = TeacherProfileForm(instance=profile)
    return render(request, 'teacher/edit_profile.html', {'form': form})


@teacher_required
def upload_lesson(request):
    if request.method == 'POST':
        form = LessonVideoForm(request.POST, request.FILES)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.teacher = request.user.teacher_profile
            lesson.save()
            messages.success(request, "Demo lesson uploaded successfully!")
            return redirect('teacher_dashboard')
    else:
        form = LessonVideoForm()
    return render(request, 'teacher/lesson_form.html', {
        'form': form,
        'action': 'Upload',
    })


@teacher_required
def edit_lesson(request, pk):
    lesson = get_object_or_404(LessonVideo, pk=pk, teacher=request.user.teacher_profile)
    if request.method == 'POST':
        form = LessonVideoForm(request.POST, request.FILES, instance=lesson)
        if form.is_valid():
            form.save()
            messages.success(request, "Lesson updated successfully!")
            return redirect('teacher_dashboard')
    else:
        form = LessonVideoForm(instance=lesson)
    return render(request, 'teacher/lesson_form.html', {
        'form': form,
        'action': 'Edit',
        'lesson': lesson,
    })


@teacher_required
def delete_lesson(request, pk):
    lesson = get_object_or_404(LessonVideo, pk=pk, teacher=request.user.teacher_profile)
    if request.method == 'POST':
        lesson.delete()
        messages.success(request, "Lesson deleted.")
        return redirect('teacher_dashboard')
    return render(request, 'teacher/confirm_delete.html', {'lesson': lesson})


# Student Dashboard (Thilina)
@student_required
def student_dashboard(request):
    return render(request, 'dashboards/student_dashboard.html')