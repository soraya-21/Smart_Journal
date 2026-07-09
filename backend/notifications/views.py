from rest_framework.response import Response
from rest_framework.views import APIView

from notifications.models import PushSubscription
from notifications.serializers import PushSubscriptionSerializer, UnsubscribeSerializer


class SubscribeView(APIView):
    def post(self, request):
        serializer = PushSubscriptionSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=201)


class UnsubscribeView(APIView):
    def delete(self, request):
        serializer = UnsubscribeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        PushSubscription.objects.filter(
            user=request.user, endpoint=serializer.validated_data["endpoint"]
        ).delete()
        return Response(status=204)
