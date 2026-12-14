import secrets

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError, transaction

from authentication.models import DesignationChoices, Profile, RoleChoices


PROFILES = (
    ("Ava", "Bennett", RoleChoices.PROJECT_COORDINATOR, ""),
    ("Mateo", "Rivera", RoleChoices.PROJECT_COORDINATOR, ""),
    ("Priya", "Nair", RoleChoices.PROJECT_COORDINATOR, ""),
    ("Chloe", "Martin", RoleChoices.DEVELOPER, DesignationChoices.FRONTEND),
    ("Ethan", "Brooks", RoleChoices.DEVELOPER, DesignationChoices.FRONTEND),
    ("Aisha", "Rahman", RoleChoices.DEVELOPER, DesignationChoices.FRONTEND),
    ("Lucas", "Kim", RoleChoices.DEVELOPER, DesignationChoices.FRONTEND),
    ("Sofia", "Patel", RoleChoices.DEVELOPER, DesignationChoices.FRONTEND),
    ("Noah", "Fischer", RoleChoices.DEVELOPER, DesignationChoices.BACKEND),
    ("Isabella", "Costa", RoleChoices.DEVELOPER, DesignationChoices.BACKEND),
    ("Arjun", "Mehta", RoleChoices.DEVELOPER, DesignationChoices.BACKEND),
    ("Grace", "Okafor", RoleChoices.DEVELOPER, DesignationChoices.BACKEND),
    ("Liam", "Chen", RoleChoices.DEVELOPER, DesignationChoices.FULLSTACK),
    ("Maya", "Thompson", RoleChoices.DEVELOPER, DesignationChoices.FULLSTACK),
    ("Elena", "Petrova", RoleChoices.DEVELOPER, DesignationChoices.UI_UX),
    ("Daniel", "Kim", RoleChoices.DEVELOPER, DesignationChoices.UI_UX),
    ("Zara", "Williams", RoleChoices.DEVELOPER, DesignationChoices.UI_UX),
    ("Owen", "Murphy", RoleChoices.DEVELOPER, DesignationChoices.TESTER),
    ("Fatima", "Hassan", RoleChoices.DEVELOPER, DesignationChoices.TESTER),
    ("Jack", "Wilson", RoleChoices.DEVELOPER, DesignationChoices.TESTER),
    ("Nia", "Johnson", RoleChoices.DEVELOPER, DesignationChoices.TESTER),
    ("Leo", "Garcia", RoleChoices.DEVELOPER, DesignationChoices.TESTER),
)


class Command(BaseCommand):
    help = "Create the requested project profiles and save their generated credentials."

    def handle(self, *args, **options):
        credentials_path = settings.BASE_DIR / "profile_credentials.txt"
        if credentials_path.exists():
            raise CommandError(
                f"{credentials_path} already exists; move it before running this command again."
            )

        accounts = []
        for first_name, last_name, role, designation in PROFILES:
            username = f"{first_name.lower()}.{last_name.lower()}@malinator.com"
            accounts.append(
                {
                    "first_name": first_name,
                    "last_name": last_name,
                    "username": username,
                    "email": username,
                    "password": secrets.token_urlsafe(18),
                    "role": role,
                    "designation": designation,
                }
            )

        usernames = [account["username"] for account in accounts]
        existing_usernames = set(
            Profile.objects.filter(username__in=usernames).values_list("username", flat=True)
        )
        if existing_usernames:
            existing = ", ".join(sorted(existing_usernames))
            raise CommandError(f"These usernames already exist: {existing}")

        lines = [
            f"{account['first_name']} {account['last_name']} | "
            f"{account['role']} | {account['designation'] or 'N/A'} | "
            f"{account['username']} | {account['password']}"
            for account in accounts
        ]

        credentials_file_created = False
        try:
            with transaction.atomic():
                with credentials_path.open("x", encoding="utf-8", newline="\n") as credentials_file:
                    credentials_file_created = True
                    credentials_file.write(
                        "Name | Role | Designation | Username | Password\n"
                        + "\n".join(lines)
                        + "\n"
                    )

                for account in accounts:
                    Profile.objects.create_user(**account)
        except DatabaseError as exc:
            if credentials_file_created:
                credentials_path.unlink()
            raise CommandError(f"Profile creation failed: {exc}") from exc
        except OSError as exc:
            if credentials_file_created:
                credentials_path.unlink()
            raise CommandError(
                f"Could not write credentials to {credentials_path}: {exc}"
            ) from exc

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {len(accounts)} profiles. Credentials saved to {credentials_path}."
            )
        )
