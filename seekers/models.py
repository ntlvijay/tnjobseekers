import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from listings.choices import Category, District
from listings.models import phrase_in_text
from moderation.cache import get_active_blocked_phrases
from moderation.denylist import denied_hosts_in_text, validate_company_url
from pages.language import phrase
from seekers.privacy import phone_hits, redact_phones


def _blocked_hits(text, *, allow_phones=False):
    from moderation.models import BlockedPhrase

    hits = []
    for phrase_text, severity in get_active_blocked_phrases():
        if severity == BlockedPhrase.Severity.BLOCK and phrase_in_text(phrase_text, text):
            hits.append(phrase_text)
    lowered = " ".join((text or "").casefold().split())
    hits.extend(denied_hosts_in_text(lowered))
    if not allow_phones and phone_hits(text):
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
    district = models.CharField(max_length=32, choices=District.choices, db_index=True)
    category = models.CharField(max_length=20, choices=Category.choices, db_index=True)
    situation = models.CharField(
        max_length=16,
        choices=Situation.choices,
        default=Situation.OPEN,
        db_index=True,
    )
    is_hired = models.BooleanField(default=False, db_index=True)
    description = models.TextField(max_length=5000)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["-created_at", "-id"], name="jobreq_recent_idx"),
            models.Index(fields=["district", "-created_at"], name="jobreq_dist_recent_idx"),
        ]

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
        indexes = [
            models.Index(fields=["job_request", "created_at"], name="comment_thread_idx"),
        ]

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
            cached_parent = self._state.fields_cache.get("parent")
            if cached_parent is not None:
                if cached_parent.parent_id:
                    self.parent_id = cached_parent.parent_id
                    self._state.fields_cache.pop("parent", None)
            else:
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
        indexes = [
            models.Index(fields=["job_request", "updated_at"], name="typing_active_idx"),
        ]


STORY_REACTION_EMOJIS = ("🤝", "❤️", "🙏")


class LayoffStory(models.Model):
    """A public layoff story shared by a member so others can learn, comment, and support."""

    class Sector(models.TextChoices):
        IT = "it", "IT & Software / மென்பொருள் & IT"
        STARTUP = "startup", "Startup & Product / ஸ்டார்ட்அப்"
        BPO = "bpo", "BPO & Support / BPO & சப்போர்ட்"
        MANUFACTURING = "manufacturing", "Auto & Factory / தொழிற்சாலை & ஆட்டோ"
        FINANCE = "finance", "Banking & Accounts / வங்கி & கணக்கு"
        RETAIL = "retail", "Sales & Retail / விற்பனை & கடை"
        OTHER = "other", "Other / பிற துறை"

    class Stage(models.TextChoices):
        RECENT = "recent", "Recently laid off / சமீபத்தில் பணிநீக்கம்"
        NOTICE = "notice", "On PIP or notice / PIP அல்லது நோட்டீஸ்"
        BOUNCED_BACK = "bounced_back", "Bounced back & hired / புதிய வேலை கிடைத்தது"
        ADVICE = "advice", "Lessons & advice / அனுபவம் & ஆலோசனை"

    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="layoff_stories")
    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    company_or_sector = models.CharField(max_length=80, blank=True)
    sector = models.CharField(max_length=24, choices=Sector.choices, default=Sector.IT, db_index=True)
    district = models.CharField(max_length=32, choices=District.choices, default=District.CHENNAI, db_index=True)
    stage = models.CharField(max_length=20, choices=Stage.choices, default=Stage.RECENT, db_index=True)
    body = models.TextField(max_length=6000)
    is_anonymous = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["-created_at", "-id"], name="story_recent_idx"),
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("stories:detail", kwargs={"slug": self.slug})

    @property
    def public_title(self):
        return redact_phones(self.title)

    @property
    def public_body(self):
        return redact_phones(self.body)

    @property
    def public_company(self):
        return redact_phones(self.company_or_sector)

    @property
    def author_name(self):
        if self.is_anonymous:
            return phrase("Anonymous Member", "பெயர் வெளியிடாத உறுப்பினர்")
        return public_display_name(self.author)

    @property
    def initials(self):
        if self.is_anonymous:
            return "TN"
        return author_initials(public_display_name(self.author))

    @property
    def avatar_hex(self):
        if self.is_anonymous:
            return "#475569"
        return avatar_color(self.author_id)

    def clean(self):
        super().clean()
        errors = {}
        for field in ("title", "company_or_sector", "body"):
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
            desired = f"{(slugify(self.title) or 'story')[:140]}-{self.pk}"
            if self.slug != desired:
                self.slug = desired
                super().save(update_fields=["slug"])
            return
        self.full_clean()
        super().save(*args, **kwargs)


class StoryComment(models.Model):
    story = models.ForeignKey(LayoffStory, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="story_comments")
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
        indexes = [
            models.Index(fields=["story", "created_at"], name="story_comment_idx"),
        ]

    def __str__(self):
        return f"Comment on story {self.story_id}"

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
                parent = StoryComment.objects.filter(pk=self.parent_id).only("id", "story_id", "parent_id").first()
                if not parent:
                    errors["parent"] = phrase("That reply is gone.", "அந்தப் பதில் இல்லை.")
                elif parent.story_id != self.story_id:
                    errors["parent"] = phrase("Reply on the same story.", "அதே கதையில் மட்டும் பதிலளிக்கவும்.")
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        if self.parent_id:
            cached_parent = self._state.fields_cache.get("parent")
            if cached_parent is not None:
                if cached_parent.parent_id:
                    self.parent_id = cached_parent.parent_id
                    self._state.fields_cache.pop("parent", None)
            else:
                parent = StoryComment.objects.filter(pk=self.parent_id).only("id", "parent_id").first()
                if parent and parent.parent_id:
                    self.parent_id = parent.parent_id
        self.full_clean()
        super().save(*args, **kwargs)


class StoryReaction(models.Model):
    story = models.ForeignKey(LayoffStory, on_delete=models.CASCADE, related_name="reactions")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="story_reactions")
    emoji = models.CharField(max_length=8)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("story", "user", "emoji"), name="unique_story_user_emoji"),
        ]

    def clean(self):
        super().clean()
        if self.emoji not in STORY_REACTION_EMOJIS:
            raise ValidationError({"emoji": "Choose a reaction on this story."})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


def generate_profile_handle(user):
    """Build a readable, non-email, non-sequential public handle (e.g. ravikumar-a4f2)."""
    base = slugify((getattr(user, "first_name", "") or "").strip())[:32] or "member"
    for _ in range(10):
        candidate = f"{base}-{uuid.uuid4().hex[:4]}"
        if not MemberProfile.objects.filter(handle=candidate).exists():
            return candidate
    return f"member-{uuid.uuid4().hex[:8]}"


class MemberProfile(models.Model):
    """Public/private member identity linked 1-to-1 with User without exposing login email."""

    class Role(models.TextChoices):
        SEEKER = "seeker", "Job Seeker / வேலை தேடுபவர்"
        EMPLOYER = "employer", "Employer & Hiring / வேலையளிப்பவர்"
        MENTOR = "mentor", "Peer & Mentor / வழிகாட்டி"

    class ExperienceBand(models.TextChoices):
        FRESHER = "fresher", "Fresher (0–1 yr) / புதியவர் (0–1 ஆண்டு)"
        EARLY = "1_3", "1–3 years / 1–3 ஆண்டுகள்"
        MID = "3_7", "3–7 years / 3–7 ஆண்டுகள்"
        SENIOR = "7_plus", "7+ years / 7+ ஆண்டுகள்"

    class DmPolicy(models.TextChoices):
        REQUESTS = "requests", "Allow message requests (with my approval) / அனுமதியுடன் தனிப்பட்ட செய்தி"
        OFF = "off", "Turn off message requests / தனிப்பட்ட செய்திகளை நிறுத்து"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name="profile",
    )
    handle = models.SlugField(max_length=48, unique=True, blank=True)
    role = models.CharField(max_length=16, choices=Role.choices, default=Role.SEEKER, db_index=True)
    headline = models.CharField(max_length=120, blank=True)
    district = models.CharField(max_length=32, choices=District.choices, blank=True, db_index=True)
    category = models.CharField(max_length=20, choices=Category.choices, blank=True)
    experience_band = models.CharField(max_length=16, choices=ExperienceBand.choices, blank=True)
    bio = models.TextField(max_length=600, blank=True)
    portfolio_url = models.URLField(max_length=240, blank=True)
    dm_policy = models.CharField(max_length=16, choices=DmPolicy.choices, default=DmPolicy.REQUESTS)
    is_public = models.BooleanField(default=True)
    email_dm_alerts = models.BooleanField(default=True)
    verified_badge = models.CharField(max_length=16, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{public_display_name(self.user)} (@{self.handle})"

    def get_absolute_url(self):
        return reverse("profiles:detail", kwargs={"handle": self.handle})

    @property
    def display_name(self):
        return public_display_name(self.user)

    @property
    def initials(self):
        return author_initials(self.display_name)

    @property
    def avatar_hex(self):
        return avatar_color(self.user_id)

    @property
    def public_headline(self):
        return redact_phones(self.headline)

    @property
    def public_bio(self):
        return redact_phones(self.bio)

    @property
    def accepts_dm_requests(self):
        return self.dm_policy == self.DmPolicy.REQUESTS

    def clean(self):
        super().clean()
        errors = {}
        for field in ("headline", "bio"):
            val = (getattr(self, field) or "").strip()
            if val:
                hits = _blocked_hits(val)
                if hits:
                    errors[field] = phrase(
                        "Remove blocked wording or phone numbers before saving: ",
                        "சேமிப்பதற்கு முன் தடைசெய்யப்பட்ட சொற்கள் அல்லது தொலைபேசி எண்ணை நீக்கவும்: ",
                    ) + ", ".join(sorted(set(hits)))
        url = (self.portfolio_url or "").strip()
        if url:
            try:
                validate_company_url(url)
            except ValueError:
                errors["portfolio_url"] = phrase(
                    "Use a full https:// link (LinkedIn, GitHub, or portfolio). Chat links and shorteners are not allowed.",
                    "முழு https:// இணைப்பைப் பயன்படுத்தவும் (LinkedIn, GitHub, போர்ட்ஃபோலியோ). WhatsApp/Telegram அல்லது குறுக்கு இணைப்புகள் அனுமதிக்கப்படாது.",
                )
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        if not self.handle:
            self.handle = generate_profile_handle(self.user)
        self.full_clean()
        super().save(*args, **kwargs)


def get_or_create_profile(user):
    """Return a MemberProfile for an authenticated user, creating one lazily if missing."""
    profile, _ = MemberProfile.objects.get_or_create(
        user=user,
        defaults={"handle": generate_profile_handle(user)},
    )
    return profile


class UserBlock(models.Model):
    """Bilateral safety block: prevents new message requests and replies between two users."""

    blocker = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="blocks_initiated",
    )
    blocked = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="blocks_received",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=("blocker", "blocked"), name="unique_user_block"),
            models.CheckConstraint(condition=~Q(blocker=F("blocked")), name="no_self_block"),
        ]

    def __str__(self):
        return f"Block {self.blocker_id} -> {self.blocked_id}"


def users_blocked_between(user_a_id, user_b_id) -> bool:
    if not user_a_id or not user_b_id:
        return False
    return UserBlock.objects.filter(
        Q(blocker_id=user_a_id, blocked_id=user_b_id) | Q(blocker_id=user_b_id, blocked_id=user_a_id)
    ).exists()


class DirectThread(models.Model):
    """Consent-first 1-on-1 message request thread between two signed-in members."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending approval / அனுமதி காத்திருக்கிறது"
        ACCEPTED = "accepted", "Active chat / உரையாடல் செயல்பாட்டில்"
        DECLINED = "declined", "Declined / நிராகரிக்கப்பட்டது"
        CLOSED = "closed", "Closed / மூடப்பட்டது"

    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="dm_threads_sent",
    )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="dm_threads_received",
    )
    job_request = models.ForeignKey(
        JobRequest,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="dm_threads",
    )
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING, db_index=True)
    requester_last_read_at = models.DateTimeField(null=True, blank=True)
    recipient_last_read_at = models.DateTimeField(null=True, blank=True)
    last_message_at = models.DateTimeField(default=timezone.now, db_index=True)
    last_message_sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    last_message_preview = models.CharField(max_length=140, blank=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-last_message_at", "-id"]
        constraints = [
            models.CheckConstraint(condition=~Q(requester=F("recipient")), name="dm_no_self_thread"),
            models.UniqueConstraint(
                fields=("requester", "recipient", "job_request"),
                condition=Q(job_request__isnull=False),
                name="uniq_dm_req_per_post",
            ),
            models.UniqueConstraint(
                fields=("requester", "recipient"),
                condition=Q(job_request__isnull=True),
                name="uniq_dm_req_direct",
            ),
        ]
        indexes = [
            models.Index(fields=["recipient", "status", "-last_message_at"], name="dm_inbox_recip_idx"),
            models.Index(fields=["requester", "status", "-last_message_at"], name="dm_inbox_req_idx"),
        ]

    def __str__(self):
        return f"DM {self.public_id} ({self.status})"

    def get_absolute_url(self):
        return reverse("dm:thread", kwargs={"public_id": self.public_id})

    def is_participant(self, user) -> bool:
        uid = getattr(user, "pk", None)
        return bool(uid and uid in (self.requester_id, self.recipient_id))

    def other_user(self, user):
        return self.recipient if user.pk == self.requester_id else self.requester

    def is_unread_for(self, user) -> bool:
        if not self.is_participant(user):
            return False
        if self.last_message_sender_id == user.pk:
            return False
        if self.status == self.Status.DECLINED and user.pk == self.recipient_id:
            return False
        cursor = self.requester_last_read_at if user.pk == self.requester_id else self.recipient_last_read_at
        if cursor is None:
            return True
        return self.last_message_at > cursor

    def mark_read_for(self, user, now=None) -> bool:
        if not self.is_participant(user):
            return False
        now = now or timezone.now()
        field = "requester_last_read_at" if user.pk == self.requester_id else "recipient_last_read_at"
        current = getattr(self, field)
        if current is None or current < self.last_message_at:
            setattr(self, field, now)
            DirectThread.objects.filter(pk=self.pk).update(**{field: now})
            return True
        return False


class DirectMessage(models.Model):
    """A private message inside a DirectThread. Phones allowed only once thread is accepted."""

    thread = models.ForeignKey(DirectThread, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="direct_messages")
    body = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]
        indexes = [
            models.Index(fields=["thread", "created_at"], name="dm_msg_thread_idx"),
        ]

    def __str__(self):
        return f"DM message #{self.pk} in {self.thread_id}"

    @property
    def sender_name(self):
        return public_display_name(self.sender)

    def clean(self):
        super().clean()
        errors = {}
        body = (self.body or "").strip()
        if not body:
            errors["body"] = phrase("Write a message before sending.", "அனுப்புவதற்கு முன் செய்தியை எழுதுங்கள்.")
        elif self.thread_id:
            if self.sender_id not in (self.thread.requester_id, self.thread.recipient_id):
                errors["sender"] = phrase("You are not part of this conversation.", "நீங்கள் இந்த உரையாடலில் இல்லை.")
            allow_phones = self.thread.status == DirectThread.Status.ACCEPTED
            hits = _blocked_hits(body, allow_phones=allow_phones)
            if hits:
                if not allow_phones and phone_hits(body):
                    errors["body"] = phrase(
                        "Phone numbers can be shared only after the recipient accepts your message request.",
                        "பெறுநர் உங்கள் செய்திக் கோரிக்கையை ஏற்ற பின்பே தொலைபேசி எண்ணைப் பகிர முடியும்.",
                    )
                else:
                    errors["body"] = phrase(
                        "Remove blocked wording or chat invite links before sending: ",
                        "அனுப்புவதற்கு முன் தடைசெய்யப்பட்ட சொற்கள் அல்லது அழைப்பு இணைப்புகளை நீக்கவும்: ",
                    ) + ", ".join(sorted(set(hits)))
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.body = (self.body or "").strip()
        self.full_clean()
        super().save(*args, **kwargs)
