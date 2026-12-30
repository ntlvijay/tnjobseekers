import uuid
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from listings.choices import Category, District, ListingType
from moderation.cache import get_active_blocked_phrases
from moderation.denylist import validate_company_url

SCAN_FIELDS = ("title", "company_name", "notes_ta", "notes_en")


def _normalize(text: str) -> str:
    return " ".join((text or "").casefold().split())


def phrase_in_text(phrase: str, text: str) -> bool:
    needle = _normalize(phrase)
    hay = _normalize(text)
    if not needle or not hay:
        return False
    # ASCII phrases match whole tokens so "forex" does not hit unrelated words.
    if needle.isascii():
        return f" {needle} " in f" {hay} "
    return needle in hay


class WalkInQuerySet(models.QuerySet):
    def public(self):
        cutoff = timezone.localdate() - timedelta(days=30)
        return self.filter(
            is_published=True,
            last_verified__gte=cutoff,
            apply_url__startswith="https://",
        )


class WalkIn(models.Model):
    """A staff-entered walk-in or company career page. This site does not take applications."""

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    company_name = models.CharField(max_length=200)
    district = models.CharField(max_length=32, choices=District.choices)
    city_text = models.CharField(max_length=120)
    category = models.CharField(max_length=20, choices=Category.choices)
    listing_type = models.CharField(max_length=20, choices=ListingType.choices)
    apply_url = models.URLField(
        max_length=500,
        help_text="Official company page only (https). This site never accepts applications.",
    )
    walk_in_date = models.DateField(null=True, blank=True)
    last_verified = models.DateField()
    is_published = models.BooleanField(default=False)
    needs_review = models.BooleanField(default=False)
    reviewed_ok = models.BooleanField(default=False)
    notes_ta = models.TextField(blank=True)
    notes_en = models.TextField(blank=True)
    source_name = models.CharField(max_length=120, default="company careers")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = WalkInQuerySet.as_manager()

    class Meta:
        ordering = ["-last_verified", "-created_at"]
        verbose_name = "listing"
        verbose_name_plural = "listings"
        indexes = [
            models.Index(fields=["is_published", "last_verified"]),
            models.Index(fields=["district", "category", "listing_type"]),
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("listings:detail", kwargs={"slug": self.slug})

    @property
    def verify_before_you_go(self):
        if not self.last_verified:
            return False
        return (timezone.localdate() - self.last_verified).days > 14

    def clean(self):
        super().clean()
        errors = {}
        try:
            self.apply_url = validate_company_url(self.apply_url)
        except ValueError as exc:
            errors["apply_url"] = str(exc)

        from moderation.models import BlockedPhrase

        hits = []
        block_hits = []
        flag_hits = []
        for phrase_text, severity in get_active_blocked_phrases():
            for field in SCAN_FIELDS:
                value = getattr(self, field, "") or ""
                if phrase_in_text(phrase_text, value):
                    hit = {"phrase": phrase_text, "field": field, "severity": severity}
                    hits.append(hit)
                    if severity == BlockedPhrase.Severity.BLOCK:
                        block_hits.append(hit)
                    elif severity == BlockedPhrase.Severity.FLAG:
                        flag_hits.append(hit)

        self._moderation_hits = hits

        if flag_hits or block_hits:
            self.needs_review = True

        if self.is_published:
            if not self.apply_url:
                errors["apply_url"] = "A company https URL is required to publish."
            if not self.last_verified:
                errors["last_verified"] = "Last verified date is required to publish."
            if block_hits:
                fields = ", ".join(sorted({h["field"] for h in block_hits}))
                found = ", ".join(sorted({h["phrase"] for h in block_hits}))
                errors["is_published"] = (
                    f"Cannot publish. Blocked phrase(s) in {fields}: {found}."
                )
            elif self.needs_review and not self.reviewed_ok:
                errors["is_published"] = (
                    "Flagged text must be marked reviewed OK before this listing can be published."
                )

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = f"pending-{uuid.uuid4().hex[:16]}"
        self.full_clean()
        hits = list(getattr(self, "_moderation_hits", []) or [])
        super().save(*args, **kwargs)
        base = (slugify(self.title) or "listing")[:180]
        desired = f"{base}-{self.pk}"
        if self.slug != desired:
            self.slug = desired
            super().save(update_fields=["slug"])
        if hits:
            from moderation.models import ModerationEvent

            ModerationEvent.objects.bulk_create(
                [
                    ModerationEvent(listing=self, phrase=hit["phrase"], field=hit["field"])
                    for hit in hits
                ]
            )
