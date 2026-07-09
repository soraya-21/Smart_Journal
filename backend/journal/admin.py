from django.contrib import admin

from journal.models import JournalEntry


@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    list_display = ("user", "entry_date", "created_at")
    list_filter = ("entry_date",)
