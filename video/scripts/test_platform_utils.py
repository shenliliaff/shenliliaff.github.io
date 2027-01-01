"""Unit tests for cross-platform binary resolution in platform_utils.py."""

from __future__ import annotations

import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import platform_utils


class PlatformUtilsTest(unittest.TestCase):
    def test_env_override_takes_priority(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fake_ffmpeg = Path(tmp) / "custom-ffmpeg"
            fake_ffmpeg.write_text("#!/bin/sh\n", encoding="utf-8")
            with mock.patch.dict(os.environ, {"FFMPEG_PATH": str(fake_ffmpeg)}):
                self.assertEqual(platform_utils.find_ffmpeg(), fake_ffmpeg)

    def test_env_override_missing_raises(self) -> None:
        with mock.patch.dict(os.environ, {"FFMPEG_PATH": "/nonexistent/ffmpeg-xyz"}):
            with self.assertRaises(FileNotFoundError):
                platform_utils.find_ffmpeg()

    def test_remotion_compositor_resolved_for_darwin_x64(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bin_path = root / "node_modules" / "@remotion" / "compositor-darwin-x64" / "ffmpeg"
            bin_path.parent.mkdir(parents=True)
            bin_path.write_text("bin", encoding="utf-8")
            with (
                mock.patch.dict(os.environ, {"FFMPEG_PATH": ""}, clear=False),
                mock.patch.object(platform_utils.platform, "system", return_value="Darwin"),
                mock.patch.object(platform_utils.platform, "machine", return_value="x86_64"),
                mock.patch.object(platform_utils, "_is_windows", return_value=False),
            ):
                self.assertEqual(platform_utils.find_ffmpeg(video_root=root), bin_path)

    def test_remotion_compositor_resolved_for_linux_x64(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bin_path = root / "node_modules" / "@remotion" / "compositor-linux-x64-gnu" / "ffprobe"
            bin_path.parent.mkdir(parents=True)
            bin_path.write_text("bin", encoding="utf-8")
            with (
                mock.patch.dict(os.environ, {"FFPROBE_PATH": ""}, clear=False),
                mock.patch.object(platform_utils.platform, "system", return_value="Linux"),
                mock.patch.object(platform_utils.platform, "machine", return_value="x86_64"),
                mock.patch.object(platform_utils, "_is_windows", return_value=False),
            ):
                self.assertEqual(platform_utils.find_ffprobe(video_root=root), bin_path)

    def test_chrome_env_override(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fake_chrome = Path(tmp) / "chrome"
            fake_chrome.write_text("bin", encoding="utf-8")
            with mock.patch.dict(os.environ, {"CHROME_PATH": str(fake_chrome)}):
                self.assertEqual(platform_utils.find_chrome(), fake_chrome)


if __name__ == "__main__":
    unittest.main()
