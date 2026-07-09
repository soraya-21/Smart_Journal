import json
import logging
from zoneinfo import ZoneInfo

from celery import shared_task
from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils import timezone
from pywebpush import WebPushException, webpush

from journal.models import JournalEntry
from notifications.models import PushSubscription

logger = logging.getLogger(__name__)


@shared_task
def send_push_to_user(user_id: int):
    subscriptions = PushSubscription.objects.filter(user_id=user_id)
    payload = json.dumps(
        {
            "title": "Journal Intelligent",
            "body": "It's 6pm. Take a moment to write about your day.",
        }
    )

    for subscription in subscriptions:
        try:
            webpush(
                subscription_info={
                    "endpoint": subscription.endpoint,
                    "keys": {"p256dh": subscription.p256dh, "auth": subscription.auth},
                },
                data=payload,
                vapid_private_key=settings.VAPID_PRIVATE_KEY,
                vapid_claims={"sub": f"mailto:{settings.VAPID_CONTACT_EMAIL}"},
            )
        except WebPushException as exc:
            status_code = getattr(exc.response, "status_code", None)
            if status_code in (404, 410):
                subscription.delete()
            else:
                logger.warning("Push failed for subscription %s: %s", subscription.id, exc)


@shared_task
def send_reminder_notifications():
    User = get_user_model()
    users = User.objects.filter(push_subscriptions__isnull=False).distinct()

    for user in users:
        now_local = timezone.now().astimezone(ZoneInfo(user.timezone))
        if now_local.hour != 18:
            continue
        if JournalEntry.objects.filter(user=user, entry_date=now_local.date()).exists():
            continue
        send_push_to_user.delay(user.id)
