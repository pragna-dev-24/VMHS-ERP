
from django.contrib.gis import serializers
from requests import request
from rest_framework import viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import DjangoModelPermissions
from django.db.models import Sum, Count, Q
from django.utils import timezone
from .permissions import RoleBasedModelPermissions
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied, ValidationError
from .models import Attendance, Student, TeacherAssignment
from .serializers import TeacherAssignmentSerializer
from .serializers import AttendanceSerializer
from django.utils.dateparse import parse_date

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

from django.db.models import Q


def teacher_assigned_student_filter(teacher):
    condition = Q(pk__in=[])

    assignments = TeacherAssignment.objects.filter(
        teacher=teacher,
        academic_year__is_current=True,
    )

    for assignment in assignments:
        condition |= Q(
            school_class_id=assignment.school_class_id,
            section_id=assignment.section_id,
        )

    return condition

def get_logged_in_student(user):
    try:
        return Student.objects.get(user=user)
    except Student.DoesNotExist:
        return None

def get_logged_in_teacher(user):
    try:
        return Teacher.objects.get(user=user, is_active=True)
    except Teacher.DoesNotExist:
        return None


def is_school_admin(user):
    return (
        user.is_superuser
        or user.groups.filter(name__in=["Admin", "Principal"]).exists()
    )


def teacher_has_assignment(user, school_class_id, section_id):
    teacher = get_logged_in_teacher(user)

    if not teacher:
        return False

    return TeacherAssignment.objects.filter(
        teacher=teacher,
        school_class_id=school_class_id,
        section_id=section_id,
        academic_year__is_current=True,
    ).exists()


def can_access_class_section(user, school_class_id, section_id):
    if is_school_admin(user):
        return True

    return teacher_has_assignment(
        user, school_class_id, section_id
    )



class BaseViewSet(viewsets.ModelViewSet):
    permission_classes = [RoleBasedModelPermissions]

class TeacherAssignmentViewSet(BaseViewSet):
    queryset = TeacherAssignment.objects.select_related(
        "teacher", "academic_year", "school_class", "section", "subject"
    ).all()
    serializer_class = TeacherAssignmentSerializer

    def get_queryset(self):
        queryset = super().get_queryset()

        if is_school_admin(self.request.user):
            return queryset

        teacher = get_logged_in_teacher(self.request.user)
        if teacher:
            return queryset.filter(teacher=teacher)

        return queryset.none()
    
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
    serializer_class = StudentSerializer

    def get_queryset(self):
        queryset = Student.objects.select_related(
            "parent", "academic_year", "school_class", "section"
        ).all()

        if is_school_admin(self.request.user):
            return queryset

        teacher = get_logged_in_teacher(self.request.user)
        if teacher:
            return queryset.filter(
                teacher_assigned_student_filter(teacher)
            ).distinct()

        return queryset.none()


class AttendanceViewSet(BaseViewSet):
    serializer_class = AttendanceSerializer

    def get_queryset(self):
        queryset = Attendance.objects.select_related(
            "student",
            "student__school_class",
            "student__section",
        ).all()

        user = self.request.user

        if is_school_admin(user):
            return queryset

        teacher = get_logged_in_teacher(user)

        if teacher:
            allowed_students = get_teacher_students_queryset(teacher)

            return queryset.filter(
                student__in=allowed_students
            ).distinct()

        return queryset.none()

    def perform_create(self, serializer):
        student = serializer.validated_data["student"]

        if not can_access_class_section(
            self.request.user,
            student.school_class_id,
            student.section_id,
        ):
            raise PermissionDenied(
                "You are not assigned to this class and section."
            )

        serializer.save()

    def perform_update(self, serializer):
        student = serializer.validated_data.get(
            "student",
            serializer.instance.student,
        )

        if not can_access_class_section(
            self.request.user,
            student.school_class_id,
            student.section_id,
        ):
            raise PermissionDenied(
                "You are not assigned to this class and section."
            )

        serializer.save()

    @action(
        detail=False,
        methods=["get"],
        url_path="class-register",
    )
    def class_register(self, request):
        class_id = request.query_params.get("class_id")
        section_id = request.query_params.get("section_id")
        date_value = request.query_params.get("date")

        if not class_id or not section_id:
            return Response(
                {"error": "Class and section are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        attendance_date = (
            parse_date(date_value)
            if date_value
            else timezone.localdate()
        )

        if attendance_date is None:
            return Response(
                {"error": "Invalid date. Use YYYY-MM-DD."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = request.user
        teacher = get_logged_in_teacher(user)

        if not is_school_admin(user) and not teacher:
            return Response(
                {"error": "You are not authorized."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if not is_school_admin(user):
            if not can_access_class_section(
                user,
                class_id,
                section_id,
            ):
                return Response(
                    {
                        "error": (
                            "You are not assigned to this "
                            "class and section."
                        )
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

        students = Student.objects.filter(
            school_class_id=class_id,
            section_id=section_id,
        ).order_by("id")

        if teacher and not is_school_admin(user):
            students = students.filter(
                id__in=get_teacher_students(
                    teacher,
                    class_id,
                    section_id,
                ).values("id")
            )

        attendance_records = Attendance.objects.filter(
            student__in=students,
            date=attendance_date,
        )

        attendance_map = {
            item.student_id: item
            for item in attendance_records
        }

        result = []

        for student in students:
            record = attendance_map.get(student.id)

            result.append({
                "student_id": student.id,
                "student_name": str(student),
                "attendance_id": record.id if record else None,
                "status": record.status if record else "",
                "remarks": record.remarks or "" if record else "",
            })

        return Response({
            "date": attendance_date.isoformat(),
            "class_id": class_id,
            "section_id": section_id,
            "students": result,
        })

    @action(
        detail=False,
        methods=["post"],
        url_path="save-class-register",
    )
    def save_class_register(self, request):
        class_id = request.data.get("class_id")
        section_id = request.data.get("section_id")
        date_value = request.data.get("date")

        records = request.data.get("records")
        if records is None:
            records = request.data.get("students")

        if records is None:
            records = []

        if not class_id or not section_id or not date_value:
            return Response(
                {"error": "Class, section and date are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        attendance_date = parse_date(date_value)

        if attendance_date is None:
            return Response(
                {"error": "Invalid date."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not isinstance(records, list) or not records:
            return Response(
                {"error": "Attendance records are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = request.user
        teacher = get_logged_in_teacher(user)

        if not is_school_admin(user) and not teacher:
            return Response(
                {"error": "You are not authorized."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if not is_school_admin(user):
            if not can_access_class_section(
                user,
                class_id,
                section_id,
            ):
                return Response(
                    {"error": "You are not assigned to this class."},
                    status=status.HTTP_403_FORBIDDEN,
                )

        students = Student.objects.filter(
            school_class_id=class_id,
            section_id=section_id,
        )

        if teacher and not is_school_admin(user):
            students = students.filter(
                id__in=get_teacher_students(
                    teacher,
                    class_id,
                    section_id,
                ).values("id")
            )

        allowed_ids = set(
            students.values_list("id", flat=True)
        )

        valid_statuses = {
            "Present", "Absent", "Late", "Leave"
        }

        for item in records:
            student_id = item.get("student_id")
            attendance_status = item.get("status")

            if student_id not in allowed_ids:
                return Response(
                    {"error": f"Student {student_id} is not in your assigned class."},
                    status=status.HTTP_403_FORBIDDEN,
                )

            if attendance_status not in valid_statuses:
                return Response(
                    {"error": f"Invalid attendance status for student {student_id}."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        with transaction.atomic():
            for item in records:
                Attendance.objects.update_or_create(
                    student_id=item["student_id"],
                    date=attendance_date,
                    defaults={
                        "status": item["status"],
                        "remarks": item.get("remarks", ""),
                    },
                )

        return Response({
            "message": "Attendance saved successfully.",
            "saved_count": len(records),
        })

def get_teacher_students(teacher, class_id, section_id):
    assignments = TeacherAssignment.objects.filter(
        teacher=teacher,
        academic_year__is_current=True,
        school_class_id=class_id,
        section_id=section_id,
    )

    if not assignments.exists():
        return Student.objects.none()

    return Student.objects.filter(
        school_class_id=class_id,
        section_id=section_id,
    ).distinct()

def get_teacher_students_queryset(teacher):
    condition = Q(pk__in=[])

    assignments = TeacherAssignment.objects.filter(
        teacher=teacher,
        academic_year__is_current=True,
    )

    for assignment in assignments:
        condition |= Q(
            school_class_id=assignment.school_class_id,
            section_id=assignment.section_id,
        )

    return Student.objects.filter(condition).distinct()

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

    # 1. Identify student accounts.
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

    # 2. Identify teacher accounts.
    teacher = Teacher.objects.filter(user=user, is_active=True).first()

    if teacher:
        groups = list(user.groups.values_list("name", flat=True))

        if "Teacher" not in groups:
            groups.append("Teacher")

        assignments = TeacherAssignment.objects.filter(
            teacher=teacher,
            academic_year__is_current=True
        ).select_related(
            "academic_year",
            "school_class",
            "section",
            "subject"
        )

        return Response({
            "id": user.id,
            "username": user.username,
            "is_superuser": user.is_superuser,
            "role": "Teacher",
            "roles": groups,
            "is_student": False,
            "is_teacher": True,
            "teacher_id": teacher.id,
            "employee_id": teacher.employee_id,
            "teacher_name": f"{teacher.first_name} {teacher.last_name}",
            
            "assignments": [
                {
                    "id": assignment.id,
                    "academic_year": assignment.academic_year_id,
                    "academic_year_name": assignment.academic_year.name,
                    "school_class": assignment.school_class_id,
                    "class_name": str(assignment.school_class),
                    "section": assignment.section_id,
                    "section_name": str(assignment.section),
                    "subject": assignment.subject_id,
                    "subject_name": str(assignment.subject),
                    "is_class_teacher": assignment.is_class_teacher,
                }
                for assignment in assignments
            ],
        })

    # 3. Identify other staff accounts.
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
        "is_teacher": False,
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


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def attendance_class_register(request):
    school_class_id = (
        request.query_params.get("class_id")
        or request.query_params.get("school_class")
    )
    section_id = (
        request.query_params.get("section_id")
        or request.query_params.get("section")
    )
    date_value = request.query_params.get("date")

    if not school_class_id or not section_id or not date_value:
        return Response(
            {"detail": "Class, section and date are required."},
            status=400
        )

    attendance_date = parse_date(date_value)

    if attendance_date is None:
        return Response({"detail": "Invalid date."}, status=400)

    user = request.user
    teacher = get_logged_in_teacher(user)

    if not is_school_admin(user):
        if not teacher or not can_access_class_section(
            user, school_class_id, section_id
        ):
            return Response(
                {"detail": "You are not assigned to this class and section."},
                status=403
            )

    students = Student.objects.filter(
        school_class_id=school_class_id,
        section_id=section_id,
        is_active=True,
    ).order_by("admission_number")

    if teacher and not is_school_admin(user):
        students = students.filter(
            id__in=get_teacher_students(
                teacher, school_class_id, section_id
            ).values("id")
        )

    existing = {
        item.student_id: item
        for item in Attendance.objects.filter(
            student__in=students,
            date=attendance_date,
        )
    }

    records = []
    for student in students:
        attendance = existing.get(student.id)
        records.append({
            "student_id": student.id,
            "admission_number": student.admission_number,
            "student_name": str(student),
            "status": attendance.status if attendance else "Present",
            "remarks": attendance.remarks if attendance else "",
        })

    return Response({
        "date": str(attendance_date),
        "class_id": school_class_id,
        "section_id": section_id,
        "students": records,
    })


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def attendance_bulk_save(request):
    school_class_id = request.data.get("school_class")
    section_id = request.data.get("section")
    date_value = request.data.get("date")
    records = request.data.get("records", [])

    if not school_class_id or not section_id or not date_value:
        return Response(
            {"detail": "Class, section and date are required."},
            status=400
        )

    if not isinstance(records, list) or not records:
        return Response(
            {"detail": "Attendance records are required."},
            status=400
        )

    if not can_access_class_section(
        request.user, school_class_id, section_id
    ):
        return Response(
            {"detail": "You are not assigned to this class and section."},
            status=403
        )

    valid_statuses = {"Present", "Absent", "Late", "Leave"}

    student_ids = [item.get("student") for item in records]
    if None in student_ids or len(student_ids) != len(set(student_ids)):
        return Response(
            {"detail": "Each student must appear exactly once."},
            status=400
        )

    students = Student.objects.filter(
        id__in=student_ids,
        school_class_id=school_class_id,
        section_id=section_id,
        is_active=True,
    )
    students_by_id = {student.id: student for student in students}

    if len(students_by_id) != len(student_ids):
        return Response(
            {"detail": "One or more students do not belong to this class and section."},
            status=400
        )

    for item in records:
        if item.get("status") not in valid_statuses:
            return Response(
                {"detail": "Invalid attendance status."},
                status=400
            )

    with transaction.atomic():
        for item in records:
            Attendance.objects.update_or_create(
                student=students_by_id[item["student"]],
                date=date_value,
                defaults={
                    "status": item["status"],
                    "remarks": item.get("remarks", ""),
                },
            )

    return Response({
        "message": "Attendance saved successfully.",
        "saved_count": len(records),
    })