from rest_framework import serializers

from notifications.models import PushSubscription


class PushSubscriptionKeysSerializer(serializers.Serializer):
    p256dh = serializers.CharField()
    auth = serializers.CharField()


class PushSubscriptionSerializer(serializers.Serializer):
    endpoint = serializers.URLField(max_length=500)
    keys = PushSubscriptionKeysSerializer()

    def create(self, validated_data):
        user = self.context["request"].user
        keys = validated_data["keys"]
        subscription, _ = PushSubscription.objects.update_or_create(
            endpoint=validated_data["endpoint"],
            defaults={"user": user, "p256dh": keys["p256dh"], "auth": keys["auth"]},
        )
        return subscription


class UnsubscribeSerializer(serializers.Serializer):
    endpoint = serializers.URLField(max_length=500)
