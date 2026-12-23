from django.contrib import admin

from seekers.models import Comment, CommentReaction, JobRequest, ThreadTyping


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    readonly_fields = ("author", "parent", "body", "created_at")


@admin.register(JobRequest)
class JobRequestAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "district", "category", "situation", "created_at")
    list_filter = ("district", "category", "situation")
    search_fields = ("title", "description", "author__email")
    readonly_fields = ("slug", "created_at", "updated_at")
    inlines = [CommentInline]


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("job_request", "author", "parent", "created_at")
    search_fields = ("body", "author__email")


@admin.register(CommentReaction)
class CommentReactionAdmin(admin.ModelAdmin):
    list_display = ("comment", "user", "emoji", "created_at")


@admin.register(ThreadTyping)
class ThreadTypingAdmin(admin.ModelAdmin):
    list_display = ("job_request", "user", "updated_at")
