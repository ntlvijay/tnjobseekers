import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("moderation", "0004_site_feedback"),
        ("seekers", "0004_comment_parent_set_null_and_updated"),
    ]

    operations = [
        migrations.AlterField(
            model_name="contentreport",
            name="job_request",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="reports",
                to="seekers.jobrequest",
            ),
        ),
        migrations.AlterField(
            model_name="contentreport",
            name="comment",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="reports",
                to="seekers.comment",
            ),
        ),
    ]
