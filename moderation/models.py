from django.conf import settings
from django.db import models
from django.db.models import Q


class BlockedPhrase(models.Model):
    class Language(models.TextChoices):
        EN = "en", "English"
        TA = "ta", "Tamil"
        BOTH = "both", "Both"

    class Severity(models.TextChoices):
        BLOCK = "block", "Block"
        FLAG = "flag", "Flag"

    phrase = models.CharField(max_length=200)
    language = models.CharField(max_length=8, choices=Language.choices, default=Language.BOTH)
    severity = models.CharField(max_length=8, choices=Severity.choices, default=Severity.BLOCK)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["phrase"]

    def __str__(self):
        return self.phrase


class ModerationEvent(models.Model):
    listing = models.ForeignKey(
        "listings.WalkIn",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="moderation_events",
    )
    phrase = models.CharField(max_length=200)
    field = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.phrase} ({self.field})"


class ContentReport(models.Model):
    class Reason(models.TextChoices):
        SPAM = "spam", "Spam"
        SCAM = "scam", "Scam or fee"
        ABUSE = "abuse", "Abuse"
        PERSONAL = "personal", "Personal details"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        REVIEWED = "reviewed", "Reviewed"
        DISMISSED = "dismissed", "Dismissed"

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        on_delete=models.SET_NULL,
        related_name="content_reports",
    )
    job_request = models.ForeignKey(
        "seekers.JobRequest",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="reports",
    )
    comment = models.ForeignKey(
        "seekers.Comment",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="reports",
    )
    layoff_story = models.ForeignKey(
        "seekers.LayoffStory",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="reports",
    )
    story_comment = models.ForeignKey(
        "seekers.StoryComment",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="reports",
    )
    direct_thread = models.ForeignKey(
        "seekers.DirectThread",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="reports",
    )
    reason = models.CharField(max_length=16, choices=Reason.choices)
    detail = models.CharField(max_length=400, blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["status", "-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(job_request__isnull=False)
                    | Q(comment__isnull=False)
                    | Q(layoff_story__isnull=False)
                    | Q(story_comment__isnull=False)
                    | Q(direct_thread__isnull=False)
                ),
                name="report_has_target",
            ),
            models.UniqueConstraint(
                fields=("reporter", "job_request"),
                condition=Q(comment__isnull=True, job_request__isnull=False, reporter__isnull=False),
                name="unique_open_post_report",
            ),
            models.UniqueConstraint(
                fields=("reporter", "comment"),
                condition=Q(comment__isnull=False, reporter__isnull=False),
                name="unique_open_comment_report",
            ),
            models.UniqueConstraint(
                fields=("reporter", "layoff_story"),
                condition=Q(story_comment__isnull=True, layoff_story__isnull=False, reporter__isnull=False),
                name="unique_open_story_report",
            ),
            models.UniqueConstraint(
                fields=("reporter", "story_comment"),
                condition=Q(story_comment__isnull=False, reporter__isnull=False),
                name="unique_open_story_comment_report",
            ),
            models.UniqueConstraint(
                fields=("reporter", "direct_thread"),
                condition=Q(direct_thread__isnull=False, reporter__isnull=False),
                name="unique_open_dm_report",
            ),
        ]

    def __str__(self):
        if self.comment_id:
            return f"Comment {self.comment_id} ({self.reason})"
        if self.job_request_id:
            return f"Request {self.job_request_id} ({self.reason})"
        if self.story_comment_id:
            return f"StoryComment {self.story_comment_id} ({self.reason})"
        if self.layoff_story_id:
            return f"Story {self.layoff_story_id} ({self.reason})"
        if self.direct_thread_id:
            return f"DM {self.direct_thread_id} ({self.reason})"
        return f"Report ({self.reason})"

    def save(self, *args, **kwargs):
        if self.comment_id and not self.job_request_id:
            self.job_request_id = self.comment.job_request_id
        if self.story_comment_id and not self.layoff_story_id:
            self.layoff_story_id = self.story_comment.story_id
        super().save(*args, **kwargs)


class SiteFeedback(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        READ = "read", "Read"

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="site_feedback",
    )
    name = models.CharField(max_length=80)
    email = models.EmailField()
    body = models.TextField(max_length=2000)
    status = models.CharField(max_length=8, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["status", "-created_at"]
        verbose_name = "Write to us"
        verbose_name_plural = "Write to us"

    def __str__(self):
        return f"{self.name}: {self.body[:40]}"
