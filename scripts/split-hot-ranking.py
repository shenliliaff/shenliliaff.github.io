#!/usr/bin/env python3
"""Losslessly split legacy docs/.vuepress/data/hot-ranking.ts into data/hot/YYYY-MM.json.

Reusable during Phase 2.5 Cutover to sync any new items pushed to `main` before merging:
    python3 scripts/split-hot-ranking.py --git-ref origin/main
    python3 scripts/split-hot-ranking.py --file docs/.vuepress/data/hot-ranking.ts
"""

from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import subprocess
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TS_REL = "docs/.vuepress/data/hot-ranking.ts"


def ts_array_to_json(ts_src: str) -> list[dict]:
    marker = "export const hotRanking: HotItem[] = "
    idx = ts_src.index(marker) + len(marker)
    s = ts_src[idx:]
    n = len(s)

    out: list[str] = []
    i = 0
    depth = 0
    started = False

    while i < n:
        ch = s[i]
        if ch == '"':
            j = i + 1
            while j < n:
                if s[j] == "\\":
                    j += 2
                    continue
                if s[j] == '"':
                    j += 1
                    break
                j += 1
            out.append(s[i:j])
            i = j
            continue
        if ch == "'":
            j = i + 1
            buf = ['"']
            while j < n:
                c = s[j]
                if c == "\\":
                    nxt = s[j + 1] if j + 1 < n else ""
                    if nxt == "'":
                        buf.append("'")
                    elif nxt == '"':
                        buf.append('\\"')
                    else:
                        buf.append("\\" + nxt)
                    j += 2
                    continue
                if c == '"':
                    buf.append('\\"')
                    j += 1
                    continue
                if c == "'":
                    j += 1
                    break
                buf.append(c)
                j += 1
            buf.append('"')
            out.append("".join(buf))
            i = j
            continue
        if ch == "/" and i + 1 < n and s[i + 1] == "/":
            nl = s.find("\n", i)
            i = n if nl == -1 else nl
            continue
        if ch == "/" and i + 1 < n and s[i + 1] == "*":
            end = s.find("*/", i + 2)
            i = n if end == -1 else end + 2
            continue

        if ch == "[":
            started = True
            depth += 1
            out.append(ch)
            i += 1
            continue
        if ch == "]":
            depth -= 1
            out.append(ch)
            i += 1
            if started and depth == 0:
                break
            continue
        if ch in "{},:":
            out.append(ch)
            i += 1
            continue
        if ch.isspace():
            out.append(ch)
            i += 1
            continue

        m = re.match(r"[A-Za-z_$][A-Za-z0-9_$]*", s[i:])
        if m:
            word = m.group(0)
            after = i + len(word)
            k = after
            while k < n and s[k].isspace():
                k += 1
            if k < n and s[k] == ":":
                out.append(f'"{word}"')
            else:
                out.append(word)
            i = after
            continue

        m_num = re.match(r"-?\d+(?:\.\d+)?", s[i:])
        if m_num:
            out.append(m_num.group(0))
            i += len(m_num.group(0))
            continue
        raise ValueError(f"Unexpected char {ch!r} near: {s[max(0, i-20):i+20]!r}")

    text = "".join(out)
    cleaned: list[str] = []
    i = 0
    m = len(text)
    while i < m:
        ch = text[i]
        if ch == '"':
            j = i + 1
            while j < m:
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == '"':
                    j += 1
                    break
                j += 1
            cleaned.append(text[i:j])
            i = j
            continue
        if ch == ",":
            k = i + 1
            while k < m and text[k].isspace():
                k += 1
            if k < m and text[k] in "}]":
                i += 1
                continue
        cleaned.append(ch)
        i += 1

    return json.loads("".join(cleaned))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Split legacy hot-ranking.ts into monthly JSON files")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--file", help="Path to legacy hot-ranking.ts")
    group.add_argument("--git-ref", help="Git ref to read legacy hot-ranking.ts from (e.g. origin/main)")
    parser.add_argument("--out-dir", default=str(REPO_ROOT / "data" / "hot"))
    args = parser.parse_args(argv)

    if args.git_ref:
        proc = subprocess.run(
            ["git", "show", f"{args.git_ref}:{DEFAULT_TS_REL}"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        ts_src = proc.stdout
    else:
        ts_src = Path(args.file).read_text(encoding="utf-8")

    items = ts_array_to_json(ts_src)
    print(f"Parsed {len(items)} hot-ranking items.")

    by_month: dict[str, list[dict]] = defaultdict(list)
    seen_ids: set[str] = set()
    for item in items:
        item_id = item["id"]
        if item_id in seen_ids:
            raise ValueError(f"Duplicate id: {item_id}")
        seen_ids.add(item_id)
        month = item["date"][:7]
        if not re.fullmatch(r"\d{4}-\d{2}", month):
            raise ValueError(f"Invalid date: {item['date']}")
        by_month[month].append(item)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for month, month_items in sorted(by_month.items()):
        month_items.sort(key=lambda x: (x["date"], x["heat"], x["id"]), reverse=True)
        out_path = out_dir / f"{month}.json"
        out_path.write_text(json.dumps(month_items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"  wrote {out_path.relative_to(REPO_ROOT)}: {len(month_items)} items ({out_path.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
