---
name: qa-and-copy-audit
description: >-
  Run a full technical QA, statutory/legal fact-check, Indian English + Tamil copy polish,
  live source link verification, and desktop/mobile visual audit across VelaiPechu.
  Use this skill when the user asks to audit, review, QA, fact-check, or polish the site.
---

# QA, Legal & Copy Audit (`qa-and-copy-audit`)

Comprehensive multi-angle audit catching technical bugs, stale laws, broken external links, awkward copy, and mobile UI regressions in one structured pass.

## Steps

1. **Automated Guardrail & SEO/XML Audit (sandboxed)**
   ```powershell
   .venv\Scripts\python.exe tools\guard.py
   .venv\Scripts\python.exe manage.py check
   .venv\Scripts\python.exe tools\full_audit.py
   ```
   Confirm zero banned words, zero broken templates, valid JSON-LD across all EN/TA pages, valid `sitemap.xml` / `news-sitemap.xml` / `feed.xml`, and balanced CSS braces.

2. **Desktop (`1366px`) & Mobile (`360px`) Visual Overflow Audit (sandboxed)**
   ```powershell
   .venv\Scripts\python.exe tools\mobile_check.py
   ```
   Every tested route must have `0px` horizontal overflow. If a specific visual glitch is reported, capture screenshots or use the `browser` subagent to inspect rendered layout.

3. **Live External Source URL Verification (`BypassSandbox: true`)**
   Run a quick Python HTTP check against every unique URL in `pages/layoff_news_data.py`:
   - Flag any `401`, `403`, `404`, or `5xx` responses and replace with verified `200 OK` official or Indian business press sources.

4. **Statutory & Factual Spot-Check (via `search_web`)**
   Verify calculators (`pages/pf_calculator.py`, `pages/ctc.py`, `pages/settlement.py`, `pages/notice_buyout.py`), guides (`pages/layoff_data.py`, `pages/guides.py`), and news briefings (`pages/layoff_news_data.py`) against current Indian rules:
   - Four Labour Codes (Code on Wages Sec 17(2) 2-day pay & 50% Basic; Industrial Relations Code Sec 70 & 83; Code on Social Security Sec 53 & 56(3)–(4))
   - EPFO (`₹25,000` ceiling `S.O. 5109(E)`, EPF Scheme 2026, Section 192A 10%/20% TDS)
   - CBIC no-GST notice buyout circular (`178/10/2022-GST`) & ESIC ABVKY
   - Verify no district slug typos in `pages/layoff_tracker_data.py` against `listings/choices.py`.

5. **Senior Indian English & Tamil Copy Review**
   Scan visible headings, CTAs, error messages, and article text for stiff corporate/US jargon (such as `runway`, `GMV`, `triage`, `backfill`, `rationalisation`, `Layoff Hub`) and polish into clear, warm Indian English with aligned Tamil copy.

6. **Run Full Test Suite & Report**
   ```powershell
   .venv\Scripts\python.exe manage.py test -v 1
   ```
   Present a clear list of every issue found and fixed, plus exact pass counts. Ask before pushing to `main` unless the user already requested deployment.
