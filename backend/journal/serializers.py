from rest_framework import serializers

from analysis.serializers import MoodAnalysisSerializer
from journal.models import JournalEntry


class JournalEntrySerializer(serializers.ModelSerializer):
    analysis = MoodAnalysisSerializer(read_only=True)

    class Meta:
        model = JournalEntry
        fields = (
            "id",
            "entry_date",
            "content",
            "analysis",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)
