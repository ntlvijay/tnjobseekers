from datetime import datetime, timezone

from django.contrib.auth.hashers import make_password
from django.db import migrations


def _dt(year, month, day, hour, minute):
    """Return a UTC datetime from IST (UTC+5:30) wall time."""
    # Convert IST to UTC by subtracting 5h 30m using timestamp arithmetic
    ist_ts = datetime(year, month, day, hour, minute, tzinfo=timezone.utc).timestamp() - (5 * 3600 + 30 * 60)
    return datetime.fromtimestamp(ist_ts, tz=timezone.utc)


def _user(User, email, first_name):
    existing = User.objects.filter(username=email).first()
    if existing:
        if existing.first_name != first_name:
            existing.first_name = first_name
            existing.save(update_fields=["first_name"])
        return existing
    return User.objects.create(
        username=email,
        email=email,
        first_name=first_name,
        password=make_password(None),
        is_active=True,
    )


def apply_realistic_dates_and_comments(apps, schema_editor):
    User = apps.get_model("auth", "User")
    JobRequest = apps.get_model("seekers", "JobRequest")
    Comment = apps.get_model("seekers", "Comment")
    LayoffStory = apps.get_model("seekers", "LayoffStory")
    StoryComment = apps.get_model("seekers", "StoryComment")
    StoryReaction = apps.get_model("seekers", "StoryReaction")

    # 1. Upgrade the placeholder "Hi" / "Hi" sample comments on Anbu's Coimbatore sample request
    anbu_post = JobRequest.objects.filter(
        author__username="anbu.sample@velaipechu.invalid",
        title="Looking for part-time job in Coimbatore",
    ).first()
    if anbu_post:
        post_dt = _dt(2026, 12, 10, 10, 15)
        JobRequest.objects.filter(pk=anbu_post.pk).update(created_at=post_dt, updated_at=post_dt)
        sample_comments = list(
            Comment.objects.filter(
                job_request=anbu_post,
                author__username__in=("thiyagu.sample@velaipechu.invalid", "anbu.sample@velaipechu.invalid"),
            ).order_by("pk")
        )
        for c in sample_comments:
            if c.body.strip().lower() == "hi" and c.author.username == "thiyagu.sample@velaipechu.invalid":
                Comment.objects.filter(pk=c.pk).update(
                    body=(
                        "Hi Anbu, an accounts and GST office near Gandhipuram 100 Feet Road was looking for an "
                        "evening computer operator (5 PM to 9 PM). If you know Excel and basic Tally, drop by "
                        "there or share your exact tools here."
                    ),
                    created_at=_dt(2026, 12, 11, 11, 20),
                )
            elif c.body.strip().lower() == "hi" and c.author.username == "anbu.sample@velaipechu.invalid":
                Comment.objects.filter(pk=c.pk).update(
                    body=(
                        "Thanks Thiyagu! I am comfortable with Excel, MS Office, and basic Tally. "
                        "Gandhipuram is easy for me to commute to — will check this week."
                    ),
                    created_at=_dt(2026, 12, 11, 14, 5),
                )

    # 2. Give the 3 seeded Layoff Stories realistic staggered dates & natural Tamil Nadu replies
    vignesh = _user(User, "vignesh.story@velaipechu.invalid", "Vignesh M")
    divya = _user(User, "divya.story@velaipechu.invalid", "Divya S")
    aravind = _user(User, "aravind.story@velaipechu.invalid", "Aravind")
    nandhini = _user(User, "nandhini.story@velaipechu.invalid", "Nandhini")
    saravanan = _user(User, "saravanan.story@velaipechu.invalid", "Saravanan")

    seed_authors = {
        "karthik.story@velaipechu.invalid",
        "priya.story@velaipechu.invalid",
        "senthil.story@velaipechu.invalid",
        "meena.story@velaipechu.invalid",
    }

    # Story 1: Chennai OMR comeback
    s1 = LayoffStory.objects.filter(
        author__username="karthik.story@velaipechu.invalid",
        title__startswith="Laid off from an OMR IT services project",
    ).first()
    if s1:
        s1_dt = _dt(2026, 12, 18, 20, 14)
        LayoffStory.objects.filter(pk=s1.pk).update(created_at=s1_dt, updated_at=s1_dt)
        StoryComment.objects.filter(story=s1, author__username__in=seed_authors).delete()
        if not StoryComment.objects.filter(story=s1, author=vignesh).exists():
            c1 = StoryComment.objects.create(
                story=s1,
                author=vignesh,
                body=(
                    "Congrats bro, 6 weeks is honestly fast in this market. Did the Taramani GCC ask for "
                    "your relieving letter during interviews or were they fine with LWD email first?"
                ),
            )
            StoryComment.objects.filter(pk=c1.pk).update(created_at=_dt(2026, 12, 19, 9, 38))
            r1 = StoryComment.objects.create(
                story=s1,
                author=s1.author,
                parent=c1,
                body=(
                    "Thanks Vignesh! During interviews they only asked for my LWD confirmation mail. "
                    "Relieving letter was needed only on joining day for BGV."
                ),
            )
            StoryComment.objects.filter(pk=r1.pk).update(created_at=_dt(2026, 12, 19, 11, 22))
        if not StoryComment.objects.filter(story=s1, author=divya).exists():
            c2 = StoryComment.objects.create(
                story=s1,
                author=divya,
                body=(
                    "Didn't know about the 4 years 240 days gratuity rule — I am at 4 yrs 9 months right now "
                    "and currently on bench. Checking with HR tomorrow, thanks for sharing."
                ),
            )
            StoryComment.objects.filter(pk=c2.pk).update(created_at=_dt(2026, 12, 21, 16, 45))
        StoryReaction.objects.get_or_create(story=s1, user=vignesh, emoji="🤝")
        StoryReaction.objects.get_or_create(story=s1, user=divya, emoji="🙏")

    # Story 2: Coimbatore anonymous 30-day PIP
    s2 = LayoffStory.objects.filter(
        author__username="priya.story@velaipechu.invalid",
        title__startswith="Put on a sudden 30-day PIP in Coimbatore",
    ).first()
    if s2:
        s2_dt = _dt(2026, 12, 14, 13, 42)
        LayoffStory.objects.filter(pk=s2.pk).update(created_at=s2_dt, updated_at=s2_dt)
        StoryComment.objects.filter(story=s2, author__username__in=seed_authors).delete()
        if not StoryComment.objects.filter(story=s2, author=aravind).exists():
            c1 = StoryComment.objects.create(
                story=s2,
                author=aravind,
                body=(
                    "Same thing happened to two of my batchmates in CHIL SEZ Saravanampatti last month. "
                    "Don't resign on day 1 whatever they say — get full notice pay confirmed in mail and "
                    "apply quietly to Peelamedu and Tidel Park teams."
                ),
            )
            StoryComment.objects.filter(pk=c1.pk).update(created_at=_dt(2026, 12, 14, 21, 15))
        if not StoryComment.objects.filter(story=s2, author=nandhini).exists():
            c2 = StoryComment.objects.create(
                story=s2,
                author=nandhini,
                body=(
                    "Take care — a sudden PIP right after a client ramp-down is a budget cut, not your fault. "
                    "Download your payslips and PF passbook before portal access is disabled."
                ),
            )
            StoryComment.objects.filter(pk=c2.pk).update(created_at=_dt(2026, 12, 16, 10, 8))
        StoryReaction.objects.get_or_create(story=s2, user=aravind, emoji="🤝")
        StoryReaction.objects.get_or_create(story=s2, user=nandhini, emoji="❤️")

    # Story 3: Hosur SIPCOT manufacturing pivot
    s3 = LayoffStory.objects.filter(
        author__username="senthil.story@velaipechu.invalid",
        title__startswith="Shift cuts at a Hosur auto-parts supplier",
    ).first()
    if s3:
        s3_dt = _dt(2026, 12, 9, 19, 5)
        LayoffStory.objects.filter(pk=s3.pk).update(created_at=s3_dt, updated_at=s3_dt)
        StoryComment.objects.filter(story=s3, author__username__in=seed_authors).delete()
        if not StoryComment.objects.filter(story=s3, author=saravanan).exists():
            c1 = StoryComment.objects.create(
                story=s3,
                author=saravanan,
                body=(
                    "Very practical post for Hosur SIPCOT side people. Many contract workers never check "
                    "whether the contractor actually deposited PF every month. Glad you moved into a "
                    "supervisor role so quickly anna."
                ),
            )
            StoryComment.objects.filter(pk=c1.pk).update(created_at=_dt(2026, 12, 10, 18, 30))
            r1 = StoryComment.objects.create(
                story=s3,
                author=s3.author,
                parent=c1,
                body=(
                    "True Saravanan, two friends from my shift found missing PF months only after exiting. "
                    "Checking UMANG or EPFO passbook once a month avoids so much trouble."
                ),
            )
            StoryComment.objects.filter(pk=r1.pk).update(created_at=_dt(2026, 12, 11, 8, 12))
        StoryReaction.objects.get_or_create(story=s3, user=saravanan, emoji="🙏")


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("seekers", "0011_seed_layoff_stories"),
    ]

    operations = [
        migrations.RunPython(apply_realistic_dates_and_comments, noop_reverse),
    ]
