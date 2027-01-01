"""Comprehensive security, privacy, anonymity, and flow tests for Member Profiles & Consent-First DM."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth.models import AnonymousUser, User
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from moderation.models import BlockedPhrase, ContentReport
from seekers.dm_views import dm_unread_count_for
from seekers.models import (
    DirectMessage,
    DirectThread,
    JobRequest,
    LayoffStory,
    MemberProfile,
    UserBlock,
)

ROOT = Path(settings.BASE_DIR)


def _make_user(email: str, name: str) -> User:
    return User.objects.create_user(email, email, "StrongPass-99!", first_name=name)


class MemberProfileTests(TestCase):
    def setUp(self):
        cache.clear()
        self.seeker = _make_user("ravi-prof@example.com", "Ravikumar")
        self.employer = _make_user("studio-prof@example.com", "Karthik")

    def test_profile_auto_created_on_signup_without_leaking_email(self):
        profile = MemberProfile.objects.get(user=self.seeker)
        self.assertTrue(profile.handle.startswith("ravikumar-"))
        self.assertNotIn("@", profile.handle)

        res = self.client.get(profile.get_absolute_url(), HTTP_HOST="velaipechu.com")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res["X-Robots-Tag"], "noindex, follow")
        self.assertContains(res, "Ravikumar")
        self.assertNotContains(res, "ravi-prof@example.com")

    def test_anonymous_layoff_story_never_appears_on_public_profile(self):
        pub_story = LayoffStory.objects.create(
            author=self.seeker,
            title="Public recovery journey in Madurai",
            sector=LayoffStory.Sector.IT,
            district="madurai",
            stage=LayoffStory.Stage.BOUNCED_BACK,
            body="Sharing how I rebuilt my portfolio and found local clients within a month.",
            is_anonymous=False,
        )
        anon_story = LayoffStory.objects.create(
            author=self.seeker,
            title="Secret anonymous PIP story never to link",
            sector=LayoffStory.Sector.IT,
            district="madurai",
            stage=LayoffStory.Stage.NOTICE,
            body="Sharing my confidential experience anonymously so nobody identifies me.",
            is_anonymous=True,
        )

        profile = self.seeker.profile
        pub = self.client.get(profile.get_absolute_url(), HTTP_HOST="velaipechu.com")
        self.assertContains(pub, pub_story.title)
        self.assertNotContains(pub, anon_story.title)

        # Owner still sees their own anonymous story privately in /accounts/profile/.
        self.client.force_login(self.seeker)
        acct = self.client.get(reverse("profile"), HTTP_HOST="velaipechu.com")
        self.assertEqual(acct.status_code, 200)
        self.assertEqual(acct["X-Robots-Tag"], "noindex, nofollow")
        self.assertIn("no-store", acct["Cache-Control"])
        self.assertContains(acct, anon_story.title)

    def test_private_profile_hidden_from_strangers_and_edit_blocks_phones_and_bad_urls(self):
        self.client.force_login(self.seeker)
        bad = self.client.post(
            reverse("profile"),
            {
                "display_name": "Ravikumar",
                "role": MemberProfile.Role.SEEKER,
                "headline": "Call 9876543210 for shoots",
                "district": "madurai",
                "category": "media",
                "experience_band": "3_7",
                "bio": "Good photographer",
                "portfolio_url": "https://chat.whatsapp.com/Abc123",
                "dm_policy": MemberProfile.DmPolicy.REQUESTS,
                "is_public": "on",
            },
            HTTP_HOST="velaipechu.com",
        )
        self.assertEqual(bad.status_code, 200)
        self.seeker.profile.refresh_from_db()
        self.assertEqual(self.seeker.profile.headline, "")

        # Valid save with is_public=False hides profile from strangers.
        ok = self.client.post(
            reverse("profile"),
            {
                "display_name": "Ravi Studio",
                "role": MemberProfile.Role.SEEKER,
                "headline": "Event Photographer in Madurai",
                "district": "madurai",
                "category": "other",
                "experience_band": "3_7",
                "bio": "Available on weekends across Madurai.",
                "portfolio_url": "https://example.com/ravi-work",
                "dm_policy": MemberProfile.DmPolicy.REQUESTS,
            },
            HTTP_HOST="velaipechu.com",
        )
        self.assertEqual(ok.status_code, 302)
        self.seeker.refresh_from_db()
        self.seeker.profile.refresh_from_db()
        self.assertEqual(self.seeker.first_name, "Ravi Studio")
        self.assertFalse(self.seeker.profile.is_public)

        # Stranger gets 404 on hidden profile
        self.client.force_login(self.employer)
        self.assertEqual(self.client.get(self.seeker.profile.get_absolute_url()).status_code, 404)


class ConsentBasedDirectMessagingTests(TestCase):
    def setUp(self):
        cache.clear()
        self.seeker = _make_user("seeker-dm@example.com", "Ravikumar")
        self.employer = _make_user("employer-dm@example.com", "Karthik")
        self.stranger = _make_user("stranger-dm@example.com", "Strangerman")
        self.post = JobRequest.objects.create(
            author=self.seeker,
            title="Part-time photographer in Madurai",
            district="madurai",
            category="other",
            description="Looking for weekend wedding and event photography work in Madurai.",
        )

    def test_full_consent_flow_blocks_phone_until_accepted_then_allows_private_phone(self):
        # Anonymous users incur 0 DB queries for unread count.
        with self.assertNumQueries(0):
            self.assertEqual(dm_unread_count_for(AnonymousUser()), 0)

        # Job request detail exposes Message Request CTA + clickable profile link
        pub_detail = self.client.get(self.post.get_absolute_url(), HTTP_HOST="velaipechu.com")
        self.assertContains(pub_detail, self.seeker.profile.get_absolute_url())
        self.assertContains(pub_detail, "Sign in to Message")

        # 1. Employer tries sending a phone number in cold unaccepted request -> blocked, no orphan thread
        self.client.force_login(self.employer)
        start_url = reverse("dm:start-post", args=[self.post.slug])
        cold_phone = self.client.post(start_url, {"body": "Hi Ravi call me on 9876543210 right now."})
        self.assertEqual(cold_phone.status_code, 200)
        self.assertEqual(DirectThread.objects.count(), 0)
        self.assertContains(cold_phone, "Phone numbers can be shared only after the recipient accepts")

        # 2. Employer sends clean intro request -> creates PENDING thread + 1 message
        ok = self.client.post(start_url, {"body": "Hi Ravikumar, we run a Madurai studio looking for weekend shooters."})
        self.assertEqual(ok.status_code, 302)
        thread = DirectThread.objects.get()
        self.assertEqual(thread.status, DirectThread.Status.PENDING)
        self.assertEqual(thread.job_request_id, self.post.pk)
        self.assertEqual(DirectMessage.objects.filter(thread=thread).count(), 1)

        # Unread count is 1 for recipient, 0 for requester
        self.assertEqual(dm_unread_count_for(self.seeker), 1)
        self.assertEqual(dm_unread_count_for(self.employer), 0)

        # Requester cannot keep messaging while still pending, and cannot self-accept
        spam_attempt = self.client.post(thread.get_absolute_url(), {"body": "Ping again before accept"})
        self.assertEqual(spam_attempt.status_code, 302)
        self.assertEqual(DirectMessage.objects.filter(thread=thread).count(), 1)
        self.assertEqual(self.client.post(reverse("dm:accept", args=[thread.public_id])).status_code, 404)

        # Stranger gets 404 on every thread endpoint
        self.client.force_login(self.stranger)
        for url in (
            thread.get_absolute_url(),
            reverse("dm:accept", args=[thread.public_id]),
            reverse("dm:decline", args=[thread.public_id]),
            reverse("dm:block", args=[thread.public_id]),
            reverse("dm:report", args=[thread.public_id]),
            reverse("dm:poll", args=[thread.public_id]),
        ):
            self.assertEqual(self.client.post(url, {}).status_code, 404, url)

        # 3. Seeker sees request in inbox and accepts it
        self.client.force_login(self.seeker)
        inbox_res = self.client.get(reverse("dm:inbox"), HTTP_HOST="velaipechu.com")
        self.assertEqual(inbox_res.status_code, 200)
        self.assertEqual(inbox_res["X-Robots-Tag"], "noindex, nofollow")
        self.assertIn("no-store", inbox_res["Cache-Control"])
        self.assertContains(inbox_res, "Karthik")

        acc = self.client.post(reverse("dm:accept", args=[thread.public_id]))
        self.assertEqual(acc.status_code, 302)
        thread.refresh_from_db()
        self.assertEqual(thread.status, DirectThread.Status.ACCEPTED)
        self.assertEqual(dm_unread_count_for(self.seeker), 0)

        # 4. Now that consent is granted, phone numbers ARE allowed privately
        phone_ok = self.client.post(
            thread.get_absolute_url(),
            {"body": "Thanks Karthik! You can call me at 9876543210 after 6 PM."},
        )
        self.assertEqual(phone_ok.status_code, 302)
        self.assertEqual(DirectMessage.objects.filter(thread=thread).count(), 2)
        self.assertEqual(dm_unread_count_for(self.employer), 1)

        # Scam phrases are STILL blocked even in accepted chats
        BlockedPhrase.objects.get_or_create(
            phrase="pay registration fee immediately",
            defaults={"severity": BlockedPhrase.Severity.BLOCK, "is_active": True},
        )
        cache.clear()
        scam = self.client.post(
            thread.get_absolute_url(),
            {"body": "Please pay registration fee immediately to confirm."},
        )
        self.assertEqual(scam.status_code, 200)
        self.assertEqual(DirectMessage.objects.filter(thread=thread).count(), 2)

        # 5. Employer polls thread JSON and gets the new message + clears unread count
        self.client.force_login(self.employer)
        first_msg_id = DirectMessage.objects.filter(thread=thread).order_by("id").first().pk
        poll = self.client.get(reverse("dm:poll", args=[thread.public_id]) + f"?after={first_msg_id}")
        self.assertEqual(poll.status_code, 200)
        payload = poll.json()
        self.assertTrue(payload["ok"])
        self.assertEqual(len(payload["messages"]), 1)
        self.assertIn("9876543210", payload["messages"][0]["body"])
        self.assertEqual(dm_unread_count_for(self.employer), 0)

    def test_decline_block_report_dm_off_and_rate_limit(self):
        # DM policy OFF rejects requests cleanly
        self.seeker.profile.dm_policy = MemberProfile.DmPolicy.OFF
        self.seeker.profile.save()
        self.client.force_login(self.employer)
        res_off = self.client.get(reverse("dm:start-post", args=[self.post.slug]))
        self.assertEqual(res_off.status_code, 302)
        self.assertEqual(DirectThread.objects.count(), 0)

        # Turn DM back ON, send request, report + block
        self.seeker.profile.dm_policy = MemberProfile.DmPolicy.REQUESTS
        self.seeker.profile.save()
        self.client.post(
            reverse("dm:start-post", args=[self.post.slug]),
            {"body": "Hello, interested in discussing a weekend event project."},
        )
        thread = DirectThread.objects.get()

        self.client.force_login(self.seeker)
        rep = self.client.post(
            reverse("dm:report", args=[thread.public_id]),
            {"reason": ContentReport.Reason.SPAM, "detail": "Suspicious message", "also_block": "1"},
        )
        self.assertEqual(rep.status_code, 302)
        self.assertEqual(ContentReport.objects.filter(direct_thread=thread).count(), 1)
        self.assertTrue(UserBlock.objects.filter(blocker=self.seeker, blocked=self.employer).exists())
        thread.refresh_from_db()
        self.assertEqual(thread.status, DirectThread.Status.CLOSED)

        # Blocked employer cannot send a new direct request
        self.client.force_login(self.employer)
        blocked_try = self.client.post(
            reverse("dm:start-member", args=[self.seeker.profile.handle]),
            {"body": "Trying again via profile"},
        )
        self.assertEqual(blocked_try.status_code, 302)
        self.assertEqual(DirectThread.objects.count(), 1)

        # Seeker can unblock from /accounts/profile/
        self.client.force_login(self.seeker)
        self.client.post(reverse("profile"), {"action": "unblock", "user_id": str(self.employer.pk)})
        self.assertFalse(UserBlock.objects.filter(blocker=self.seeker, blocked=self.employer).exists())

    @patch.dict("moderation.ratelimit.LIMITS", {"dm_request": (1, 86400)})
    def test_dm_request_rate_limit_blocks_spam_blasting(self):
        other_seeker = _make_user("seeker2-dm@example.com", "Meena")
        post2 = JobRequest.objects.create(
            author=other_seeker,
            title="Accountant in Coimbatore",
            district="coimbatore",
            category="it",
            description="Tally Prime and GST experience in Coimbatore.",
        )
        self.client.force_login(self.employer)
        r1 = self.client.post(reverse("dm:start-post", args=[self.post.slug]), {"body": "First intro message."})
        self.assertEqual(r1.status_code, 302)
        r2 = self.client.post(reverse("dm:start-post", args=[post2.slug]), {"body": "Second intro message."})
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(DirectThread.objects.count(), 1)

    def test_robots_sw_and_dm_poll_js_syntax(self):
        robots = self.client.get("/robots.txt", HTTP_HOST="velaipechu.com").content.decode("utf-8")
        self.assertIn("Disallow: /messages/", robots)
        self.assertIn("Disallow: /members/", robots)

        sw = self.client.get("/sw.js", HTTP_HOST="velaipechu.com").content.decode("utf-8")
        self.assertIn('"/messages/"', sw)
        self.assertIn('"/members/"', sw)

        dm_js = ROOT / "static" / "js" / "dm-poll.js"
        self.assertTrue(dm_js.exists())
        node = shutil.which("node")
        if node:
            chk = subprocess.run([node, "--check", str(dm_js)], capture_output=True, text=True, check=False)
            self.assertEqual(chk.returncode, 0, chk.stderr)
