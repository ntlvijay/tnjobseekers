from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from django.utils import timezone

from moderation.models import BlockedPhrase, ContentReport, ModerationEvent, SiteFeedback


@admin.register(BlockedPhrase)
class BlockedPhraseAdmin(admin.ModelAdmin):
    list_display = ("phrase", "language", "severity", "is_active")
    list_filter = ("language", "severity", "is_active")
    search_fields = ("phrase",)


@admin.register(ModerationEvent)
class ModerationEventAdmin(admin.ModelAdmin):
    list_display = ("created_at", "phrase", "field", "listing")
    list_select_related = ("listing",)
    list_filter = ("field",)
    search_fields = ("phrase",)
    readonly_fields = ("listing", "phrase", "field", "created_at")

    def has_add_permission(self, request):
        return False


@admin.register(ContentReport)
class ContentReportAdmin(admin.ModelAdmin):
    list_display = ("created_at", "status", "reason", "target_link", "reporter", "detail")
    list_select_related = ("reporter", "job_request", "comment", "layoff_story", "story_comment", "direct_thread")
    list_filter = ("status", "reason")
    search_fields = ("detail", "reporter__email", "job_request__title", "comment__body", "layoff_story__title", "story_comment__body")
    readonly_fields = ("reporter", "job_request", "comment", "layoff_story", "story_comment", "direct_thread", "reason", "detail", "created_at")
    actions = ("mark_reviewed", "mark_dismissed")
    ordering = ("status", "-created_at")

    def has_add_permission(self, request):
        return False

    @admin.display(description="Target")
    def target_link(self, obj):
        if obj.comment_id and obj.job_request_id:
            url = reverse("admin:seekers_comment_change", args=[obj.comment_id])
            return format_html('<a href="{}">Comment #{}</a>', url, obj.comment_id)
        if obj.job_request_id:
            url = reverse("admin:seekers_jobrequest_change", args=[obj.job_request_id])
            return format_html('<a href="{}">{}</a>', url, obj.job_request)
        if obj.story_comment_id:
            url = reverse("admin:seekers_storycomment_change", args=[obj.story_comment_id])
            return format_html('<a href="{}">Story Comment #{}</a>', url, obj.story_comment_id)
        if obj.layoff_story_id:
            url = reverse("admin:seekers_layoffstory_change", args=[obj.layoff_story_id])
            return format_html('<a href="{}">Story: {}</a>', url, obj.layoff_story)
        if obj.direct_thread_id:
            url = reverse("admin:seekers_directthread_change", args=[obj.direct_thread_id])
            return format_html('<a href="{}">DM Thread #{}</a>', url, obj.direct_thread_id)
        return "—"

    @admin.action(description="Mark as reviewed")
    def mark_reviewed(self, request, queryset):
        queryset.update(status=ContentReport.Status.REVIEWED, reviewed_at=timezone.now())

    @admin.action(description="Dismiss")
    def mark_dismissed(self, request, queryset):
        queryset.update(status=ContentReport.Status.DISMISSED, reviewed_at=timezone.now())


@admin.register(SiteFeedback)
class SiteFeedbackAdmin(admin.ModelAdmin):
    list_display = ("created_at", "status", "name", "email", "short_body", "author")
    list_select_related = ("author",)
    list_filter = ("status",)
    search_fields = ("name", "email", "body", "author__email")
    readonly_fields = ("author", "name", "email", "body", "created_at")
    actions = ("mark_read",)
    ordering = ("status", "-created_at")

    def has_add_permission(self, request):
        return False

    @admin.display(description="Message")
    def short_body(self, obj):
        text = " ".join((obj.body or "").split())
        return text[:80] + ("…" if len(text) > 80 else "")

    @admin.action(description="Mark as read")
    def mark_read(self, request, queryset):
        queryset.update(status=SiteFeedback.Status.READ, reviewed_at=timezone.now())
