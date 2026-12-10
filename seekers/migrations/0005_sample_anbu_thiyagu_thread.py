from django.contrib.auth.hashers import make_password
from django.db import migrations
from django.utils.text import slugify


ANBU_EMAIL = "anbu.sample@velaipechu.invalid"
THIYAGU_EMAIL = "thiyagu.sample@velaipechu.invalid"
TITLE = "Looking for part-time job in Coimbatore"
DESCRIPTION = (
    "I completed B.Tech and I live in Coimbatore. I am looking for a part-time job, "
    "preferably evening or weekend hours. I can help with computer work, data entry, "
    "or other part-time work. Please reply on this post."
)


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


def seed(apps, schema_editor):
    User = apps.get_model("auth", "User")
    JobRequest = apps.get_model("seekers", "JobRequest")
    Comment = apps.get_model("seekers", "Comment")

    if JobRequest.objects.filter(title=TITLE).exists():
        return

    anbu = _user(User, ANBU_EMAIL, "Anbu")
    thiyagu = _user(User, THIYAGU_EMAIL, "Thiyagu")
    post = JobRequest.objects.create(
        author=anbu,
        title=TITLE,
        district="coimbatore",
        category="other",
        description=DESCRIPTION,
        slug="pending-sample-anbu",
    )
    post.slug = f"{slugify(TITLE)[:140]}-{post.pk}"
    post.save(update_fields=["slug"])

    greeting = Comment.objects.create(
        job_request=post,
        author=thiyagu,
        body="Hi",
        parent=None,
    )
    Comment.objects.create(
        job_request=post,
        author=anbu,
        body="Hi",
        parent=greeting,
    )


def unseed(apps, schema_editor):
    User = apps.get_model("auth", "User")
    JobRequest = apps.get_model("seekers", "JobRequest")
    JobRequest.objects.filter(title=TITLE).delete()
    User.objects.filter(username__in=[ANBU_EMAIL, THIYAGU_EMAIL]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("seekers", "0004_comment_parent_set_null_and_updated"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.RunPython(seed, unseed),
    ]
