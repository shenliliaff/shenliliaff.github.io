"""Phase 3 unit tests: Linux CJK font fallbacks, clean publishing copy guard, delivery bundle & Drive upload."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from pipeline.cli import load_and_validate_job
from pipeline.config import REPO_ROOT
from pipeline.render.delivery import (
    build_delivery_bundle,
    render_readme_copy,
    sanitize_copy_text,
    upload_delivery_bundle,
)


class Phase3RenderAndDeliveryTest(unittest.TestCase):
    def test_video_components_include_noto_cjk_fallback(self) -> None:
        templates = [
            "XhsVideo.tsx",
            "TalkingVideo.tsx",
            "BloggerFull.tsx",
            "CongressVideo.tsx",
            "IronVideo.tsx",
            "IronVideoV2.tsx",
        ]
        for name in templates:
            text = (REPO_ROOT / "video" / "src" / name).read_text(encoding="utf-8")
            self.assertIn("Noto Sans CJK SC", text, f"{name} missing Linux CJK font fallback")

    def test_readme_copy_is_clean_and_blocks_forbidden_disclaimers(self) -> None:
        job, errs = load_and_validate_job(REPO_ROOT / "jobs" / "example-2027-01-01-jd-joyai-xhs.json")
        self.assertEqual(errs, [])
        readme = render_readme_copy(job, extra_files=["2027-01-01-xhs-jd-joyai-first-order.mp4", "cover-blog.webp"])
        self.assertIn("小红书", readme)
        self.assertNotIn("Prompt 1", readme)
        self.assertNotIn("Nano Banana", readme)
        self.assertNotIn("rclone", readme)
        self.assertEqual(sanitize_copy_text(readme), [])

        bad_job = {**job, "title": "演示视频（由 AI 生成 1080x1920）"}
        with self.assertRaises(ValueError):
            render_readme_copy(bad_job)

    def test_delivery_bundle_and_drive_upload(self) -> None:
        job, _ = load_and_validate_job(REPO_ROOT / "jobs" / "example-2027-01-01-jd-joyai-xhs.json")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            fake_mp4 = tmp_dir / "fake.mp4"
            fake_mp4.write_bytes(b"mp4-bytes")
            fake_webp = tmp_dir / "cover.webp"
            fake_webp.write_bytes(b"webp-bytes")

            manifest = build_delivery_bundle(
                job=job,
                out_root=tmp_dir / "publish",
                video_file=fake_mp4,
                blog_cover=fake_webp,
            )
            bundle_dir = Path(manifest["bundleDir"])
            self.assertTrue((bundle_dir / "2027-01-01-xhs-jd-joyai-first-order.mp4").is_file())
            self.assertTrue((bundle_dir / "2027-01-01-xhs-jd-joyai-first-order-交付配套.md").is_file())
            self.assertTrue((bundle_dir / "cover-prompts.internal.txt").is_file())
            self.assertTrue((bundle_dir / "cover-blog.webp").is_file())
            self.assertTrue((bundle_dir / "README-copy.txt").is_file())
            self.assertTrue((bundle_dir / "delivery-manifest.json").is_file())

            calls: list[list[str]] = []
            with mock.patch("pipeline.render.delivery._rclone_bin", return_value="/usr/local/bin/rclone"), \
                 mock.patch("pipeline.render.delivery._run_rclone", side_effect=lambda args, timeout=300: calls.append(args) or ""):
                remote = upload_delivery_bundle(bundle_dir, job["date"], "xhs-jd-joyai-first-order")

            self.assertEqual(remote, "gdrive:fengsKB-publish/2027-01-01/xhs-jd-joyai-first-order")
            self.assertEqual(calls[0][0], "copy")
            self.assertEqual(calls[0][2], remote)

    def test_render_workflow_installs_noto_cjk(self) -> None:
        wf = (REPO_ROOT / ".github" / "workflows" / "render-and-deliver.yml").read_text(encoding="utf-8")
        self.assertIn("fonts-noto-cjk", wf)
        self.assertIn("pipeline render run", wf)

    def test_remotion_props_builder_and_root_registration(self) -> None:
        from pipeline.render.job_runner import build_remotion_props

        job, errs = load_and_validate_job(REPO_ROOT / "jobs" / "example-2027-01-01-jd-joyai-xhs.json")
        self.assertEqual(errs, [])
        props = build_remotion_props(
            job=job,
            duration_sec=24.5,
            captions=[{"text": "测试", "startMs": 0, "endMs": 2000}],
            audio_rel="media/demo/voice.mp3",
            bgm_rel="media/demo/bgm.mp3",
            clip_entries=[("media/demo/c1.mp4", 10.0), ("media/demo/c2.mp4", 12.0), ("media/demo/c3.mp4", 8.0)],
        )
        self.assertGreater(props["durationInFrames"], 700)
        self.assertGreaterEqual(len(props["clips"]), 3)
        self.assertEqual(sum(c["frames"] for c in props["clips"]), props["durationInFrames"])
        self.assertEqual(props["captionAnchor"], "bottom")

        dy_props = build_remotion_props(
            job={**job, "platform": "dy"},
            duration_sec=24.5,
            captions=[{"text": "测试", "startMs": 0, "endMs": 2000}],
            audio_rel="media/demo/voice.mp3",
            bgm_rel="media/demo/bgm.mp3",
            clip_entries=[("media/demo/c1.mp4", 10.0)],
        )
        self.assertEqual(dy_props["captionAnchor"], "middle")

        root_tsx = (REPO_ROOT / "video" / "src" / "Root.tsx").read_text(encoding="utf-8")
        self.assertIn('id="FengsKBJobVideo"', root_tsx)


if __name__ == "__main__":
    unittest.main()
