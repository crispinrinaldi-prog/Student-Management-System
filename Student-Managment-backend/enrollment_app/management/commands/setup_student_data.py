"""
Django management command to update student data and add payment records.

Usage:
    python manage.py setup_student_data

This command:
1. Finds students with names containing "student two" (case-insensitive) and updates them
2. Adds payment records to students missing payments
"""

from django.core.management.base import BaseCommand
from django.db.models import Q
from enrollment_app.models import Student, Payment
from datetime import date, timedelta


class Command(BaseCommand):
    help = 'Update student names and add payment records'

    def handle(self, *args, **options):
        # 1. Find and update student named "student two" or similar
        students_to_update = Student.objects.filter(
            Q(name__icontains='student two') | 
            Q(name__icontains='studenttwo') |
            Q(name__iexact='student two')
        )
        
        updated_count = 0
        for student in students_to_update:
            # Update to a better name based on their existing name
            if 'two' in student.name.lower() or '2' in student.name:
                student.name = student.name.replace('student two', 'Bob Smith').replace('Student Two', 'Bob Smith').replace('studenttwo', 'Bob Smith')
                if student.name == 'Bob Smith':
                    student.name = 'Bob Smith'
            student.save()
            updated_count += 1
            self.stdout.write(
                self.style.SUCCESS(f'✅ Updated student: {student.student_id} - {student.name}')
            )
        
        if updated_count == 0:
            self.stdout.write(
                self.style.WARNING('⚠️  No students found with "student two" in name')
            )
        
        # 2. Add payment records to students missing payments
        all_students = Student.objects.all()
        students_without_payments = [s for s in all_students if s.payments.count() == 0]
        
        if not students_without_payments:
            self.stdout.write(
                self.style.WARNING('⚠️  All students already have payment records')
            )
        else:
            # Find a student with payments to use as template
            template_student = Student.objects.filter(payments__isnull=False).first()
            
            if template_student and template_student.payments.exists():
                # Use existing payment structure as template
                template_payment = template_student.payments.first()
                self.stdout.write(
                    f'Using payment structure from {template_student.name} as template'
                )
            else:
                # Create default payment structure
                template_payment = None
            
            # Add payments to students without them
            for student in students_without_payments:
                # Create 2-3 sample payments
                payments_to_create = [
                    {
                        'amount': 15000.00,
                        'due_date': date.today() + timedelta(days=30),
                        'paid_on': None,
                        'note': 'Semester tuition fee'
                    },
                    {
                        'amount': 5000.00,
                        'due_date': date.today() - timedelta(days=15),  # Overdue
                        'paid_on': None,
                        'note': 'Library and lab fees'
                    },
                    {
                        'amount': 3000.00,
                        'due_date': date.today() - timedelta(days=45),  # Past due, paid
                        'paid_on': date.today() - timedelta(days=30),
                        'note': 'Hostel fee (paid)'
                    }
                ]
                
                created_payments = []
                for payment_data in payments_to_create:
                    payment = Payment.objects.create(
                        student=student,
                        **payment_data
                    )
                    created_payments.append(payment)
                
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✅ Added {len(created_payments)} payments to {student.student_id} - {student.name}'
                    )
                )
        
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write(self.style.SUCCESS('Student Data Setup Complete!'))
        self.stdout.write(self.style.SUCCESS('=' * 60))

