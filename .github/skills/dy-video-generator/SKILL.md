---
name: dy-video-generator
description: "从值得出稿的 fengsKB 文章生成抖音专属写实竖屏口播短视频（1080×1920，35–42s，字幕居中、前10秒快切、停顿≤200ms）与独立 9:16 写实封面提示词，适配跨平台 7 源素材引擎、动态 FengsKBJobVideo 与 Google Drive 直传。Use when: 抖音视频、dy 视频、DyVideo、每日按质择优路C。"
argument-hint: "博客文章路径（如 docs/blog/2027-01-01-jd-joyai-first-order.md）"
---

# 抖音竖屏写实视频生成（按质择优 + 独立写实封面提示词版）

本 skill 只负责**抖音（`dy`）**平台，产出独立成片、抖音发布配套与**抖音专属 `cover-prompts.internal.txt`**，严禁与小红书/B站共用同一 MP4。**不必每日强出，窗口内无达到抖音强反差/2秒防坑门槛的稿件则直接跳过本轨。**
统一底层能力：`pipeline/` CLI + `PLATFORM_PROFILES["dy"]` + 7 源素材引擎 + 动态模板 `FengsKBJobVideo`（[XhsVideo.tsx](../../../video/src/XhsVideo.tsx)），**不再按 slug 复制 `fetch-clips-*.py` / `generate-bgm-*.py`，也不再每条视频手改 `Root.tsx`**。

---

## 抖音专属硬性规范（与小红书/B站的核心差异）

1. **命名规范**：成片 `<yyyy-mm-dd>-dy-<slug>.mp4` + 配套 `<yyyy-mm-dd>-dy-<slug>-发布配套.md` + 独立内部制图参考 `cover-prompts.internal.txt`，上传至 `gdrive:fengsKB-publish/<yyyy-mm-dd>/dy-<slug>/`。
2. **黄金时长（硬红线）**：**35–42 秒**（30fps 下 `1050–1260` 帧，目标 **38 秒**）。
3. **极速开场与节奏（抖音专属，程序自动强制执行）**：
   - **首句 ≤12 字，2.5 秒内抛反常识暴击或 2 秒防坑警告**（压低 2 秒跳出率）；
   - **前 10 秒内至少 2 次镜头切换**：`pipeline/render/profiles.py` 自动为 `dy` 启用 `fast_opening_cuts`（前两段短切 ≤125–135 帧）；
   - **句间停顿 ≤200ms + 快语速（`+14% / +10%`）**：`normalize_sentences_for_platform(..., "dy")` 自动收紧句间停顿，防止后半段掉完播；
   - 结尾互动引导固定用**二选一打字**（如「同意打 1，不同意打 2」）；
   - 音色按 seed 轮换，抖音默认 `zh-CN-YunxiNeural`。
4. **字幕位置与抖音专属写实封面规范（强制）**：
   - **必须使用 `captionAnchor: "middle"`**（字幕落在 y≈880–1060，自动避开抖音底部作者昵称/文案区；`job_runner.py` 对 `platform="dy"` 强制锁定）；
   - 封面大字 **≤8 字**；数字卡 1–3 张随机分布；转场按 seed 随机排序；`playbackRate` 严禁低于 `0.90`（切点对齐字幕句边界）；
   - **抖音专属独立 `cover-prompts.internal.txt`（绝不与其他平台重复）**：
     - 规格固定 **`1080×1920`（`9:16` 竖屏强冲击特写）**，视觉定位为**近景特写纪实科技摄影**（贴近本条视频具体事件，强对比强焦点集中在中上部，底部 25% 与右侧留白避开抖音按钮与文案遮挡，去 AI 塑料味、无文字、无水印），由 `pipeline/cover/prompts.py` 根据本条视频文案自动生成并写入独立文件 `cover-prompts.internal.txt`，供作者看额度手动生图。
5. **7 源免费无水印素材 & 质量去重硬门槛**：
   - 统一通过 `pipeline` 7 源抓取（`flow-clips` → `self-shot` → `pixabay` → `mixkit` → `wikimedia` CC0/PD → `nasa` → `internet-archive` PD/CC0；已淘汰 Pexels 与 Coverr）。
   - **硬质检**：1080p 优先、灰度均值 **≥95/255**、暗像素 **<35%**、零水印、**7 天 `data/media-history.json` 资产 ID 与 dHash 去重**、**连续 2 天禁同 `sceneType`**、同批 3–4 段动作/景别/色调两两不同；避开「民警/警察/制服/公职身份」画面，直接换中性实拍。
   - **宁缺勿滥**：无值得出稿件或素材不达标即跳过抖音并如实汇报，绝不硬凑。
6. **画面与配套纯净 & 安全红线**：
   - **严禁**在画面、Composition `tag`、`*-发布配套.md` 或 `README-copy.txt` 中出现「画面示意」「AI 生成」「AI 合成」、「Nano Banana」、「Prompt 1/2」、「rclone」、分辨率/帧率/编码参数或合规声明（封面提示词只允许隔离在 `cover-prompts.internal.txt` 中）；
   - 遇配额报错（退出码 `42`）立即停机；收尾清理临时媒体与抽帧，大体积文件不入 Git，不自动 commit/push。

---

## 跨平台标准执行流程

1. **编写任务声明** `jobs/<yyyy-mm-dd>-<slug>-dy.json`（含 `platform: "dy"`、`topic`、`title`（封面大字 ≤8 字）、`seed`、`statCards`、`media.slots`（≥3 个不重复 `sceneType`）、`bgm.mood`、`narration.sentences`、`altTitles`（≤18 字抖音语感）、`tags`），校验：
   ```bash
   python3 -m pipeline job validate jobs/<yyyy-mm-dd>-<slug>-dy.json
   ```
2. **一键端到端执行**（自动应用抖音快切、≤200ms 停顿、`captionAnchor="middle"`、`YunxiNeural`、7 源质检、独立 `cover-prompts.internal.txt` 与 Drive 直传）：
   ```bash
   python3 -m pipeline render run \
     --job jobs/<yyyy-mm-dd>-<slug>-dy.json \
     --record-history \
     --strict-duration \
     --upload
   ```
3. **收尾清理**：清理 `video/public/media/clips-<slug>-dy/` 临时文件；交付目录含成片、纯净发布配套和独立 `cover-prompts.internal.txt`（由作者看额度手动生图）。
