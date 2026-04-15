# enrollment_app/permissions.py
from rest_framework.permissions import BasePermission

class IsAdminOrSelf(BasePermission):
    """
    Allow access if user is staff OR the object belongs to the user's student record.
    """
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        
        # Check if user is a teacher
        teacher = getattr(request.user, 'teacher', None)
        if teacher:
            # Teachers can view students who have subjects they teach
            if hasattr(obj, 'subjects'):
                student_subjects = [s.name for s in obj.subjects.all()]
                teacher_subjects = teacher.subjects or []
                # Check if any student subject matches teacher's subjects
                if any(subj in teacher_subjects for subj in student_subjects):
                    return True
            # Teachers can view subjects they teach
            if hasattr(obj, 'name'):  # It's a Subject
                return obj.name in (teacher.subjects or [])
            # Teachers can view payments for students they teach
            if hasattr(obj, 'student'):  # It's a Payment
                student = obj.student
                student_subjects = [s.name for s in student.subjects.all()]
                teacher_subjects = teacher.subjects or []
                return any(subj in teacher_subjects for subj in student_subjects)
        
        # obj can be Student or Payment - check if it belongs to user's student record
        student = obj if hasattr(obj, 'user') else getattr(obj, 'student', None)
        return bool(student and student.user == request.user)
