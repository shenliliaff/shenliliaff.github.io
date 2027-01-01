---
name: bili-video-generator
description: "从值得出稿的 fengsKB 文章生成 B 站专属写实竖屏口播短视频（1080×1920，42–50s，大写 B 命名、1–2 张数字卡）与独立 16:9 横版写实科技封面提示词，适配跨平台 7 源素材引擎、动态 FengsKBJobVideo 与 Google Drive 直传。Use when: B站视频、bili 视频、BiliVideo、每日按质择优路D。"
argument-hint: "博客文章路径（如 docs/blog/2027-01-01-jd-joyai-first-order.md）"
---

# B 站竖屏写实视频生成（按质择优 + 独立 16:9 写实封面提示词版）

本 skill 只负责 **B 站（`bili`）** 平台，产出独立成片、B 站发布配套与**B 站专属 16:9 `cover-prompts.internal.txt`**，严禁与小红书/抖音共用同一 MP4。**不必每日强出，窗口内无达到 B 站深度拆解/信息密度门槛的稿件则直接跳过本轨。**
统一底层能力：`pipeline/` CLI + `PLATFORM_PROFILES["bili"]` + 7 源素材引擎 + 动态模板 `FengsKBJobVideo`（[XhsVideo.tsx](../../../video/src/XhsVideo.tsx)），**不再按 slug 复制 `fetch-clips-*.py` / `generate-bgm-*.py`，也不再每条视频手改 `Root.tsx`**。

---

## B 站专属硬性规范（与小红书/抖音的核心差异）

1. **命名规范（强制大写 `B`）**：成片 **`<yyyy-mm-dd>-B-<slug>.mp4`** + 配套 **`<yyyy-mm-dd>-B-<slug>-发布配套.md`** + 独立内部制图参考 `cover-prompts.internal.txt`，上传至 `gdrive:fengsKB-publish/<yyyy-mm-dd>/B-<slug>/`。
2. **黄金时长（硬红线）**：**42–50 秒**（30fps 下 `1260–1500` 帧，目标 **46 秒**）。
3. **信息密度与双互动点（B 站专属）**：
   - 首句可稍稳、**信息密度前置**（8–10 句，170–220 字，单句 ≤28 字，语速 `+4% / +6%`），讲透「为什么 / 真相 / 怎么算」；
   - **中后段（约 65%–75% 处）加一次明确的三连/投票提问点**，结尾再落「投币收藏三连 + 深度追问」；
   - **数字卡刻意减量至 1–2 张**（`PLATFORM_PROFILES["bili"].max_stat_cards = 2` 自动截断），把信息密度留在口播而非满屏大字；
   - 音色按 seed 轮换，B 站默认 `zh-CN-XiaoyiNeural`。
4. **标题、简介、标签与 B 站专属 16:9 横版写实封面规范（强制）**：
   - 3 组备选标题 **20–35 字**，带「为什么 / 真相 / 怎么算」，拒绝标题党；
   - 简介 **100–250 字**（发生了什么 + 读者意义 + 结尾互动提问），**禁止外链、二维码、联系方式**；
   - **5–8 个逗号分隔 tag**；分区固定 **人工智能**，稿件类型选 **自制**，原始文件直传；
   - 字幕保持 `captionAnchor: "bottom"`（`bottom: 305`），`playbackRate` 严禁低于 `0.90`（切点对齐字幕句边界）；
   - **B 站专属独立 16:9 `cover-prompts.internal.txt`（绝不与其他平台重复）**：
     - 规格固定 **`1920×1080`（`16:9` 宽银幕横版）**，视觉定位为**科技纪录片级写实摄影**（真实工程现场、硬件细节、数据环境纵深与自然电影光影，贴近本条视频具体主题，去 AI 塑料味、无文字、无水印），由 `pipeline/cover/prompts.py` 根据本条视频文案自动生成并写入独立文件 `cover-prompts.internal.txt`，供作者按额度手动生图作 B 站横版封面；同时发布配套也附带横版取帧时间点参考（约 `00:01` 与数字卡帧）。
5. **7 源免费无水印素材 & 质量去重硬门槛**：
   - 统一通过 `pipeline` 7 源抓取（`flow-clips` → `self-shot` → `pixabay` → `mixkit` → `wikimedia` CC0/PD → `nasa` → `internet-archive` PD/CC0；已淘汰 Pexels 与 Coverr）。
   - **硬质检**：1080p 优先、信息密度型清晰实拍（办公/工厂/设备/图表/人物讲解）、灰度均值 **≥95/255**、暗像素 **<35%**、零水印、**7 天 `data/media-history.json` 去重**、**连续 2 天禁同 `sceneType`**、同批 3–4 段两两不同；无值得出稿件或素材不达标即跳过 B 站并如实汇报。
6. **画面与配套纯净 & 安全红线**：
   - **严禁**在画面、Composition `tag`、`*-发布配套.md` 或 `README-copy.txt` 中出现「画面示意」「AI 生成」「AI 合成」、「Nano Banana」、「Prompt 1/2」、「rclone」、分辨率/帧率/编码参数或合规声明（封面提示词只允许隔离在 `cover-prompts.internal.txt` 中）；
   - 遇配额报错（退出码 `42`）立即停机；收尾清理临时媒体与抽帧，大体积文件不入 Git，不自动 commit/push。

---

## 跨平台标准执行流程

1. **编写任务声明** `jobs/<yyyy-mm-dd>-<slug>-bili.json`（含 `platform: "bili"`、`topic`、`title`、`seed`、`statCards`（1–2 张）、`media.slots`（3–4 个不重复 `sceneType`）、`bgm.mood`、`narration.sentences`（含 65–75% 互动点 + 结尾三连追问）、`altTitles`（20–35 字）、`tags`（5–8 个）），校验：
   ```bash
   python3 -m pipeline job validate jobs/<yyyy-mm-dd>-<slug>-bili.json
   ```
2. **一键端到端执行**（自动应用 B 站大写 `B` 命名、1–2 张数字卡上限、`XiaoyiNeural`、独立 16:9 `cover-prompts.internal.txt` 与 Drive 直传）：
   ```bash
   python3 -m pipeline render run \
     --job jobs/<yyyy-mm-dd>-<slug>-bili.json \
     --record-history \
     --strict-duration \
     --upload
   ```
3. **收尾清理**：清理 `video/public/media/clips-<slug>-B/` 临时文件；交付目录含成片、纯净发布配套和独立 16:9 `cover-prompts.internal.txt`（由作者看额度手动生图）。
