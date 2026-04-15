# enrollment_app/admin.py
from django.contrib import admin
from django.utils import timezone
from .models import Student, Payment, Subject, Teacher

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("student_id", "name", "email", "course", "cgpa")
    search_fields = ("student_id", "name", "email", "course")
    readonly_fields = ('cgpa',)

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('student', 'name', 'code', 'classes_held', 'classes_attended', 'marks', 'attendance_percent_display')
    list_filter = ('name',)
    search_fields = ('student__student_id', 'student__name', 'name', 'code')
    
    def attendance_percent_display(self, obj):
        return f"{obj.attendance_percent()}%"
    attendance_percent_display.short_description = "Attendance %"

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subjects_display', 'user')
    search_fields = ('name', 'email', 'user__username')
    
    def subjects_display(self, obj):
        return ', '.join(obj.subjects) if obj.subjects else 'No subjects'
    subjects_display.short_description = "Subjects"

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("id", "student", "amount", "due_date", "paid_on", "status_display")
    list_select_related = ("student",)
    search_fields = ("student__student_id", "student__name", "note")
    list_filter = ("due_date",)

    @admin.display(description="Status")
    def status_display(self, obj: Payment):
        if obj.paid_on:
            return "Paid"
        return "Overdue" if obj.due_date < timezone.now().date() else "Pending"
