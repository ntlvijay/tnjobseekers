import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from listings.choices import Category, District
from listings.models import phrase_in_text
from pages.language import phrase


def _blocked_hits(text):
    from moderation.models import BlockedPhrase

    hits = []
    for phrase in BlockedPhrase.objects.filter(is_active=True, severity=BlockedPhrase.Severity.BLOCK):
        if phrase_in_text(phrase.phrase, text):
            hits.append(phrase.phrase)
    lowered = " ".join((text or "").casefold().split())
    for host in ("wa.me", "t.me", "bit.ly", "tinyurl.com"):
        if host in lowered:
            hits.append(host)
    return hits


class JobRequest(models.Model):
    """A job seeker saying what work they want. This is not a company vacancy."""

    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="job_requests")
    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    district = models.CharField(max_length=32, choices=District.choices)
    category = models.CharField(max_length=20, choices=Category.choices)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("seekers:detail", kwargs={"slug": self.slug})

    @property
    def author_name(self):
        return (self.author.first_name or self.author.username).strip()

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


class Comment(models.Model):
    job_request = models.ForeignKey(JobRequest, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="request_comments")
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Comment on {self.job_request_id}"

    @property
    def author_name(self):
        return (self.author.first_name or self.author.username).strip()

    def clean(self):
        super().clean()
        hits = _blocked_hits(self.body)
        if hits:
            raise ValidationError(
                {
                    "body": phrase(
                        "This comment cannot be posted: ",
                        "தடைசெய்யப்பட்ட சொற்கள் உள்ளதால் இந்தப் பதிலை வெளியிட முடியாது: ",
                    )
                    + ", ".join(sorted(set(hits)))
                }
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
