from django.db import connection, transaction
from rest_framework import viewsets

from analysis.tasks import analyze_journal_entry
from journal.models import JournalEntry
from journal.serializers import JournalEntrySerializer


class JournalEntryViewSet(viewsets.ModelViewSet):
    serializer_class = JournalEntrySerializer

    def get_queryset(self):
        queryset = JournalEntry.objects.filter(user=self.request.user)
        date_from = self.request.query_params.get("date_from")
        date_to = self.request.query_params.get("date_to")
        theme = self.request.query_params.get("theme")
        if date_from:
            queryset = queryset.filter(entry_date__gte=date_from)
        if date_to:
            queryset = queryset.filter(entry_date__lte=date_to)
        if theme:
            if connection.features.supports_json_field_contains:
                queryset = queryset.filter(analysis__themes__contains=[theme])
            else:
                # SQLite (e.g. PythonAnywhere free plan) has no JSON containment lookup.
                matching_ids = [
                    entry_id
                    for entry_id, themes in queryset.values_list("id", "analysis__themes")
                    if themes and theme in themes
                ]
                queryset = queryset.filter(id__in=matching_ids)
        return queryset

    def perform_create(self, serializer):
        entry = serializer.save()
        transaction.on_commit(lambda: analyze_journal_entry.delay(entry.id))

    def perform_update(self, serializer):
        entry = serializer.save()
        transaction.on_commit(lambda: analyze_journal_entry.delay(entry.id))
