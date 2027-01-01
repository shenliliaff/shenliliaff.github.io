"""Platform-differentiated, content-grounded photorealistic tech cover prompt builder.

Design principles (user-specified):
  - Completely replaces legacy `docs/blog` Oriental xianxia / anime / ink-cel templates.
  - Every pipeline (`wechat`, `xhs`, `dy`, `bili`) generates its OWN unique, non-duplicate
    `cover-prompts.internal.txt` tailored to the specific article/video content.
  - Aesthetic: photorealistic editorial / documentary photography, modern realistic tech feel,
    tightly grounded in the actual article/video subject matter, anti-AI-gloss, zero watermark,
    zero embedded text/logos.
  - Distinct aspect ratio, resolution, lens, lighting, and visual framing per platform so no two
    pipelines ever share a prompt.
  - Strictly stored ONLY in `cover-prompts.internal.txt` for manual Nano Banana generation based
    on user quota — NEVER mixed into publishing copy (`article.md`, `editor-notes.md`,
    `*-交付配套.md`, `*-发布配套.md`, `README-copy.txt`).
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import re


@dataclass(frozen=True)
class PlatformCoverSpec:
    platform: str
    label_cn: str
    resolution: str
    aspect_ratio: str
    style_summary_cn: str
    framing_en: str
    camera_primary_en: str
    camera_alt_en: str
    lighting_primary_en: str
    lighting_alt_en: str
    composition_note_cn: str


PLATFORM_COVER_SPECS: dict[str, PlatformCoverSpec] = {
    "wechat": PlatformCoverSpec(
        platform="wechat",
        label_cn="微信公众号",
        resolution="1800×766",
        aspect_ratio="2.35:1",
        style_summary_cn="商业科技媒体纪实头图风（真实摄影质感，主体居中 1:1 安全区，兼容朋友圈方图裁切）",
        framing_en=(
            "wide 2.35:1 editorial banner photography, primary real-world subject centered inside the middle 1:1 safe square "
            "with clean calm negative space on left and right margins"
        ),
        camera_primary_en="shot on Leica Q3 28mm full-frame lens, f/4, crisp realistic depth of field, authentic documentary photojournalism",
        camera_alt_en="shot on Sony A7RV 50mm lens, f/2.8, sharp foreground materiality with natural optical bokeh",
        lighting_primary_en="clean overcast window daylight mixed with subtle cool office key light, natural shadow falloff, true-to-life color science",
        lighting_alt_en="late-afternoon architectural natural light across brushed metal and matte paper textures, understated high-trust editorial tones",
        composition_note_cn="横幅 2.35:1（1800×766），核心视觉主体务必落在中间 1:1 正方形安全区内，左右两侧留干净实景虚化背景；无文字无水印。",
    ),
    "xhs": PlatformCoverSpec(
        platform="xhs",
        label_cn="小红书",
        resolution="1200×1600",
        aspect_ratio="3:4",
        style_summary_cn="生活化写实科技杂志风（明亮通透自然光，贴近普通人桌面/日常消费场景，上方 25% 柔和留白）",
        framing_en=(
            "vertical 3:4 lifestyle tech magazine photography, bright airy tabletop or everyday urban scene, "
            "clean uncluttered upper 25 percent breathing room, subject anchored in lower-middle third"
        ),
        camera_primary_en="shot on Fujifilm GFX100 II 55mm lens, f/2.8, organic film grain, authentic candid everyday perspective",
        camera_alt_en="shot on 35mm full-frame mirrorless camera, slight overhead 45-degree real-desk angle, crisp tactile focus",
        lighting_primary_en="bright morning sunlight through sheer curtains, crisp airy highlights, zero dark gloom, realistic neutral warmth",
        lighting_alt_en="soft daylight near a modern cafe or home desk window, realistic glass reflections and natural skin/object tones",
        composition_note_cn="竖版 3:4（1200×1600），明亮生活实拍质感，上方保留约 25% 干净浅色留白不压主体；无文字无水印。",
    ),
    "dy": PlatformCoverSpec(
        platform="dy",
        label_cn="抖音",
        resolution="1080×1920",
        aspect_ratio="9:16",
        style_summary_cn="强焦点纪实特写科技风（近景强视觉抓力，焦点锁定中上部避开底部文案区与右侧互动栏）",
        framing_en=(
            "vertical 9:16 high-impact documentary close-up photography, strong focal subject placed in upper-center frame "
            "leaving bottom 25 percent and right edge clean for mobile UI clearance"
        ),
        camera_primary_en="shot on 85mm full-frame telephoto lens, f/2.0, razor-sharp close-up subject separation, raw journalistic realism",
        camera_alt_en="shot on 40mm street documentary lens, dynamic eye-level perspective, crisp kinetic realism",
        lighting_primary_en="high-contrast crisp directional daylight with clean specular highlights on real glass and hardware, zero neon cliché",
        lighting_alt_en="bright realistic studio-free urban architectural lighting, sharp contrast, authentic street-level clarity",
        composition_note_cn="竖屏 9:16（1080×1920），主体视觉冲击力强且集中在中上部，避开底部 25% 字幕文案区与右侧按钮栏；无文字无水印。",
    ),
    "bili": PlatformCoverSpec(
        platform="bili",
        label_cn="B站",
        resolution="1920×1080",
        aspect_ratio="16:9",
        style_summary_cn="科技纪录片级宽屏写实风（硬核工程/真实硬件/数据环境纵深，电影级自然纪实光影）",
        framing_en=(
            "widescreen 16:9 documentary film still photography, rule-of-thirds depth composition showing real engineering "
            "environment, hardware details, and spatial context across the wide frame"
        ),
        camera_primary_en="shot on ARRI Alexa Mini LF with 35mm cinema prime lens, T2.8, realistic documentary cinema grain, natural optical contrast",
        camera_alt_en="shot on 24mm architectural documentary lens, f/4, crisp foreground-to-background storytelling depth",
        lighting_primary_en="realistic practical cool-white laboratory/server-room light balanced with warm desk tungsten accents, zero sci-fi neon",
        lighting_alt_en="crisp daylight pouring into a real modern tech engineering space, grounded documentary color grading",
        composition_note_cn="横版 16:9（1920×1080），宽画幅纪录片质感，突出技术/数据/真实产业现场纵深；无文字无水印。",
    ),
}

# Content-grounded real-world photographic scene extractors (matched directly against article/video text)
_CONTENT_SCENE_RULES: tuple[tuple[tuple[str, ...], str, dict[str, str]], ...] = (
    (
        ("涨价", "翻倍", "定价", "美元", "费用", "账单", "优惠", "收费", "算账", "成本", "token", "词元", "api"),
        "云端算力账单与开发者定价变动",
        {
            "wechat": "a real modern software workstation with an aluminum laptop showing abstract monochrome line-graph pricing charts (no readable text), a printed paper receipt and metallic calculator beside a ceramic coffee cup on a walnut desk",
            "xhs": "a clean sunlit home desk with a smartphone next to a slim leather wallet, matte paper notebook, and minimalist laptop displaying blurred financial bar charts (no text)",
            "dy": "tight close-up of a hand pausing over a smartphone payment screen and an aluminum laptop keyboard on a bright desk, crisp reflection of rising chart bars on eyeglasses (no readable text)",
            "bili": "wide documentary shot inside a real cloud engineering workspace with server rack telemetry racks visible through glass behind an engineer's multi-monitor desk showing abstract cost curves (no text)",
        },
    ),
    (
        ("下单", "外卖", "快递", "购物", "零售", "支付", "免密", "京东", "电商", "订单", "消费"),
        "智能代下单与日常消费支付场景",
        {
            "wechat": "a realistic urban apartment kitchen counter at sunrise with a freshly delivered brown cardboard parcel, a smartphone face-up beside a ceramic mug, and clean modern appliances in the softly blurred background",
            "xhs": "an airy daylight entryway table with a neatly stacked delivery box, a minimalist smartphone, and house keys on warm pale oak wood, candid real-home photography",
            "dy": "tight foreground close-up of an East Asian hand holding a smartphone beside a sealed delivery parcel on a bright minimalist counter, crisp natural light",
            "bili": "widescreen documentary view of a real automated logistics fulfillment bench and modern consumer desk split-depth composition, real parcels, barcode scanner hardware, and daylight industrial glass",
        },
    ),
    (
        ("芯片", "gpu", "算力", "数据中心", "服务器", "英伟达", "nvidia", "硬件", "半导体", "机房"),
        "真实算力基础设施与芯片硬件现场",
        {
            "wechat": "photorealistic macro-editorial view of a real silicon wafer and precision metallic server heatsink resting on an anti-static matte slate bench under clean architectural daylight",
            "xhs": "minimalist modern tech desk featuring a compact matte-aluminum desktop workstation, subtle indicator LEDs, and clean cable organization in soft natural daylight",
            "dy": "dramatic close-up of brushed-aluminum server blades and precision fiber-optic cables in crisp directional lighting, sharp metallic detail",
            "bili": "widescreen documentary interior of a real modern data center corridor with symmetrical matte-black server racks, structured fiber cabling, and cool practical overhead lighting",
        },
    ),
    (
        ("手机", "眼镜", "汽车", "robotaxi", "自动驾驶", "终端", "苹果", "华为", "特斯拉", "硬件发布", "可穿戴"),
        "真实智能终端与日常出行硬件场景",
        {
            "wechat": "a realistic minimalist matte-glass smartphone and sleek titanium hardware prototype resting on a brushed concrete studio table with soft daylight shadows",
            "xhs": "candid sunlit lifestyle photo of a commuter's hand holding a modern frameless smartphone near a bright train window with realistic city bokeh",
            "dy": "tight high-clarity close-up of a sleek dark-glass smart device lens and machined aluminum frame catching crisp natural window light",
            "bili": "widescreen documentary shot of an industrial design workbench with precision calipers, realistic smart hardware chassis, and engineering blueprints (no readable text)",
        },
    ),
    (
        ("隐私", "安全", "封号", "漏洞", "骗", "克隆", "声音", "人脸", "合规", "监管", "禁令", "数据泄露"),
        "数字隐私边界与真实防骗安全场景",
        {
            "wechat": "a realistic frosted glass privacy partition in a bright modern office with a closed brushed-metal laptop and mechanical brass lock key placed cleanly in center focus",
            "xhs": "a calm sunlit desk with a smartphone placed face-down beside a clean glass of water and a frosted privacy screen protector, authentic everyday safety mood",
            "dy": "close-up documentary shot of a smartphone microphone grille and lens shutter slider in sharp focus under crisp daylight, high-alert realistic clarity",
            "bili": "widescreen documentary photography of a modern cybersecurity monitoring room through clean architectural glass, physical hardware security keys on a real steel desk",
        },
    ),
    (
        ("裁员", "岗位", "职场", "员工", "开源", "离职", "工作流", "办公", "效率", "团队", "开发者", "代码"),
        "真实科技职场与开发者工作流现场",
        {
            "wechat": "an authentic contemporary sunlit tech office desk with an open matte-black laptop, mechanical keyboard, notebook, and glass-walled meeting room softly out of focus behind",
            "xhs": "bright overhead-angle candid shot of a real creator's wooden desk with laptop, wireless mouse, ceramic cup, and warm sunlight stripes",
            "dy": "close-up candid shot of hands typing quickly on a tactile mechanical keyboard next to a real desk clock in crisp natural daylight",
            "bili": "widescreen documentary view of a real software engineering studio with dual monitors displaying blurred IDE geometry (no readable code), whiteboards, and natural window light",
        },
    ),
)

_DEFAULT_REALISTIC_SCENES: dict[str, str] = {
    "wechat": "an authentic modern technology newsroom desk with an open matte-aluminum laptop, metallic pen, and clean architectural glass backdrop under calm natural daylight",
    "xhs": "a bright minimalist everyday wooden desk near a sunlit window with a sleek smartphone, notebook, and subtle modern tech accessories in natural morning light",
    "dy": "a razor-sharp close-up of a contemporary glass-and-aluminum smart device held in natural daylight with crisp architectural depth behind",
    "bili": "a widescreen documentary shot of a real modern technology research studio with physical hardware modules, optical glass instruments, and clean natural daylight",
}

_ALT_REALISTIC_ANGLES: dict[str, str] = {
    "wechat": "clean overhead-45-degree real-world still life of precision metallic tech hardware, matte paper briefing sheets (blank, no text), and subtle architectural glass refraction",
    "xhs": "candid window-side real-life detail shot with warm sunlit desktop texture, smartphone edge-lighting, and crisp minimal depth of field",
    "dy": "tight vertical macro documentary detail of tactile physical hardware switches, glass screen reflection, and crisp real-world shadow geometry",
    "bili": "wide architectural documentary establishing frame of an authentic modern glass-and-steel innovation lab in crisp morning daylight",
}

_ANTI_AI_REALISM_GUARD = (
    "authentic real-world editorial photography, subtle natural 35mm sensor grain, true physical textures and optical lens imperfections, "
    "strictly NO AI-art plastic gloss, NO 3D render look, NO anime or fantasy elements, NO glowing holographic brains or sci-fi neon clichés, "
    "ZERO embedded text, ZERO letters, ZERO numbers, ZERO brand logos, ZERO watermarks"
)


def _extract_content_facts(title: str, body_text: str) -> tuple[str, list[str], dict[str, str]]:
    """Extract real-world subject cues and matched photographic scenes directly from content."""
    combined = f"{title}\n{body_text}"
    lower = combined.lower()

    matched_label = "前沿科技与现实应用场景"
    matched_scenes = _DEFAULT_REALISTIC_SCENES
    best_hits = 0
    for keywords, label, scene_map in _CONTENT_SCENE_RULES:
        hits = sum(1 for kw in keywords if kw.lower() in lower)
        if hits > best_hits:
            best_hits = hits
            matched_label = label
            matched_scenes = scene_map

    # Extract concrete numeric/entity anchors from content for human reference in header
    cues: list[str] = []
    nums = re.findall(r"(?:\$?\d+(?:\.\d+)?\s*(?:美元|元|块|倍|%|万|亿|折|小时|秒|天))", combined)
    for n in nums:
        cleaned = re.sub(r"\s+", "", n)
        if cleaned not in cues:
            cues.append(cleaned)
        if len(cues) >= 3:
            break

    entities = (
        "Google", "Gemini", "OpenAI", "ChatGPT", "Claude", "DeepSeek", "Kimi",
        "Apple", "Tesla", "NVIDIA", "京东", "微信", "字节", "豆包", "阿里", "华为", "腾讯",
    )
    for ent in entities:
        if ent.lower() in lower and ent not in cues:
            cues.append(ent)
        if len(cues) >= 6:
            break

    return matched_label, cues, matched_scenes


_THEME_ENGLISH_MOOD: dict[str, str] = {
    "云端算力账单与开发者定价变动": "quiet financial pressure of rising cloud computing costs represented through real-world billing paperwork and engineering workspace details",
    "智能代下单与日常消费支付场景": "everyday modern convenience of automated home delivery and mobile checkout captured in an authentic residential interior",
    "真实算力基础设施与芯片硬件现场": "precision industrial reality of modern semiconductor hardware and physical server infrastructure",
    "真实智能终端与日常出行硬件场景": "tactile industrial design of next-generation personal smart devices in real everyday environments",
    "数字隐私边界与真实防骗安全场景": "calm personal digital security and physical privacy boundaries in everyday modern life",
    "真实科技职场与开发者工作流现场": "focused contemporary software engineering studio and authentic human-centered technology workflow",
    "前沿科技与现实应用场景": "grounded contemporary technology journalism capturing real-world tools and calm modern architecture",
}


def build_platform_cover_prompts(
    *,
    platform: str,
    title: str,
    body_text: str = "",
    slug: str = "",
    date_str: str = "",
) -> dict:
    """Build unique, content-grounded, photorealistic tech cover prompts for a single platform."""
    key = platform.lower().strip()
    if key not in PLATFORM_COVER_SPECS:
        raise ValueError(f"Unsupported cover prompt platform: {platform}")

    spec = PLATFORM_COVER_SPECS[key]
    theme_label, cues, scene_map = _extract_content_facts(title, body_text)
    primary_scene = scene_map[key]
    alt_scene = _ALT_REALISTIC_ANGLES[key]
    mood_en = _THEME_ENGLISH_MOOD.get(theme_label, _THEME_ENGLISH_MOOD["前沿科技与现实应用场景"])

    # Deterministic per-pipeline signature so two pipelines on the same article stay visibly distinct
    sig = hashlib.sha256(f"{date_str}|{slug}|{key}|{title}".encode("utf-8")).hexdigest()[:8]

    prompt_a = (
        f"{spec.framing_en}; {primary_scene}; visual story mood conveying {mood_en}; "
        f"{spec.camera_primary_en}; {spec.lighting_primary_en}; "
        f"aspect ratio {spec.aspect_ratio} ({spec.resolution}); {_ANTI_AI_REALISM_GUARD}."
    )
    prompt_b = (
        f"{spec.framing_en}; {alt_scene}, paired subtly with elements of {primary_scene}; "
        f"visual story mood conveying {mood_en}; "
        f"{spec.camera_alt_en}; {spec.lighting_alt_en}; "
        f"aspect ratio {spec.aspect_ratio} ({spec.resolution}); {_ANTI_AI_REALISM_GUARD}."
    )

    return {
        "platform": key,
        "labelCn": spec.label_cn,
        "resolution": spec.resolution,
        "aspectRatio": spec.aspect_ratio,
        "styleSummary": spec.style_summary_cn,
        "compositionNote": spec.composition_note_cn,
        "contentTheme": theme_label,
        "contentCues": cues,
        "signature": sig,
        "prompts": [prompt_a, prompt_b],
    }


def render_internal_cover_prompts_txt(
    *,
    platform: str,
    title: str,
    body_text: str = "",
    slug: str = "",
    date_str: str = "",
    custom_prompts: list[str] | None = None,
) -> str:
    """Render standalone `cover-prompts.internal.txt` for manual Nano Banana generation."""
    info = build_platform_cover_prompts(
        platform=platform,
        title=title,
        body_text=body_text,
        slug=slug,
        date_str=date_str,
    )
    prompts = custom_prompts if custom_prompts and len(custom_prompts) >= 1 else info["prompts"]
    p1 = prompts[0]
    p2 = prompts[1] if len(prompts) > 1 else info["prompts"][1]
    cues_str = " / ".join(info["contentCues"]) if info["contentCues"] else "以当前文章/视频核心事件为实景依据"

    lines = [
        f"# 内部手动封面提示词（{info['labelCn']}专属 · 勿复制到发布正文）",
        f"# 对应内容：{date_str or 'N/A'} / {slug or 'N/A'} — {title}",
        f"# 专属尺寸与画幅：{info['resolution']}（{info['aspectRatio']}）",
        f"# 视觉定位：{info['styleSummary']}",
        f"# 内容映射：{info['contentTheme']}（关键锚点：{cues_str}）",
        f"# 构图要点：{info['compositionNote']}",
        f"# 管线唯一编号：{info['platform']}-{info['signature']}（与其他平台完全独立不重复）",
        "# 使用方式：按当前剩余免费额度，直接复制方案 1 或方案 2 到网页端手动生图并下载保存即可；成图须无文字、无水印、无塑料 AI 味。",
        "",
        f"1: {p1}",
        "",
        f"2: {p2}",
        "",
    ]
    return "\n".join(lines)
