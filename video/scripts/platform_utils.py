"""Cross-platform binary resolution for fengsKB video & verification scripts.

Resolves ffmpeg, ffprobe, and headless Chrome across macOS (arm64/x64),
Linux (x64/arm64, glibc/musl), and Windows without hardcoded win32 paths.
Pure Python 3.9+ standard library (zero external dependencies).
"""

from __future__ import annotations

import os
from pathlib import Path
import platform
import shutil
import sys

VIDEO_ROOT = Path(__file__).resolve().parent.parent


def _is_windows() -> bool:
    return sys.platform == "win32" or platform.system().lower() == "windows"


def _remotion_compositor_candidates() -> list[str]:
    """Return ordered @remotion/compositor-* directory names for the host OS/arch."""
    sys_name = platform.system().lower()
    machine = platform.machine().lower()
    is_arm = machine in ("arm64", "aarch64")

    if sys_name == "darwin":
        return (
            ["compositor-darwin-arm64", "compositor-darwin-x64"]
            if is_arm
            else ["compositor-darwin-x64", "compositor-darwin-arm64"]
        )
    if sys_name == "linux":
        if is_arm:
            return ["compositor-linux-arm64-gnu", "compositor-linux-arm64-musl"]
        return ["compositor-linux-x64-gnu", "compositor-linux-x64-musl"]
    if sys_name == "windows" or sys.platform == "win32":
        return ["compositor-win32-x64-msvc"]
    return []


def _find_media_binary(name: str, env_var: str, video_root: Path | None = None) -> Path:
    env_override = os.environ.get(env_var, "").strip()
    if env_override:
        p = Path(env_override)
        if p.is_file():
            return p
        raise FileNotFoundError(f"{env_var} points to missing file: {p}")

    root = video_root or VIDEO_ROOT
    exe_name = f"{name}.exe" if _is_windows() else name

    # 1. Remotion bundled compositor matching host OS/arch
    remotion_dir = root / "node_modules" / "@remotion"
    for pkg in _remotion_compositor_candidates():
        candidate = remotion_dir / pkg / exe_name
        if candidate.is_file():
            return candidate

    # 2. Any installed @remotion/compositor-* binary as fallback (skip wrong-OS .exe mismatch)
    if remotion_dir.is_dir():
        for pkg_dir in sorted(remotion_dir.glob("compositor-*")):
            candidate = pkg_dir / exe_name
            if candidate.is_file():
                return candidate

    # 3. System PATH (Homebrew, apt, scoop, choco, etc.)
    which_hit = shutil.which(name)
    if which_hit:
        return Path(which_hit)

    # 4. Common macOS / Linux non-login PATH locations
    for extra_dir in ("/opt/homebrew/bin", "/usr/local/bin", "/usr/bin"):
        candidate = Path(extra_dir) / exe_name
        if candidate.is_file():
            return candidate

    raise FileNotFoundError(
        f"Cannot locate '{name}'. Checked ${env_var}, {remotion_dir}/compositor-*/, "
        f"and PATH. Install dependencies (`cd video && npm ci`) or install {name} "
        f"(`brew install ffmpeg` on macOS / `apt-get install ffmpeg` on Linux)."
    )


def find_ffmpeg(video_root: Path | None = None) -> Path:
    return _find_media_binary("ffmpeg", "FFMPEG_PATH", video_root=video_root)


def find_ffprobe(video_root: Path | None = None) -> Path:
    return _find_media_binary("ffprobe", "FFPROBE_PATH", video_root=video_root)


def find_chrome(video_root: Path | None = None) -> Path:
    env_override = os.environ.get("CHROME_PATH", "").strip()
    if env_override:
        p = Path(env_override)
        if p.is_file():
            return p
        raise FileNotFoundError(f"CHROME_PATH points to missing file: {p}")

    sys_name = platform.system().lower()
    candidates: list[Path] = []

    if sys_name == "darwin":
        candidates.extend([
            Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
            Path("/Applications/Chromium.app/Contents/MacOS/Chromium"),
            Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
            Path.home() / "Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        ])
    elif sys_name == "linux":
        for bin_name in (
            "google-chrome",
            "google-chrome-stable",
            "chromium",
            "chromium-browser",
            "microsoft-edge",
        ):
            hit = shutil.which(bin_name)
            if hit:
                candidates.append(Path(hit))
    elif sys_name == "windows" or sys.platform == "win32":
        local_app = os.environ.get("LOCALAPPDATA", "")
        candidates.extend([
            Path("C:/Program Files/Google/Chrome/Application/chrome.exe"),
            Path("C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"),
            Path("C:/Program Files/Microsoft/Edge/Application/msedge.exe"),
        ])
        if local_app:
            candidates.append(Path(local_app) / "Google/Chrome/Application/chrome.exe")

    for c in candidates:
        if c.is_file():
            return c

    # Fallback: Remotion's downloaded chrome-headless-shell inside video/node_modules/.remotion
    root = video_root or VIDEO_ROOT
    remotion_browser_dir = root / "node_modules" / ".remotion"
    if remotion_browser_dir.is_dir():
        pattern = "chrome-headless-shell.exe" if _is_windows() else "chrome-headless-shell"
        for hit in sorted(remotion_browser_dir.rglob(pattern)):
            if hit.is_file():
                return hit

    raise FileNotFoundError(
        "Cannot locate Chrome/Chromium. Set CHROME_PATH or install Google Chrome / Chromium."
    )
