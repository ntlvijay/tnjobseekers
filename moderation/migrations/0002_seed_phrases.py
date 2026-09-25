from django.db import migrations

# English phrases block pay-for-job and identity scams.
# Tamil phrases are full pay-for-job lines. The single word கட்டணம் is intentionally absent.
PHRASES = [
    ("processing fee", "en", "block"),
    ("registration fee", "en", "block"),
    ("pay to apply", "en", "block"),
    ("interview fee", "en", "block"),
    ("visa guarantee", "en", "block"),
    ("guaranteed job", "en", "block"),
    ("send aadhaar", "en", "block"),
    ("send aadhar", "en", "block"),
    ("send otp", "en", "block"),
    ("western union", "en", "block"),
    ("gift card", "en", "block"),
    ("whatsapp admin", "en", "block"),
    ("crypto job", "en", "block"),
    ("forex", "en", "block"),
    # பணம் கட்டி = pay money (toward a job), not the bare word கட்டணம்.
    ("பணம் கட்டி", "ta", "block"),
    # வேலைக்கு பணம் = money in exchange for a job.
    ("வேலைக்கு பணம்", "ta", "block"),
    # பதிவு கட்டணம் = registration fee.
    ("பதிவு கட்டணம்", "ta", "block"),
    # நேர்காணல் கட்டணம் = interview fee.
    ("நேர்காணல் கட்டணம்", "ta", "block"),
    # விசா உத்தரவாதம் = visa guarantee.
    ("விசா உத்தரவாதம்", "ta", "block"),
    # உத்தரவாதமான வேலை = guaranteed job.
    ("உத்தரவாதமான வேலை", "ta", "block"),
    # ஆதார் அனுப்ப = send Aadhaar.
    ("ஆதார் அனுப்ப", "ta", "block"),
    # ஓடிபி அனுப்ப = send OTP.
    ("ஓடிபி அனுப்ப", "ta", "block"),
    # பரிசு அட்டை = gift card.
    ("பரிசு அட்டை", "ta", "block"),
    # Flag only: ask a human to read it before publishing.
    ("telegram only", "en", "flag"),
]


def seed(apps, schema_editor):
    BlockedPhrase = apps.get_model("moderation", "BlockedPhrase")
    for phrase, language, severity in PHRASES:
        BlockedPhrase.objects.get_or_create(
            phrase=phrase,
            defaults={"language": language, "severity": severity, "is_active": True},
        )


def unseed(apps, schema_editor):
    BlockedPhrase = apps.get_model("moderation", "BlockedPhrase")
    BlockedPhrase.objects.filter(phrase__in=[row[0] for row in PHRASES]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("moderation", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed, unseed),
    ]
