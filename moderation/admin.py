from django.contrib import admin

from moderation.models import BlockedPhrase, ModerationEvent


@admin.register(BlockedPhrase)
class BlockedPhraseAdmin(admin.ModelAdmin):
    list_display = ("phrase", "language", "severity", "is_active")
    list_filter = ("language", "severity", "is_active")
    search_fields = ("phrase",)


@admin.register(ModerationEvent)
class ModerationEventAdmin(admin.ModelAdmin):
    list_display = ("created_at", "phrase", "field", "listing")
    list_filter = ("field",)
    search_fields = ("phrase",)
    readonly_fields = ("listing", "phrase", "field", "created_at")

    def has_add_permission(self, request):
        return False
