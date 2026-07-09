from django.urls import path

from notifications.views import SubscribeView, UnsubscribeView

urlpatterns = [
    path("subscribe/", SubscribeView.as_view(), name="notifications-subscribe"),
    path("unsubscribe/", UnsubscribeView.as_view(), name="notifications-unsubscribe"),
]
