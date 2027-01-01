from django.contrib import admin

from seekers.models import (
    Comment,
    CommentReaction,
    DirectMessage,
    DirectThread,
    JobRequest,
    LayoffStory,
    MemberProfile,
    StoryComment,
    StoryReaction,
    ThreadTyping,
    UserBlock,
)


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    readonly_fields = ("author", "parent", "body", "created_at")


class StoryCommentInline(admin.TabularInline):
    model = StoryComment
    extra = 0
    readonly_fields = ("author", "parent", "body", "created_at")


@admin.register(JobRequest)
class JobRequestAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "district", "category", "situation", "created_at")
    list_select_related = ("author",)
    list_filter = ("district", "category", "situation")
    search_fields = ("title", "description", "author__email")
    readonly_fields = ("slug", "created_at", "updated_at")
    inlines = [CommentInline]


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("job_request", "author", "parent", "created_at")
    list_select_related = ("job_request", "author", "parent")
    search_fields = ("body", "author__email")


@admin.register(CommentReaction)
class CommentReactionAdmin(admin.ModelAdmin):
    list_display = ("comment", "user", "emoji", "created_at")
    list_select_related = ("comment", "user")


@admin.register(ThreadTyping)
class ThreadTypingAdmin(admin.ModelAdmin):
    list_display = ("job_request", "user", "updated_at")
    list_select_related = ("job_request", "user")


@admin.register(LayoffStory)
class LayoffStoryAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "district", "sector", "stage", "is_anonymous", "created_at")
    list_select_related = ("author",)
    list_filter = ("sector", "stage", "district", "is_anonymous")
    search_fields = ("title", "company_or_sector", "body", "author__email")
    readonly_fields = ("slug", "created_at", "updated_at")
    inlines = [StoryCommentInline]


@admin.register(StoryComment)
class StoryCommentAdmin(admin.ModelAdmin):
    list_display = ("story", "author", "parent", "created_at")
    list_select_related = ("story", "author", "parent")
    search_fields = ("body", "author__email")


@admin.register(StoryReaction)
class StoryReactionAdmin(admin.ModelAdmin):
    list_display = ("story", "user", "emoji", "created_at")
    list_select_related = ("story", "user")


@admin.register(MemberProfile)
class MemberProfileAdmin(admin.ModelAdmin):
    list_display = ("handle", "user", "role", "district", "dm_policy", "is_public", "verified_badge", "updated_at")
    list_select_related = ("user",)
    list_filter = ("role", "dm_policy", "is_public", "district")
    search_fields = ("handle", "headline", "user__first_name", "user__email")
    readonly_fields = ("created_at", "updated_at")


class DirectMessageInline(admin.TabularInline):
    model = DirectMessage
    extra = 0
    readonly_fields = ("sender", "body", "created_at")


@admin.register(DirectThread)
class DirectThreadAdmin(admin.ModelAdmin):
    list_display = ("public_id", "requester", "recipient", "status", "job_request", "last_message_at")
    list_select_related = ("requester", "recipient", "job_request")
    list_filter = ("status",)
    search_fields = ("requester__email", "recipient__email", "last_message_preview")
    readonly_fields = ("public_id", "created_at", "updated_at")
    inlines = [DirectMessageInline]


@admin.register(UserBlock)
class UserBlockAdmin(admin.ModelAdmin):
    list_display = ("blocker", "blocked", "created_at")
    list_select_related = ("blocker", "blocked")
