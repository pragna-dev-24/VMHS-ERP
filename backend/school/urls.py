
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token

from .views import (
    dashboard_stats,
    current_user,
    AcademicYearViewSet,
    TeacherViewSet,
    SchoolClassViewSet,
    SectionViewSet,
    ParentViewSet,
    SubjectViewSet,
    StudentViewSet,
    AttendanceViewSet,
    FeeStructureViewSet,
    PaymentViewSet,
    ExamViewSet,
    ResultViewSet,
    NoticeViewSet,
    TeacherAssignmentViewSet,
    attendance_class_register,
    attendance_bulk_save,
    student_portal_profile,
student_portal_attendance,
student_portal_payments,
student_portal_results,
)

router = DefaultRouter()

router.register("academic-years", AcademicYearViewSet)
router.register("teachers", TeacherViewSet)
router.register("classes", SchoolClassViewSet)
router.register("sections", SectionViewSet)
router.register("parents", ParentViewSet)
router.register("subjects", SubjectViewSet)
router.register("students", StudentViewSet, basename="student")
router.register("attendance", AttendanceViewSet, basename="attendance")
router.register("teacher-assignments", TeacherAssignmentViewSet, basename="teacher-assignment")
router.register("fee-structures", FeeStructureViewSet)
router.register("payments", PaymentViewSet)
router.register("exams", ExamViewSet)
router.register("results", ResultViewSet)
router.register("notices", NoticeViewSet)

urlpatterns = [
    path("login/", obtain_auth_token, name="api-login"),
    path("dashboard/", dashboard_stats, name="dashboard-stats"),
    path("me/", current_user, name="current-user"),
    path("student-portal/profile/", student_portal_profile, name="student-portal-profile"),
    path("student-portal/attendance/", student_portal_attendance, name="student-portal-attendance"),
    path("student-portal/payments/", student_portal_payments, name="student-portal-payments"),
    path("student-portal/results/", student_portal_results, name="student-portal-results"),
    path(
    "attendance/class-register/",
    attendance_class_register,
    name="attendance-class-register",
),
path(
    "attendance/bulk/",
    attendance_bulk_save,
    name="attendance-bulk-save",
),
    path("", include(router.urls)),
]
