"""Seed the single owner account from env vars (idempotent).

FR-014 requires login for every operation; this gives the deploy pipeline
a way to provision the one owner account per environment without a manual
createsuperuser session over SSH. Reads OWNER_USERNAME / OWNER_PASSWORD /
OWNER_EMAIL from the environment; does nothing if OWNER_USERNAME is unset
or the user already exists.
"""

import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = (
        "Create the single owner superuser from OWNER_USERNAME/OWNER_PASSWORD env vars, if missing."
    )

    def handle(self, *args, **options):
        username = os.environ.get("OWNER_USERNAME")
        password = os.environ.get("OWNER_PASSWORD")
        email = os.environ.get("OWNER_EMAIL", "")

        if not username or not password:
            self.stdout.write(
                self.style.WARNING("OWNER_USERNAME/OWNER_PASSWORD not set — skipping seed.")
            )
            return

        User = get_user_model()
        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.SUCCESS(f"Owner '{username}' already exists — skipping."))
            return

        User.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write(self.style.SUCCESS(f"Created owner account '{username}'."))
