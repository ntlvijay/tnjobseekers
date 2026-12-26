---
name: ship-velaipechu
description: >-
  Verify, audit, deploy, and live-check VelaiPechu (velaipechu.com) via GitHub API.
  Use this skill whenever the user asks to ship, deploy, release, or push changes to live.
---

# Ship VelaiPechu (`ship-velaipechu`)

End-to-end release checklist for `velaipechu.com` (Django 5.2 on Render + Neon Postgres, deployed via `gh api` since `git.exe` is not installed).

## Prerequisites
- Confirm the user explicitly asked to push to `main` in the current turn. Never push unprompted.

## Steps

1. **Run Guardrail & Django Checks (sandboxed)**
   ```powershell
   .venv\Scripts\python.exe tools\guard.py
   .venv\Scripts\python.exe manage.py check
   ```
   Fix any reported banned copy, broken template, CSS brace mismatch, or Django issue before continuing.

2. **Run Full Test Suite & SEO/XML Audit (sandboxed)**
   ```powershell
   .venv\Scripts\python.exe manage.py test -v 1
   .venv\Scripts\python.exe tools\full_audit.py
   ```
   All unit tests must pass (`OK`) and `full_audit.py` must report `Issues found: 0`.

3. **Run Visual Desktop + Mobile Overflow Check (sandboxed)**
   Run whenever templates, CSS, JS, or visible copy changed:
   ```powershell
   .venv\Scripts\python.exe tools\mobile_check.py
   ```
   Confirm `0px` horizontal overflow across `360px` mobile and `1366px` desktop.

4. **Preview Exact Remote Diff (`BypassSandbox: true` for `gh api`)**
   ```powershell
   .venv\Scripts\python.exe tools\deploy_github.py --dry-run
   ```
   Inspect `ADDED`, `MODIFIED`, and `DELETED` lists to confirm no unintended files, secrets, or scratch artifacts are included.

5. **Push to `main` via GitHub API (`BypassSandbox: true`)**
   ```powershell
   .venv\Scripts\python.exe tools\deploy_github.py --push -m "Clear release summary"
   ```
   Handles UTF-8 LF normalization and binary `.jpg` OG card blob uploads automatically.

6. **Verify Live Production HTTP 200 (`BypassSandbox: true`)**
   Check `https://velaipechu.com/`, `https://velaipechu.com/sitemap.xml`, `https://velaipechu.com/news-sitemap.xml`, and any newly added route return HTTP `200` (note Render takes ~1–3 minutes to build after push).

7. **Deliver Partner Post-Deploy Review**
   Report the pushed commit SHA, verification results, and proactively include **2–3 concrete, high-ROI ideas** to grow viewers and AdSense revenue.
