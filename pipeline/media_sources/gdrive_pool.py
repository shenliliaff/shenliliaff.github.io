"""Sources 6 & 7: Google Drive private asset pools via rclone (drive.file isolated scope).

- Source 6 (`self-shot`):  gdrive:fengsKB-assets/self-shot/ (user phone footage & screen recordings)
- Source 7 (`flow-clips`): gdrive:fengsKB-assets/flow-clips/<topic>/ (highest priority, AI Pro 1,000 credits)
"""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess

from pipeline.config import GDRIVE_FLOW_CLIPS_DIR, GDRIVE_SELF_SHOT_DIR, QuotaExceededError
from pipeline.media_sources.base import MediaCandidate

VIDEO_EXTS = {".mp4", ".mov", ".webm", ".mkv"}


def _rclone_bin() -> str | None:
    hit = shutil.which("rclone")
    if hit:
        return hit
    for extra in ("/usr/local/bin/rclone", "/opt/homebrew/bin/rclone"):
        if Path(extra).is_file():
            return extra
    return None


def _run_rclone(args: list[str], timeout: int = 90) -> str:
    rclone = _rclone_bin()
    if not rclone:
        raise FileNotFoundError("rclone not installed")
    proc = subprocess.run([rclone, *args], capture_output=True, text=True, timeout=timeout)
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "").strip()
        if any(tok in err.lower() for tok in ("quota", "rate limit", "storagequotaexceeded", "userRateLimitExceeded".lower())):
            raise QuotaExceededError("google-drive", err[:300])
        raise RuntimeError(f"rclone failed ({proc.returncode}): {err[:300]}")
    return proc.stdout


def list_pool(source: str, topic: str | None = None, per_page: int = 10) -> list[MediaCandidate]:
    if not _rclone_bin():
        return []
    if source == "flow-clips":
        remote_dir = f"{GDRIVE_FLOW_CLIPS_DIR}/{topic}" if topic else GDRIVE_FLOW_CLIPS_DIR
        lic = "Google Flow (AI Pro monthly credits)"
    elif source == "self-shot":
        remote_dir = GDRIVE_SELF_SHOT_DIR
        lic = "Author Original Footage"
    else:
        return []

    try:
        raw = _run_rclone(["lsjson", "-R", "--files-only", remote_dir], timeout=30)
    except QuotaExceededError:
        raise
    except Exception:
        return []

    entries = json.loads(raw or "[]")
    results: list[MediaCandidate] = []
    for item in entries:
        rel_path = item.get("Path", "")
        if Path(rel_path).suffix.lower() not in VIDEO_EXTS:
            continue
        remote_path = f"{remote_dir}/{rel_path}"
        results.append(
            MediaCandidate(
                source=source,
                asset_id=f"{source}:{rel_path}",
                title=Path(rel_path).stem.replace("-", " ").replace("_", " "),
                download_url=remote_path,
                page_url=remote_path,
                license_name=lic,
                extra={"remotePath": remote_path, "size": item.get("Size", 0)},
            )
        )
        if len(results) >= per_page:
            break
    return results


def download_remote(candidate: MediaCandidate, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    remote_path = candidate.extra.get("remotePath") or candidate.download_url
    _run_rclone(["copyto", remote_path, str(dest)], timeout=120)
    return dest
