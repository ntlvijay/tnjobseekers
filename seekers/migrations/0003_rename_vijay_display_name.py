from django.db import migrations


OLD_NAME = "Vijay Devarakonda"
NEW_NAME = "Vijay T"


def rename_forward(apps, schema_editor):
    User = apps.get_model("auth", "User")
    User.objects.filter(first_name=OLD_NAME).update(first_name=NEW_NAME)


def rename_backward(apps, schema_editor):
    User = apps.get_model("auth", "User")
    User.objects.filter(first_name=NEW_NAME).update(first_name=OLD_NAME)


class Migration(migrations.Migration):
    dependencies = [
        ("seekers", "0002_thread_replies_reactions_typing"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.RunPython(rename_forward, rename_backward),
    ]
