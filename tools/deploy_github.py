"""Deploy VelaiPechu to GitHub main via GitHub Data API (`gh api`, no git.exe needed).

Handles both UTF-8 text files (LF-normalized) and binary files (such as 1200x630 JPEG OG cards).

Usage:
  .venv\\Scripts\\python.exe tools\\deploy_github.py --dry-run
  .venv\\Scripts\\python.exe tools\\deploy_github.py --push -m "Commit title"
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "ntlvijay/tnjobseekers"
BRANCH = "main"

IGNORED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "staticfiles",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
    ".mypy_cache",
    ".idea",
    ".vscode",
    "brand",
}
IGNORED_FILES = {".env", "db.sqlite3", "googlef8534865187a46b4.html"}
IGNORED_SUFFIXES = {".pyc", ".pyo", ".pyd", ".sqlite3", ".mp4", ".pem", ".key"}


def _is_ignored_file(rel: Path) -> bool:
    if any(part in IGNORED_DIRS for part in rel.parts):
        return True
    name = rel.name
    if name in IGNORED_FILES:
        return True
    if name.startswith(".env.") and name != ".env.example":
        return True
    if name.startswith("client_secret_") and name.endswith(".json"):
        return True
    return rel.suffix.lower() in IGNORED_SUFFIXES


def _gh_json(args: list[str], payload: dict | None = None) -> dict:
    cmd = ["gh", "api", *args]
    tmp_path: Path | None = None
    try:
        if payload is not None:
            fd, name = tempfile.mkstemp(prefix="vp_gh_", suffix=".json")
            tmp_path = Path(name)
            with open(fd, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, ensure_ascii=False)
            cmd.extend(["--input", str(tmp_path)])
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print(f"gh api failed ({args}): {res.stderr.strip() or res.stdout.strip()}", file=sys.stderr)
            raise subprocess.CalledProcessError(res.returncode, cmd, output=res.stdout, stderr=res.stderr)
        return json.loads(res.stdout)
    finally:
        if tmp_path and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def _git_blob_sha(raw: bytes) -> str:
    return hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()


def _is_binary(raw: bytes) -> bool:
    return b"\0" in raw


def _normalize_lf(raw: bytes) -> bytes:
    return raw if _is_binary(raw) else raw.replace(b"\r\n", b"\n")


def _collect_local_files() -> dict[str, Path]:
    files: dict[str, Path] = {}
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        if _is_ignored_file(rel):
            continue
        files[rel.as_posix()] = p
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description="Diff and deploy workspace to GitHub via gh api.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true", help="Print diff vs remote main without pushing.")
    mode.add_argument("--push", action="store_true", help="Create commit and fast-forward remote main.")
    parser.add_argument("-m", "--message", default="", help="Commit message (required with --push).")
    args = parser.parse_args()

    if args.push and not args.message.strip():
        print("Error: --push requires a non-empty -m/--message.", file=sys.stderr)
        return 2

    ref = _gh_json([f"repos/{REPO}/git/ref/heads/{BRANCH}"])
    base_commit_sha = ref["object"]["sha"]
    commit = _gh_json([f"repos/{REPO}/git/commits/{base_commit_sha}"])
    base_tree_sha = commit["tree"]["sha"]
    tree_data = _gh_json([f"repos/{REPO}/git/trees/{base_tree_sha}?recursive=1"])

    remote_blobs = {
        item["path"]: (item["sha"], item["mode"])
        for item in tree_data["tree"]
        if item["type"] == "blob"
    }
    local_files = _collect_local_files()

    added, modified, deleted = [], [], []
    for path, p in sorted(local_files.items()):
        raw = p.read_bytes()
        sha_raw = _git_blob_sha(raw)
        sha_lf = _git_blob_sha(_normalize_lf(raw))
        if path not in remote_blobs:
            added.append(path)
        else:
            rsha, _ = remote_blobs[path]
            if rsha != sha_raw and rsha != sha_lf:
                modified.append(path)
    for path in sorted(remote_blobs):
        if path not in local_files:
            deleted.append(path)

    print(f"BASE_COMMIT : {base_commit_sha}")
    print(f"ADDED   ({len(added)}): {added}")
    print(f"MODIFIED({len(modified)}): {modified}")
    print(f"DELETED ({len(deleted)}): {deleted}")

    if not (added or modified or deleted):
        print("No local changes compared to remote main.")
        return 0
    if args.dry_run:
        return 0

    tree_entries = []
    bin_count = 0
    for path in added + modified:
        raw = local_files[path].read_bytes()
        mode_str = remote_blobs[path][1] if path in remote_blobs else "100644"
        if _is_binary(raw):
            bin_count += 1
            blob = _gh_json(
                ["--method", "POST", f"repos/{REPO}/git/blobs"],
                {"content": base64.b64encode(raw).decode("ascii"), "encoding": "base64"},
            )
            tree_entries.append({"path": path, "mode": mode_str, "type": "blob", "sha": blob["sha"]})
        else:
            text_bytes = _normalize_lf(raw)
            if len(text_bytes) > 10_000:
                blob = _gh_json(
                    ["--method", "POST", f"repos/{REPO}/git/blobs"],
                    {"content": text_bytes.decode("utf-8"), "encoding": "utf-8"},
                )
                tree_entries.append({"path": path, "mode": mode_str, "type": "blob", "sha": blob["sha"]})
            else:
                tree_entries.append(
                    {"path": path, "mode": mode_str, "type": "blob", "content": text_bytes.decode("utf-8")}
                )
    for path in deleted:
        tree_entries.append({"path": path, "mode": remote_blobs[path][1], "type": "blob", "sha": None})

    new_tree = _gh_json(
        ["--method", "POST", f"repos/{REPO}/git/trees"],
        {"base_tree": base_tree_sha, "tree": tree_entries},
    )
    new_commit = _gh_json(
        ["--method", "POST", f"repos/{REPO}/git/commits"],
        {"message": args.message.strip(), "tree": new_tree["sha"], "parents": [base_commit_sha]},
    )
    updated_ref = _gh_json(
        ["--method", "PATCH", f"repos/{REPO}/git/refs/heads/{BRANCH}"],
        {"sha": new_commit["sha"], "force": False},
    )
    print(
        f"PUSHED {updated_ref['object']['sha']} ({len(tree_entries)} entries, {bin_count} binary blobs)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
