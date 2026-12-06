
from rest_framework import serializers
from .models import (
    AcademicYear, Teacher, SchoolClass, Section, Parent, Subject, TeacherAssignment,
    Student, Attendance, FeeStructure, Payment, Exam, Result, Notice,
)
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

User = get_user_model()

class AcademicYearSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicYear
        fields = "__all__"

    def validate(self, attrs):
        start = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end = attrs.get("end_date", getattr(self.instance, "end_date", None))
        if start and end and start >= end:
            raise serializers.ValidationError(
                {"end_date": "End date must be after start date."}
            )
        return attrs



class TeacherSerializer(serializers.ModelSerializer):
    portal_password = serializers.CharField(
        write_only=True, required=False, allow_blank=False
    )
    has_login = serializers.SerializerMethodField()

    class Meta:
        model = Teacher
        fields = "__all__"
        read_only_fields = ("user",)

    def get_has_login(self, obj):
        return bool(obj.user_id)

    def create(self, validated_data):
        password = validated_data.pop("portal_password", None)
        teacher = Teacher.objects.create(**validated_data)

        if password:
            user = User.objects.create_user(
                username=teacher.employee_id,
                password=password,
                email=teacher.email or "",
            )
            teacher.user = user
            teacher.save(update_fields=["user"])

            group, _ = Group.objects.get_or_create(name="Teacher")
            user.groups.add(group)

        return teacher

    def update(self, instance, validated_data):
        password = validated_data.pop("portal_password", None)

        for key, value in validated_data.items():
            setattr(instance, key, value)
        instance.save()

        if password:
            if instance.user_id:
                user = instance.user
                user.set_password(password)
                user.save()
            else:
                user = User.objects.create_user(
                    username=instance.employee_id,
                    password=password,
                    email=instance.email or "",
                )
                instance.user = user
                instance.save(update_fields=["user"])

                group, _ = Group.objects.get_or_create(name="Teacher")
                user.groups.add(group)

        return instance


class TeacherAssignmentSerializer(serializers.ModelSerializer):
    teacher_name = serializers.SerializerMethodField()

    def get_teacher_name(self, obj):
        return str(obj.teacher)

    class_name = serializers.CharField(
        source="school_class.name", read_only=True
    )
    section_name = serializers.CharField(
        source="section.name", read_only=True
    )
    subject_name = serializers.CharField(
        source="subject.name", read_only=True
    )
    academic_year_name = serializers.CharField(
        source="academic_year.name", read_only=True
    )

    class Meta:
        model = TeacherAssignment
        fields = "__all__"

    def validate(self, attrs):
        school_class = attrs.get(
            "school_class",
            getattr(self.instance, "school_class", None)
        )
        section = attrs.get(
            "section",
            getattr(self.instance, "section", None)
        )
        if section and school_class and section.school_class_id != school_class.id:
            raise serializers.ValidationError({
                "section": "This section does not belong to the selected class."
            })
        return attrs

class SchoolClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = SchoolClass
        fields = "__all__"


class SectionSerializer(serializers.ModelSerializer):
    school_class_name = serializers.CharField(
        source="school_class.name", read_only=True
    )

    class Meta:
        model = Section
        fields = "__all__"


class ParentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Parent
        fields = "__all__"


class SubjectSerializer(serializers.ModelSerializer):
    teacher_names = serializers.SerializerMethodField()

    class Meta:
        model = Subject
        fields = "__all__"

    def get_teacher_names(self, obj):
        return [
            f"{teacher.first_name} {teacher.last_name}".strip()
            for teacher in obj.teachers.all()
        ]


class StudentSerializer(serializers.ModelSerializer):
    parent_name = serializers.SerializerMethodField()

    academic_year_name = serializers.CharField(
        source="academic_year.name", read_only=True
    )
    school_class_name = serializers.CharField(
        source="school_class.name", read_only=True
    )
    section_name = serializers.CharField(
        source="section.name", read_only=True, allow_null=True
    )

    class Meta:
        model = Student
        fields = "__all__"
        read_only_fields = ("user",)

    def get_parent_name(self, obj):
        if not obj.parent:
            return ""
        return f"{obj.parent.first_name} {obj.parent.last_name}".strip()
    def validate(self, attrs):
        school_class = attrs.get(
            "school_class",
            getattr(self.instance, "school_class", None)
        )
        section = attrs.get(
            "section",
            getattr(self.instance, "section", None)
        )

        if section and school_class and section.school_class_id != school_class.id:
            raise serializers.ValidationError({
                "section": "The selected section does not belong to the selected class."
            })

        return attrs

class StudentPortalProfileSerializer(serializers.ModelSerializer):
    parent_name = serializers.SerializerMethodField()
    academic_year_name = serializers.CharField(
        source="academic_year.name",
        read_only=True
    )
    school_class_name = serializers.CharField(
        source="school_class.name",
        read_only=True
    )
    section_name = serializers.CharField(
        source="section.name",
        read_only=True,
        allow_null=True
    )

    class Meta:
        model = Student
        fields = [
            "id",
            "admission_number",
            "first_name",
            "last_name",
            "date_of_birth",
            "gender",
            "email",
            "phone",
            "address",
            "parent_name",
            "academic_year_name",
            "school_class_name",
            "section_name",
            "admission_date",
        ]

    def get_parent_name(self, obj):
        if not obj.parent:
            return ""
        return f"{obj.parent.first_name} {obj.parent.last_name}".strip()
    
class AttendanceSerializer(serializers.ModelSerializer):

    student_name = serializers.CharField(
        source="student.__str__",
        read_only=True
    )

    class Meta:
        model = Attendance
        fields = "__all__"

class FeeStructureSerializer(serializers.ModelSerializer):
    school_class_name = serializers.CharField(
        source="school_class.name", read_only=True
    )
    academic_year_name = serializers.CharField(
        source="academic_year.name", read_only=True
    )

    class Meta:
        model = FeeStructure
        fields = "__all__"


class PaymentSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    admission_number = serializers.CharField(
        source="student.admission_number", read_only=True
    )
    fee_type = serializers.CharField(
        source="fee_structure.fee_type", read_only=True
    )

    class Meta:
        model = Payment
        fields = "__all__"

    def get_student_name(self, obj):
        return f"{obj.student.first_name} {obj.student.last_name}".strip()


class ExamSerializer(serializers.ModelSerializer):
    academic_year_name = serializers.CharField(
        source="academic_year.name", read_only=True
    )
    school_class_name = serializers.CharField(
        source="school_class.name", read_only=True
    )
    subject_name = serializers.CharField(
        source="subject.name", read_only=True
    )

    class Meta:
        model = Exam
        fields = "__all__"


class ResultSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    subject_name = serializers.CharField(
    source="exam.subject.name",
    read_only=True
)
    admission_number = serializers.CharField(
        source="student.admission_number", read_only=True
    )
    exam_name = serializers.CharField(
        source="exam.name", read_only=True
    )
    max_marks = serializers.IntegerField(
        source="exam.max_marks", read_only=True
    )

    class Meta:
        model = Result
        fields = "__all__"

    def get_student_name(self, obj):
        return f"{obj.student.first_name} {obj.student.last_name}".strip()

    def validate(self, attrs):
        exam = attrs.get("exam", getattr(self.instance, "exam", None))
        marks = attrs.get(
            "marks_obtained",
            getattr(self.instance, "marks_obtained", None)
        )

        if exam and marks is not None and marks > exam.max_marks:
            raise serializers.ValidationError({
                "marks_obtained": f"Marks cannot exceed the exam maximum of {exam.max_marks}."
            })

        if marks is not None and marks < 0:
            raise serializers.ValidationError({
                "marks_obtained": "Marks cannot be negative."
            })

        return attrs


class NoticeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notice
        fields = "__all__"
