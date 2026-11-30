
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType


ROLE_PERMISSIONS = {
    "Admin": {
        "*": ["add", "view", "change", "delete"],
    },
    "Principal": {
        "*": ["view"],
        "attendance": ["add", "change"],
        "result": ["add", "change"],
        "notice": ["add", "change"],
    },
    "Teacher": {
        "academicyear": ["view"],
        "schoolclass": ["view"],
        "section": ["view"],
        "subject": ["view"],
        "student": ["view"],
        "attendance": ["add", "view", "change"],
        "exam": ["view"],
        "result": ["add", "view", "change"],
        "notice": ["view"],
    },
    "Accountant": {
        "student": ["view"],
        "parent": ["view"],
        "schoolclass": ["view"],
        "section": ["view"],
        "academicyear": ["view"],
        "feestructure": ["add", "view", "change"],
        "payment": ["add", "view", "change"],
    },
    "Receptionist": {
        "student": ["add", "view", "change"],
        "parent": ["add", "view", "change"],
        "schoolclass": ["view"],
        "section": ["view"],
        "academicyear": ["view"],
        "teacher": ["view"],
    },
}


class Command(BaseCommand):
    help = "Create VMHS ERP roles and permissions"

    def handle(self, *args, **options):
        content_types = ContentType.objects.filter(app_label="school")
        all_permissions = Permission.objects.filter(
            content_type__in=content_types
        )

        for role_name, rules in ROLE_PERMISSIONS.items():
            group, created = Group.objects.get_or_create(name=role_name)
            permissions = set()

            for model_name, actions in rules.items():
                if model_name == "*":
                    for permission in all_permissions:
                        if any(
                            permission.codename.startswith(action + "_")
                            for action in actions
                        ):
                            permissions.add(permission)
                    continue

                content_type = content_types.filter(
                    model=model_name
                ).first()

                if not content_type:
                    self.stdout.write(
                        self.style.WARNING(
                            f"Model not found: {model_name}"
                        )
                    )
                    continue

                for action in actions:
                    permission = Permission.objects.filter(
                        content_type=content_type,
                        codename=f"{action}_{model_name}"
                    ).first()

                    if permission:
                        permissions.add(permission)

            group.permissions.set(permissions)

            self.stdout.write(
                self.style.SUCCESS(
                    f"{'Created' if created else 'Updated'} "
                    f"{role_name}: {len(permissions)} permissions"
                )
            )

        self.stdout.write(
            self.style.SUCCESS("All five VMHS roles are ready.")
        )
