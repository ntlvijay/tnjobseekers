# VelaiPechu (`velaipechu.com`) — Project Rules

> Keep this file under 50 lines. Reusable multi-step playbooks go in `.agents/skills/`.

## Architecture
- `config/` — Django 5.2 settings, URLs, context processors, Gunicorn (`2 workers × 8 threads`)
- `pages/` — Calculators (CTC, Settlement, PF/TDS, Notice Buyout, Scam Check), Layoff News (`layoff_news_data.py`), Layoff Guides (`layoff_data.py`), Tracker (`layoff_tracker_data.py`), Career Guides (`guides.py`), Districts (`districts_data.py`), SEO (`seo.py`)
- `seekers/` — Job Requests, Layoff Stories, comments, reactions, live thread polling (`thread.py`), Google Auth (`google_auth.py`), cache signals (`signals.py`)
- `listings/` & `moderation/` — Choices, rate limits, denylist, content reports
- `templates/` & `static/` — Bilingual EN + Tamil (`?lang=ta`) templates, CSS (`tokens.css`, `layoff.css`), JS, `1200×630` OG cards (`static/og/`)
- `tools/` — Permanent guard, SEO audit, OG generator, and GitHub API deploy scripts (excluded from Docker image)

## Verification Commands
- Guardrail check: `.venv\Scripts\python.exe tools\guard.py`
- Django check + tests: `.venv\Scripts\python.exe manage.py check` and `.venv\Scripts\python.exe manage.py test`
- Full SEO/HTML/XML audit: `.venv\Scripts\python.exe tools\full_audit.py`
- Regenerate OG cards: `.venv\Scripts\python.exe tools\generate_og_cards.py`

## Deploy Workflow (No `git.exe` Installed)
- Never push to `main` without explicit user confirmation in the current turn.
- Dry-run diff vs remote `main`: `.venv\Scripts\python.exe tools\deploy_github.py --dry-run`
- Push (handles UTF-8 text + binary `.jpg` blobs via `gh api`): `.venv\Scripts\python.exe tools\deploy_github.py --push -m "Summary"`
- Live stack: Render auto-deploys `main` (`start.sh` runs `migrate --noinput`), Neon Postgres, WhiteNoise static storage.

## Editorial, Legal & Copy Standards
- Write plain, empathetic **Indian English** and natural **Tamil** on every bilingual page.
- **Banned public copy:** `2027`, `F&F`, `runway`, `Layoff Hub`, `Survival Sheet`, repeating `38` districts everywhere, OTP/bank-detail resume advice, and repealed Act citations (`Section 25F`, `Section 7(3)`).
- Keep all Indian legal/tax copy aligned with enforced statutes: Four Labour Codes (Code on Wages Sec 17(2) 2-day pay & 50% Basic; Industrial Relations Code Sec 70 & 83; Code on Social Security Sec 53 & 56(3)-(4)), EPFO (`₹25,000` ceiling S.O. 5109(E), EPF Scheme 2026, Sec 192A 10%/20% TDS), CBIC no-GST notice buyout circular, ESIC ABVKY.
- Every news article source URL must be verified live (`200 OK` official govt/agency or Indian business press; avoid paywalled/403 endpoints).

## Standing Workflow Rules
- Visually verify UI changes at desktop (`1366px`) and mobile (`360px`) with 0px horizontal overflow before asking the user to review.
- Keep `.agents/hooks.json` passing — banned terms, broken templates, or CSS brace mismatches must be fixed before reporting done.
- **Partner Post-Deploy Review:** After EVERY push to live, proactively suggest 2–3 concrete ideas to grow viewers and AdSense revenue.
