
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import DjangoModelPermissions
from django.db.models import Sum, Count, Q
from django.utils import timezone
from .permissions import RoleBasedModelPermissions

from .models import (
    AcademicYear,
    Teacher,
    SchoolClass,
    Section,
    Parent,
    Subject,
    Student,
    Attendance,
    FeeStructure,
    Payment,
    Exam,
    Result,
    Notice,
)

from .serializers import (
    AcademicYearSerializer,
    TeacherSerializer,
    SchoolClassSerializer,
    SectionSerializer,
    ParentSerializer,
    SubjectSerializer,
    StudentSerializer,
    AttendanceSerializer,
    FeeStructureSerializer,
    PaymentSerializer,
    ExamSerializer,
    ResultSerializer,
    NoticeSerializer,
    StudentPortalProfileSerializer,
)
def get_logged_in_student(user):
    try:
        return Student.objects.get(user=user)
    except Student.DoesNotExist:
        return None

class BaseViewSet(viewsets.ModelViewSet):
    permission_classes = [RoleBasedModelPermissions]


class AcademicYearViewSet(BaseViewSet):
    queryset = AcademicYear.objects.all()
    serializer_class = AcademicYearSerializer


class TeacherViewSet(BaseViewSet):
    queryset = Teacher.objects.all()
    serializer_class = TeacherSerializer


class SchoolClassViewSet(BaseViewSet):
    queryset = SchoolClass.objects.all()
    serializer_class = SchoolClassSerializer


class SectionViewSet(BaseViewSet):
    queryset = Section.objects.all()
    serializer_class = SectionSerializer


class ParentViewSet(BaseViewSet):
    queryset = Parent.objects.all()
    serializer_class = ParentSerializer


class SubjectViewSet(BaseViewSet):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer


class StudentViewSet(BaseViewSet):
    queryset = Student.objects.select_related(
        "parent", "academic_year", "school_class", "section"
    ).all()
    serializer_class = StudentSerializer


class AttendanceViewSet(BaseViewSet):
    queryset = Attendance.objects.select_related("student").all()
    serializer_class = AttendanceSerializer


class FeeStructureViewSet(BaseViewSet):
    queryset = FeeStructure.objects.select_related(
        "school_class", "academic_year"
    ).all()
    serializer_class = FeeStructureSerializer


class PaymentViewSet(BaseViewSet):
    queryset = Payment.objects.select_related(
        "student", "fee_structure"
    ).all()
    serializer_class = PaymentSerializer


class ExamViewSet(BaseViewSet):
    queryset = Exam.objects.select_related(
        "academic_year", "school_class", "subject"
    ).all()
    serializer_class = ExamSerializer


class ResultViewSet(BaseViewSet):
    queryset = Result.objects.select_related("exam", "student").all()
    serializer_class = ResultSerializer


class NoticeViewSet(BaseViewSet):
    queryset = Notice.objects.all()
    serializer_class = NoticeSerializer



@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):

    # Only authorized staff and administrators can access
    # school-wide dashboard information.
    allowed_roles = {
        "Admin",
        "Principal",
        "Teacher",
        "Accountant",
        "Receptionist",
    }

    user_roles = set(
        request.user.groups.values_list("name", flat=True)
    )

    if not request.user.is_superuser and not user_roles.intersection(allowed_roles):
        return Response(
            {"detail": "You do not have permission to access this dashboard."},
            status=403
        )

    today = timezone.localdate()

    total_students = Student.objects.count()
    total_teachers = Teacher.objects.count()
    total_parents = Parent.objects.count()
    total_classes = SchoolClass.objects.count()

    today_attendance = Attendance.objects.filter(date=today)

    attendance_summary = today_attendance.aggregate(
        present=Count("id", filter=Q(status="Present")),
        absent=Count("id", filter=Q(status="Absent")),
        late=Count("id", filter=Q(status="Late")),
        leave=Count("id", filter=Q(status="Leave")),
    )

    total_collections = Payment.objects.aggregate(
        total=Sum("amount_paid")
    )["total"] or 0

    recent_students = list(
        Student.objects.select_related(
            "school_class", "section"
        ).order_by("-admission_date").values(
            "id",
            "admission_number",
            "first_name",
            "last_name",
            "school_class__name",
            "section__name",
            "admission_date",
        )[:5]
    )

    return Response({
        "total_students": total_students,
        "total_teachers": total_teachers,
        "total_parents": total_parents,
        "total_classes": total_classes,
        "attendance": attendance_summary,
        "total_fee_collected": total_collections,
        "recent_students": recent_students,
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def current_user(request):
    user = request.user

    # Identify student accounts separately from staff accounts.
    try:
        student = user.student_profile
    except Student.DoesNotExist:
        student = None

    if student:
        return Response({
            "id": user.id,
            "username": user.username,
            "is_superuser": user.is_superuser,
            "role": "Student",
            "roles": ["Student"],
            "is_student": True,
            "student_id": student.id,
            "admission_number": student.admission_number,
        })

    groups = list(user.groups.values_list("name", flat=True))

    if user.is_superuser and "Admin" not in groups:
        groups.append("Admin")

    return Response({
        "id": user.id,
        "username": user.username,
        "is_superuser": user.is_superuser,
        "role": groups[0] if groups else "No Role",
        "roles": groups,
        "is_student": False,
    })

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def student_portal_profile(request):
    student = get_logged_in_student(request.user)
    if student is None:
        return Response(
            {"detail": "This account is not linked to a student."},
            status=403
        )

    return Response(StudentPortalProfileSerializer(student).data)

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def student_portal_attendance(request):
    student = get_logged_in_student(request.user)

    if student is None:
        return Response(
            {"detail": "This account is not linked to a student."},
            status=403
        )

    records = Attendance.objects.filter(
        student=student
    ).order_by("-date")

    return Response(AttendanceSerializer(records, many=True).data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def student_portal_payments(request):
    student = get_logged_in_student(request.user)

    if student is None:
        return Response(
            {"detail": "This account is not linked to a student."},
            status=403
        )

    records = Payment.objects.filter(
        student=student
    ).select_related("student", "fee_structure").order_by("-payment_date")

    return Response(PaymentSerializer(records, many=True).data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def student_portal_results(request):
    student = get_logged_in_student(request.user)

    if student is None:
        return Response(
            {"detail": "This account is not linked to a student."},
            status=403
        )

    records = Result.objects.filter(
        student=student
    ).select_related(
        "student",
        "exam",
        "exam__subject",
        "exam__academic_year",
        "exam__school_class"
    ).order_by("-exam__exam_date")

    return Response(ResultSerializer(records, many=True).data)