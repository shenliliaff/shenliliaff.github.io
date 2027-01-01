"""Comprehensive Phase 1 unit tests: hot-ranking gates, 7-source media adapters, QC/history, BGM synth, and D9 quota stop."""

from __future__ import annotations

from datetime import date
import importlib.util
import io
import json
from pathlib import Path
import struct
import tempfile
import unittest
from unittest import mock
import urllib.error
import wave
import zlib

from pipeline.audio.bgm import synthesize_bgm
from pipeline.cli import load_and_validate_job, main as cli_main
from pipeline.config import QUOTA_EXIT_CODE, QuotaExceededError, REPO_ROOT
from pipeline.media_sources import DEFAULT_SOURCE_ORDER, base as media_base, mixkit, pixabay
from pipeline.qc.history import MediaHistory, hamming_distance_hex
from pipeline.qc.video_qc import compute_frame_metrics


def _make_solid_png(width: int, height: int, rgb: tuple[int, int, int]) -> bytes:
    """Create a valid 8-bit RGB PNG using pure stdlib (no Pillow needed)."""
    row = bytes([0]) + bytes(rgb) * width
    raw = row * height

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 6))
        + chunk(b"IEND", b"")
    )


def _load_validate_hot():
    spec = importlib.util.spec_from_file_location("validate_hot", REPO_ROOT / "scripts" / "validate-hot.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


class HotRankingValidationTest(unittest.TestCase):
    def test_real_monthly_hot_files_valid(self) -> None:
        vh = _load_validate_hot()
        by_id, errors = vh.load_all_hot_items(REPO_ROOT / "data" / "hot")
        self.assertEqual(errors, [])
        self.assertGreaterEqual(len(by_id), 456)

    def test_diff_gate_enforces_append_only_and_strict_new_rules(self) -> None:
        vh = _load_validate_hot()
        old = {
            "item-1": {
                "id": "item-1",
                "title": "Old verified event",
                "summary": "This is an existing verified historical event summary.",
                "keyPoints": ["p1", "p2", "p3", "p4", "p5"],
                "org": "Org",
                "category": "模型发布",
                "date": "2027-01-01",
                "heat": 90,
                "authority": "official",
                "precision": "exact",
                "sourceName": "Official Blog",
                "sourceUrl": "https://example.com/1",
            }
        }
        # Deletion must fail
        _, errs_del = vh.check_diff_gate({}, old)
        self.assertTrue(any("deleted" in e for e in errs_del))

        # Mutation must fail
        mutated = {"item-1": {**old["item-1"], "heat": 50}}
        _, errs_mut = vh.check_diff_gate(mutated, old)
        self.assertTrue(any("modified" in e for e in errs_mut))

        # New item with homepage precision or != 5 keyPoints must fail
        bad_new = {
            **old,
            "item-2": {
                **old["item-1"],
                "id": "item-2",
                "precision": "homepage",
                "keyPoints": ["only-one"],
            },
        }
        _, errs_bad = vh.check_diff_gate(bad_new, old)
        self.assertTrue(any("homepage" in e for e in errs_bad))
        self.assertTrue(any("exactly 5 keyPoints" in e for e in errs_bad))

        # Valid new item passes
        good_new = {
            **old,
            "item-2": {**old["item-1"], "id": "item-2", "sourceUrl": "https://example.com/2"},
        }
        added, errs_ok = vh.check_diff_gate(good_new, old)
        self.assertEqual(errs_ok, [])
        self.assertEqual(len(added), 1)


class MediaSourcesAndQuotaTest(unittest.TestCase):
    def test_seven_sources_registered_with_flow_first(self) -> None:
        self.assertEqual(len(DEFAULT_SOURCE_ORDER), 7)
        self.assertEqual(DEFAULT_SOURCE_ORDER[0], "flow-clips")
        self.assertNotIn("pexels", DEFAULT_SOURCE_ORDER)
        self.assertNotIn("coverr", DEFAULT_SOURCE_ORDER)

    def test_http_429_triggers_d9_quota_stop(self) -> None:
        err = urllib.error.HTTPError("https://pixabay.com/api/videos/", 429, "Too Many Requests", {}, None)
        with mock.patch("urllib.request.urlopen", side_effect=err):
            with self.assertRaises(QuotaExceededError):
                media_base.http_get_json("https://pixabay.com/api/videos/", provider="pixabay")

    def test_cli_returns_quota_exit_code_42_on_quota_stop(self) -> None:
        with mock.patch("pipeline.cli.search_sources", side_effect=QuotaExceededError("pixabay", "limit hit")):
            rc = cli_main(["media", "search", "--query", "ai"])
            self.assertEqual(rc, QUOTA_EXIT_CODE)

    def test_mixkit_search_extracts_verified_slug_ids(self) -> None:
        fake_html = (
            '<a href="/free-stock-video/bright-office-desk-12345/">a</a>'
            '<a href="/free-stock-video/bright-office-desk-12345/">dup</a>'
            '<a href="/free-stock-video/typing-laptop-67890/">b</a>'
        ).encode("utf-8")

        class _Resp(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *a): return False

        with mock.patch("urllib.request.urlopen", return_value=_Resp(fake_html)):
            cands = mixkit.search("office")
        self.assertEqual([c.asset_id for c in cands], ["mixkit:12345", "mixkit:67890"])

    def test_pixabay_returns_empty_without_key(self) -> None:
        with mock.patch.dict("os.environ", {"PIXABAY_API_KEY": ""}, clear=False):
            self.assertEqual(pixabay.search("ai"), [])


class QualityControlAndHistoryTest(unittest.TestCase):
    def test_pure_png_brightness_and_tone(self) -> None:
        bright_warm = _make_solid_png(32, 18, (200, 170, 130))
        m_bright = compute_frame_metrics(bright_warm)
        self.assertGreaterEqual(m_bright["brightnessMean"], 95.0)
        self.assertLess(m_bright["darkPixelRatio"], 0.35)
        self.assertEqual(m_bright["tone"], "warm")

        dark_cool = _make_solid_png(32, 18, (15, 20, 50))
        m_dark = compute_frame_metrics(dark_cool)
        self.assertLess(m_dark["brightnessMean"], 95.0)
        self.assertGreater(m_dark["darkPixelRatio"], 0.9)
        self.assertEqual(m_dark["tone"], "cool")

    def test_history_enforces_7day_dedup_and_2day_scene_ban(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            h = MediaHistory(Path(tmp) / "media-history.json")
            h.record(
                run_date="2027-01-01",
                slug="demo",
                platform="xhs",
                source="pixabay",
                asset_id="pixabay:999",
                scene_type="mobile-payment",
                dhash="0f0f0f0f0f0f0f0f",
                tone="warm",
                brightness=140.0,
            )
            h.save()
            h2 = MediaHistory(Path(tmp) / "media-history.json")

            # Same asset_id rejected
            ok, _ = h2.check_allowed("pixabay:999", scene_type="other", as_of=date(2027, 1, 2))
            self.assertFalse(ok)

            # Same scene_type on consecutive day rejected
            ok_scene, _ = h2.check_allowed("pixabay:1000", scene_type="mobile-payment", as_of=date(2027, 1, 2))
            self.assertFalse(ok_scene)

            # Same scene_type 2 days later allowed (if different asset & dhash)
            ok_later, _ = h2.check_allowed(
                "pixabay:1000", scene_type="mobile-payment", dhash="f0f0f0f0f0f0f0f0", as_of=date(2027, 1, 3),
            )
            self.assertTrue(ok_later)

            # Visual near-duplicate dHash within 7 days rejected
            self.assertEqual(hamming_distance_hex("0f0f0f0f0f0f0f0f", "0f0f0f0f0f0f0f0e"), 1)
            ok_vis, _ = h2.check_allowed(
                "pixabay:1001", scene_type="new-scene", dhash="0f0f0f0f0f0f0f0e", as_of=date(2027, 1, 5),
            )
            self.assertFalse(ok_vis)


class BgmAndJobValidationTest(unittest.TestCase):
    def test_deterministic_wav_bgm_synthesis(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wav_path = Path(tmp) / "test-bgm.wav"
            info = synthesize_bgm(wav_path, mood="daily", bars=1, seed=42)
            self.assertTrue(wav_path.is_file())
            self.assertGreater(wav_path.stat().st_size, 50_000)
            self.assertEqual(info["mood"], "daily")
            with wave.open(str(wav_path), "rb") as wf:
                self.assertEqual(wf.getnchannels(), 2)
                self.assertEqual(wf.getsampwidth(), 2)
                self.assertEqual(wf.getframerate(), 44100)

    def test_example_job_validates_cleanly(self) -> None:
        job, errs = load_and_validate_job(REPO_ROOT / "jobs" / "example-2027-01-01-jd-joyai-xhs.json")
        self.assertEqual(errs, [])
        self.assertEqual(job["topic"], "wallet")

    def test_wikimedia_defaults_to_cc0_and_public_domain(self) -> None:
        from pipeline.media_sources import wikimedia

        fake_payload = {
            "query": {
                "pages": {
                    "1": {
                        "title": "File:ClipA.mp4",
                        "imageinfo": [{
                            "mime": "video/mp4",
                            "url": "https://upload.wikimedia.org/a.mp4",
                            "width": 1920,
                            "height": 1080,
                            "extmetadata": {"LicenseShortName": {"value": "CC BY 4.0"}},
                        }],
                    },
                    "2": {
                        "title": "File:ClipB.mp4",
                        "imageinfo": [{
                            "mime": "video/mp4",
                            "url": "https://upload.wikimedia.org/b.mp4",
                            "width": 1920,
                            "height": 1080,
                            "extmetadata": {"LicenseShortName": {"value": "CC0"}},
                        }],
                    },
                }
            }
        }
        with mock.patch("pipeline.media_sources.wikimedia.http_get_json", return_value=(fake_payload, {})):
            strict = wikimedia.search("ai")
            self.assertEqual([c.asset_id for c in strict], ["wikimedia:2"])
            relaxed = wikimedia.search("ai", allow_cc_by=True)
            self.assertEqual(len(relaxed), 2)

    def test_mixkit_falls_back_to_mapped_category(self) -> None:
        seen_paths: list[str] = []

        def fake_fetch(path: str, per_page: int):
            seen_paths.append(path)
            if path == "finance":
                return [mixkit.build_candidate("counting-cash", 4242)]
            return []

        with mock.patch("pipeline.media_sources.mixkit._fetch_slug_page", side_effect=fake_fetch):
            res = mixkit.search("mobile wallet bill")
        self.assertEqual([c.asset_id for c in res], ["mixkit:4242"])
        self.assertIn("finance", seen_paths)

    def test_drive_inbox_archives_processed_cover(self) -> None:
        from pipeline.cover import inbox

        calls: list[list[str]] = []

        def fake_rclone(args: list[str], timeout: int = 30) -> str:
            calls.append(args)
            if args[0] == "lsjson":
                return json.dumps([{"Path": "2027-01-01-demo.png"}])
            if args[0] == "copyto":
                Path(args[2]).write_bytes(_make_solid_png(16, 16, (180, 180, 180)))
                return ""
            return ""

        with mock.patch("pipeline.cover.inbox._rclone_bin", return_value="/usr/local/bin/rclone"), \
             mock.patch("pipeline.cover.inbox._run_rclone", side_effect=fake_rclone), \
             mock.patch("pipeline.cover.inbox.process_local_cover", return_value={"blogCover": "demo.webp"}):
            res = inbox.process_drive_inbox(include_wechat=False, archive=True)

        self.assertEqual(len(res), 1)
        self.assertTrue(res[0]["archivedTo"].endswith("/_processed/2027-01-01-demo.png"))
        self.assertTrue(any(c[0] == "moveto" for c in calls))


if __name__ == "__main__":
    unittest.main()
