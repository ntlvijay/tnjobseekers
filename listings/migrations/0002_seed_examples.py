from django.db import migrations
from django.utils import timezone


EXAMPLES = [
    {
        "title": "EXAMPLE Software walk-in",
        "slug": "example-software-walk-in",
        "company_name": "EXAMPLE Soft",
        "district": "chennai",
        "city_text": "T. Nagar",
        "category": "it",
        "listing_type": "walk_in",
        "apply_url": "https://careers.example.com/example-software",
    },
    {
        "title": "EXAMPLE Hospital careers",
        "slug": "example-hospital-careers",
        "company_name": "EXAMPLE Care",
        "district": "madurai",
        "city_text": "KK Nagar",
        "category": "hospital",
        "listing_type": "career_page",
        "apply_url": "https://careers.example.com/example-hospital",
    },
    {
        "title": "EXAMPLE Textile unit",
        "slug": "example-textile-unit",
        "company_name": "EXAMPLE Mills",
        "district": "coimbatore",
        "city_text": "Peelamedu",
        "category": "factory",
        "listing_type": "walk_in",
        "apply_url": "https://careers.example.com/example-textile",
    },
    {
        "title": "EXAMPLE Store hiring",
        "slug": "example-store-hiring",
        "company_name": "EXAMPLE Stores",
        "district": "salem",
        "city_text": "Gugai",
        "category": "shop",
        "listing_type": "career_page",
        "apply_url": "https://careers.example.com/example-store",
    },
    {
        "title": "EXAMPLE BPO shift",
        "slug": "example-bpo-shift",
        "company_name": "EXAMPLE Voice",
        "district": "tiruchirappalli",
        "city_text": "Thillai Nagar",
        "category": "bpo",
        "listing_type": "walk_in",
        "apply_url": "https://careers.example.com/example-bpo",
    },
]


def seed(apps, schema_editor):
    WalkIn = apps.get_model("listings", "WalkIn")
    today = timezone.localdate()
    for row in EXAMPLES:
        WalkIn.objects.get_or_create(
            title=row["title"],
            defaults={
                **row,
                "walk_in_date": today if row["listing_type"] == "walk_in" else None,
                "last_verified": today,
                "is_published": False,
                "needs_review": False,
                "reviewed_ok": False,
                "notes_ta": "",
                "notes_en": "Unpublished example. Replace this with a real company page before publishing.",
                "source_name": "company careers",
            },
        )


def unseed(apps, schema_editor):
    WalkIn = apps.get_model("listings", "WalkIn")
    WalkIn.objects.filter(title__startswith="EXAMPLE").delete()


class Migration(migrations.Migration):

    dependencies = [
        ("listings", "0001_initial"),
        ("moderation", "0002_seed_phrases"),
    ]

    operations = [
        migrations.RunPython(seed, unseed),
    ]
