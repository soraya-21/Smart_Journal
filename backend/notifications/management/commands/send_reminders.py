from django.core.management.base import BaseCommand

from notifications.tasks import send_reminder_notifications


class Command(BaseCommand):
    help = (
        "Send the daily 6pm reminder to users for whom it is currently 6pm locally. "
        "Meant to be run hourly by an external scheduler."
    )

    def handle(self, *args, **options):
        send_reminder_notifications()
        self.stdout.write(self.style.SUCCESS("Reminders processed."))
