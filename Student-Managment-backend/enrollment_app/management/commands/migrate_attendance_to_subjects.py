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
        
        default_subjects = ['Mathematics', 'Physics', 'Chemistry', 'English']
        
        for student in students:
            # Check if student already has subjects
            if student.subjects.exists():
                self.stdout.write(
                    self.style.WARNING(f'Student {student.student_id} already has subjects (skipped)')
                )
                continue
            
            # Try to use legacy attendance data
            attendance = student.attendance or {}
            classes_held = attendance.get('classes_held', 0)
            classes_attended = attendance.get('classes_attended', 0)
            
            if classes_held > 0:
                # Migrate legacy attendance to first subject (Mathematics)
                Subject.objects.create(
                    student=student,
                    name='Mathematics',
                    code='MATH101',
                    classes_held=classes_held,
                    classes_attended=classes_attended
                )
                # Create other default subjects with zero attendance
                for subject_name in default_subjects[1:]:
                    Subject.objects.create(
                        student=student,
                        name=subject_name,
                        code=f'{subject_name[:4].upper()}101',
                        classes_held=0,
                        classes_attended=0
                    )
                migrated += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Migrated attendance for {student.student_id} - {student.name}')
                )
            else:
                # Create default subjects
                for subject_name in default_subjects:
                    Subject.objects.create(
                        student=student,
                        name=subject_name,
                        code=f'{subject_name[:4].upper()}101'
                    )
                created_default += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created default subjects for {student.student_id} - {student.name}')
                )
        
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write(self.style.SUCCESS('Migration Complete!'))
        self.stdout.write(f'  Migrated attendance: {migrated} students')
        self.stdout.write(f'  Created default subjects: {created_default} students')
        self.stdout.write(self.style.SUCCESS('=' * 60))

