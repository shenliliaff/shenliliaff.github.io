#!/usr/bin/env python3
"""Evaluate auto-merge eligibility gates for hot-ranking PRs (Phase 2).

Gates enforced before GitHub App auto-merge:
  Gate 1: PR comes from the same repository (not an external fork) and author is allowlisted.
  Gate 2: Changed files are strictly non-empty and ONLY match `data/hot/YYYY-MM.json`.
  Gate 3-5: Delegated to `scripts/validate-hot.py --check-diff <base> --max-new <N> [--check-urls]`
            (schema valid, append-only no deletes/edits, strictly 5 keyPoints, no homepage precision,
             max new items cap, and live HTTPS sourceUrls).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
HOT_FILE_RE = re.compile(r"^data/hot/\d{4}-\d{2}\.json$")
DEFAULT_ALLOWED_AUTHORS = frozenset({
    "shenliliaff",
    "fengskb-hot-automerge[bot]",
    "github-actions[bot]",
})


def evaluate_pr_scope(
    changed_files: list[str],
    author: str,
    same_repo: bool,
    allowed_authors: frozenset[str] = DEFAULT_ALLOWED_AUTHORS,
) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    if not same_repo:
        reasons.append("Gate 1 failed: PR head is from an external fork (auto-merge disallowed)")
    if author not in allowed_authors:
        reasons.append(f"Gate 1 failed: PR author {author!r} is not in allowlist {sorted(allowed_authors)}")
    if not changed_files:
        reasons.append("Gate 2 failed: no changed files detected")
    non_hot = [f for f in changed_files if not HOT_FILE_RE.fullmatch(f)]
    if non_hot:
        reasons.append(
            "Gate 2 failed: PR touches files outside data/hot/YYYY-MM.json "
            f"(not eligible for hot-only auto-merge): {non_hot[:10]}"
        )
    return len(reasons) == 0, reasons


def get_changed_files(base_ref: str, head_ref: str = "HEAD") -> list[str]:
    out = subprocess.check_output(
        ["git", "diff", "--name-only", f"{base_ref}...{head_ref}"],
        cwd=str(REPO_ROOT),
        text=True,
    )
    return [line.strip() for line in out.splitlines() if line.strip()]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base-ref", required=True, help="Base git ref (e.g. origin/main)")
    ap.add_argument("--head-ref", default="HEAD", help="Head git ref")
    ap.add_argument("--author", required=True, help="PR author login")
    ap.add_argument("--same-repo", action="store_true", help="True if PR head repo equals base repo")
    ap.add_argument("--allowed-authors", default="", help="Optional comma-separated extra allowed authors")
    ap.add_argument("--max-new", type=int, default=10)
    ap.add_argument("--check-urls", action="store_true")
    ap.add_argument("--json-out", type=Path, help="Optional path to write JSON gate report")
    args = ap.parse_args(argv)

    allowed = set(DEFAULT_ALLOWED_AUTHORS)
    for extra in args.allowed_authors.split(","):
        if extra.strip():
            allowed.add(extra.strip())

    changed_files = get_changed_files(args.base_ref, args.head_ref)
    eligible, reasons = evaluate_pr_scope(
        changed_files=changed_files,
        author=args.author,
        same_repo=args.same_repo,
        allowed_authors=frozenset(allowed),
    )

    if eligible:
        cmd = [
            sys.executable,
            str(REPO_ROOT / "scripts" / "validate-hot.py"),
            "--check-diff",
            args.base_ref,
            "--max-new",
            str(args.max_new),
        ]
        if args.check_urls:
            cmd.append("--check-urls")
        proc = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True)
        if proc.stdout:
            print(proc.stdout.strip())
        if proc.returncode != 0:
            eligible = False
            reasons.append("Gate 3-5 failed: validate-hot.py reported errors")
            if proc.stderr:
                reasons.extend(line for line in proc.stderr.strip().splitlines() if line)

    report = {
        "eligible": eligible,
        "author": args.author,
        "sameRepo": args.same_repo,
        "changedFiles": changed_files,
        "reasons": reasons,
    }
    if args.json_out:
        args.json_out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if eligible:
        print(f"[hot-pr-gates] PASS: {len(changed_files)} monthly hot file(s) eligible for auto-merge.")
        return 0

    print("[hot-pr-gates] NOT ELIGIBLE for auto-merge:", file=sys.stderr)
    for r in reasons:
        print(f"  - {r}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
