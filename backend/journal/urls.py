from rest_framework.routers import DefaultRouter

from journal.views import JournalEntryViewSet

router = DefaultRouter()
router.register("entries", JournalEntryViewSet, basename="journal-entry")

urlpatterns = router.urls
