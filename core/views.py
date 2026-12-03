from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from .forms import (
    UserRegistrationForm,
    AdminUserCreateForm,
    AdminUserEditForm,
    SubjectForm,
)
from .models import User, TeacherProfile, Subject, LessonVideo
from .decorators import admin_required, teacher_required, student_required


def _safe_next_redirect(request, fallback_name):
    """Redirect to a validated local 'next' target or fall back to a named view."""
    next_url = request.POST.get('next') or request.GET.get('next')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect(fallback_name)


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


# Admin Panel Module (Dhananja Milindu - PS/2022/070)
@admin_required
def admin_dashboard(request):
    """Render platform statistics, analytics charts, and quick admin moderation controls."""
    teachers_qs = User.objects.filter(role='TEACHER')
    students_qs = User.objects.filter(role='STUDENT')
    managed_users = User.objects.filter(role__in=['TEACHER', 'STUDENT']).select_related(
        'teacher_profile'
    ).order_by('-date_joined')
    teacher_profiles = TeacherProfile.objects.select_related('user').order_by('is_verified', '-id')
    lessons = LessonVideo.objects.select_related('teacher__user', 'subject').order_by('-created_at')
    subjects = Subject.objects.annotate(
        lesson_count=Count('lessons', distinct=True),
        teacher_count=Count('lessons__teacher', distinct=True),
    ).order_by('name')

    total_students = students_qs.count()
    total_teachers = teachers_qs.count()
    verified_teachers = TeacherProfile.objects.filter(is_verified=True).count()
    pending_teachers = TeacherProfile.objects.filter(is_verified=False).count()
    total_lessons = lessons.count()
    approved_lessons = lessons.filter(is_approved=True).count()
    hidden_lessons = lessons.filter(is_approved=False).count()

    user_chart_data = {
        'students': total_students,
        'teachers': verified_teachers,
        'pending': pending_teachers,
    }
    subject_chart_data = {
        'labels': [s.name for s in subjects],
        'lessons': [s.lesson_count for s in subjects],
        'teachers': [s.teacher_count for s in subjects],
    }

    context = {
        'total_students': total_students,
        'total_teachers': total_teachers,
        'verified_teachers': verified_teachers,
        'pending_teachers': pending_teachers,
        'total_lessons': total_lessons,
        'approved_lessons': approved_lessons,
        'hidden_lessons': hidden_lessons,
        'users': managed_users,
        'teacher_profiles': teacher_profiles,
        'lessons': lessons,
        'subjects': subjects,
        'user_chart_data': user_chart_data,
        'subject_chart_data': subject_chart_data,
    }
    return render(request, 'dashboards/admin_dashboard.html', context)


@admin_required
def manage_users(request):
    """List and filter teachers and students for account activation and editing."""
    role_filter = request.GET.get('role', 'all').upper()
    status_filter = request.GET.get('status', 'all').lower()
    query = request.GET.get('q', '').strip()

    if role_filter == 'TEACHER':
        users_qs = User.objects.filter(role='TEACHER')
    elif role_filter == 'STUDENT':
        users_qs = User.objects.filter(role='STUDENT')
    else:
        role_filter = 'ALL'
        users_qs = User.objects.filter(role__in=['TEACHER', 'STUDENT'])

    if status_filter == 'active':
        users_qs = users_qs.filter(is_active=True)
    elif status_filter == 'inactive':
        users_qs = users_qs.filter(is_active=False)
    else:
        status_filter = 'all'

    if query:
        users_qs = users_qs.filter(
            Q(username__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(email__icontains=query)
        )

    users = users_qs.select_related('teacher_profile').order_by('-date_joined')
    return render(request, 'admin_panel/manage_users.html', {
        'users': users,
        'role_filter': role_filter,
        'status_filter': status_filter,
        'query': query,
    })


@admin_required
def add_user(request):
    """Create a new student or teacher account from the admin panel."""
    if request.method == 'POST':
        form = AdminUserCreateForm(request.POST)
        if form.is_valid():
            user = form.save()
            if user.role == 'TEACHER':
                TeacherProfile.objects.get_or_create(user=user)
            messages.success(request, f"User '{user.username}' created successfully.")
            return redirect('manage_users')
    else:
        form = AdminUserCreateForm()

    return render(request, 'admin_panel/user_form.html', {
        'form': form,
        'mode': 'add',
    })


@admin_required
def edit_user(request, user_id):
    """Update an existing student or teacher account."""
    user_obj = get_object_or_404(User, id=user_id, role__in=['TEACHER', 'STUDENT'])
    if request.method == 'POST':
        form = AdminUserEditForm(request.POST, instance=user_obj)
        if form.is_valid():
            updated_user = form.save()
            if updated_user.role == 'TEACHER':
                TeacherProfile.objects.get_or_create(user=updated_user)
            messages.success(request, f"User '{updated_user.username}' updated successfully.")
            return redirect('manage_users')
    else:
        form = AdminUserEditForm(instance=user_obj)

    return render(request, 'admin_panel/user_form.html', {
        'form': form,
        'mode': 'edit',
        'target_user': user_obj,
    })


@admin_required
@require_POST
def toggle_user_status(request, user_id):
    """Toggle User.is_active to activate or deactivate a student/teacher account."""
    user_obj = get_object_or_404(User, id=user_id)
    if user_obj == request.user:
        messages.error(request, "You cannot deactivate your own admin account.")
        return _safe_next_redirect(request, 'manage_users')

    user_obj.is_active = not user_obj.is_active
    user_obj.save(update_fields=['is_active'])
    state_label = "activated" if user_obj.is_active else "deactivated"
    messages.success(request, f"Account '{user_obj.username}' has been {state_label}.")
    return _safe_next_redirect(request, 'manage_users')


@admin_required
def verify_teachers(request):
    """List teacher profiles filtered by verification status."""
    status_filter = request.GET.get('status', 'pending').lower()
    query = request.GET.get('q', '').strip()

    teachers_qs = TeacherProfile.objects.select_related('user').order_by('is_verified', '-id')
    if status_filter == 'pending':
        teachers_qs = teachers_qs.filter(is_verified=False)
    elif status_filter == 'verified':
        teachers_qs = teachers_qs.filter(is_verified=True)
    else:
        status_filter = 'all'

    if query:
        teachers_qs = teachers_qs.filter(
            Q(user__username__icontains=query)
            | Q(user__first_name__icontains=query)
            | Q(user__last_name__icontains=query)
            | Q(user__email__icontains=query)
            | Q(qualifications__icontains=query)
        )

    return render(request, 'admin_panel/verify_teachers.html', {
        'teachers': teachers_qs,
        'status_filter': status_filter,
        'query': query,
    })


def _set_teacher_verification(request, teacher_id, verified):
    """Persist TeacherProfile.is_verified and notify the admin."""
    profile = get_object_or_404(TeacherProfile.objects.select_related('user'), id=teacher_id)
    profile.is_verified = verified
    profile.save(update_fields=['is_verified'])
    teacher_name = profile.user.get_full_name() or profile.user.username
    status_msg = "verified and approved" if verified else "marked as unverified"
    messages.success(request, f"Teacher '{teacher_name}' is now {status_msg}.")
    return _safe_next_redirect(request, 'verify_teachers')


@admin_required
@require_POST
def toggle_teacher_verification(request, teacher_id):
    """Toggle TeacherProfile.is_verified between verified and pending."""
    profile = get_object_or_404(TeacherProfile, id=teacher_id)
    return _set_teacher_verification(request, teacher_id, not profile.is_verified)


@admin_required
@require_POST
def approve_teacher(request, teacher_id):
    """Mark a teacher profile as verified (is_verified=True)."""
    return _set_teacher_verification(request, teacher_id, True)


@admin_required
@require_POST
def reject_teacher(request, teacher_id):
    """Revoke verification from a teacher profile (is_verified=False)."""
    return _set_teacher_verification(request, teacher_id, False)


@admin_required
def moderate_lessons(request):
    """List uploaded lessons for content approval moderation."""
    status_filter = request.GET.get('status', 'all').lower()
    query = request.GET.get('q', '').strip()

    lessons_qs = LessonVideo.objects.select_related('teacher__user', 'subject').order_by('-created_at')
    if status_filter == 'approved':
        lessons_qs = lessons_qs.filter(is_approved=True)
    elif status_filter == 'hidden':
        lessons_qs = lessons_qs.filter(is_approved=False)
    else:
        status_filter = 'all'

    if query:
        lessons_qs = lessons_qs.filter(
            Q(title__icontains=query)
            | Q(subject__name__icontains=query)
            | Q(teacher__user__username__icontains=query)
            | Q(teacher__user__first_name__icontains=query)
        )

    return render(request, 'admin_panel/moderate_lessons.html', {
        'lessons': lessons_qs,
        'status_filter': status_filter,
        'query': query,
    })


@admin_required
@require_POST
def toggle_lesson_status(request, lesson_id):
    """Toggle LessonVideo.is_approved to approve or hide a lesson."""
    lesson = get_object_or_404(LessonVideo, id=lesson_id)
    lesson.is_approved = not lesson.is_approved
    lesson.save(update_fields=['is_approved'])
    state_label = "approved" if lesson.is_approved else "hidden"
    messages.success(request, f"Lesson '{lesson.title}' has been {state_label}.")
    return _safe_next_redirect(request, 'moderate_lessons')


@admin_required
def manage_subjects(request):
    """View and create lesson subjects from the admin panel."""
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            subject = form.save()
            messages.success(request, f"Subject '{subject.name}' added.")
            return redirect('manage_subjects')
    else:
        form = SubjectForm()

    subjects = Subject.objects.annotate(lesson_count=Count('lessons')).order_by('name')
    return render(request, 'admin_panel/manage_subjects.html', {
        'form': form,
        'subjects': subjects,
    })


@admin_required
@require_POST
def delete_subject(request, subject_id):
    """Delete a subject only if no lessons currently reference it."""
    subject = get_object_or_404(Subject, id=subject_id)
    if subject.lessons.exists():
        messages.error(request, f"Cannot delete '{subject.name}' because lessons are assigned to it.")
    else:
        name = subject.name
        subject.delete()
        messages.success(request, f"Subject '{name}' deleted.")
    return redirect('manage_subjects')


@teacher_required
def teacher_dashboard(request):
    return render(request, 'dashboards/teacher_dashboard.html')


@student_required
def student_dashboard(request):
    return render(request, 'dashboards/student_dashboard.html')