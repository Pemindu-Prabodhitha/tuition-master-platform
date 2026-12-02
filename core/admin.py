from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, TeacherProfile, Subject, LessonVideo


class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Role Info', {'fields': ('role',)}),
    )
    list_display = ['username', 'email', 'role', 'is_active', 'is_staff']


admin.site.register(User, CustomUserAdmin)
admin.site.register(TeacherProfile)
admin.site.register(Subject)
admin.site.register(LessonVideo)