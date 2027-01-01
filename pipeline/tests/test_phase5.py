"""Phase 5 unit tests: 08:15 4-track candidate scanner, 3-platform video profiles, WeChat validator,
pre-production cover inbox ordering, and refactored 4 platform skills.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import importlib.util
from pathlib import Path
import struct
import tempfile
import unittest
import zlib

from pipeline.cli import load_and_validate_job
from pipeline.config import REPO_ROOT
from pipeline.render.delivery import build_delivery_bundle, render_companion_markdown
from pipeline.render.job_runner import build_remotion_props
from pipeline.render.profiles import (
    MIN_PLAYBACK_RATE,
    allocate_clip_frames,
    normalize_sentences_for_platform,
    output_companion_filename,
    output_video_filename,
)
from pipeline.wechat.validator import validate_wechat_bundle

CST = timezone(timedelta(hours=8))


def _make_png_bytes(width: int, height: int) -> bytes:
    row = b"\x00" + b"\xc8\xa0\x80" * width
    raw = row * height

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 1))
        + chunk(b"IEND", b"")
    )


def _load_candidate_scanner():
    spec = importlib.util.spec_from_file_location(
        "select_daily_candidates", REPO_ROOT / "scripts" / "select-daily-candidates.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


class Phase5FourTrackAndSkillsTest(unittest.TestCase):
    def test_24h_candidate_scanner_reads_real_blog_window(self) -> None:
        mod = _load_candidate_scanner()
        report = mod.scan_window(datetime(2027, 1, 1, 23, 0, tzinfo=CST))
        self.assertEqual(report["today"], "2027-01-01")
        self.assertGreaterEqual(report["windowCount"], 2)
        sel = report["fourTrackSelection"]
        self.assertEqual(set(sel.keys()), {"wechat", "xhs", "dy", "bili"})
        for track in sel.values():
            self.assertIn("relevance3s", track["scores"])
            self.assertIn("reason", track)

        empty = mod.scan_window(datetime(2030, 6, 1, 8, 15, tzinfo=CST))
        self.assertTrue(empty["emptyWindow"])
        self.assertIn("08:30", empty["retryHint"])

    def test_three_platform_profiles_differ_properly(self) -> None:
        # All 3 platform example job specs validate cleanly
        for jf in (
            "example-2027-01-01-jd-joyai-xhs.json",
            "example-2027-01-01-google-gemini-price-dy.json",
            "example-2027-01-01-google-gemini-price-bili.json",
        ):
            _, errs = load_and_validate_job(REPO_ROOT / "jobs" / jf)
            self.assertEqual(errs, [], f"{jf} validation errors: {errs}")

        self.assertEqual(output_video_filename("2027-01-01", "xhs", "demo"), "2027-01-01-xhs-demo.mp4")
        self.assertEqual(output_video_filename("2027-01-01", "dy", "demo"), "2027-01-01-dy-demo.mp4")
        self.assertEqual(output_video_filename("2027-01-01", "bili", "demo"), "2027-01-01-B-demo.mp4")
        self.assertTrue(output_companion_filename("2027-01-01", "xhs", "demo").endswith("交付配套.md"))
        self.assertTrue(output_companion_filename("2027-01-01", "dy", "demo").endswith("发布配套.md"))
        self.assertTrue(output_companion_filename("2027-01-01", "bili", "demo").endswith("发布配套.md"))

        # Douyin fast opening cuts: first 2 cuts finish within first 10s (300 frames)
        dy_frames = allocate_clip_frames(1140, 4, platform="dy", fps=30)
        self.assertEqual(sum(dy_frames), 1140)
        self.assertLessEqual(dy_frames[0] + dy_frames[1], 270)

        # Douyin pause cap <= 200ms and brisk +14%/+10% speech rates
        dy_sents = normalize_sentences_for_platform(
            ["第一句", {"text": "第二句", "pauseAfterMs": 450}, "最后一句"],
            platform="dy",
        )
        self.assertLessEqual(dy_sents[0]["pauseAfterMs"], 200)
        self.assertLessEqual(dy_sents[1]["pauseAfterMs"], 200)
        self.assertEqual(dy_sents[0]["rate"], "+14%")
        self.assertEqual(dy_sents[1]["rate"], "+10%")

        # Bilibili trims statCards to max 2, playbackRate never drops below 0.90, cuts sync to captions
        job, _ = load_and_validate_job(REPO_ROOT / "jobs" / "example-2027-01-01-jd-joyai-xhs.json")
        bili_job = {
            **job,
            "platform": "bili",
            "statCards": {
                "1": {"big": "1", "label": "a"},
                "3": {"big": "2", "label": "b"},
                "5": {"big": "3", "label": "c"},
            },
        }
        fake_caps = [
            {"text": f"句子{i}", "startMs": i * 4500, "endMs": (i + 1) * 4500 - 200}
            for i in range(10)
        ]
        props = build_remotion_props(
            job=bili_job,
            duration_sec=45.0,
            captions=fake_caps,
            audio_rel="media/demo/narration.mp3",
            bgm_rel="media/demo/score.mp3",
            clip_entries=[("media/demo/c1.mp4", 6.0), ("media/demo/c2.mp4", 15.0), ("media/demo/c3.mp4", 15.0)],
        )
        self.assertEqual(len(props["statCards"]), 2)
        self.assertEqual(props["captionAnchor"], "bottom")
        self.assertEqual(sum(c["frames"] for c in props["clips"]), props["durationInFrames"])
        for clip in props["clips"]:
            self.assertGreaterEqual(clip["playbackRate"], MIN_PLAYBACK_RATE)

        # Bilibili companion includes 16:9 cover note & AI partition, ZERO AI prompt hints
        bili_md = render_companion_markdown(bili_job)
        self.assertIn("16:9", bili_md)
        self.assertIn("人工智能", bili_md)
        self.assertNotIn("Nano Banana", bili_md)

        # Douyin companion enforces <=8 cover chars
        dy_md = render_companion_markdown({**job, "platform": "dy"})
        self.assertIn("≤8 字", dy_md)
        self.assertIn("打 1", dy_md)

    def test_wechat_validator_enforces_pure_markdown_h2_and_summary_limit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            good_dir = Path(tmp) / "2027-01-01-demo"
            good_dir.mkdir()
            (good_dir / "article.md").write_text(
                "# 你的手机账单为什么悄悄涨了\n\n"
                "首屏八十字段落，直击普通人钱包。\n\n"
                "## 一、到底发生了什么\n\n"
                "正文第一段。\n\n"
                "## 二、这笔账怎么算\n\n"
                "独立短金句不超过三十字。\n\n"
                "## 三、普通人现在该怎么做\n\n"
                "文末轻提问：你遇到过吗？\n",
                encoding="utf-8",
            )
            (good_dir / "editor-notes.md").write_text(
                "# 编校说明\n\n- **摘要**：某主流服务调整免费额度，普通用户如果不关自动续费每月将多花几十元，本文拆清三步止损。\n",
                encoding="utf-8",
            )
            (good_dir / "cover.png").write_bytes(_make_png_bytes(1800, 766))
            rep = validate_wechat_bundle(good_dir)
            self.assertTrue(rep["passed"], rep)
            self.assertEqual(rep["h2Count"], 3)
            self.assertEqual(rep["coverDimensions"], "1800x766")

            # Broken bundle: HTML tag + only 1 H2 + >120-char summary + extra file
            bad_dir = Path(tmp) / "2027-01-01-bad"
            bad_dir.mkdir()
            (bad_dir / "article.md").write_text("# 标题\n\n<div>非法HTML</div>\n\n## 唯一小标题\n", encoding="utf-8")
            (bad_dir / "editor-notes.md").write_text(f"- 摘要：{'很长' * 70}\n", encoding="utf-8")
            (bad_dir / "cover.png").write_bytes(_make_png_bytes(1800, 766))
            (bad_dir / "raw-temp.png").write_bytes(b"leftover")
            bad_rep = validate_wechat_bundle(bad_dir)
            self.assertFalse(bad_rep["passed"])
            joined = " ".join(bad_rep["errors"])
            self.assertIn("HTML", joined)
            self.assertIn("3-6", joined)
            self.assertIn("120", joined)
            self.assertIn("extra files", joined)

    def test_pre_production_cover_inbox_and_refactored_skills(self) -> None:
        sync_wf = (REPO_ROOT / ".github" / "workflows" / "cover-inbox-sync.yml").read_text(encoding="utf-8")
        self.assertIn('cron: "5 0 * * *"', sync_wf)
        self.assertIn("pipeline cover process-inbox", sync_wf)

        render_wf = (REPO_ROOT / ".github" / "workflows" / "render-and-deliver.yml").read_text(encoding="utf-8")
        self.assertIn("default: true", render_wf)
        self.assertLess(render_wf.index("process-inbox"), render_wf.index("pipeline render run"))

        four_track = (REPO_ROOT / ".agents" / "automations" / "daily-four-track.md").read_text(encoding="utf-8")
        self.assertIn("08:15", four_track)
        self.assertIn("cover process-inbox", four_track)
        self.assertIn("select-daily-candidates.py", four_track)

        skills = [
            REPO_ROOT / ".github" / "skills" / "wechat-editor" / "SKILL.md",
            REPO_ROOT / ".github" / "skills" / "xhs-video-generator" / "SKILL.md",
            REPO_ROOT / ".github" / "skills" / "dy-video-generator" / "SKILL.md",
            REPO_ROOT / ".github" / "skills" / "bili-video-generator" / "SKILL.md",
        ]
        for sk in skills:
            text = sk.read_text(encoding="utf-8")
            self.assertNotIn("ck_t_", text, f"Legacy WorkBuddy token remains in {sk}")
            self.assertNotIn("compositor-win32-x64-msvc", text, f"Legacy Windows path remains in {sk}")
            self.assertNotIn('tag: "抖音 · 画面示意"', text)
            self.assertNotIn('tag: "B站 · 画面示意"', text)
            self.assertIn("pipeline", text)


if __name__ == "__main__":
    unittest.main()
