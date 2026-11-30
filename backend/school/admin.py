
from django.contrib import admin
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


@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ("name", "start_date", "end_date", "is_current")
    list_filter = ("is_current",)
    search_fields = ("name",)


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = (
        "employee_id",
        "first_name",
        "last_name",
        "email",
        "phone",
        "is_active",
    )
    list_filter = ("is_active",)
    search_fields = ("employee_id", "first_name", "last_name", "email")


@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ("id", "school_class", "name")
    list_filter = ("school_class",)
    search_fields = ("name",)


@admin.register(Parent)
class ParentAdmin(admin.ModelAdmin):
    list_display = ("id", "first_name", "last_name", "phone", "email")
    search_fields = ("first_name", "last_name", "phone", "email")


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "code")
    search_fields = ("name", "code")
    filter_horizontal = ("teachers",)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        "admission_number",
        "first_name",
        "last_name",
        "school_class",
        "section",
        "academic_year",
        "is_active",
    )
    list_filter = ("school_class", "section", "academic_year", "is_active")
    search_fields = (
        "admission_number",
        "first_name",
        "last_name",
        "email",
    )


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("student", "date", "status")
    list_filter = ("date", "status")
    search_fields = (
        "student__admission_number",
        "student__first_name",
        "student__last_name",
    )


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = (
        "school_class",
        "academic_year",
        "fee_type",
        "amount",
        "due_date",
    )
    list_filter = ("school_class", "academic_year", "fee_type")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "receipt_number",
        "student",
        "fee_structure",
        "amount_paid",
        "payment_date",
        "payment_method",
    )
    list_filter = ("payment_date", "payment_method")
    search_fields = ("receipt_number", "student__admission_number")


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "school_class",
        "subject",
        "exam_date",
        "max_marks",
    )
    list_filter = ("academic_year", "school_class", "subject", "exam_date")
    search_fields = ("name", "subject__name")


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "exam",
        "marks_obtained",
        "grade",
    )
    search_fields = (
        "student__admission_number",
        "student__first_name",
        "exam__name",
    )


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "audience",
        "published_date",
        "is_active",
    )
    list_filter = ("audience", "is_active", "published_date")
    search_fields = ("title", "message")
