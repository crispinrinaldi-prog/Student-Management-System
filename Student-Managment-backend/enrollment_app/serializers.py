# enrollment_app/serializers.py
from rest_framework import serializers
from .models import Student, Payment, Subject

class PaymentSerializer(serializers.ModelSerializer):
    paid = serializers.SerializerMethodField()
    paid_at = serializers.SerializerMethodField()
    is_overdue = serializers.SerializerMethodField()

    class Meta:
        model = Payment
        fields = ['id', 'amount', 'due_date', 'paid', 'paid_at', 'paid_on', 'note', 'is_overdue']
        read_only_fields = ['id', 'paid_at', 'is_overdue', 'paid']
        extra_kwargs = {
            'paid_on': {'required': False, 'allow_null': True}
        }

    def get_paid(self, obj):
        return obj.is_paid

    def get_paid_at(self, obj):
        return obj.paid_on

    def get_is_overdue(self, obj):
        return obj.is_overdue
    
    def create(self, validated_data):
        # paid_on is handled by the view, but ensure it's set correctly
        return super().create(validated_data)


class SubjectSerializer(serializers.ModelSerializer):
    attendance_percent = serializers.SerializerMethodField()
    attendance_percentage = serializers.SerializerMethodField()  # Alias for backward compatibility
    class_average = serializers.SerializerMethodField()
    class_std_dev = serializers.SerializerMethodField()
    
    class Meta:
        model = Subject
        fields = ['id', 'name', 'code', 'classes_held', 'classes_attended', 'marks', 
                  'attendance_percent', 'attendance_percentage', 'class_average', 'class_std_dev']
        read_only_fields = ['id']
        extra_kwargs = {
            'marks': {'required': False, 'allow_null': True},
            'code': {'required': False, 'allow_blank': True},
        }
    
    def get_attendance_percent(self, obj):
        return obj.attendance_percent()
    
    def get_attendance_percentage(self, obj):
        """Alias for attendance_percent"""
        return obj.attendance_percent()
    
    def get_class_average(self, obj):
        """Get class average marks for this subject"""
        try:
            from .models import get_class_average_for_subject
            avg = get_class_average_for_subject(obj.name)
            return round(avg, 2) if avg is not None else None
        except Exception:
            return None
    
    def get_class_std_dev(self, obj):
        """Get class standard deviation for this subject"""
        try:
            from .models import get_standard_deviation_for_subject
            std = get_standard_deviation_for_subject(obj.name)
            return round(std, 2) if std is not None else None
        except Exception:
            return None
    
    def validate(self, data):
        """Validate that classes_attended doesn't exceed classes_held"""
        classes_held = data.get('classes_held', self.instance.classes_held if self.instance else 0)
        classes_attended = data.get('classes_attended', self.instance.classes_attended if self.instance else 0)
        
        if classes_attended > classes_held:
            raise serializers.ValidationError({
                'classes_attended': 'Classes attended cannot exceed classes held.'
            })
        
        return data


class StudentSerializer(serializers.ModelSerializer):
    attendance_needed = serializers.SerializerMethodField()
    attendance_percent = serializers.SerializerMethodField()
    payments = PaymentSerializer(many=True, read_only=True, required=False)
    subjects = serializers.SerializerMethodField()
    cgpa = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = [
            'id','student_id','name','email','course','document_urls','grades',
            'attendance','cgpa','attendance_needed','attendance_percent','subjects','payments'
        ]
        read_only_fields = ['cgpa']

    def get_subjects(self, obj):
        """Safely get subjects, return empty list if relationship doesn't exist"""
        try:
            if hasattr(obj, 'subjects'):
                subjects = obj.subjects.all()
                return SubjectSerializer(subjects, many=True).data
        except Exception:
            # Subject model might not exist in DB yet
            pass
        return []

    def get_cgpa(self, obj):
        """Calculate CGPA from subject marks"""
        try:
            if obj.cgpa is not None:
                return obj.cgpa
            # Try to recalculate if needed
            if hasattr(obj, 'calculate_cgpa'):
                return obj.calculate_cgpa()
        except Exception:
            pass
        return obj.cgpa

    def get_attendance_needed(self, obj):
        try:
            future_classes = self.context.get('future_classes', 10)
            return obj.attendance_projection(future_classes)
        except Exception:
            return 0

    def get_attendance_percent(self, obj):
        try:
            # Return overall attendance (average of all subjects or legacy)
            return obj.attendance_percent()
        except Exception:
            # Fallback to legacy attendance
            total = obj.attendance.get("classes_held", 0) if isinstance(obj.attendance, dict) else 0
            attended = obj.attendance.get("classes_attended", 0) if isinstance(obj.attendance, dict) else 0
            if total == 0:
                return 0.0
            return round(100 * attended / total, 1)
    
    def create(self, validated_data):
        # Handle student creation with optional default subjects
        create_default_subjects = self.context.get('create_default_subjects', False)
        student = super().create(validated_data)
        
        if create_default_subjects:
            default_subjects = [
                {'name': 'Mathematics', 'code': 'MATH101'},
                {'name': 'Physics', 'code': 'PHYS101'},
                {'name': 'Chemistry', 'code': 'CHEM101'}
            ]
            for subject_data in default_subjects:
                Subject.objects.create(student=student, **subject_data)
        
        return student
