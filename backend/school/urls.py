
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
)

router = DefaultRouter()

router.register("academic-years", AcademicYearViewSet)
router.register("teachers", TeacherViewSet)
router.register("classes", SchoolClassViewSet)
router.register("sections", SectionViewSet)
router.register("parents", ParentViewSet)
router.register("subjects", SubjectViewSet)
router.register("students", StudentViewSet)
router.register("attendance", AttendanceViewSet)
router.register("fee-structures", FeeStructureViewSet)
router.register("payments", PaymentViewSet)
router.register("exams", ExamViewSet)
router.register("results", ResultViewSet)
router.register("notices", NoticeViewSet)

urlpatterns = [
    path("login/", obtain_auth_token, name="api-login"),
    path("dashboard/", dashboard_stats, name="dashboard-stats"),
    path("me/", current_user, name="current-user"),
    path("", include(router.urls)),
]
