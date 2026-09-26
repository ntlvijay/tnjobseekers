# TN வேலை / Job Search in TN

A public board for job seekers in Tamil Nadu. Django project name: `tnjobseekers` (Python package: `config`).

This is not a government portal, not a placement agency, and not a company job board. It does not take applications.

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

The public site opens in English. Use **EN / த** in the header to switch. The choice is stored in a `tn_lang` cookie. Tamil pages use the same URLs.

Job seekers post what work they want at **Job requests** (`/requests/`). Create an account at `/accounts/register/`, then use **Add post**. Filter that list by district and category. Other signed-in people can comment on a post in public. Delete asks you to confirm first. There is no private messaging.

**Forgot password** is on the login page. With the default email setting, the reset link is printed in the `runserver` window. Signed-in users change a password from **Password** in the header.

`/listings/` redirects to `/requests/`. `migrate` still loads blocked phrases and five unpublished sample rows whose titles start with `EXAMPLE`; they are not shown on public pages.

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

Local development stays on SQLite. Production uses Neon Postgres on Render (`https://tnjobseekers.onrender.com`). The free web service sleeps after a period with no visits.

1. Create a free private GitHub repo and push this project. Do not commit `.env`.
2. Create a free Neon database and copy its connection string.
3. Create a Render web service from that GitHub repo. It builds the `Dockerfile`. Set the health check path to `/health/`.
4. Set these environment variables on the host:

```
DEBUG=False
SECRET_KEY=a-long-random-string-at-least-50-characters
ALLOWED_HOSTS=tnjobseekers.onrender.com
CSRF_TRUSTED_ORIGINS=https://tnjobseekers.onrender.com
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

5. Open a shell on the host and run `python manage.py createsuperuser`.

A push to `main` rebuilds the live site. Ask for a push after a change; it is not sent automatically.

Password reset needs the SMTP variables. Until those are set, keep the console email backend and the link only appears in the process log.

## Moderation

The phrase list is a leaky filter. It is not legal protection. Public job requests and comments are checked on save. A **block** phrase cannot be saved. The isolated Tamil word கட்டணம் is not blocked, because the disclaimer uses it.

## Intentionally not built

- Private messages, likes, or follows
- Seeker profiles, phone numbers, or “contact the poster”
- Scraping LinkedIn, Naukri, Indeed, Google Jobs, or Google Maps
- Google ratings or reviews
- Gulf or overseas placement, visa promises, or “we will get you a job”
- Charging seekers, or accepting applications on this site
- OTP / SMS
- CV or resume uploads, or a resume generator
- Employer self-serve dashboard
- Public company listing pages
- Fake job inventory for ads
