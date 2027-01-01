"""Assemble standardized platform-differentiated manual publishing bundles and upload to Google Drive.

Strictly enforces:
  - D7: Google Drive `rclone` under `drive.file` scope (`gdrive:fengsKB-publish/YYYY-MM-DD/<track>/`).
  - D8: Pure manual publishing — outputs 100% pure publishable companion Markdown & `README-copy.txt`.
  - Clean copy iron rule: NEVER includes AI generation disclaimers, AI prompt text (Nano Banana / Prompt / rclone),
    resolution/fps/codec strings, or watermarks in ANY publishing copy, image, or video!
  - Internal cover prompts (if needed for manual Nano Banana web use) are strictly isolated into a separate
    `cover-prompts.internal.txt` file outside all publishing copy files.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import shutil

from pipeline.config import GDRIVE_PUBLISH_DIR, REPO_ROOT
from pipeline.media_sources.gdrive_pool import _rclone_bin, _run_rclone
from pipeline.render.profiles import (
    get_profile,
    output_companion_filename,
    output_video_filename,
)

FORBIDDEN_COPY_TOKENS = (
    "AI 生成",
    "AI生成",
    "AI 合成",
    "AI合成",
    "视频由 AI",
    "画面示意",
    "Nano Banana",
    "Prompt 1",
    "Prompt 2",
    "rclone",
    "AI 提示",
    "AI提示",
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
    """Build 2 internal-only manual Nano Banana cover prompts (NEVER mixed into publishing copy)."""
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


def render_companion_markdown(job: dict, extra_files: list[str] | None = None) -> str:
    """Render 100% pure publishable platform companion Markdown (ZERO AI/prompt/tool hints)."""
    platform = job["platform"]
    prof = get_profile(platform)
    title = job["title"]
    sentences = (job.get("narration") or {}).get("sentences") or []
    plain_sents = [s["text"] if isinstance(s, dict) else str(s) for s in sentences]

    alt_titles = job.get("altTitles") or [
        title,
        f"为什么大家都在聊：{title}" if platform == "bili" else f"普通人必看：{title}",
        f"{title}背后的真相怎么算" if platform == "bili" else f"别踩坑！{title}",
    ]

    lines = [
        f"# {prof.label_cn}发布配套（{job['date']} / {job['slug']}）",
        "",
        "## 一、封面选取说明",
        "- 推荐手动取帧：第 30 帧（约 1.0 秒开场大字完全显现帧）或数字卡显现帧（避免默认抓首帧暗图）。",
        f"- 封面大字上限：**≤{prof.cover_max_chars} 字**（A/B 方案从痛点数字与反常识悬念二选一）。",
    ]
    if prof.needs_16_9_cover_note:
        lines.append("- **B站 16:9 横版投稿封面取帧建议**：约 `00:01`（开场主标题完整居中）或数字卡出现时间点，上传页手动截取横版画面。")

    lines.extend([
        "",
        "## 二、备选标题",
        f"（要求：{prof.title_hint}）",
        *[f"{i + 1}. {t}" for i, t in enumerate(alt_titles[:3])],
        "",
    ])

    if platform == "bili":
        body = " ".join(plain_sents[:6])[:240]
        raw_tags = job.get("tags") or ["人工智能", "科技科普", "普通人的AI", "科技前沿", "数码观察", "行业真相"]
        clean_tags = [t.lstrip("#") for t in raw_tags]
        lines.extend([
            "## 三、简介与投稿设置",
            body,
            "",
            f"- **推荐标签（逗号分隔）**：{', '.join(clean_tags[:8])}",
            "- **分区与类型**：分区选「人工智能」，稿件类型选「自制」，原始文件直传，简介不放外链或联系方式。",
            f"- **互动设计**：{prof.cta_hint}",
        ])
    else:
        body = "\n".join(plain_sents[:4])
        raw_tags = job.get("tags") or ["#科技观察", "#普通人的日常", f"#{job.get('topic', 'wallet')}"]
        hash_tags = [t if t.startswith("#") else f"#{t}" for t in raw_tags]
        lines.extend([
            "## 三、正文与话题标签",
            body,
            "",
            f"- **互动引导**：{prof.cta_hint}",
            f"- **话题标签**：{' '.join(hash_tags[:5])}",
        ])

    if extra_files:
        lines.extend(["", "## 四、本交付包文件清单", *[f"- `{name}`" for name in sorted(extra_files)]])

    content = "\n".join(lines).strip() + "\n"
    violations = sanitize_copy_text(f"{title}\n{content}")
    if violations:
        raise ValueError(f"Publishing copy violates clean-copy rule; forbidden token(s) found: {violations}")
    return content


def render_readme_copy(job: dict, extra_files: list[str] | None = None) -> str:
    """Backwards-compatible alias rendering clean publishable copy."""
    return render_companion_markdown(job, extra_files=extra_files)


def build_delivery_bundle(
    job: dict,
    out_root: Path | None = None,
    video_file: Path | None = None,
    blog_cover: Path | None = None,
    wechat_cover: Path | None = None,
) -> dict:
    """Assemble output/publish/<date>/<prefix>-<slug>/ containing pure publishable files."""
    prof = get_profile(job["platform"])
    base = out_root or (REPO_ROOT / "output" / "publish")
    track_dir_name = f"{prof.file_prefix}-{job['slug']}"
    bundle_dir = base / job["date"] / track_dir_name
    bundle_dir.mkdir(parents=True, exist_ok=True)

    copied: list[str] = []
    if video_file and video_file.is_file():
        mp4_name = output_video_filename(job["date"], job["platform"], job["slug"])
        dst = bundle_dir / mp4_name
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

    companion_name = output_companion_filename(job["date"], job["platform"], job["slug"])
    companion_text = render_companion_markdown(job, extra_files=copied)
    (bundle_dir / companion_name).write_text(companion_text, encoding="utf-8")
    (bundle_dir / "README-copy.txt").write_text(companion_text, encoding="utf-8")

    # Internal-only cover prompt file (strictly separated from publishing copy!)
    prompts = job.get("coverPrompts") or default_cover_prompts(job)
    internal_prompts = (
        f"# 内部手动制图参考（勿复制到发布正文）\n"
        f"1: {prompts[0]}\n"
        f"2: {prompts[1] if len(prompts) > 1 else prompts[0]}\n"
    )
    (bundle_dir / "cover-prompts.internal.txt").write_text(internal_prompts, encoding="utf-8")

    manifest = {
        "date": job["date"],
        "slug": job["slug"],
        "platform": job["platform"],
        "bundleDir": str(bundle_dir),
        "remoteTarget": f"{GDRIVE_PUBLISH_DIR}/{job['date']}/{track_dir_name}",
        "files": sorted(["README-copy.txt", companion_name, *copied]),
    }
    (bundle_dir / "delivery-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def upload_delivery_bundle(bundle_dir: Path, run_date: str, track_name: str) -> str:
    """Upload assembled delivery directory to Google Drive under drive.file scope."""
    if not bundle_dir.is_dir():
        raise FileNotFoundError(f"Delivery bundle directory not found: {bundle_dir}")
    if not _rclone_bin():
        raise FileNotFoundError("rclone is required to upload delivery bundle to Google Drive")
    remote_target = f"{GDRIVE_PUBLISH_DIR}/{run_date}/{track_name}"
    _run_rclone(["copy", str(bundle_dir), remote_target], timeout=300)
    return remote_target
