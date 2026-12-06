
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.db import transaction
from django.apps import apps
from django.db.models import Q


class Command(BaseCommand):
    help = "Safely transfer missing VMHS records from MySQL to Render PostgreSQL"

    def handle(self, *args, **options):
        User = get_user_model()

        def source(model):
            return model.objects.using("default")

        def target(model):
            return model.objects.using("render")

        def get_or_create(model, lookup, defaults=None):
            obj = target(model).filter(**lookup).first()
            if obj:
                return obj, False
            return target(model).get_or_create(
                **lookup, defaults=defaults or {}
            )

        created = {}
        skipped = {}

        def record(label, was_created):
            created[label] = created.get(label, 0) + int(was_created)
            skipped[label] = skipped.get(label, 0) + int(not was_created)

        try:
            with transaction.atomic(using="render"):

                # 1. Academic years
                AcademicYear = apps.get_model("school", "AcademicYear")
                years = {}
                for obj in source(AcademicYear).all():
                    new, made = get_or_create(
                        AcademicYear, {"name": obj.name},
                        {"start_date": obj.start_date,
                         "end_date": obj.end_date,
                         "is_current": obj.is_current}
                    )
                    years[obj.pk] = new
                    record("Academic years", made)

                # 2. Classes
                SchoolClass = apps.get_model("school", "SchoolClass")
                classes = {}
                for obj in source(SchoolClass).all():
                    new, made = get_or_create(
                        SchoolClass, {"name": obj.name}
                    )
                    classes[obj.pk] = new
                    record("Classes", made)

                # 3. Sections
                Section = apps.get_model("school", "Section")
                sections = {}
                for obj in source(Section).select_related("school_class"):
                    new, made = get_or_create(
                        Section,
                        {"school_class": classes[obj.school_class_id],
                         "name": obj.name}
                    )
                    sections[obj.pk] = new
                    record("Sections", made)

                # 4. Parents
                Parent = apps.get_model("school", "Parent")
                parents = {}
                for obj in source(Parent).all():
                    lookup = {}
                    if obj.email:
                        lookup = {"email": obj.email}
                    elif obj.phone:
                        lookup = {"phone": obj.phone}
                    else:
                        lookup = {
                            "first_name": obj.first_name,
                            "last_name": obj.last_name,
                            "address": obj.address,
                        }

                    new, made = get_or_create(
                        Parent, lookup,
                        {"first_name": obj.first_name,
                         "last_name": obj.last_name,
                         "phone": obj.phone,
                         "email": obj.email,
                         "address": obj.address}
                    )
                    parents[obj.pk] = new
                    record("Parents", made)

                # 5. Groups and permissions
                group_map = {}
                for group in Group.objects.using("default").all():
                    new, made = get_or_create(Group, {"name": group.name})
                    group_map[group.pk] = new
                    if made:
                        permission_ids = group.permissions.using(
                            "default"
                        ).values_list("pk", flat=True)
                        for permission in Permission.objects.using(
                            "default"
                        ).filter(pk__in=permission_ids):
                            target(Permission).filter(
                                content_type__app_label=permission.content_type.app_label,
                                content_type__model=permission.content_type.model,
                                codename=permission.codename,
                            ).first()
                            target_permission = Permission.objects.using(
                                "render"
                            ).filter(
                                content_type__app_label=permission.content_type.app_label,
                                content_type__model=permission.content_type.model,
                                codename=permission.codename,
                            ).first()
                            if target_permission:
                                new.permissions.add(target_permission)
                    record("Groups", made)

                # Only transfer users attached to student/teacher profiles.
                Student = apps.get_model("school", "Student")
                Teacher = apps.get_model("school", "Teacher")
                relevant_user_ids = set(
                    source(Student).exclude(user_id=None).values_list(
                        "user_id", flat=True
                    )
                )
                relevant_user_ids.update(
                    source(Teacher).exclude(user_id=None).values_list(
                        "user_id", flat=True
                    )
                )

                users = {}
                for old_user in source(User).filter(
                    pk__in=relevant_user_ids
                ):
                    new_user = target(User).filter(
                        username=old_user.username
                    ).first()

                    if new_user is None:
                        new_user = User(
                            username=old_user.username,
                            password=old_user.password,
                            first_name=old_user.first_name,
                            last_name=old_user.last_name,
                            email=old_user.email,
                            is_staff=old_user.is_staff,
                            is_active=old_user.is_active,
                            is_superuser=old_user.is_superuser,
                            last_login=old_user.last_login,
                            date_joined=old_user.date_joined,
                        )
                        new_user.save(using="render")
                        record("Users", True)

                        for old_group in old_user.groups.using(
                            "default"
                        ).all():
                            if old_group.pk in group_map:
                                new_user.groups.add(
                                    group_map[old_group.pk]
                                )

                        permission_ids = old_user.user_permissions.using(
                            "default"
                        ).values_list("pk", flat=True)
                        for permission in Permission.objects.using(
                            "default"
                        ).filter(pk__in=permission_ids):
                            matching = Permission.objects.using(
                                "render"
                            ).filter(
                                content_type__app_label=permission.content_type.app_label,
                                content_type__model=permission.content_type.model,
                                codename=permission.codename,
                            ).first()
                            if matching:
                                new_user.user_permissions.add(matching)
                    else:
                        record("Users", False)

                    users[old_user.pk] = new_user

                # 6. Teachers
                teachers = {}
                for obj in source(Teacher).all():
                    user = users.get(obj.user_id) if obj.user_id else None
                    lookup = {"employee_id": obj.employee_id}
                    defaults = {
                        "user": user,
                        "first_name": obj.first_name,
                        "last_name": obj.last_name,
                        "email": obj.email,
                        "phone": obj.phone,
                        "qualification": obj.qualification,
                        "joining_date": obj.joining_date,
                        "is_active": obj.is_active,
                    }
                    new, made = get_or_create(Teacher, lookup, defaults)
                    if new.user_id is None and user:
                        new.user = user
                        new.save(using="render", update_fields=["user"])
                    teachers[obj.pk] = new
                    record("Teachers", made)

                # 7. Subjects
                Subject = apps.get_model("school", "Subject")
                subjects = {}
                for obj in source(Subject).all():
                    new, made = get_or_create(
                        Subject, {"code": obj.code},
                        {"name": obj.name}
                    )
                    subjects[obj.pk] = new
                    record("Subjects", made)

                    for old_teacher in obj.teachers.using(
                        "default"
                    ).all():
                        mapped = teachers.get(old_teacher.pk)
                        if mapped:
                            new.teachers.add(mapped)

                # 8. Students
                students = {}
                for obj in source(Student).all():
                    user = users.get(obj.user_id) if obj.user_id else None
                    defaults = {
                        "user": user,
                        "first_name": obj.first_name,
                        "last_name": obj.last_name,
                        "date_of_birth": obj.date_of_birth,
                        "gender": obj.gender,
                        "email": obj.email,
                        "phone": obj.phone,
                        "address": obj.address,
                        "parent": parents.get(obj.parent_id),
                        "academic_year": years[obj.academic_year_id],
                        "school_class": classes[obj.school_class_id],
                        "section": sections.get(obj.section_id),
                        "admission_date": obj.admission_date,
                        "is_active": obj.is_active,
                    }
                    new, made = get_or_create(
                        Student,
                        {"admission_number": obj.admission_number},
                        defaults
                    )
                    if new.user_id is None and user:
                        new.user = user
                        new.save(using="render", update_fields=["user"])
                    students[obj.pk] = new
                    record("Students", made)

                # 9. Teacher assignments
                Assignment = apps.get_model(
                    "school", "TeacherAssignment"
                )
                for obj in source(Assignment).all():
                    lookup = {
                        "teacher": teachers[obj.teacher_id],
                        "academic_year": years[obj.academic_year_id],
                        "school_class": classes[obj.school_class_id],
                        "section": sections.get(obj.section_id),
                        "subject": subjects[obj.subject_id],
                    }
                    _, made = get_or_create(Assignment, lookup)
                    record("Teacher assignments", made)

                # 10. Attendance
                Attendance = apps.get_model("school", "Attendance")
                for obj in source(Attendance).all():
                    lookup = {
                        "student": students[obj.student_id],
                        "date": obj.date,
                    }
                    _, made = get_or_create(
                        Attendance, lookup,
                        {"status": obj.status, "remarks": obj.remarks}
                    )
                    record("Attendance", made)

        except Exception as exc:
            raise CommandError(
                "Transfer failed. Render transaction rolled back. "
                "Details: " + str(exc)
            )

        self.stdout.write(self.style.SUCCESS(
            "TRANSFER COMPLETED"
        ))
        for label in created:
            self.stdout.write(
                f"{label}: added {created[label]}, "
                f"already existed {skipped[label]}"
            )
