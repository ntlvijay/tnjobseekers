from django.db import migrations

from seekers.privacy import redact_phones


def redact_existing(apps, schema_editor):
    JobRequest = apps.get_model("seekers", "JobRequest")
    Comment = apps.get_model("seekers", "Comment")
    for post in JobRequest.objects.all().only("id", "title", "description"):
        updates = {}
        cleaned_title = redact_phones(post.title)
        cleaned_description = redact_phones(post.description)
        if cleaned_title != post.title:
            updates["title"] = cleaned_title
        if cleaned_description != post.description:
            updates["description"] = cleaned_description
        if updates:
            for field, value in updates.items():
                setattr(post, field, value)
            post.save(update_fields=list(updates))
    for comment in Comment.objects.all().only("id", "body"):
        cleaned = redact_phones(comment.body)
        if cleaned != comment.body:
            comment.body = cleaned
            comment.save(update_fields=["body"])


class Migration(migrations.Migration):
    dependencies = [
        ("seekers", "0008_redact_phone_numbers"),
    ]

    operations = [
        migrations.RunPython(redact_existing, migrations.RunPython.noop),
    ]
