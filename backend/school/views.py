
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
)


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

    recent_students = Student.objects.select_related(
        "school_class", "section"
    ).order_by("-admission_date")[:5]

    return Response({
        "total_students": total_students,
        "total_teachers": total_teachers,
        "total_parents": total_parents,
        "total_classes": total_classes,
        "attendance": {
            "present": attendance_summary["present"],
            "absent": attendance_summary["absent"],
            "late": attendance_summary["late"],
            "leave": attendance_summary["leave"],
        },
        "total_fee_collected": total_collections,
        "recent_students": StudentSerializer(
            recent_students, many=True
        ).data,
    })

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def current_user(request):
    user = request.user

    groups = list(user.groups.values_list("name", flat=True))

    if user.is_superuser and "Admin" not in groups:
        groups.append("Admin")

    return Response({
        "id": user.id,
        "username": user.username,
        "is_superuser": user.is_superuser,
        "role": groups[0] if groups else "No Role",
        "roles": groups,
    })