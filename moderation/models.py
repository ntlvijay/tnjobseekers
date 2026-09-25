from django.db import models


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
