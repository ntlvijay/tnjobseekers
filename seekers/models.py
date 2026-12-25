import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from listings.choices import Category, District
from listings.models import phrase_in_text
from moderation.denylist import denied_hosts_in_text
from pages.language import phrase
from seekers.privacy import phone_hits, redact_phones


def _blocked_hits(text):
    from moderation.models import BlockedPhrase

    hits = []
    for row in BlockedPhrase.objects.filter(is_active=True, severity=BlockedPhrase.Severity.BLOCK):
        if phrase_in_text(row.phrase, text):
            hits.append(row.phrase)
    lowered = " ".join((text or "").casefold().split())
    hits.extend(denied_hosts_in_text(lowered))
    if phone_hits(text):
        hits.append(phrase("phone number", "தொலைபேசி எண்"))
    return hits


def public_display_name(user):
    """Public byline. Never fall back to the login email stored as username."""
    name = (getattr(user, "first_name", None) or "").strip()
    if name:
        return name
    return phrase("Member", "உறுப்பினர்")


class JobRequest(models.Model):
    """A job seeker saying what work they want. This is not a company vacancy."""

    class Situation(models.TextChoices):
        OPEN = "open", "Looking for work / வேலை தேடுகிறேன்"
        IMMEDIATE = "immediate", "Can join immediately / உடனே சேரத் தயார்"
        LAYOFF = "layoff", "Lost job (Layoff) / பணிநீக்கம் ஆனவர்"
        NOTICE = "notice", "In notice period / நோட்டீஸ் காலத்தில்"
        FRESHER = "fresher", "Fresher / புதிய பட்டதாரி"

    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="job_requests")
    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    district = models.CharField(max_length=32, choices=District.choices)
    category = models.CharField(max_length=20, choices=Category.choices)
    situation = models.CharField(
        max_length=16,
        choices=Situation.choices,
        default=Situation.OPEN,
        db_index=True,
    )
    description = models.TextField(max_length=5000)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("seekers:detail", kwargs={"slug": self.slug})

    @property
    def public_title(self):
        return redact_phones(self.title)

    @property
    def public_description(self):
        return redact_phones(self.description)

    @property
    def author_name(self):
        return public_display_name(self.author)

    @property
    def initials(self):
        return author_initials(self.author_name)

    @property
    def avatar_hex(self):
        return avatar_color(self.author_id)

    def clean(self):
        super().clean()
        errors = {}
        for field in ("title", "description"):
            hits = _blocked_hits(getattr(self, field) or "")
            if hits:
                errors[field] = phrase(
                    "Remove blocked wording before posting: ",
                    "பதிவிடுவதற்கு முன் தடைசெய்யப்பட்ட சொற்களை நீக்குங்கள்: ",
                ) + ", ".join(sorted(set(hits)))
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        if not self.slug or str(self.slug).startswith("pending-"):
            self.slug = f"pending-{uuid.uuid4().hex[:12]}"
            self.full_clean()
            super().save(*args, **kwargs)
            desired = f"{(slugify(self.title) or 'request')[:140]}-{self.pk}"
            if self.slug != desired:
                self.slug = desired
                super().save(update_fields=["slug"])
            return
        self.full_clean()
        super().save(*args, **kwargs)


REACTION_EMOJIS = ("👍", "❤️", "🙏")
AVATAR_COLORS = ("#0f766e", "#1d4ed8", "#b45309", "#be123c", "#047857", "#475569", "#9a3412", "#0369a1")


def author_initials(name):
    parts = [p for p in (name or "").split() if p]
    if not parts:
        return "?"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def avatar_color(user_id):
    return AVATAR_COLORS[int(user_id or 0) % len(AVATAR_COLORS)]


class Comment(models.Model):
    job_request = models.ForeignKey(JobRequest, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="request_comments")
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="replies",
    )
    body = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Comment on {self.job_request_id}"

    @property
    def author_name(self):
        return public_display_name(self.author)

    @property
    def initials(self):
        return author_initials(self.author_name)

    @property
    def avatar_hex(self):
        return avatar_color(self.author_id)

    @property
    def public_body(self):
        return redact_phones(self.body)

    def clean(self):
        super().clean()
        errors = {}
        hits = _blocked_hits(self.body)
        if hits:
            errors["body"] = phrase(
                "This comment cannot be posted: ",
                "தடைசெய்யப்பட்ட சொற்கள் உள்ளதால் இந்தப் பதிலை வெளியிட முடியாது: ",
            ) + ", ".join(sorted(set(hits)))
        if self.parent_id:
            if self.pk and self.parent_id == self.pk:
                errors["parent"] = phrase("A reply cannot point to itself.", "பதில் தன்னையே சுட்ட முடியாது.")
            else:
                parent = Comment.objects.filter(pk=self.parent_id).only("id", "job_request_id", "parent_id").first()
                if not parent:
                    errors["parent"] = phrase("That reply is gone.", "அந்தப் பதில் இல்லை.")
                elif parent.job_request_id != self.job_request_id:
                    errors["parent"] = phrase("Reply the same request thread.", "அதே கோரிக்கை உரையாடலில் மட்டும் பதிலளிக்கவும்.")
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        if self.parent_id:
            parent = Comment.objects.filter(pk=self.parent_id).only("id", "parent_id").first()
            if parent and parent.parent_id:
                self.parent_id = parent.parent_id
        self.full_clean()
        super().save(*args, **kwargs)


class CommentReaction(models.Model):
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name="reactions")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comment_reactions")
    emoji = models.CharField(max_length=8)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("comment", "user", "emoji"), name="unique_comment_user_emoji"),
        ]

    def clean(self):
        super().clean()
        if self.emoji not in REACTION_EMOJIS:
            raise ValidationError({"emoji": "Choose a reaction on this thread."})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


class ThreadTyping(models.Model):
    job_request = models.ForeignKey(JobRequest, on_delete=models.CASCADE, related_name="typing")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="thread_typing")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("job_request", "user"), name="unique_thread_typing_user"),
        ]
