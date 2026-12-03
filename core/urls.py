from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_redirect, name='dashboard_redirect'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/admin/users/', views.manage_users, name='manage_users'),
    path('dashboard/admin/users/add/', views.add_user, name='add_user'),
    path('dashboard/admin/users/<int:user_id>/edit/', views.edit_user, name='edit_user'),
    path('dashboard/admin/users/<int:user_id>/toggle/', views.toggle_user_status, name='toggle_user_status'),
    path('dashboard/admin/teachers/verify/', views.verify_teachers, name='verify_teachers'),
    path('dashboard/admin/teachers/<int:teacher_id>/toggle/', views.toggle_teacher_verification, name='toggle_teacher_verification'),
    path('dashboard/admin/teachers/<int:teacher_id>/approve/', views.approve_teacher, name='approve_teacher'),
    path('dashboard/admin/teachers/<int:teacher_id>/reject/', views.reject_teacher, name='reject_teacher'),
    path('dashboard/admin/lessons/moderate/', views.moderate_lessons, name='moderate_lessons'),
    path('dashboard/admin/lessons/<int:lesson_id>/toggle/', views.toggle_lesson_status, name='toggle_lesson_status'),
    path('dashboard/admin/subjects/', views.manage_subjects, name='manage_subjects'),
    path('dashboard/admin/subjects/<int:subject_id>/delete/', views.delete_subject, name='delete_subject'),
    path('dashboard/teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('dashboard/student/', views.student_dashboard, name='student_dashboard'),
]