"""Assemble standardized four-platform manual publishing bundles and upload to Google Drive.

Strictly enforces:
  - D7: Google Drive `rclone` under `drive.file` scope (`gdrive:fengsKB-publish/YYYY-MM-DD/<slug>/`).
  - D8: Pure manual publishing — outputs clean copy-paste `README-copy.txt`, zero platform cookies.
  - Clean copy rule: NEVER includes AI generation disclaimers, resolution/fps/codec strings, or watermarks.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import shutil

from pipeline.config import GDRIVE_PUBLISH_DIR, REPO_ROOT
from pipeline.media_sources.gdrive_pool import _rclone_bin, _run_rclone

PLATFORM_LABELS = {
    "xhs": "小红书",
    "dy": "抖音",
    "bili": "B站",
}

PLATFORM_CTA_HINTS = {
    "xhs": "评论区报个数 / 晒晒你的经历",
    "dy": "同意打 1，不同意打 2",
    "bili": "三连收藏，评论区聊聊你怎么看",
}

FORBIDDEN_COPY_TOKENS = (
    "AI 生成",
    "AI生成",
    "AI 合成",
    "AI合成",
    "视频由 AI",
    "画面示意",
    "1080x1920",
    "1920x1080",
    "30fps",
    "60fps",
    "H.264",
    "h264",
    "crf",
)


def sanitize_copy_text(text: str) -> list[str]:
    """Return list of forbidden tokens found in publishing copy (must be empty)."""
    hits: list[str] = []
    for tok in FORBIDDEN_COPY_TOKENS:
        if re.search(re.escape(tok), text, flags=re.IGNORECASE):
            hits.append(tok)
    return hits


def default_cover_prompts(job: dict) -> list[str]:
    """Build 2 copy-pasteable Nano Banana cover prompts (3:2, clean, no text/watermark)."""
    title = job.get("title", "")
    topic = job.get("topic", "ai-tech")
    theme_scene = {
        "wallet": "a luminous jade ledger and floating golden coins dissolving into glowing digital light streams in an atmospheric pavilion",
        "ai-tech": "a translucent celestial crystal astrolabe illuminating a serene studio desk with emerald accent light (#00893D)",
        "workplace": "an airy sunlit modern scholar studio blending traditional ink architecture with subtle floating holographic scrolls",
        "privacy": "an ornate translucent jade seal guarding glowing sound-wave ribbons inside a quiet mist-filled courtyard",
    }.get(topic, "a serene architectural courtyard illuminated by warm golden hour light and subtle emerald accents (#00893D)")

    return [
        (
            f"Oriental xianxia 3D animated film still inspired by '{title}', adult proportions, stylized animated features, "
            f"subsurface scattering, cinematic warm-and-emerald (#00893D accent) lighting, {theme_scene}, "
            "3:2 aspect ratio, clean composition, ultra-detailed, zero text, zero watermark, no logos."
        ),
        (
            f"2D theatrical anime film still with ink-cel shading inspired by '{title}', clean atmospheric depth, "
            f"{theme_scene}, warm daylight with subtle emerald (#00893D) rim highlight, "
            "3:2 aspect ratio, balanced negative space, zero text, zero watermark, no letters."
        ),
    ]


def render_readme_copy(job: dict, extra_files: list[str] | None = None) -> str:
    """Render a clean, one-page manual copy-paste publishing sheet."""
    platform = job["platform"]
    platform_cn = PLATFORM_LABELS.get(platform, platform)
    title = job["title"]
    sentences = (job.get("narration") or {}).get("sentences") or []
    summary_body = "\n".join(sentences[:4])
    tags = job.get("tags") or ["#AI科技", "#普通人的AI观察", f"#{job.get('topic', 'ai-tech')}"]
    prompts = job.get("coverPrompts") or default_cover_prompts(job)

    lines = [
        f"=== fengsKB 手动发布交付包（{job['date']} / {job['slug']}） ===",
        "",
        f"【平台】{platform_cn}（{platform}）",
        f"【标题】{title}",
        "",
        "【简介 / 正文可直接复制】",
        summary_body,
        "",
        f"【互动引导】{PLATFORM_CTA_HINTS.get(platform, '')}",
        f"【推荐标签】{' '.join(tags)}",
        "",
        "---",
        "【Nano Banana 手动精修封面 Prompt（Pro 网页版不扣积分，选 1 张后 rclone copy 至 gdrive:fengsKB-inbox/covers/）】",
        f"Prompt 1: {prompts[0]}",
        f"Prompt 2: {prompts[1] if len(prompts) > 1 else prompts[0]}",
    ]
    if extra_files:
        lines.extend(["", "【本包内文件】", *[f"- {name}" for name in sorted(extra_files)]])

    content = "\n".join(lines).strip() + "\n"
    violations = sanitize_copy_text(content)
    if violations:
        raise ValueError(f"Publishing copy violates clean-copy rule; forbidden token(s) found: {violations}")
    return content


def build_delivery_bundle(
    job: dict,
    out_root: Path | None = None,
    video_file: Path | None = None,
    blog_cover: Path | None = None,
    wechat_cover: Path | None = None,
) -> dict:
    """Assemble output/publish/<date>/<slug>/ containing video, covers, manifest, and README-copy.txt."""
    base = out_root or (REPO_ROOT / "output" / "publish")
    bundle_dir = base / job["date"] / job["slug"]
    bundle_dir.mkdir(parents=True, exist_ok=True)

    copied: list[str] = []
    if video_file and video_file.is_file():
        dst = bundle_dir / f"{job['platform']}.mp4"
        shutil.copy2(video_file, dst)
        copied.append(dst.name)

    if blog_cover and blog_cover.is_file():
        dst = bundle_dir / "cover-blog.webp"
        shutil.copy2(blog_cover, dst)
        copied.append(dst.name)

    if wechat_cover and wechat_cover.is_file():
        dst = bundle_dir / "cover-wechat.png"
        shutil.copy2(wechat_cover, dst)
        copied.append(dst.name)

    readme_text = render_readme_copy(job, extra_files=copied)
    readme_path = bundle_dir / "README-copy.txt"
    readme_path.write_text(readme_text, encoding="utf-8")

    manifest = {
        "date": job["date"],
        "slug": job["slug"],
        "platform": job["platform"],
        "bundleDir": str(bundle_dir),
        "remoteTarget": f"{GDRIVE_PUBLISH_DIR}/{job['date']}/{job['slug']}",
        "files": sorted(["README-copy.txt", *copied]),
    }
    (bundle_dir / "delivery-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def upload_delivery_bundle(bundle_dir: Path, run_date: str, slug: str) -> str:
    """Upload assembled delivery directory to Google Drive under drive.file scope."""
    if not bundle_dir.is_dir():
        raise FileNotFoundError(f"Delivery bundle directory not found: {bundle_dir}")
    if not _rclone_bin():
        raise FileNotFoundError("rclone is required to upload delivery bundle to Google Drive")
    remote_target = f"{GDRIVE_PUBLISH_DIR}/{run_date}/{slug}"
    _run_rclone(["copy", str(bundle_dir), remote_target], timeout=300)
    return remote_target
