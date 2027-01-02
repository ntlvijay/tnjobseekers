"""Backfill MemberProfile for existing users and enable Postgres RLS on new public tables."""

from __future__ import annotations

import uuid

from django.db import migrations
from django.utils.text import slugify


NEW_RLS_TABLES = (
    "seekers_memberprofile",
    "seekers_directthread",
    "seekers_directmessage",
    "seekers_userblock",
)


def backfill_profiles(apps, schema_editor):
    User = apps.get_model("auth", "User")
    MemberProfile = apps.get_model("seekers", "MemberProfile")
    existing_user_ids = set(MemberProfile.objects.values_list("user_id", flat=True))
    used_handles = set(MemberProfile.objects.values_list("handle", flat=True))
    to_create = []
    for user in User.objects.only("id", "first_name").iterator():
        if user.pk in existing_user_ids:
            continue
        base = slugify((user.first_name or "").strip())[:32] or "member"
        handle = f"{base}-{uuid.uuid4().hex[:4]}"
        while handle in used_handles:
            handle = f"{base}-{uuid.uuid4().hex[:6]}"
        used_handles.add(handle)
        to_create.append(MemberProfile(user_id=user.pk, handle=handle))
    if to_create:
        MemberProfile.objects.bulk_create(to_create, ignore_conflicts=True)


def enable_postgres_rls(apps, schema_editor):
    if schema_editor.connection.vendor != "postgresql":
        return
    with schema_editor.connection.cursor() as cursor:
        for table in NEW_RLS_TABLES:
            cursor.execute(f'ALTER TABLE public."{table}" ENABLE ROW LEVEL SECURITY;')


class Migration(migrations.Migration):
    atomic = False

    dependencies = [
        ("seekers", "0014_memberprofile_directthread_directmessage_userblock_and_more"),
    ]

    operations = [
        migrations.RunPython(enable_postgres_rls, migrations.RunPython.noop),
        migrations.RunPython(backfill_profiles, migrations.RunPython.noop),
    ]
