# TN வேலை / Job Search in TN

A small independent guide to walk-in notices and company career pages in Tamil Nadu. Django project name: `tnjobseekers` (Python package: `config`).

This is not a government portal and not a job board. It does not take applications.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/

The public site opens in English. Use **ENGLISH / TAMIL** in the header to switch. The choice is stored in a `tn_lang` cookie. Tamil pages use the same URLs.

Job seekers post what work they want at **Job requests** (`/requests/`). Create an account at `/accounts/register/`, then use **Add post**. Filter that list by district and department. Other signed-in people can comment on a post in public. Delete asks you to confirm first. There is no private messaging.

**Forgot password** is on the login page. With the default email setting, the reset link is printed in the `runserver` window. Signed-in users change a password from **Password** in the header.

Company listings under `/listings/` stay empty until a staff user publishes a real company page in the admin. The five `EXAMPLE` rows are unpublished on purpose and are not shown to the public.

`migrate` loads blocked phrases and five unpublished listings whose titles start with `EXAMPLE`.

## Add a real walk-in

1. Sign in at http://127.0.0.1:8000/admin/
2. Add a listing.
3. Set the company name, district, city, category, and type (`walk_in` or `career_page`).
4. Paste the company’s own `https://` career page or notice. Messaging links and shorteners are rejected.
5. Set **Last verified** to the day you checked that page.
6. Tick **Published** only when the text is clean. Flagged phrases also need **Reviewed ok**.
7. Save. The public slug is built from the title and id.

There is no employer dashboard. Staff use Django admin only.

## Stale listings

```powershell
python manage.py flag_stale_listings
```

- Last verified more than 14 days ago: stays public, with “Verify before you go”.
- Last verified more than 30 days ago: `is_published` is set to false. The public queryset also hides those rows.

Run this on a schedule if the site stays up. The queryset does not wait for the command.

## AdSense

In `.env`:

```
ADSENSE_CLIENT=ca-pub-xxxxxxxxxxxxxxxx
ADSENSE_SLOT_HEADER=
ADSENSE_SLOT_FEED=
ADSENSE_SLOT_DETAIL=
ADSENSE_SLOT_SIDEBAR=
ADSENSE_SLOT_FOOTER=
DEBUG=False
```

If `ADSENSE_CLIENT` is empty, or `DEBUG=True`, pages show grey “Advertisement” boxes and do not load `adsbygoogle.js`.

`/ads.txt` is:

```
google.com, pub-XXX, DIRECT, f08c47fec0942fa0
```

Replace `pub-XXX` after Google approves the site (set `ADSENSE_CLIENT` and the file uses that publisher id). Approval is Google’s decision, not something this project can guarantee.

Do not click your own ads. Do not tell people to disable an ad blocker. Do not invent listings to fill ad space.

## Tests

```powershell
python manage.py test
```

## Deploy

Local development stays on SQLite. A container host such as Koyeb wipes the disk on every deploy, so production should use Neon Postgres.

1. Create a free private GitHub repo and push this project. Do not commit `.env`.
2. Create a free Neon database and copy its connection string.
3. Create a Koyeb web service from that GitHub repo. It builds the `Dockerfile`. Set the health check path to `/health/`.
4. Set these environment variables on the host:

```
DEBUG=False
SECRET_KEY=a-long-random-string-at-least-50-characters
ALLOWED_HOSTS=your-app.koyeb.app
CSRF_TRUSTED_ORIGINS=https://your-app.koyeb.app
SECURE_SSL_REDIRECT=True
DATABASE_URL=postgres://USER:PASSWORD@HOST/DBNAME
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.example.com
EMAIL_PORT=587
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
EMAIL_USE_TLS=True
DEFAULT_FROM_EMAIL=noreply@yourdomain.example
```

`DEBUG=False` refuses the insecure example `SECRET_KEY`. Static files are served by WhiteNoise. Each start runs migrations, then Gunicorn.

5. Open a shell on the host and run `python manage.py createsuperuser`. Publish real company listings in the admin. The EXAMPLE rows stay unpublished.
6. Schedule `python manage.py flag_stale_listings` once a day if the host offers a job. Otherwise listings older than 30 days stay hidden by the public query until you run the command.

A push to `main` rebuilds the live site. Ask for a push after a change; it is not sent automatically.

Password reset needs the SMTP variables. Until those are set, keep the console email backend and the link only appears in the process log.

## Moderation

The phrase list is a leaky filter. It is not legal protection. v1 has no public posts, so there is no user content to filter. Staff-entered title, company name, and notes are checked on save. A **block** phrase cannot be published. A **flag** phrase sets “needs review” and cannot be published until “reviewed ok” is ticked. The isolated Tamil word கட்டணம் is not blocked, because the disclaimer uses it.

## Intentionally not built

- Job-seeker registration, login, or “I need a job” posts
- Seeker profiles, phone numbers, or “contact the poster”
- DMs, chat, comments, likes, follows
- Scraping LinkedIn, Naukri, Indeed, Google Jobs, or Google Maps
- Google ratings or reviews
- Gulf or overseas placement, visa promises, or “we will get you a job”
- Charging seekers, or accepting applications on this site
- OTP / SMS
- CV or resume uploads, or a resume generator
- Employer self-serve dashboard
- Fake job inventory for ads
- Public user-generated posts
