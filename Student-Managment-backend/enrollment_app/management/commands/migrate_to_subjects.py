"""
Django management command to migrate existing attendance data to Subject model.

This command:
1. Creates Subject records for existing students based on their legacy attendance data
2. Creates default subjects if no attendance data exists
"""

from django.core.management.base import BaseCommand
from enrollment_app.models import Student, Subject


class Command(BaseCommand):
    help = 'Migrate existing student attendance data to Subject model'

    def handle(self, *args, **options):
        students = Student.objects.all()
        migrated = 0
        created_default = 0
        
        for student in students:
            # Check if student already has subjects
            if student.subjects.exists():
                self.stdout.write(
                    self.style.WARNING(f'⚠️  Student {student.student_id} already has subjects (skipped)')
                )
                continue
            
            # Try to use legacy attendance data
            attendance = student.attendance or {}
            classes_held = attendance.get('classes_held', 0)
            classes_attended = attendance.get('classes_attended', 0)
            
            if classes_held > 0:
                # Migrate legacy attendance to first subject
                Subject.objects.create(
                    student=student,
                    name='General Attendance',
                    code='GEN001',
                    classes_held=classes_held,
                    classes_attended=classes_attended
                )
                migrated += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Migrated attendance for {student.student_id} - {student.name}')
                )
            else:
                # Create default subjects
                default_subjects = [
                    {'name': 'Mathematics', 'code': 'MATH101'},
                    {'name': 'Physics', 'code': 'PHYS101'},
                    {'name': 'Chemistry', 'code': 'CHEM101'}
                ]
                for subject_data in default_subjects:
                    Subject.objects.create(student=student, **subject_data)
                created_default += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Created default subjects for {student.student_id} - {student.name}')
                )
        
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write(self.style.SUCCESS('Migration Complete!'))
        self.stdout.write(f'  Migrated attendance: {migrated} students')
        self.stdout.write(f'  Created default subjects: {created_default} students')
        self.stdout.write(self.style.SUCCESS('=' * 60))

