from django.core.management.base import BaseCommand
from django.utils import timezone

from analysis.tasks import generate_weekly_insights_for_all_users


class Command(BaseCommand):
    help = (
        "Generate last week's insights for every user with entries. Meant to be run "
        "daily by an external scheduler: it only acts on Mondays unless --force is given."
    )

    def add_arguments(self, parser):
        parser.add_argument("--force", action="store_true", help="Run even if today is not Monday.")

    def handle(self, *args, **options):
        if not options["force"] and timezone.now().weekday() != 0:
            self.stdout.write("Not Monday (UTC), skipping. Use --force to run anyway.")
            return
        generate_weekly_insights_for_all_users()
        self.stdout.write(self.style.SUCCESS("Weekly insights generated."))
