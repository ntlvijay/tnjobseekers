from django.contrib import admin

from seekers.models import Comment, JobRequest


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    readonly_fields = ("author", "body", "created_at")


@admin.register(JobRequest)
class JobRequestAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "district", "category", "created_at")
    list_filter = ("district", "category")
    search_fields = ("title", "description", "author__email")
    readonly_fields = ("slug", "created_at", "updated_at")
    inlines = [CommentInline]


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("job_request", "author", "created_at")
    search_fields = ("body", "author__email")
