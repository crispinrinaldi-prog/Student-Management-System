"""
Django management command to generate sample student and teacher data.

Usage:
    python manage.py generate_sample_data

Creates:
    - 20 sample students with subjects and marks
    - 3-4 teacher accounts
    - Sample payment records
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from enrollment_app.models import Student, Subject, Payment, Teacher
from datetime import date, timedelta
import random


class Command(BaseCommand):
    help = 'Generate sample student and teacher data for testing'

    def handle(self, *args, **options):
        # Create teachers
        teachers_data = [
            {'username': 'teacher_math', 'name': 'Dr. Mathematics', 'email': 'math@university.edu', 'subjects': ['Mathematics']},
            {'username': 'teacher_physics', 'name': 'Prof. Physics', 'email': 'physics@university.edu', 'subjects': ['Physics']},
            {'username': 'teacher_chemistry', 'name': 'Dr. Chemistry', 'email': 'chemistry@university.edu', 'subjects': ['Chemistry']},
            {'username': 'teacher_english', 'name': 'Ms. English', 'email': 'english@university.edu', 'subjects': ['English']},
        ]
        
        created_teachers = []
        for teacher_data in teachers_data:
            username = teacher_data.pop('username')
            subjects = teacher_data.pop('subjects')
            
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'email': teacher_data['email']}
            )
            
            if created:
                user.set_password('teacher123')
                user.save()
            
            teacher, t_created = Teacher.objects.get_or_create(
                user=user,
                defaults={**teacher_data, 'subjects': subjects}
            )
            
            if not teacher.subjects:
                teacher.subjects = subjects
                teacher.save()
            
            created_teachers.append(teacher)
            self.stdout.write(
                self.style.SUCCESS(f'✅ Created/Updated teacher: {teacher.name} - {", ".join(subjects)}')
            )
        
        # Subject names
        all_subjects = ['Mathematics', 'Physics', 'Chemistry', 'English']
        
        # Create 20 students
        courses = ['Computer Science', 'Electrical Engineering', 'Mechanical Engineering', 'Civil Engineering']
        
        for i in range(1, 21):
            student_id = f'S{str(i).zfill(3)}'
            
            # Check if student exists
            student, created = Student.objects.get_or_create(
                student_id=student_id,
                defaults={
                    'name': f'Student {i}',
                    'email': f'student{i}@university.edu',
                    'course': random.choice(courses),
                    'cgpa': None,
                }
            )
            
            if not created:
                continue  # Skip if already exists
            
            # Create user for student
            username = f'student{i}'
            user, u_created = User.objects.get_or_create(
                username=username,
                defaults={'email': student.email}
            )
            
            if u_created:
                user.set_password('student123')
                user.save()
            
            student.user = user
            student.save()
            
            # Create subjects for student (3-4 subjects)
            num_subjects = random.randint(3, 4)
            selected_subjects = random.sample(all_subjects, num_subjects)
            
            for subject_name in selected_subjects:
                classes_held = random.randint(30, 60)
                classes_attended = random.randint(int(classes_held * 0.6), classes_held)
                marks = round(random.uniform(60, 95), 2) if random.random() > 0.1 else None  # 90% chance of having marks
                
                Subject.objects.create(
                    student=student,
                    name=subject_name,
                    code=f'{subject_name[:4].upper()}{random.randint(100, 999)}',
                    classes_held=classes_held,
                    classes_attended=classes_attended,
                    marks=marks
                )
            
            # Calculate CGPA
            student.calculate_cgpa()
            
            # Create 1-3 payment records
            num_payments = random.randint(1, 3)
            for j in range(num_payments):
                amount = random.choice([5000, 10000, 15000, 20000])
                due_date = date.today() + timedelta(days=random.randint(-60, 30))
                paid = random.random() > 0.3  # 70% chance of being paid
                paid_on = due_date - timedelta(days=random.randint(0, 10)) if paid and due_date < date.today() else (date.today() if paid else None)
                
                Payment.objects.create(
                    student=student,
                    amount=amount,
                    due_date=due_date,
                    paid_on=paid_on,
                    note=f'Semester {j+1} tuition fee'
                )
            
            self.stdout.write(
                self.style.SUCCESS(f'✅ Created student: {student.student_id} - {student.name} ({len(selected_subjects)} subjects)')
            )
        
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write(self.style.SUCCESS('Sample Data Generated Successfully!'))
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write('')
        self.stdout.write('Teachers created:')
        for teacher in created_teachers:
            self.stdout.write(f'  Username: {teacher.user.username}, Password: teacher123')
        self.stdout.write('')
        self.stdout.write('Students created:')
        self.stdout.write('  Username: student1-student20, Password: student123')
        self.stdout.write('')

