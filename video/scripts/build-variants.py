"""Build platform-differentiated scripts and randomized variant configs from one base script.

Usage:
    .venv/Scripts/python.exe video/scripts/build-variants.py \
        --base video/scripts/xhs-<slug>.json

The base script MUST contain:
  "variants": {
    "xhs": {"hook": "...", "cta": "...", "title": "..."},
    "dy":  {"hook": "...", "cta": "...", "title": "..."},
    "bili":{"hook": "...", "cta": "...", "title": "..."}
  },
  "statCardCandidates": [{"idx": 2, "big": "...", "label": "..."}, ...]

Outputs (one per platform):
  video/scripts/<prefix>-<slug>.json
  video/src/generated/variant-<slug>-<platform>.json

Variant JSON carries only seed / voice / transitions / statCards / hook / cta.
No series label or on-screen badge is generated: video frames show only the
normal title, narration subtitles and fact-based stat cards.
`--series` is still accepted as a no-op for old automation prompts.

No media is generated; voice-xhs.py must be run on each output script separately.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORMS = {
    "xhs": {"prefix": "xhs", "voice": "zh-CN-XiaoxiaoNeural", "cta_hint": "报数/晒经历"},
    "dy": {"prefix": "dy", "voice": "zh-CN-YunxiNeural", "cta_hint": "二选一打1或2"},
    "bili": {"prefix": "bili", "voice": "zh-CN-XiaoyiNeural", "cta_hint": "投币收藏+深度追问"},
}
TRANSITIONS = ["dissolve", "push-in", "slide-left", "slide-up", "dip-black"]


def stable_seed(base_seed: int, slug: str, platform: str) -> int:
    raw = f"{base_seed}|{slug}|{platform}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(raw).digest()[:4], "big")


def build(base: dict, slug: str, platform: str, cfg: dict) -> tuple[dict, dict]:
    v = base["variants"][platform]
    spec = dict(base)
    spec["title"] = v["title"]
    spec["voice"] = v.get("voice") or cfg["voice"]
    # xhs keeps the original base paths; dy/bili get their own batch directories.
    if platform != "xhs":
        for key in ("audio", "captions", "timeline"):
            if key in spec:
                spec[key] = str(spec[key]).replace(slug, f"{slug}-{platform}")

    body = base["sentences"][1:-1]
    first = {
        "text": v["hook"],
        "rate": v.get("hookRate", "+20%"),
    }
    last = {
        "text": v["cta"],
        "pauseAfterMs": v.get("ctaPauseMs", 480),
        "rate": v.get("ctaRate", "-4%"),
        "pitch": v.get("ctaPitch", "-2Hz"),
    }
    spec["sentences"] = [first, *body, last]

    seed = stable_seed(base.get("seed", 0), slug, platform)
    rng = random.Random(seed)
    transitions = rng.sample(TRANSITIONS, k=len(TRANSITIONS))
    candidates = base.get("statCardCandidates", [])
    n_cards = rng.randint(1, min(3, len(candidates))) if candidates else 0
    picked = rng.sample(candidates, k=n_cards) if n_cards else []
    stat_cards = {int(c["idx"]): {"big": c["big"], "label": c["label"]} for c in picked}

    meta = {
        "slug": slug,
        "platform": platform,
        "seed": seed,
        "transitions": transitions,
        "statCards": stat_cards,
        "voice": spec["voice"],
        "hook": v["hook"],
        "cta": v["cta"],
    }
    return spec, meta


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base", required=True, help="Base script JSON with variants + statCardCandidates")
    ap.add_argument("--series", default="", help="Deprecated no-op: series badges are no longer rendered on video")
    args = ap.parse_args()

    base_path = Path(args.base)
    base = json.loads(base_path.read_text(encoding="utf-8"))
    slug = base.get("slug") or base_path.stem.replace("xhs-", "")
    if "variants" not in base:
        raise SystemExit("[ERROR] base script must contain 'variants' with xhs/dy/bili hook/cta/title")
    for p in PLATFORMS:
        if p not in base["variants"]:
            raise SystemExit(f"[ERROR] variants.{p} missing")

    # --series is accepted but ignored: on-screen series badges are retired.
    for platform, cfg in PLATFORMS.items():
        spec, meta = build(base, slug, platform, cfg)
        out_script = ROOT / "scripts" / f"{cfg['prefix']}-{slug}.json"
        out_meta = ROOT / "src" / "generated" / f"variant-{slug}-{platform}.json"
        out_script.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        out_meta.parent.mkdir(parents=True, exist_ok=True)
        out_meta.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({
            "platform": platform,
            "script": str(out_script),
            "variant": str(out_meta),
            "voice": meta["voice"],
            "transitions": meta["transitions"],
            "statCards": len(meta["statCards"]),
        }, ensure_ascii=False))


if __name__ == "__main__":
    main()
