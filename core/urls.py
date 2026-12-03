from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_redirect, name='dashboard_redirect'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('dashboard/teacher/profile/edit/', views.edit_teacher_profile, name='edit_teacher_profile'),
    path('dashboard/teacher/lessons/upload/', views.upload_lesson, name='upload_lesson'),
    path('dashboard/teacher/lessons/<int:pk>/edit/', views.edit_lesson, name='edit_lesson'),
    path('dashboard/teacher/lessons/<int:pk>/delete/', views.delete_lesson, name='delete_lesson'),
    path('dashboard/student/', views.student_dashboard, name='student_dashboard'),
]