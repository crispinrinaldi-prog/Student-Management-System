# enrollment_app/views.py
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q, Count
from datetime import date
from .models import Student, Payment, Subject
from .serializers import StudentSerializer, PaymentSerializer, SubjectSerializer
from .permissions import IsAdminOrSelf
from .models import get_class_average_for_subject, get_standard_deviation_for_subject

class StudentViewSet(viewsets.ModelViewSet):
    serializer_class = StudentSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrSelf]

    def get_queryset(self):
        qs = Student.objects.all().prefetch_related('payments', 'subjects')
        user = self.request.user
        if user.is_staff:
            return qs
        
        # Check if user is a teacher
        teacher = getattr(user, 'teacher', None)
        if teacher and teacher.subjects:
            # Teachers can see students who have subjects they teach
            teacher_subjects = teacher.subjects
            qs = qs.filter(subjects__name__in=teacher_subjects).distinct()
            return qs
        
        # student user -> only their record
        return qs.filter(user=user)

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        if self.request:
            future = int(self.request.query_params.get('future_classes', 10))
            ctx['future_classes'] = future
            # Handle create_default_subjects flag
            if self.action == 'create':
                ctx['create_default_subjects'] = self.request.data.get('create_default_subjects', False)
        return ctx
    
    def create(self, request, *args, **kwargs):
        """Create student with optional default subjects"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    @action(detail=False, methods=['get'], url_path='me')
    def me(self, request):
        student = getattr(request.user, 'student', None)
        if not student:
            return Response({'detail': 'Not a student account.'}, status=403)
        ser = self.get_serializer(student)
        return Response(ser.data)
    
    @action(detail=False, methods=['get'], url_path='profile')
    def profile(self, request):
        """Get current user's profile (student, teacher, or admin)"""
        user = request.user
        profile_data = {
            'username': user.username,
            'email': user.email,
            'is_staff': user.is_staff,
            'is_student': hasattr(user, 'student'),
            'is_teacher': hasattr(user, 'teacher'),
        }
        
        if hasattr(user, 'student'):
            profile_data['student_id'] = user.student.student_id
            profile_data['name'] = user.student.name
        
        if hasattr(user, 'teacher'):
            profile_data['teacher_name'] = user.teacher.name
            profile_data['subjects'] = user.teacher.subjects
        
        return Response(profile_data)

    @action(detail=True, methods=['get'])
    def attendance_projection(self, request, pk=None):
        student = self.get_object()
        future_classes = int(request.query_params.get('future_classes', 10))
        needed = student.attendance_projection(future_classes)
        return Response({'classes_needed': needed})

    @action(detail=True, methods=['get'])
    def payment_alerts(self, request, pk=None):
        student = self.get_object()
        from django.utils import timezone
        today = timezone.localdate()
        overdue = student.payments.filter(paid_on__isnull=True, due_date__lt=today)
        ser = PaymentSerializer(overdue, many=True)
        return Response({'overdue': ser.data})

    @action(detail=True, methods=['post'], url_path='payments')
    def create_payment(self, request, pk=None):
        """
        Create a new payment for a student.
        POST /api/students/{id}/payments/
        """
        from rest_framework import status
        from datetime import date
        import logging
        
        logger = logging.getLogger(__name__)
        student = self.get_object()
        
        # Handle 'paid' boolean -> 'paid_on' date conversion
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        
        # Remove read-only fields that frontend might send
        for field in ['paid_at', 'is_overdue', 'id']:
            data.pop(field, None)
        
        # Convert 'paid' boolean to 'paid_on' date
        if 'paid' in data:
            paid = data.pop('paid')
            if isinstance(paid, str):
                paid = paid.lower() in ('true', '1', 'yes')
            if paid:
                # If paid is true, set paid_on to provided date or today
                if 'paid_on' not in data or not data.get('paid_on'):
                    data['paid_on'] = date.today().isoformat()
            else:
                # If paid is false, ensure paid_on is None
                data['paid_on'] = None
        
        # If paid_on is provided as string, ensure it's valid
        if 'paid_on' in data and isinstance(data['paid_on'], str) and not data['paid_on']:
            data['paid_on'] = None
        
        # Ensure amount is Decimal compatible
        if 'amount' in data:
            try:
                data['amount'] = str(data['amount'])  # Convert to string for DecimalField
            except Exception:
                pass
        
        serializer = PaymentSerializer(data=data)
        if serializer.is_valid():
            serializer.save(student=student)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        # Log validation errors for debugging
        logger.error(f"Payment validation errors: {serializer.errors}, data: {data}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'], url_path='payments')
    def list_payments(self, request, pk=None):
        """
        List all payments for a student.
        GET /api/students/{id}/payments/
        """
        student = self.get_object()
        payments = student.payments.all().order_by('-due_date')
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], url_path='subjects')
    def create_subject(self, request, pk=None):
        """Create a new subject for a student"""
        student = self.get_object()
        serializer = SubjectSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(student=student)
            # Recalculate CGPA after adding subject
            student.calculate_cgpa()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'], url_path='subjects')
    def list_subjects(self, request, pk=None):
        """List all subjects for a student"""
        student = self.get_object()
        
        # Check if user is a teacher
        user = request.user
        teacher = getattr(user, 'teacher', None)
        
        if teacher and teacher.subjects:
            # Teachers can only see subjects they teach
            subjects = student.subjects.filter(name__in=teacher.subjects).order_by('name')
        else:
            # Admin and students see all subjects
            subjects = student.subjects.all().order_by('name')
        
        serializer = SubjectSerializer(subjects, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def risk(self, request, pk=None):
        """
        Dropout risk prediction with new calculation including:
        - CGPA from subject marks
        - Worst attendance across subjects
        - Marks deviation from class average
        - Payment status
        """
        from django.utils import timezone
        
        try:
            s = self.get_object()
            today = timezone.localdate()
            risk = 0
            reasons = []
            
            # 1. CGPA Check
            try:
                cgpa = float(s.cgpa or 0.0) if s.cgpa else None
                if cgpa is None:
                    # Try to calculate if not set
                    calculated = s.calculate_cgpa()
                    cgpa = float(calculated) if calculated else 0.0
            except Exception:
                cgpa = 0.0
            
            if cgpa < 7.0:
                risk += 30
                reasons.append(f"CGPA below 7.0 ({cgpa:.2f})")
            
            # 2. Attendance Check (worst subject attendance)
            try:
                worst_attendance = s.get_worst_attendance_percentage()
                if worst_attendance < 75:
                    risk += 25
                    reasons.append(f"Attendance below 75% in at least one subject ({worst_attendance:.1f}%)")
                elif worst_attendance < 85:
                    risk += 10
                    reasons.append(f"Attendance below 85% in at least one subject ({worst_attendance:.1f}%)")
            except Exception as e:
                # If attendance calculation fails, skip
                pass
            
            # 3. Marks Check (mean deviation from class average)
            try:
                if hasattr(s, 'subjects'):
                    for subject in s.subjects.all():
                        if subject.marks:
                            try:
                                class_avg = get_class_average_for_subject(subject.name)
                                std_dev = get_standard_deviation_for_subject(subject.name)
                                
                                if class_avg is not None and std_dev is not None:
                                    subject_marks = float(subject.marks)
                                    # If student is more than 1 std dev below average
                                    if subject_marks < (class_avg - std_dev):
                                        risk += 15
                                        reasons.append(f"{subject.name} marks significantly below class average ({subject_marks:.1f} vs {class_avg:.1f})")
                                    # If student is below average
                                    elif subject_marks < class_avg:
                                        risk += 5
                                        reasons.append(f"{subject.name} marks below class average ({subject_marks:.1f} vs {class_avg:.1f})")
                            except Exception:
                                # Skip if class average calculation fails
                                pass
            except Exception:
                # Subjects don't exist or can't be accessed
                pass
            
            # 4. Payment Check
            try:
                if hasattr(s, 'payments'):
                    pending_payments = s.payments.filter(paid_on__isnull=True)
                    overdue_payments = pending_payments.filter(due_date__lt=today)
                    
                    if overdue_payments.exists():
                        risk += 30
                        reasons.append(f"{overdue_payments.count()} payment(s) overdue")
                    elif pending_payments.exists():
                        risk += 15
                        reasons.append(f"{pending_payments.count()} pending payment(s)")
            except Exception:
                # Payments don't exist or can't be accessed
                pass
            
            # Cap risk at 100
            risk = min(risk, 100)
            
            # Try CatBoost if available (using legacy features for now)
            use_ml = False
            try:
                import os
                model_path = os.path.join(os.path.dirname(__file__), 'risk_model.cbm')
                
                if os.path.exists(model_path):
                    from catboost import CatBoostClassifier
                    import numpy as np
                    
                    model = CatBoostClassifier()
                    model.load_model(model_path)
                    
                    # Use overall attendance and CGPA for ML model
                    overall_attend = s.attendance_percent()
                    overdue_count = 0
                    try:
                        if hasattr(s, 'payments'):
                            overdue_payments = s.payments.filter(paid_on__isnull=True, due_date__lt=today)
                            overdue_count = overdue_payments.count()
                    except Exception:
                        pass
                    
                    features = np.array([[overall_attend, cgpa, overdue_count]])
                    dropout_prob = model.predict_proba(features)[0, 1]
                    ml_risk = int(round(dropout_prob * 100))
                    
                    # Use ML risk if it's higher (more conservative)
                    if ml_risk > risk:
                        risk = ml_risk
                        use_ml = True
            except Exception as e:
                # Fall back to rule-based
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"CatBoost model failed: {e}, using rule-based")
            
            return Response({
                'risk': risk,
                'reasons': reasons,
                'method': 'catboost' if use_ml else 'rule-based'
            })
            
        except Exception as e:
            # If anything fails, return minimal response
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Risk calculation error: {e}", exc_info=True)
            return Response({
                'risk': 0,
                'reasons': ['Risk calculation error. Please check backend logs.'],
                'method': 'error'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class SubjectViewSet(viewsets.ModelViewSet):
    serializer_class = SubjectSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrSelf]
    
    def get_queryset(self):
        qs = Subject.objects.select_related('student').all()
        user = self.request.user
        if user.is_staff:
            return qs
        
        # Check if user is a teacher
        teacher = getattr(user, 'teacher', None)
        if teacher and teacher.subjects:
            # Teachers can see subjects they teach
            return qs.filter(name__in=teacher.subjects)
        
        # student user -> only their subjects
        return qs.filter(student__user=user)
    
    def update(self, request, *args, **kwargs):
        """Update subject and recalculate student CGPA"""
        response = super().update(request, *args, **kwargs)
        subject = self.get_object()
        subject.student.calculate_cgpa()
        return response
    
    @action(detail=False, methods=['get'], url_path='my-subjects')
    def my_subjects(self, request):
        """Get all subjects for current teacher (across all students)"""
        user = request.user
        teacher = getattr(user, 'teacher', None)
        
        if not teacher or not teacher.subjects:
            return Response({'detail': 'Not a teacher account or no subjects assigned.'}, status=403)
        
        # Get all subjects this teacher teaches across all students
        subjects = Subject.objects.filter(name__in=teacher.subjects).select_related('student').order_by('name', 'student__name')
        serializer = SubjectSerializer(subjects, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['patch'], url_path='update-attendance')
    def update_attendance(self, request, pk=None):
        """Update attendance for a subject"""
        subject = self.get_object()
        
        classes_held = request.data.get('classes_held')
        classes_attended = request.data.get('classes_attended')
        
        # Validation
        if classes_held is not None:
            if classes_held < 0:
                return Response(
                    {'detail': 'Classes held cannot be negative.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            subject.classes_held = classes_held
        
        if classes_attended is not None:
            if classes_attended < 0:
                return Response(
                    {'detail': 'Classes attended cannot be negative.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            if subject.classes_held > 0 and classes_attended > subject.classes_held:
                return Response(
                    {'detail': 'Classes attended cannot exceed classes held.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            subject.classes_attended = classes_attended
        
        subject.save()
        # Recalculate student CGPA
        subject.student.calculate_cgpa()
        
        serializer = self.get_serializer(subject)
        return Response(serializer.data)
    
    @action(detail=True, methods=['patch'], url_path='update-marks')
    def update_marks(self, request, pk=None):
        """Update marks for a subject"""
        subject = self.get_object()
        marks = request.data.get('marks')
        
        if marks is not None:
            try:
                marks = float(marks)
                if marks < 0 or marks > 100:
                    return Response(
                        {'detail': 'Marks must be between 0 and 100.'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                subject.marks = marks
                subject.save()
                # Recalculate student CGPA
                subject.student.calculate_cgpa()
            except (ValueError, TypeError):
                return Response(
                    {'detail': 'Invalid marks value.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        serializer = self.get_serializer(subject)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='statistics')
    def subject_statistics(self, request):
        """Get statistics for a subject (average, std dev, count)"""
        subject_name = request.query_params.get('subject_name') or request.query_params.get('name')
        if not subject_name:
            return Response(
                {'detail': 'Subject name is required. Use query parameter: ?subject_name=Mathematics'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get all subjects with this name
        subjects = Subject.objects.filter(name=subject_name)
        
        if not subjects.exists():
            return Response({
                'subject_name': subject_name,
                'average': None,
                'std_dev': None,
                'count': 0
            })
        
        # Calculate statistics
        marks_data = [float(s.marks) for s in subjects.filter(marks__isnull=False) if s.marks]
        
        if not marks_data:
            return Response({
                'subject_name': subject_name,
                'average': None,
                'std_dev': None,
                'count': 0
            })
        
        import statistics
        average = statistics.mean(marks_data)
        std_dev = statistics.stdev(marks_data) if len(marks_data) > 1 else 0
        
        return Response({
            'subject_name': subject_name,
            'average': round(average, 2),
            'std_dev': round(std_dev, 2),
            'count': len(marks_data)
        })
    
    @action(detail=True, methods=['get'], url_path='stats')
    def stats(self, request, pk=None):
        """Get class statistics for this subject"""
        subject = self.get_object()
        class_avg = get_class_average_for_subject(subject.name)
        std_dev = get_standard_deviation_for_subject(subject.name)
        student_marks = float(subject.marks) if subject.marks else None
        
        response_data = {
            'subject_name': subject.name,
            'class_average': class_avg,
            'standard_deviation': std_dev,
            'student_marks': student_marks,
            'attendance_percent': subject.attendance_percent(),
            'classes_held': subject.classes_held,
            'classes_attended': subject.classes_attended,
        }
        
        if student_marks and class_avg:
            response_data['deviation_from_avg'] = round(student_marks - class_avg, 2)
            if std_dev:
                response_data['z_score'] = round((student_marks - class_avg) / std_dev, 2) if std_dev > 0 else 0
        
        return Response(response_data)


class PaymentViewSet(viewsets.ModelViewSet):
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrSelf]
    
    def get_queryset(self):
        qs = Payment.objects.select_related('student').all()
        user = self.request.user
        if user.is_staff:
            return qs
        
        # Check if user is a teacher
        teacher = getattr(user, 'teacher', None)
        if teacher and teacher.subjects:
            # Teachers can see payments for students with their subjects
            teacher_subjects = teacher.subjects
            qs = qs.filter(student__subjects__name__in=teacher_subjects).distinct()
            return qs
        
        # student user -> only their payments
        return qs.filter(student__user=user)
