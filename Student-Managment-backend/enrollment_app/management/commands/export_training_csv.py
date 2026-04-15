import csv
from django.core.management.base import BaseCommand
from django.utils import timezone
from enrollment_app.models import Student

class Command(BaseCommand):
    help = 'Export student data with features to CSV for CatBoost training'

    def handle(self, *args, **kwargs):
        filename = 'training_data.csv'
        today = timezone.localdate()

        with open(filename, 'w', newline='') as csvfile:
            fieldnames = ['student_id', 'attendance_percent', 'cgpa', 'overdue_payments', 'dropout_label']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for student in Student.objects.all():
                attendance = student.attendance or {}
                classes_held = attendance.get('classes_held', 0)
                classes_attended = attendance.get('classes_attended', 0)
                if classes_held > 0:
                    attendance_percent = (classes_attended / classes_held) * 100
                else:
                    attendance_percent = 0.0

                overdue_count = student.payments.filter(paid_on__isnull=True, due_date__lt=today).count()

                # Replace the following line with actual dropout label logic or manual tagging later
                dropout_label = 0

                writer.writerow({
                    'student_id': student.student_id,
                    'attendance_percent': round(attendance_percent, 2),
                    'cgpa': float(student.cgpa or 0.0),
                    'overdue_payments': overdue_count,
                    'dropout_label': dropout_label,  # Set manually in CSV after export
                })

        self.stdout.write(self.style.SUCCESS(f'Successfully exported data to {filename}'))
