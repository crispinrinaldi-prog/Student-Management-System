# enrollment_app/models.py
from django.db import models
from django.db.models import Avg
from datetime import date
from django.contrib.auth.models import User
import statistics


class Teacher(models.Model):
    """Teacher model linked to User, can teach specific subjects"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='teacher', null=True, blank=True)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subjects = models.JSONField(default=list, blank=True)  # List of subject names they teach
    
    def __str__(self):
        return f"{self.name} - {', '.join(self.subjects) if self.subjects else 'No subjects'}"


class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student', null=True, blank=True)
    student_id = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    course = models.CharField(max_length=100)
    document_urls = models.JSONField(default=list, blank=True)
    grades = models.JSONField(default=dict, blank=True)
    # Legacy attendance field - kept for backward compatibility
    attendance = models.JSONField(default=dict, blank=True)
    cgpa = models.FloatField(null=True, blank=True, default=None)
    
    def calculate_cgpa(self):
        """Calculate CGPA from all subject marks"""
        try:
            if hasattr(self, 'subjects'):
                subjects_with_marks = [s for s in self.subjects.all() if s.marks is not None]
                if not subjects_with_marks:
                    return None
                # Convert marks to 10-point scale (assuming marks out of 100)
                total = sum(float(s.marks) / 10 for s in subjects_with_marks)
                cgpa = total / len(subjects_with_marks)
                self.cgpa = round(cgpa, 2)
                self.save(update_fields=['cgpa'])
                return self.cgpa
        except Exception:
            pass
        return None
    
    def get_worst_attendance_percentage(self):
        """Get the worst attendance percentage across all subjects"""
        try:
            if hasattr(self, 'subjects'):
                subjects = self.subjects.all()
                if subjects.exists():
                    percentages = []
                    for subject in subjects:
                        if subject.classes_held > 0:
                            percentages.append((subject.classes_attended / subject.classes_held) * 100)
                    if percentages:
                        return min(percentages)
        except Exception:
            pass
        
        # Fallback to legacy attendance if no subjects
        total = self.attendance.get("classes_held", 0)
        attended = self.attendance.get("classes_attended", 0)
        if total == 0:
            return 100
        return round(100 * attended / total, 1)
    
    def attendance_projection(self, future_classes):
        """Calculate classes needed to maintain 75% attendance"""
        try:
            if hasattr(self, 'subjects') and self.subjects.exists():
                total_classes_held = sum(s.classes_held for s in self.subjects.all())
                total_classes_attended = sum(s.classes_attended for s in self.subjects.all())
            else:
                total_classes_held = self.attendance.get("classes_held", 0)
                total_classes_attended = self.attendance.get("classes_attended", 0)
        except Exception:
            total_classes_held = self.attendance.get("classes_held", 0)
            total_classes_attended = self.attendance.get("classes_attended", 0)
        
        C = total_classes_held
        A = total_classes_attended
        F = future_classes
        x = (0.75 * (C + F)) - A
        return max(0, int(x))

    def attendance_percent(self):
        """Get overall attendance percentage (average of all subjects)"""
        try:
            if hasattr(self, 'subjects'):
                subjects = self.subjects.all()
                if subjects.exists():
                    percentages = []
                    for subject in subjects:
                        if subject.classes_held > 0:
                            percentages.append((subject.classes_attended / subject.classes_held) * 100)
                    if percentages:
                        return round(sum(percentages) / len(percentages), 1)
        except Exception:
            pass
        
        # Fallback to legacy attendance
        total = self.attendance.get("classes_held", 0)
        attended = self.attendance.get("classes_attended", 0)
        if total == 0:
            return 0
        return round(100 * attended / total, 1)

    def __str__(self):
        return f"{self.student_id} - {self.name}"


class Subject(models.Model):
    student = models.ForeignKey(Student, related_name='subjects', on_delete=models.CASCADE)
    name = models.CharField(max_length=100)  # e.g., "Mathematics", "Physics", "Chemistry"
    code = models.CharField(max_length=20, blank=True)  # Optional: "MATH101"
    classes_held = models.PositiveIntegerField(default=0)
    classes_attended = models.PositiveIntegerField(default=0)
    marks = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)  # e.g., 85.50
    
    class Meta:
        unique_together = ['student', 'name']  # One subject name per student
        ordering = ['name']
    
    def attendance_percent(self):
        """Calculate attendance percentage for this subject"""
        if self.classes_held == 0:
            return 0
        if self.classes_attended > self.classes_held:
            return 100  # Cap at 100%
        return round(100 * self.classes_attended / self.classes_held, 2)
    
    def attendance_percentage(self):
        """Alias for attendance_percent for backward compatibility"""
        return self.attendance_percent()
    
    def __str__(self):
        return f"{self.student.student_id} - {self.name}"

class Payment(models.Model):
    student = models.ForeignKey(Student, related_name="payments", on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    paid_on = models.DateField(null=True, blank=True)
    note = models.CharField(max_length=255, blank=True)

    @property
    def is_paid(self):
        return self.paid_on is not None

    @property
    def is_overdue(self):
        return (not self.is_paid) and self.due_date < date.today()

    def __str__(self):
        return f"{self.student.student_id} - {self.amount} due {self.due_date}"


# Helper functions for risk calculation
def get_class_average_for_subject(subject_name):
    """Get average marks for a subject across all students"""
    from django.db.models import Avg
    subjects = Subject.objects.filter(name=subject_name, marks__isnull=False)
    if not subjects.exists():
        return None
    result = subjects.aggregate(avg_marks=Avg('marks'))
    return float(result['avg_marks']) if result['avg_marks'] else None


def get_standard_deviation_for_subject(subject_name):
    """Get standard deviation of marks for a subject"""
    subjects = Subject.objects.filter(name=subject_name, marks__isnull=False)
    if not subjects.exists():
        return None
    marks_list = [float(s.marks) for s in subjects]
    if len(marks_list) < 2:
        return 0
    try:
        return statistics.stdev(marks_list)
    except:
        return 0
