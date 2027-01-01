#!/usr/bin/env python3
"""Validate monthly hot-ranking JSON files in data/hot/YYYY-MM.json.

Pure Python 3.9+ stdlib. Supports two modes:
  1. Full repository integrity check (default): validates schema, types, date/filename match,
     and global ID uniqueness across all data/hot/*.json files.
  2. Auto-merge diff gate (`--check-diff <base_ref>`): enforces Phase 2 append-only gates:
     - No deleted or modified historical entries
     - Newly added entries must have `precision != "homepage"` and exactly 5 `keyPoints`
     - Newly added count <= `--max-new` (default 10)
     - Optional `--check-urls` HTTP 2xx/3xx liveness probe for newly added `sourceUrl`s
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import urllib.error
import urllib.request

REPO_ROOT = Path(__file__).resolve().parent.parent
HOT_DIR = REPO_ROOT / "data" / "hot"

VALID_CATEGORIES = {
    "模型发布",
    "产品发布",
    "安全对齐",
    "硬件航天",
    "行业动态",
    "学术公益",
    "开源项目",
}
VALID_AUTHORITIES = {"official", "verified"}
VALID_PRECISIONS = {"exact", "section", "homepage"}
ALLOWED_KEYS = {
    "id", "title", "summary", "keyPoints", "org", "category", "date",
    "heat", "authority", "precision", "sourceName", "sourceUrl", "refs", "article",
}
REQUIRED_KEYS = {
    "id", "title", "summary", "org", "category", "date",
    "heat", "authority", "precision", "sourceName", "sourceUrl",
}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MONTH_FILE_RE = re.compile(r"^\d{4}-\d{2}\.json$")
URL_RE = re.compile(r"^https?://\S+$")


def validate_item(item: object, expected_month: str, strict_new: bool = False) -> list[str]:
    errors: list[str] = []
    if not isinstance(item, dict):
        return [f"Item must be an object, got {type(item).__name__}"]

    item_id = item.get("id", "<missing-id>")
    missing = REQUIRED_KEYS - set(item.keys())
    if missing:
        errors.append(f"[{item_id}] Missing required keys: {sorted(missing)}")
    extra = set(item.keys()) - ALLOWED_KEYS
    if extra:
        errors.append(f"[{item_id}] Unexpected keys: {sorted(extra)}")

    for k in ("id", "title", "summary", "org", "sourceName", "sourceUrl"):
        v = item.get(k)
        if not isinstance(v, str) or not v.strip():
            errors.append(f"[{item_id}] Field '{k}' must be a non-empty string")

    date = item.get("date")
    if not isinstance(date, str) or not DATE_RE.match(date):
        errors.append(f"[{item_id}] Invalid date: {date!r}")
    elif date[:7] != expected_month:
        errors.append(f"[{item_id}] Date {date} does not match file month {expected_month}")

    heat = item.get("heat")
    if not isinstance(heat, (int, float)) or isinstance(heat, bool) or not (1 <= heat <= 100):
        errors.append(f"[{item_id}] Field 'heat' must be a number in [1, 100], got {heat!r}")

    if item.get("category") not in VALID_CATEGORIES:
        errors.append(f"[{item_id}] Invalid category: {item.get('category')!r}")
    if item.get("authority") not in VALID_AUTHORITIES:
        errors.append(f"[{item_id}] Invalid authority: {item.get('authority')!r}")
    if item.get("precision") not in VALID_PRECISIONS:
        errors.append(f"[{item_id}] Invalid precision: {item.get('precision')!r}")

    src_url = item.get("sourceUrl", "")
    if isinstance(src_url, str) and not URL_RE.match(src_url):
        errors.append(f"[{item_id}] Invalid sourceUrl: {src_url!r}")

    kp = item.get("keyPoints")
    if kp is not None:
        if not isinstance(kp, list) or not all(isinstance(x, str) and x.strip() for x in kp):
            errors.append(f"[{item_id}] keyPoints must be a list of non-empty strings")
        elif len(kp) == 0:
            errors.append(f"[{item_id}] keyPoints must not be empty")

    if strict_new:
        if item.get("precision") == "homepage":
            errors.append(f"[{item_id}] New auto-merge item cannot use precision='homepage'")
        if not isinstance(kp, list) or len(kp) != 5:
            errors.append(f"[{item_id}] New auto-merge item must have exactly 5 keyPoints")

    refs = item.get("refs")
    if refs is not None:
        if not isinstance(refs, list):
            errors.append(f"[{item_id}] refs must be a list")
        else:
            for r in refs:
                if not isinstance(r, dict) or not isinstance(r.get("name"), str) or not URL_RE.match(str(r.get("url", ""))):
                    errors.append(f"[{item_id}] Invalid ref entry: {r!r}")

    article = item.get("article")
    if article is not None:
        if not isinstance(article, str) or not article.strip():
            errors.append(f"[{item_id}] Invalid article link: {article!r}")
        elif strict_new and not article.endswith(".html"):
            errors.append(f"[{item_id}] New item article link must end with .html: {article!r}")
        elif not (article.endswith(".html") or article.endswith(".md")):
            errors.append(f"[{item_id}] Invalid article link: {article!r}")

    return errors


def load_all_hot_items(hot_dir: Path = HOT_DIR) -> tuple[dict[str, dict], list[str]]:
    errors: list[str] = []
    by_id: dict[str, dict] = {}
    if not hot_dir.is_dir():
        return by_id, [f"Hot directory missing: {hot_dir}"]

    files = sorted(hot_dir.glob("*.json"))
    if not files:
        return by_id, [f"No monthly JSON files found in {hot_dir}"]

    for path in files:
        if not MONTH_FILE_RE.match(path.name):
            errors.append(f"Unexpected filename in {hot_dir}: {path.name} (expected YYYY-MM.json)")
            continue
        expected_month = path.stem
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{path.name}: invalid JSON ({exc})")
            continue
        if not isinstance(data, list):
            errors.append(f"{path.name}: top-level value must be a JSON array")
            continue
        for item in data:
            item_errs = validate_item(item, expected_month)
            errors.extend(f"{path.name}: {e}" for e in item_errs)
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                item_id = item["id"]
                if item_id in by_id:
                    errors.append(f"{path.name}: duplicate id {item_id!r}")
                else:
                    by_id[item_id] = item
    return by_id, errors


def _load_git_hot_items(base_ref: str) -> dict[str, dict]:
    ls_out = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", base_ref, "data/hot"],
        cwd=str(REPO_ROOT),
        text=True,
    )
    base_items: dict[str, dict] = {}
    for rel in ls_out.splitlines():
        if not rel.endswith(".json"):
            continue
        raw = subprocess.check_output(
            ["git", "show", f"{base_ref}:{rel}"],
            cwd=str(REPO_ROOT),
            text=True,
        )
        for item in json.loads(raw):
            base_items[item["id"]] = item
    return base_items


def _probe_url(url: str, timeout: int = 15) -> tuple[bool, str]:
    headers = {"User-Agent": "Mozilla/5.0 (compatible; fengsKB-hot-validator/1.0)"}
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                code = resp.getcode()
                if 200 <= code < 400:
                    return True, f"HTTP {code}"
                return False, f"HTTP {code}"
        except urllib.error.HTTPError as exc:
            if method == "HEAD" and exc.code in (403, 405):
                continue
            return False, f"HTTP {exc.code}"
        except Exception as exc:
            if method == "HEAD":
                continue
            return False, str(exc)
    return False, "probe failed"


def check_diff_gate(
    current_by_id: dict[str, dict],
    base_by_id: dict[str, dict],
    max_new: int = 10,
    check_urls: bool = False,
) -> tuple[list[dict], list[str]]:
    errors: list[str] = []
    # 1. Append-only: no deletions or mutations of existing items
    for old_id, old_item in base_by_id.items():
        if old_id not in current_by_id:
            errors.append(f"Append-only violation: historical item deleted ({old_id})")
        elif current_by_id[old_id] != old_item:
            errors.append(f"Append-only violation: historical item modified ({old_id})")

    # 2. Strict check on newly added items
    new_items = [item for item_id, item in current_by_id.items() if item_id not in base_by_id]
    if len(new_items) > max_new:
        errors.append(f"Too many new items in single PR: {len(new_items)} > max {max_new}")

    for item in new_items:
        month = item["date"][:7]
        for e in validate_item(item, month, strict_new=True):
            errors.append(f"New item gate: {e}")
        if check_urls:
            ok, detail = _probe_url(item["sourceUrl"])
            if not ok:
                errors.append(f"URL check failed for {item['id']} ({item['sourceUrl']}): {detail}")

    return new_items, errors


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--hot-dir", type=Path, default=HOT_DIR)
    ap.add_argument("--check-diff", metavar="BASE_REF", help="Enforce append-only & strict new-item gates against git ref")
    ap.add_argument("--max-new", type=int, default=10, help="Maximum new items allowed in diff gate")
    ap.add_argument("--check-urls", action="store_true", help="Probe HTTP liveness of newly added sourceUrls")
    args = ap.parse_args()

    by_id, errors = load_all_hot_items(args.hot_dir)
    if args.check_diff and not errors:
        base_by_id = _load_git_hot_items(args.check_diff)
        new_items, diff_errors = check_diff_gate(
            by_id, base_by_id, max_new=args.max_new, check_urls=args.check_urls,
        )
        errors.extend(diff_errors)
        if not errors:
            print(f"[validate-hot] Diff gate OK vs {args.check_diff}: +{len(new_items)} new items (total {len(by_id)})")

    if errors:
        print(f"[validate-hot] FAILED ({len(errors)} error(s)):", file=sys.stderr)
        for e in errors[:50]:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(f"[validate-hot] OK: {len(by_id)} items across {len(list(args.hot_dir.glob('*.json')))} monthly files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
