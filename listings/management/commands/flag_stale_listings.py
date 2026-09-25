from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from listings.models import WalkIn


class Command(BaseCommand):
    help = (
        "Unpublish listings last verified more than 30 days ago. "
        "Listings older than 14 days stay public and show a verify-before-you-go badge."
    )

    def handle(self, *args, **options):
        cutoff = timezone.localdate() - timedelta(days=30)
        updated = WalkIn.objects.filter(
            is_published=True,
            last_verified__lt=cutoff,
        ).update(is_published=False)
        self.stdout.write(
            self.style.SUCCESS(
                f"Unpublished {updated} listing(s) last verified before {cutoff.isoformat()}."
            )
        )
        self.stdout.write(
            "Listings last verified more than 14 days ago stay public with a badge only."
        )
