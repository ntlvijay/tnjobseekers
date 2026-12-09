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
GOOGLE_SITE_VERIFICATION=
GOOGLE_SITE_VERIFICATION_FILE=googlef8534865187a46b4.html
DEBUG=False
```

If `ADSENSE_CLIENT` is empty, or `DEBUG=True`, pages do not show ad boxes and do not load `adsbygoogle.js`. `/ads.txt` returns 404 until `ADSENSE_CLIENT` is a `ca-pub-…` or `pub-…` id. Then the file is:

```
google.com, pub-YOURID, DIRECT, f08c47fec0942fa0
```

Ads sit below the disclaimer ticker (header), in the feed after the 4th and 8th cards when more posts follow, once between a request and its thread, and once above the footer. Login, register, password, report, disclaimer, and privacy pages have no ad slots.

Approval is Google’s decision, not something this project can guarantee.

Do not click your own ads. Do not tell people to disable an ad blocker. Do not invent listings to fill ad space.

## Tests

```powershell
python manage.py test
```

## Deploy

Local development stays on SQLite. Production uses Neon Postgres on Render (`https://tnjobseekers.onrender.com`). The public domain is `https://velaipechu.com`. The free web service sleeps after a period with no visits.

1. Create a free private GitHub repo and push this project. Do not commit `.env`.
2. Create a free Neon database and copy its connection string.
3. Create a Render web service from that GitHub repo. It builds the `Dockerfile`. Set the health check path to `/health/`.
4. Set these environment variables on the host:

```
DEBUG=False
SECRET_KEY=a-long-random-string-at-least-50-characters
ALLOWED_HOSTS=tnjobseekers.onrender.com,velaipechu.com,www.velaipechu.com
CSRF_TRUSTED_ORIGINS=https://tnjobseekers.onrender.com,https://velaipechu.com,https://www.velaipechu.com
SECURE_SSL_REDIRECT=True
DATABASE_URL=postgres://USER:PASSWORD@HOST/DBNAME
REDIS_URL=
WEB_CONCURRENCY=2
GUNICORN_THREADS=8
CONN_MAX_AGE=60
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.example.com
EMAIL_PORT=587
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
EMAIL_USE_TLS=True
DEFAULT_FROM_EMAIL=noreply@velaipechu.com
GOOGLE_SITE_VERIFICATION=
GOOGLE_SITE_VERIFICATION_FILE=googlef8534865187a46b4.html
```

The app also hard-includes `velaipechu.com`, `www.velaipechu.com`, and `tnjobseekers.onrender.com` in `ALLOWED_HOSTS` / CSRF origins. `DEBUG=False` refuses the insecure example `SECRET_KEY`. Static files are hashed and served by WhiteNoise. Each start runs migrations, then Gunicorn with `gthread` workers (2 workers × 8 threads by default).

5. Open a shell on the host and run `python manage.py createsuperuser`.

A push to `main` rebuilds the live site. Ask for a push after a change; it is not sent automatically.

GitHub Actions pings `/health/` about every 10 minutes, all day, so the free Render box is less likely to sleep. It tries `https://velaipechu.com/health/` first and falls back to `https://tnjobseekers.onrender.com/health/`. Optional repo secret `KEEPALIVE_URL` overrides both. GitHub can delay cron, so a visit can still hit the Render loading page. A free 5-minute monitor (UptimeRobot or similar) pointed at `https://velaipechu.com/health/` is more reliable. Do not ping `/robots.txt`; Render answers that while the app is asleep, so it will not wake the service.

A running Free service uses most of the 750 free instance hours in a month; a sleeping one does not. Do not add a second always-on free service. If GitHub shows the keepalive workflow as disabled, turn it back on under Actions. Pay for Render Starter if you need the site awake with no spinner.

Password reset needs the SMTP variables. Until those are set, keep the console email backend and the link only appears in the process log.

## Custom domain (`velaipechu.com`)

The domain is registered at BigRock. The app stays on Render. Do not buy BigRock hosting.

1. In Render: the web service → **Settings** → **Custom Domains** → add `velaipechu.com` (Render also attaches `www`).
2. In BigRock DNS, remove parking / URL-forward / `AAAA` records, then set:
   - **A** `@` → `216.24.57.1`
   - **CNAME** `www` → `tnjobseekers.onrender.com` (or the target Render shows)
3. In Render, click **Verify** and wait for the TLS certificate.
4. Keep the `onrender.com` URL enabled until `https://velaipechu.com` loads.

## Search Console

1. Open [Google Search Console](https://search.google.com/search-console) and add the URL prefix `https://velaipechu.com`.
2. Choose **HTML tag**. Copy the `content="…"` value into Render as `GOOGLE_SITE_VERIFICATION`.
3. Or choose **HTML file**. The current file is already served at `https://velaipechu.com/googlef8534865187a46b4.html`. For a new file, set `GOOGLE_SITE_VERIFICATION_FILE` and open that URL.
4. Click **Verify**. Then **Sitemaps** → submit `https://velaipechu.com/sitemap.xml`.

Staff guides live at `/guides/` (English and `?lang=ta`). Home, About, and each guide have WhatsApp send plus copy for Instagram (Instagram has no web compose button).

A domain name does not add capacity. The current free Render web service sleeps and cannot hold 1,000 open tabs. For that load, use a **paid** Render web service (about 1 GB RAM or more, always on) and **Render Redis**. Set `REDIS_URL`, `WEB_CONCURRENCY=4`, and `GUNICORN_THREADS=8`. Use Neon’s pooled `DATABASE_URL` if the dashboard offers one, and then `CONN_MAX_AGE=0`. Put Cloudflare in front of the domain and cache `/static/` if you want; the app already emits hashed static URLs.

That stack is built for about 1,000 people browsing at once, including many with a discussion tab open (polls every 8–15 seconds, `304` when nothing changed). It is still WSGI polling, not WebSockets. One very busy thread where everyone is typing at once will be heavier than mixed browsing.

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
