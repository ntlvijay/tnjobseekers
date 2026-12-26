---
name: write-layoff-briefing
description: >-
  Research, verify, write, and publish a bilingual (Indian English + Tamil) Layoff News briefing
  with verified 200-OK sources, tracker sync, and a 1200x630 OG/Discover card. Use this skill
  whenever the user asks to add a new layoff news post, company briefing, or labour/EPFO update.
---

# Write Layoff Briefing (`write-layoff-briefing`)

Produces newsroom-grade bilingual briefings for `velaipechu.com/layoff/news/` optimized for Google News, Google Discover, and high-RPM AdSense engagement.

## Steps

1. **Fact-Check the Story via Web Search**
   - Use `search_web` to verify exact 2025–2026 facts: company names, impacted teams/campuses (especially Chennai, Coimbatore, Madurai, Hosur, Tiruppur, Bengaluru), dates, official statutory section numbers, and recent numbers.
   - Never fabricate headcount numbers or guess policy dates. Align all Indian legal/EPFO references with `AGENTS.md` (Four Labour Codes, EPF Scheme 2026, `₹25,000` ceiling `S.O. 5109(E)`, Section 192A 10%/20% TDS, CBIC no-GST circular, ESIC ABVKY).

2. **Verify Every External Source URL Live (`200 OK`)**
   - Pick 2–3 authoritative sources: official Government of India / Tamil Nadu portals (`epfindia.gov.in`, `indiacode.nic.in`, `labour.gov.in`, `labour.tn.gov.in`, `esic.gov.in`, `incometax.gov.in`, `investingintamilnadu.com`, `nasscom.in`) and open Indian business press (`The Hindu`, `The Economic Times`, `Mint`, `Business Standard`).
   - Avoid paywalled/bot-blocked URLs (`reuters.com`, `moneycontrol.com`). Verify every chosen URL returns HTTP `200` live before inserting it.

3. **Draft Bilingual Copy in `pages/layoff_news_data.py`**
   - Insert the new entry at the **top** of `LAYOFF_NEWS` with today's ISO date (`YYYY-MM-DD`) so `/news-sitemap.xml` picks it up within Google News's 48-hour freshness window.
   - Follow plain, empathetic **Indian English** and natural **Tamil** standards (zero banned terms: no `2027`, `F&F`, `runway`, `Layoff Hub`, `Survival Sheet`, or repealed `Section 25F` / `Section 7(3)`).
   - Include: `title`, `summary`, `takeaway`, 3 structured `sections` ("What happened", employee rights/impact, practical next steps in Tamil Nadu), a 4-point actionable `checklist`, and verified `sources`.

4. **Update Tracker & District Cross-Links (When Applicable)**
   - Update `pages/layoff_tracker_data.py` (`TRACKER_ROWS` and `_DISTRICT_NEWS_MAP`, using exact `District` slugs such as `tiruvallur`, not `thiruvallur`).

5. **Regenerate 1200×630 OG & Discover Cards**
   ```powershell
   .venv\Scripts\python.exe tools\generate_og_cards.py
   ```
   Confirm `static/og/news/<slug>.jpg` is created cleanly.

6. **Verify Everything Passes**
   ```powershell
   .venv\Scripts\python.exe tools\guard.py
   .venv\Scripts\python.exe tools\full_audit.py
   .venv\Scripts\python.exe manage.py test -v 1
   ```
   *(Update any test that checks exact `news-sitemap.xml` URL count if `LAYOFF_NEWS` length grew.)*

7. **Output Promo Pack for External Signals**
   Provide a ready-to-paste **45-second Tamil/English YouTube Shorts script + pinned comment**, **LinkedIn post**, and **WhatsApp share text** linking directly to the new briefing. Ask before pushing to `main` (unless the user already asked to push).
