"""Deterministic VelaiPechu guardrail (CLI + Antigravity PreToolUse / Stop hooks).

Checks:
  1. All Django templates compile cleanly (catches syntax errors, unclosed tags, missing loads).
  2. No banned public copy in templates or content data modules (2027, F&F, runway,
     Layoff Hub, Survival Sheet, repealed Section 25F / Section 7(3), blocked source domains).
  3. CSS brace balance in static/css/tokens.css and static/css/layoff.css.
  4. Python syntax compilation across app modules.

Modes:
  python tools/guard.py                 -> human-readable CLI report (exit 0 pass / 1 fail)
  python tools/guard.py --hook-stop     -> Antigravity Stop hook JSON contract (always exit 0)
  python tools/guard.py --hook-pretool  -> Antigravity PreToolUse hook JSON contract (always exit 0)
"""

from __future__ import annotations

import ast
import json
import os
import py_compile
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

BANNED_COPY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("year '2027'", re.compile(r"\b2027\b")),
    ("jargon 'F&F'", re.compile(r"\bF\s*&(?:amp;)?\s*F\b", re.IGNORECASE)),
    ("jargon 'runway'", re.compile(r"\brunway\b", re.IGNORECASE)),
    ("odd phrase 'Layoff Hub'", re.compile(r"\blayoff\s+hub\b", re.IGNORECASE)),
    ("jargon 'Survival Sheet'", re.compile(r"\bsurvival\s+sheet\b", re.IGNORECASE)),
    ("repealed 'Section 25F'", re.compile(r"\bsection\s+25f\b", re.IGNORECASE)),
    ("repealed 'Section 7(3)'", re.compile(r"\bsection\s+7\s*\(\s*3\s*\)", re.IGNORECASE)),
]

BLOCKED_SOURCE_DOMAINS = (
    ("paywalled reuters.com", re.compile(r"https?://(?:www\.)?reuters\.com/", re.IGNORECASE)),
    ("403-blocked moneycontrol.com", re.compile(r"https?://(?:www\.)?moneycontrol\.com/", re.IGNORECASE)),
    ("403-blocked business-standard.com", re.compile(r"https?://(?:www\.)?business-standard\.com/", re.IGNORECASE)),
)

CONTENT_MODULES = (
    ROOT / "pages" / "layoff_news_data.py",
    ROOT / "pages" / "layoff_data.py",
    ROOT / "pages" / "layoff_tracker_data.py",
    ROOT / "pages" / "guides.py",
    ROOT / "pages" / "districts_data.py",
)

CSS_FILES = (
    ROOT / "static" / "css" / "tokens.css",
    ROOT / "static" / "css" / "layoff.css",
    ROOT / "static" / "css" / "profiles-dm.css",
)

PY_DIRS = ("config", "pages", "seekers", "listings", "moderation")

SECRET_PATTERNS = (
    re.compile(r"AIza[0-9A-Za-z\-_]{30,}"),
    re.compile(r"ghp_[0-9A-Za-z]{36}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
)


def _strip_template_code(raw_html: str) -> str:
    """Keep only visible template copy (strip Django tags, variables, HTML tags, comments)."""
    text = re.sub(r"\{#.*?#\}", " ", raw_html, flags=re.DOTALL)
    text = re.sub(r"\{%.*?%\}", " ", text, flags=re.DOTALL)
    text = re.sub(r"\{\{.*?\}\}", " ", text, flags=re.DOTALL)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    text = re.sub(r"<script\b[^>]*>.*?</script>", " ", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<style\b[^>]*>.*?</style>", " ", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    return text


def check_templates() -> list[str]:
    issues: list[str] = []
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    import django
    from django.apps import apps

    if not apps.ready:
        django.setup()
    from django.template.loader import get_template

    tpl_root = ROOT / "templates"
    for path in sorted(tpl_root.rglob("*.html")):
        rel = path.relative_to(tpl_root).as_posix()
        try:
            get_template(rel)
        except Exception as exc:  # noqa: BLE001
            issues.append(f"Template syntax error in templates/{rel}: {exc}")
            continue
        visible = _strip_template_code(path.read_text(encoding="utf-8", errors="replace"))
        for label, pat in BANNED_COPY_PATTERNS:
            if pat.search(visible):
                issues.append(f"Banned public copy ({label}) in templates/{rel}")
    return issues


def check_content_modules() -> list[str]:
    issues: list[str] = []
    for path in CONTENT_MODULES:
        if not path.exists():
            continue
        rel = path.relative_to(ROOT).as_posix()
        src = path.read_text(encoding="utf-8", errors="replace")
        try:
            tree = ast.parse(src, filename=rel)
        except SyntaxError as exc:
            issues.append(f"Python syntax error in {rel}: {exc}")
            continue
        # Walk string literals (skip module docstring)
        body_nodes = tree.body[1:] if (
            tree.body
            and isinstance(tree.body[0], ast.Expr)
            and isinstance(tree.body[0].value, ast.Constant)
            and isinstance(tree.body[0].value.value, str)
        ) else tree.body
        seen: set[str] = set()
        for root_node in body_nodes:
            for node in ast.walk(root_node):
                if isinstance(node, ast.Constant) and isinstance(node.value, str):
                    val = node.value
                    for label, pat in BANNED_COPY_PATTERNS:
                        if pat.search(val):
                            key = f"{rel}:{label}"
                            if key not in seen:
                                seen.add(key)
                                issues.append(f"Banned content ({label}) in {rel}:{getattr(node, 'lineno', '?')}")
                    if path.name == "layoff_news_data.py":
                        for label, pat in BLOCKED_SOURCE_DOMAINS:
                            if pat.search(val):
                                key = f"{rel}:{label}"
                                if key not in seen:
                                    seen.add(key)
                                    issues.append(f"Blocked source ({label}) in {rel}:{getattr(node, 'lineno', '?')}")
    return issues


def check_css() -> list[str]:
    issues: list[str] = []
    for path in CSS_FILES:
        if not path.exists():
            continue
        txt = path.read_text(encoding="utf-8", errors="replace")
        opens, closes = txt.count("{"), txt.count("}")
        if opens != closes:
            issues.append(f"CSS brace mismatch in {path.relative_to(ROOT).as_posix()}: {{={opens} }}={closes}")
    return issues


def check_python_syntax() -> list[str]:
    issues: list[str] = []
    for folder in PY_DIRS:
        base = ROOT / folder
        if not base.exists():
            continue
        for path in base.rglob("*.py"):
            if "__pycache__" in path.parts:
                continue
            try:
                py_compile.compile(str(path), doraise=True)
            except py_compile.PyCompileError as exc:
                issues.append(f"Python compile error in {path.relative_to(ROOT).as_posix()}: {exc.msg}")
    return issues


def run_all_checks() -> list[str]:
    issues: list[str] = []
    issues.extend(check_python_syntax())
    issues.extend(check_css())
    issues.extend(check_content_modules())
    issues.extend(check_templates())
    return issues


def handle_pretool() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        print(json.dumps({"decision": "allow"}))
        return 0

    tool_call = payload.get("toolCall") or {}
    args = tool_call.get("args") or {}
    target_path = str(args.get("Path") or "").replace("\\", "/")
    if target_path.endswith("/.env") or target_path == ".env":
        print(
            json.dumps(
                {
                    "decision": "deny",
                    "reason": "Blocked by .agents/hooks.json: do not edit .env directly; update .env.example or ask the user to set Render env vars.",
                }
            )
        )
        return 0

    texts_to_scan: list[str] = []
    for key in ("Content", "Replacement"):
        if isinstance(args.get(key), str):
            texts_to_scan.append(args[key])
    if isinstance(args.get("Edits"), list):
        for item in args["Edits"]:
            if isinstance(item, dict) and isinstance(item.get("Replacement"), str):
                texts_to_scan.append(item["Replacement"])

    joined = "\n".join(texts_to_scan)
    for pat in SECRET_PATTERNS:
        if pat.search(joined):
            print(
                json.dumps(
                    {
                        "decision": "deny",
                        "reason": "Blocked by .agents/hooks.json: potential hardcoded API key or private key detected in file write.",
                    }
                )
            )
            return 0

    print(json.dumps({"decision": "allow"}))
    return 0


def handle_stop() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        print(json.dumps({"decision": "allow"}))
        return 0

    # Avoid infinite continuation loops and only gate normal turn completion.
    if payload.get("continuationActive") or payload.get("terminationReason") != "NO_TOOL_CALL":
        print(json.dumps({"decision": "allow"}))
        return 0

    issues = run_all_checks()
    if issues:
        summary = "; ".join(issues[:6])
        more = f" (+{len(issues) - 6} more)" if len(issues) > 6 else ""
        print(
            json.dumps(
                {
                    "decision": "continue",
                    "reason": f"VelaiPechu guardrail failed ({len(issues)} issue(s)): {summary}{more}. Fix these issues and run tools/guard.py before finishing.",
                }
            )
        )
        return 0

    print(json.dumps({"decision": "allow"}))
    return 0


def main() -> int:
    if "--hook-pretool" in sys.argv:
        return handle_pretool()
    if "--hook-stop" in sys.argv:
        return handle_stop()

    issues = run_all_checks()
    if issues:
        print(f"GUARD FAILED: {len(issues)} issue(s) found:")
        for item in issues:
            print(" -", item)
        return 1
    print("GUARD OK: templates, public copy, sources, CSS braces, and Python syntax are all clean.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
