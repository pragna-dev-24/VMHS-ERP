
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib import messages
from .models import (
    AcademicYear,
    Teacher,
    SchoolClass,
    Section,
    Parent,
    Subject,
    TeacherAssignment,
    Student,
    Attendance,
    FeeStructure,
    Payment,
    Exam,
    Result,
    Notice,
)
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from django import forms
from django.contrib.auth.models import Group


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
    class Meta:
        model = Teacher
        fields = "__all__"

    list_filter = ("is_active",)
    search_fields = ("employee_id", "first_name", "last_name", "email")

    def login_status(self, obj):
        return "Created" if obj.user_id else "Not created"

    login_status.short_description = "Login Account"

    def save_model(self, request, obj, form, change):
        password = form.cleaned_data.get("portal_password")

        if obj.user_id:
            user = obj.user
            user.username = obj.employee_id
            user.email = obj.email or ""
            if password:
                user.set_password(password)
            user.save()
        elif password:
            user = User.objects.create_user(
                username=obj.employee_id,
                password=password,
                email=obj.email or "",
            )
            obj.user = user

            group, _ = Group.objects.get_or_create(name="Teacher")
            user.groups.add(group)

        super().save_model(request, obj, form, change)
@admin.register(TeacherAssignment)
class TeacherAssignmentAdmin(admin.ModelAdmin):
    list_display = (
        "teacher",
        "academic_year",
        "school_class",
        "section",
        "subject",
        "is_class_teacher",
    )
    list_filter = (
        "academic_year",
        "school_class",
        "subject",
        "is_class_teacher",
    )
    search_fields = (
        "teacher__employee_id",
        "teacher__first_name",
        "teacher__last_name",
    )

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


from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()


class StudentAdminForm(forms.ModelForm):
    portal_password = forms.CharField(
        label="Student Portal Password",
        widget=forms.PasswordInput,
        required=False,
        help_text="Set a password for the student portal. Leave blank to keep the existing password."
    )

    class Meta:
        model = Student
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if not self.instance.pk or not self.instance.user_id:
            self.fields["portal_password"].required = True
            self.fields["portal_password"].help_text = (
                "Required when creating a student portal account."
            )

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get("portal_password")
        user = cleaned_data.get("user")
        admission_number = cleaned_data.get("admission_number")
        if password:
            try:
                validate_password(password, user=user)
            except ValidationError as error:
                self.add_error("portal_password", error)

        if not user and not password:
            self.add_error(
                "portal_password",
                "A password is required to create a student login."
            )

        if admission_number:
            existing_user = User.objects.filter(
                username=admission_number
            ).first()

            if existing_user and existing_user != user:
                self.add_error(
                    "admission_number",
                    "A login account already uses this admission number."
                )

        return cleaned_data



@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    form = StudentAdminForm

    list_display = (
        "admission_number",
        "first_name",
        "last_name",
        "school_class",
        "section",
        "academic_year",
        "is_active",
        "portal_account_status",
    )

    list_filter = ("school_class", "section", "academic_year", "is_active")

    search_fields = (
        "admission_number",
        "first_name",
        "last_name",
        "email",
    )

    def portal_account_status(self, obj):
        return "Created" if obj.user_id else "Not created"

    portal_account_status.short_description = "Portal Account"

    def save_model(self, request, obj, form, change):
        password = form.cleaned_data.get("portal_password")

        if obj.user_id:
            user = obj.user
            user.username = obj.admission_number

            if password:
                user.set_password(password)

            if obj.email:
                user.email = obj.email

            user.save()

        else:
            user = User.objects.create_user(
                username=obj.admission_number,
                password=password,
                email=obj.email or "",
            )

            obj.user = user

        super().save_model(request, obj, form, change)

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
