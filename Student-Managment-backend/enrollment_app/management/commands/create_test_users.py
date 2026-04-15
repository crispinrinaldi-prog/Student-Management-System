"""
Django management command to create test users for the enrollment portal.

Usage:
    python manage.py create_test_users

Creates:
    - 1 admin user (username: admin, password: admin123)
    - 3 test student users with linked Student records
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from enrollment_app.models import Student


class Command(BaseCommand):
    help = 'Create test admin and student users for development'

    def add_arguments(self, parser):
        parser.add_argument(
            '--admin-password',
            type=str,
            default='admin123',
            help='Password for admin user (default: admin123)',
        )
        parser.add_argument(
            '--student-password',
            type=str,
            default='student123',
            help='Password for student users (default: student123)',
        )

    def handle(self, *args, **options):
        admin_password = options['admin_password']
        student_password = options['student_password']

        # Create or get admin user
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@university.edu',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password(admin_password)
            admin_user.save()
            self.stdout.write(
                self.style.SUCCESS(f'✅ Created admin user: username=admin, password={admin_password}')
            )
        else:
            self.stdout.write(
                self.style.WARNING('⚠️  Admin user already exists (skipped)')
            )

        # Create test students
        students_data = [
            {
                'username': 'student1',
                'student_id': 'S001',
                'name': 'Alice Johnson',
                'email': 'alice@university.edu',
                'course': 'Computer Science',
                'attendance': {'classes_held': 40, 'classes_attended': 35},
                'cgpa': 8.5,
            },
            {
                'username': 'student2',
                'student_id': 'S002',
                'name': 'Bob Smith',
                'email': 'bob@university.edu',
                'course': 'Electrical Engineering',
                'attendance': {'classes_held': 45, 'classes_attended': 25},
                'cgpa': 6.2,
            },
            {
                'username': 'student3',
                'student_id': 'S003',
                'name': 'Carol Williams',
                'email': 'carol@university.edu',
                'course': 'Mechanical Engineering',
                'attendance': {'classes_held': 50, 'classes_attended': 48},
                'cgpa': 9.2,
            },
        ]

        created_count = 0
        student_usernames = []  # Store usernames for summary
        
        for student_data in students_data:
            # Make a copy to preserve original for summary
            data_copy = student_data.copy()
            username = data_copy.pop('username')
            student_usernames.append(username)
            
            # Create or get user
            user, user_created = User.objects.get_or_create(
                username=username,
                defaults={'email': data_copy['email']}
            )
            
            if user_created:
                user.set_password(student_password)
                user.save()
            
            # Create or get student record
            student, student_created = Student.objects.get_or_create(
                student_id=data_copy['student_id'],
                defaults={
                    'user': user,
                    **data_copy
                }
            )
            
            if student_created or not student.user:
                # Link user to student if not linked
                student.user = user
                student.save()
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✅ Created student: {student.student_id} - {student.name} '
                        f'(username: {username}, password: {student_password})'
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING(
                        f'⚠️  Student {data_copy["student_id"]} already exists (skipped)'
                    )
                )

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write(self.style.SUCCESS('Test Users Created Successfully!'))
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write('')
        self.stdout.write('Admin Login:')
        self.stdout.write(f'  Username: admin')
        self.stdout.write(f'  Password: {admin_password}')
        self.stdout.write('')
        self.stdout.write('Student Logins:')
        for username in student_usernames:
            self.stdout.write(
                f'  Username: {username}, '
                f'Password: {student_password}'
            )
        self.stdout.write('')
        self.stdout.write('Now you can test login from your frontend! 🎉')

