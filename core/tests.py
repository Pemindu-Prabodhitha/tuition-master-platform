from django.test import TestCase
from django.urls import reverse
from .models import User, TeacherProfile, Subject, LessonVideo


class AdminPanelTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(
            username='admin1',
            password='Password123!',
            email='admin@example.com',
            role='ADMIN',
        )
        self.teacher_user = User.objects.create_user(
            username='teacher1',
            first_name='Kasun',
            last_name='Silva',
            password='Password123!',
            email='kasun@example.com',
            role='TEACHER',
        )
        self.teacher_profile = TeacherProfile.objects.create(
            user=self.teacher_user,
            qualifications='B.Sc. Mathematics',
            whatsapp_number='94771234567',
            is_verified=False,
        )
        self.student_user = User.objects.create_user(
            username='student1',
            first_name='Nimal',
            last_name='Perera',
            password='Password123!',
            email='nimal@example.com',
            role='STUDENT',
        )
        self.subject = Subject.objects.create(name='Combined Maths', description='A/L Maths')
        self.lesson = LessonVideo.objects.create(
            teacher=self.teacher_profile,
            subject=self.subject,
            title='Calculus Limits Demo',
            video_url='https://www.youtube.com/watch?v=dQw4w9WgXcQ',
            is_approved=True,
        )

    def test_admin_routes_require_admin_role(self):
        protected_urls = [
            reverse('admin_dashboard'),
            reverse('manage_users'),
            reverse('add_user'),
            reverse('verify_teachers'),
            reverse('moderate_lessons'),
            reverse('manage_subjects'),
        ]
        # Anonymous redirects to login
        for url in protected_urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)

        # Student and Teacher receive 403 Forbidden
        for non_admin in (self.student_user, self.teacher_user):
            self.client.force_login(non_admin)
            for url in protected_urls:
                response = self.client.get(url)
                self.assertEqual(response.status_code, 403)

    def test_admin_dashboard_statistics(self):
        self.client.force_login(self.admin_user)
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_students'], 1)
        self.assertEqual(response.context['total_teachers'], 1)
        self.assertEqual(response.context['pending_teachers'], 1)
        self.assertEqual(response.context['total_lessons'], 1)

    def test_toggle_user_is_active_and_prevent_self_disable(self):
        self.client.force_login(self.admin_user)
        toggle_student_url = reverse('toggle_user_status', args=[self.student_user.id])
        response = self.client.post(toggle_student_url, {'next': reverse('manage_users')})
        self.assertRedirects(response, reverse('manage_users'))
        self.student_user.refresh_from_db()
        self.assertFalse(self.student_user.is_active)

        # Re-activate
        self.client.post(toggle_student_url)
        self.student_user.refresh_from_db()
        self.assertTrue(self.student_user.is_active)

        # Admin cannot deactivate themselves
        self.client.post(reverse('toggle_user_status', args=[self.admin_user.id]))
        self.admin_user.refresh_from_db()
        self.assertTrue(self.admin_user.is_active)

    def test_manage_users_role_filter_and_create_teacher(self):
        self.client.force_login(self.admin_user)
        response = self.client.get(reverse('manage_users'), {'role': 'TEACHER'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['users']), [self.teacher_user])

        create_response = self.client.post(reverse('add_user'), {
            'username': 'teacher2',
            'first_name': 'Sanduni',
            'last_name': 'Rathnayake',
            'email': 'sanduni@example.com',
            'role': 'TEACHER',
            'is_active': 'on',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertRedirects(create_response, reverse('manage_users'))
        created_teacher = User.objects.get(username='teacher2')
        self.assertTrue(hasattr(created_teacher, 'teacher_profile'))
        self.assertFalse(created_teacher.teacher_profile.is_verified)

    def test_teacher_verification_toggles(self):
        self.client.force_login(self.admin_user)
        self.client.post(reverse('approve_teacher', args=[self.teacher_profile.id]))
        self.teacher_profile.refresh_from_db()
        self.assertTrue(self.teacher_profile.is_verified)

        self.client.post(reverse('reject_teacher', args=[self.teacher_profile.id]))
        self.teacher_profile.refresh_from_db()
        self.assertFalse(self.teacher_profile.is_verified)

        self.client.post(reverse('toggle_teacher_verification', args=[self.teacher_profile.id]))
        self.teacher_profile.refresh_from_db()
        self.assertTrue(self.teacher_profile.is_verified)

    def test_lesson_moderation_toggle(self):
        self.client.force_login(self.admin_user)
        toggle_url = reverse('toggle_lesson_status', args=[self.lesson.id])
        self.client.post(toggle_url)
        self.lesson.refresh_from_db()
        self.assertFalse(self.lesson.is_approved)

        self.client.post(toggle_url)
        self.lesson.refresh_from_db()
        self.assertTrue(self.lesson.is_approved)

    def test_subject_management(self):
        self.client.force_login(self.admin_user)
        # Cannot delete subject with lessons
        self.client.post(reverse('delete_subject', args=[self.subject.id]))
        self.assertTrue(Subject.objects.filter(id=self.subject.id).exists())

        # Create and delete unused subject
        self.client.post(reverse('manage_subjects'), {
            'name': 'Physics',
            'description': 'A/L Physics',
        })
        physics = Subject.objects.get(name='Physics')
        self.client.post(reverse('delete_subject', args=[physics.id]))
        self.assertFalse(Subject.objects.filter(id=physics.id).exists())
