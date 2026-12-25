from django.contrib.auth.hashers import make_password
from django.db import migrations
from django.utils.text import slugify

KARTHIK_EMAIL = "karthik.story@velaipechu.invalid"
PRIYA_EMAIL = "priya.story@velaipechu.invalid"
SENTHIL_EMAIL = "senthil.story@velaipechu.invalid"
MEENA_EMAIL = "meena.story@velaipechu.invalid"

SEED_STORIES = (
    {
        "email": KARTHIK_EMAIL,
        "name": "Karthik R",
        "title": "Laid off from an OMR IT services project after 4 years — how I landed a new role in 6 weeks",
        "company_or_sector": "Chennai OMR IT Services MNC",
        "sector": "it",
        "district": "chennai",
        "stage": "bounced_back",
        "is_anonymous": False,
        "body": (
            "After 4 years on a US banking support project along OMR, our client automated half the queue and put 18 of us on bench. "
            "After 35 days, HR asked me to resign 'for a smooth relieving letter'.\n\n"
            "Instead of panicking on the call, I asked for the notice pay and unused leave breakup over email. "
            "Because I had completed 4 years and 250 days, I politely asked HR to confirm gratuity eligibility too—and they included it.\n\n"
            "For the next 5 weeks I treated job hunting like a 9-to-5 shift: updated my resume to one clean page, practised SQL and Python automation daily, "
            "and applied directly on Chennai GCC career pages (Taramani and Porur). Two interviews later, I joined a mid-sized product GCC with a 15% hike. "
            "To anyone going through this today: breathe, protect your dues in writing, and do not pay any WhatsApp agent."
        ),
        "reply_email": MEENA_EMAIL,
        "reply_name": "Meena",
        "reply_body": "Really needed to read this today. Asking for the notice pay and gratuity breakup calmly by email is such solid advice — congratulations on the new Chennai role!",
    },
    {
        "email": PRIYA_EMAIL,
        "name": "Priya",
        "title": "Put on a sudden 30-day PIP in Coimbatore — what I checked before signing anything",
        "company_or_sector": "Coimbatore Software Services",
        "sector": "it",
        "district": "coimbatore",
        "stage": "notice",
        "is_anonymous": True,
        "body": (
            "I received 'meets expectations' last year, so getting a sudden 30-day PIP email right after a client ramp-down in Saravanampatti shocked me. "
            "My manager hinted that resigning immediately would be easier.\n\n"
            "I took 24 hours to cool down, saved my payslips and Form 16 to my personal drive, and asked HR over email for clear weekly goals and written confirmation of notice period pay. "
            "I also checked how many months our savings would cover rent and EMIs so my family did not panic.\n\n"
            "Sharing this anonymously so others in Coimbatore know you are not alone — a sudden PIP during a slowdown is almost always a budget cut, not a reflection of your worth."
        ),
        "reply_email": KARTHIK_EMAIL,
        "reply_name": "Karthik R",
        "reply_body": "Stay strong! You handled the first 24 hours the right way. Keep applying to Peelamedu and Tidel Park Coimbatore product teams while your notice runs.",
    },
    {
        "email": SENTHIL_EMAIL,
        "name": "Senthil K",
        "title": "Shift cuts at a Hosur auto-parts supplier — how I moved into quality and warehouse supervision",
        "company_or_sector": "Hosur SIPCOT Auto Component Unit",
        "sector": "manufacturing",
        "district": "krishnagiri",
        "stage": "bounced_back",
        "is_anonymous": False,
        "body": (
            "When export orders dropped last quarter at our Hosur SIPCOT unit, the night shift was stopped and 12 of us were asked to leave. "
            "Many of us did not know that our PF money stays safe even after exit or how to check UAN passbook online.\n\n"
            "I checked my UAN, confirmed all PF contributions were deposited, and waited to withdraw instead of taking an unnecessary loan. "
            "I highlighted my 5 years of inspection logs, Excel tracking, and dispatch experience and applied directly at nearby electronics and EV assembly plants in Hosur. "
            "Got selected as a Quality & Dispatch Supervisor within 3 weeks. Keep your attendance records and payslips safe, friends."
        ),
        "reply_email": MEENA_EMAIL,
        "reply_name": "Meena",
        "reply_body": "Great share for Hosur and Krishnagiri factory staff! Checking the UAN passbook early saves so much headache later.",
    },
)


def _user(User, email, first_name):
    existing = User.objects.filter(username=email).first()
    if existing:
        return existing
    return User.objects.create(
        username=email,
        email=email,
        first_name=first_name,
        password=make_password(None),
        is_active=True,
    )


def seed(apps, schema_editor):
    User = apps.get_model("auth", "User")
    LayoffStory = apps.get_model("seekers", "LayoffStory")
    StoryComment = apps.get_model("seekers", "StoryComment")
    StoryReaction = apps.get_model("seekers", "StoryReaction")

    for item in SEED_STORIES:
        if LayoffStory.objects.filter(title=item["title"]).exists():
            continue
        author = _user(User, item["email"], item["name"])
        replier = _user(User, item["reply_email"], item["reply_name"])
        story = LayoffStory.objects.create(
            author=author,
            title=item["title"],
            slug=f"pending-story-{slugify(item['name'])}",
            company_or_sector=item["company_or_sector"],
            sector=item["sector"],
            district=item["district"],
            stage=item["stage"],
            is_anonymous=item["is_anonymous"],
            body=item["body"],
        )
        story.slug = f"{slugify(item['title'])[:140]}-{story.pk}"
        story.save(update_fields=["slug"])
        StoryComment.objects.create(
            story=story,
            author=replier,
            body=item["reply_body"],
            parent=None,
        )
        StoryReaction.objects.create(story=story, user=replier, emoji="🤝")


def unseed(apps, schema_editor):
    User = apps.get_model("auth", "User")
    LayoffStory = apps.get_model("seekers", "LayoffStory")
    titles = [item["title"] for item in SEED_STORIES]
    LayoffStory.objects.filter(title__in=titles).delete()
    User.objects.filter(username__in=[KARTHIK_EMAIL, PRIYA_EMAIL, SENTHIL_EMAIL, MEENA_EMAIL]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("seekers", "0010_layoffstory_storycomment_storyreaction"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.RunPython(seed, unseed),
    ]
