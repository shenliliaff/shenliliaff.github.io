"""Unified cross-platform CLI for fengsKB content production pipeline.

Usage:
    python3 -m pipeline media search --query "smartphone payment" --topic wallet
    python3 -m pipeline media fetch --job jobs/example-2027-01-01-jd-joyai-xhs.json
    python3 -m pipeline media qc --video path/to/clip.mp4
    python3 -m pipeline bgm generate --out video/out/test-bgm.mp3 --mood tech --seed 20270101
    python3 -m pipeline cover process-inbox
    python3 -m pipeline cover process-local --src raw.png --name 2027-01-02-cover
    python3 -m pipeline job validate jobs/example-2027-01-01-jd-joyai-xhs.json
"""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import sys
import tempfile

from pipeline.audio.bgm import resolve_bgm
from pipeline.config import (
    MAX_DARK_PIXEL_RATIO,
    MIN_ACCEPTABLE_WIDTH,
    MIN_BRIGHTNESS_MEAN,
    QUOTA_EXIT_CODE,
    QuotaExceededError,
    VIDEO_ROOT,
)
from pipeline.cover.inbox import process_drive_inbox, process_local_cover
from pipeline.media_sources import DEFAULT_SOURCE_ORDER, download_candidate, search_sources
from pipeline.media_sources.mixkit import build_candidate as build_mixkit_candidate
from pipeline.qc.history import MediaHistory
from pipeline.qc.video_qc import evaluate_clip

REQUIRED_JOB_KEYS = {"slug", "date", "platform", "topic", "title", "media", "bgm", "narration"}
VALID_PLATFORMS = {"xhs", "dy", "bili"}
VALID_TOPICS = {"wallet", "ai-tech", "workplace", "privacy"}
VALID_MOODS = {"alert", "tech", "daily", "deep"}


def load_and_validate_job(path: Path) -> tuple[dict, list[str]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    errors: list[str] = []
    if not isinstance(raw, dict):
        return {}, ["Job root must be a JSON object"]
    missing = REQUIRED_JOB_KEYS - set(raw.keys())
    if missing:
        errors.append(f"Missing required keys: {sorted(missing)}")
    if raw.get("platform") not in VALID_PLATFORMS:
        errors.append(f"Invalid platform: {raw.get('platform')!r}")
    if raw.get("topic") not in VALID_TOPICS:
        errors.append(f"Invalid topic: {raw.get('topic')!r}")
    bgm = raw.get("bgm") or {}
    if bgm.get("mood") not in VALID_MOODS:
        errors.append(f"Invalid bgm.mood: {bgm.get('mood')!r}")
    slots = (raw.get("media") or {}).get("slots") or []
    if not isinstance(slots, list) or not (3 <= len(slots) <= 6):
        errors.append(f"media.slots must have 3..6 items, got {len(slots) if isinstance(slots, list) else type(slots).__name__}")
    for i, slot in enumerate(slots):
        for req in ("name", "query", "sceneType"):
            if not isinstance(slot, dict) or not str(slot.get(req, "")).strip():
                errors.append(f"media.slots[{i}] missing '{req}'")
    nar = raw.get("narration") or {}
    sents = nar.get("sentences") or []
    if not isinstance(sents, list) or not (6 <= len(sents) <= 14):
        errors.append(f"narration.sentences must have 6..14 items, got {len(sents) if isinstance(sents, list) else 0}")
    return raw, errors


def _cmd_media_search(args: argparse.Namespace) -> int:
    sources = args.sources.split(",") if args.sources else DEFAULT_SOURCE_ORDER
    cands = search_sources(
        query=args.query,
        sources=sources,
        topic=args.topic,
        orientation=args.orientation,
        per_source=args.per_source,
    )
    print(json.dumps([c.to_dict() for c in cands], ensure_ascii=False, indent=2))
    return 0


def _cmd_media_qc(args: argparse.Namespace) -> int:
    report = evaluate_clip(
        Path(args.video),
        min_width=args.min_width,
        min_brightness=args.min_brightness,
        max_dark_ratio=args.max_dark_ratio,
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 1


def _cmd_media_fetch(args: argparse.Namespace) -> int:
    job, errs = load_and_validate_job(Path(args.job))
    if errs:
        print("Invalid job:", errs, file=sys.stderr)
        return 2

    slug = job["slug"]
    batch = job.get("batch", "r1")
    run_date = job["date"]
    as_of = date.fromisoformat(run_date)
    media_cfg = job["media"]
    out_dir = Path(args.out_dir) if args.out_dir else (VIDEO_ROOT / "public" / "media" / f"clips-{slug}" / batch)
    out_dir.mkdir(parents=True, exist_ok=True)

    history = MediaHistory()
    selected: list[dict] = []
    gaps: list[dict] = []
    used_scenes_in_batch: set[str] = set()
    used_ids_in_batch: set[str] = set()

    for slot in media_cfg["slots"]:
        name = slot["name"]
        scene_type = slot["sceneType"]
        if scene_type in used_scenes_in_batch:
            gaps.append({"slot": name, "reason": f"duplicate sceneType in same batch: {scene_type}"})
            continue

        if slot.get("mixkitId") and slot.get("mixkitSlug"):
            candidates = [build_mixkit_candidate(slot["mixkitSlug"], int(slot["mixkitId"]))]
        else:
            candidates = search_sources(
                query=slot["query"],
                sources=slot.get("sources") or DEFAULT_SOURCE_ORDER,
                topic=job["topic"],
                orientation=media_cfg.get("orientation", "portrait"),
                per_source=5,
            )

        winner = None
        reject_reasons: list[str] = []
        with tempfile.TemporaryDirectory() as tmp:
            for idx, cand in enumerate(candidates):
                if cand.asset_id in used_ids_in_batch:
                    continue
                ok_pre, reason_pre = history.check_allowed(
                    cand.asset_id,
                    scene_type=scene_type,
                    as_of=as_of,
                    allow_reuse_after_window=cand.source in ("flow-clips", "self-shot"),
                )
                if not ok_pre:
                    reject_reasons.append(f"{cand.asset_id}: {reason_pre}")
                    continue

                tmp_file = Path(tmp) / f"cand_{idx}.mp4"
                try:
                    _, dl_url = download_candidate(cand, tmp_file)
                    qc = evaluate_clip(
                        tmp_file,
                        min_width=int(media_cfg.get("minWidth", MIN_ACCEPTABLE_WIDTH)),
                        min_brightness=float(media_cfg.get("minBrightness", MIN_BRIGHTNESS_MEAN)),
                        max_dark_ratio=float(media_cfg.get("maxDarkRatio", MAX_DARK_PIXEL_RATIO)),
                    )
                except QuotaExceededError:
                    raise
                except Exception as exc:
                    reject_reasons.append(f"{cand.asset_id}: download/qc error ({exc})")
                    continue

                if not qc["passed"]:
                    reject_reasons.append(f"{cand.asset_id}: {', '.join(qc['reasons'])}")
                    continue

                ok_vis, reason_vis = history.check_allowed(
                    cand.asset_id,
                    scene_type=scene_type,
                    dhash=qc["dhash"],
                    as_of=as_of,
                    allow_reuse_after_window=cand.source in ("flow-clips", "self-shot"),
                )
                if not ok_vis:
                    reject_reasons.append(f"{cand.asset_id}: {reason_vis}")
                    continue

                dest = out_dir / f"{name}.mp4"
                dest.write_bytes(tmp_file.read_bytes())
                sha = hashlib.sha256(dest.read_bytes()).hexdigest()
                winner = {
                    "file": dest.name,
                    "source": cand.source,
                    "assetId": cand.asset_id,
                    "sceneType": scene_type,
                    "title": cand.title,
                    "pageUrl": cand.page_url,
                    "downloadUrl": dl_url,
                    "license": cand.license_name,
                    "sha256": sha,
                    **qc,
                }
                used_scenes_in_batch.add(scene_type)
                used_ids_in_batch.add(cand.asset_id)
                if args.record_history:
                    history.record(
                        run_date=run_date,
                        slug=slug,
                        platform=job["platform"],
                        source=cand.source,
                        asset_id=cand.asset_id,
                        scene_type=scene_type,
                        dhash=qc["dhash"],
                        tone=qc["tone"],
                        brightness=qc["brightnessMean"],
                    )
                break

        if winner:
            selected.append(winner)
        else:
            gaps.append({"slot": name, "query": slot["query"], "rejects": reject_reasons[:5]})

    manifest = {
        "slug": slug,
        "date": run_date,
        "platform": job["platform"],
        "selected": selected,
        "gaps": gaps,
    }
    (out_dir / "candidates.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.record_history and selected:
        history.save()

    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    # Rule 16: never deliver padded low-quality videos; fail loudly if any slot has a gap
    return 0 if not gaps else 3


def _cmd_bgm_generate(args: argparse.Namespace) -> int:
    info = resolve_bgm(
        dest=Path(args.out),
        mood=args.mood,
        provider=args.provider,
        bpm=args.bpm,
        transpose=args.transpose,
        bars=args.bars,
        seed=args.seed,
    )
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0


def _cmd_cover(args: argparse.Namespace) -> int:
    if args.cover_cmd == "process-inbox":
        results = process_drive_inbox(include_wechat=not args.no_wechat)
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return 0
    wechat_dir = Path(args.wechat_out) if args.wechat_out else None
    result = process_local_cover(Path(args.src), blog_name=args.name, wechat_out_dir=wechat_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def _cmd_job_validate(args: argparse.Namespace) -> int:
    job, errs = load_and_validate_job(Path(args.job))
    if errs:
        print(f"[job-validate] FAILED ({len(errs)} error(s)):", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print(f"[job-validate] OK: {job['slug']} ({job['platform']}, {len(job['media']['slots'])} slots, mood={job['bgm']['mood']})")
    return 0


from pipeline.render.delivery import build_delivery_bundle, upload_delivery_bundle
from pipeline.render.job_runner import run_video_job
from pipeline.render.profiles import get_profile
from pipeline.wechat.validator import upload_wechat_bundle, validate_wechat_bundle


def _cmd_render_run(args: argparse.Namespace) -> int:
    job_path = Path(args.job)
    job, errs = load_and_validate_job(job_path)
    if errs:
        print("Invalid job:", errs, file=sys.stderr)
        return 2
    result = run_video_job(
        job_path=job_path,
        job=job,
        upload=args.upload,
        record_history=args.record_history,
        strict_duration=args.strict_duration,
        crf=args.crf,
        concurrency=args.concurrency,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def _cmd_deliver(args: argparse.Namespace) -> int:
    job, errs = load_and_validate_job(Path(args.job))
    if errs:
        print("Invalid job:", errs, file=sys.stderr)
        return 2
    out_root = Path(args.out_root) if args.out_root else None
    manifest = build_delivery_bundle(
        job=job,
        out_root=out_root,
        video_file=Path(args.video) if args.video else None,
        blog_cover=Path(args.blog_cover) if args.blog_cover else None,
        wechat_cover=Path(args.wechat_cover) if args.wechat_cover else None,
    )
    if args.deliver_cmd == "upload":
        prof = get_profile(job["platform"])
        remote = upload_delivery_bundle(Path(manifest["bundleDir"]), job["date"], f"{prof.file_prefix}-{job['slug']}")
        manifest["uploadedTo"] = remote
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


def _cmd_wechat(args: argparse.Namespace) -> int:
    bundle_dir = Path(args.dir)
    report = validate_wechat_bundle(bundle_dir)
    if not report["passed"]:
        print(json.dumps(report, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1
    if args.wechat_cmd == "deliver":
        report["uploadedTo"] = upload_wechat_bundle(bundle_dir, run_date=args.date or None, slug=args.slug or None)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python3 -m pipeline", description=__doc__)
    sub = parser.add_subparsers(dest="group", required=True)

    # media
    p_media = sub.add_parser("media", help="7-source media discovery, fetch, and QC")
    m_sub = p_media.add_subparsers(dest="media_cmd", required=True)

    p_ms = m_sub.add_parser("search", help="Search candidates across the 7 free sources")
    p_ms.add_argument("--query", required=True)
    p_ms.add_argument("--topic", choices=sorted(VALID_TOPICS), default=None)
    p_ms.add_argument("--orientation", choices=("portrait", "landscape", "any"), default="portrait")
    p_ms.add_argument("--sources", help="Comma-separated source subset")
    p_ms.add_argument("--per-source", type=int, default=5)
    p_ms.set_defaults(func=_cmd_media_search)

    p_mq = m_sub.add_parser("qc", help="Run hard brightness/resolution/dHash QC on a video file")
    p_mq.add_argument("--video", required=True)
    p_mq.add_argument("--min-width", type=int, default=MIN_ACCEPTABLE_WIDTH)
    p_mq.add_argument("--min-brightness", type=float, default=MIN_BRIGHTNESS_MEAN)
    p_mq.add_argument("--max-dark-ratio", type=float, default=MAX_DARK_PIXEL_RATIO)
    p_mq.set_defaults(func=_cmd_media_qc)

    p_mf = m_sub.add_parser("fetch", help="Fetch and QC all media slots defined in a job JSON")
    p_mf.add_argument("--job", required=True)
    p_mf.add_argument("--out-dir", default="")
    p_mf.add_argument("--record-history", action="store_true", help="Record selected clips in data/media-history.json")
    p_mf.set_defaults(func=_cmd_media_fetch)

    # bgm
    p_bgm = sub.add_parser("bgm", help="Unified parameterized BGM engine")
    b_sub = p_bgm.add_subparsers(dest="bgm_cmd", required=True)
    p_bg = b_sub.add_parser("generate", help="Pick from Drive bgm-pool or synthesize deterministic BGM")
    p_bg.add_argument("--out", required=True)
    p_bg.add_argument("--mood", choices=sorted(VALID_MOODS), default="tech")
    p_bg.add_argument("--provider", choices=("pool-or-synth", "pool", "synth"), default="pool-or-synth")
    p_bg.add_argument("--bpm", type=float, default=None)
    p_bg.add_argument("--transpose", type=int, default=None)
    p_bg.add_argument("--bars", type=int, default=16)
    p_bg.add_argument("--seed", type=int, default=20270101)
    p_bg.set_defaults(func=_cmd_bgm_generate)

    # cover
    p_cov = sub.add_parser("cover", help="Process manual Nano Banana covers from Drive inbox or local file")
    c_sub = p_cov.add_subparsers(dest="cover_cmd", required=True)
    p_ci = c_sub.add_parser("process-inbox", help="Download and convert all covers in gdrive:fengsKB-inbox/covers/")
    p_ci.add_argument("--no-wechat", action="store_true")
    p_ci.set_defaults(func=_cmd_cover)

    p_cl = c_sub.add_parser("process-local", help="Convert a local raw cover into blog WebP + optional WeChat PNG")
    p_cl.add_argument("--src", required=True)
    p_cl.add_argument("--name", default=None)
    p_cl.add_argument("--wechat-out", default="")
    p_cl.set_defaults(func=_cmd_cover)

    # job
    p_job = sub.add_parser("job", help="Video job specification utilities")
    j_sub = p_job.add_subparsers(dest="job_cmd", required=True)
    p_jv = j_sub.add_parser("validate", help="Validate a job JSON file")
    p_jv.add_argument("job")
    p_jv.set_defaults(func=_cmd_job_validate)

    # render
    p_ren = sub.add_parser("render", help="End-to-end cloud video rendering from a job JSON")
    r_sub = p_ren.add_subparsers(dest="render_cmd", required=True)
    p_rr = r_sub.add_parser("run", help="Fetch footage, synthesize TTS + BGM, render MP4, and optionally upload to Drive")
    p_rr.add_argument("--job", required=True)
    p_rr.add_argument("--upload", action="store_true")
    p_rr.add_argument("--record-history", action="store_true")
    p_rr.add_argument("--strict-duration", action="store_true", help="Fail if narration falls outside platform golden window")
    p_rr.add_argument("--crf", type=int, default=20)
    p_rr.add_argument("--concurrency", type=int, default=2)
    p_rr.set_defaults(func=_cmd_render_run)

    # deliver
    p_del = sub.add_parser("deliver", help="Assemble standardized publishing bundle and upload to Google Drive")
    d_sub = p_del.add_subparsers(dest="deliver_cmd", required=True)
    for sub_name, help_text in (
        ("build", "Assemble local platform companion MD, README-copy.txt, and media bundle"),
        ("upload", "Assemble bundle and upload directly to gdrive:fengsKB-publish/<date>/<prefix>-<slug>/"),
    ):
        p_d = d_sub.add_parser(sub_name, help=help_text)
        p_d.add_argument("--job", required=True)
        p_d.add_argument("--video", default="")
        p_d.add_argument("--blog-cover", default="")
        p_d.add_argument("--wechat-cover", default="")
        p_d.add_argument("--out-root", default="")
        p_d.set_defaults(func=_cmd_deliver)

    # wechat
    p_wc = sub.add_parser("wechat", help="Validate WeChat Official Account deliverables and upload to Google Drive")
    w_sub = p_wc.add_subparsers(dest="wechat_cmd", required=True)
    for sub_name, help_text in (
        ("validate", "Validate pure UTF-8 Markdown, 3-6 H2 headings, <=120-char summary, and cover.png"),
        ("deliver", "Validate and upload WeChat bundle to gdrive:fengsKB-publish/<date>/wechat-<slug>/"),
    ):
        p_w = w_sub.add_parser(sub_name, help=help_text)
        p_w.add_argument("--dir", required=True, help="Path to output/wechat/<YYYY-MM-DD>-<slug>/")
        p_w.add_argument("--date", default="")
        p_w.add_argument("--slug", default="")
        p_w.set_defaults(func=_cmd_wechat)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except QuotaExceededError as exc:
        print(f"\n{exc}\nAction required: task halted per Rule D9 (zero overage). Notify user.\n", file=sys.stderr)
        return QUOTA_EXIT_CODE


if __name__ == "__main__":
    raise SystemExit(main())
