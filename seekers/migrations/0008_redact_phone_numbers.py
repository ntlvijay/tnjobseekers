from django.db import migrations

from seekers.privacy import redact_phones


def redact_existing(apps, schema_editor):
    JobRequest = apps.get_model("seekers", "JobRequest")
    Comment = apps.get_model("seekers", "Comment")
    for post in JobRequest.objects.all().only("id", "description"):
        cleaned = redact_phones(post.description)
        if cleaned != post.description:
            post.description = cleaned
            post.save(update_fields=["description"])
    for comment in Comment.objects.all().only("id", "body"):
        cleaned = redact_phones(comment.body)
        if cleaned != comment.body:
            comment.body = cleaned
            comment.save(update_fields=["body"])


class Migration(migrations.Migration):
    dependencies = [
        ("seekers", "0007_alter_jobrequest_situation"),
    ]

    operations = [
        migrations.RunPython(redact_existing, migrations.RunPython.noop),
    ]
