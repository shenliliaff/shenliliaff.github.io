---
name: xhs-video-generator
description: "从值得出稿的 fengsKB 文章生成小红书专属写实竖屏口播短视频（1080×1920，30–40s）与独立 3:4 写实封面提示词，适配跨平台 7 源素材引擎、动态 FengsKBJobVideo 与 Google Drive 直传。Use when: 小红书视频、xhs 视频、XhsVideo、每日按质择优路B。"
argument-hint: "博客文章路径（如 docs/blog/2027-01-01-jd-joyai-first-order.md）"
---

# 小红书竖屏写实视频生成（按质择优 + 独立写实封面提示词版）

本 skill 只负责**小红书（`xhs`）**平台，产出独立成片、小红书交付配套与**小红书专属 `cover-prompts.internal.txt`**，严禁与抖音/B站共用同一 MP4。**不必每日强出，窗口内无达到小红书生活/钱包痛点门槛的稿件则直接跳过本轨。**
统一底层能力：`pipeline/` CLI + 7 源素材引擎 + 动态模板 `FengsKBJobVideo`（[XhsVideo.tsx](../../../video/src/XhsVideo.tsx)），**不再按 slug 复制 `fetch-clips-*.py` / `generate-bgm-*.py`，也不再每条视频手改 `Root.tsx`**。

---

## 小红书专属硬性规范（必须全部满足）

1. **命名规范**：成片 `<yyyy-mm-dd>-xhs-<slug>.mp4` + 配套 `<yyyy-mm-dd>-xhs-<slug>-交付配套.md` + 独立内部制图参考 `cover-prompts.internal.txt`，上传至 `gdrive:fengsKB-publish/<yyyy-mm-dd>/xhs-<slug>/`。
2. **黄金时长（硬红线）**：**30–40 秒**（30fps 下 `900–1200` 帧，目标 **34 秒**）。前 15 秒必须甩完核心数字与结论，后段只留证据与互动引导。
3. **口播与互动设计**：
   - 首句 ≤14 字，**2.5 秒内直击钱包 / 家人 / 日常生活痛点**，严禁报日期或外媒名字；
   - 全片 8–10 句紧凑短句（140–190 字，单句 ≤26 字），自然偏快语速（`+10% / +6%`）；
   - 最后一句固定为**报数型 / 晒经历型互动引导**（如「评论区报个数 / 晒晒你的经历」），绑定 `quoteIdx`；
   - 音色按 seed 轮换，小红书默认 `zh-CN-XiaoxiaoNeural`（防骗题材可选稳重音色）。
4. **排版、画面与小红书专属写实封面规范**：
   - 字幕 `captionAnchor: "bottom"`（`bottom: 305`，右侧留 `right: 92` 避开小红书互动栏），Linux 云端使用 `Noto Sans CJK SC` 回退；
   - 数字卡 1–3 张浮动、位置随机分布；转场按 seed 在 `dissolve/push-in/slide-left/slide-up/dip-black` 随机排序；
   - **流畅度硬规范**：`playbackRate` 严禁低于 `0.90`（保持 `0.90–1.0`），镜头切点对齐字幕句子边界，杜绝慢放与音画错位；
   - **小红书专属独立 `cover-prompts.internal.txt`（绝不与其他平台重复）**：
     - 规格固定 **`1200×1600`（`3:4` 竖版杂志感）**，视觉定位为**生活化写实科技摄影**（贴近本条视频具体内容的真实桌面/日常消费/通勤场景、明亮自然日光、上方 25% 柔和留白、去 AI 塑料味、无文字、无水印），由 `pipeline/cover/prompts.py` 根据本条视频文案自动生成并写入独立文件 `cover-prompts.internal.txt`，供作者看额度手动去生图；
     - 若不额外生图，也可在发布页手动取成片第 30 帧（约 1.0s 开场大字显现帧，大字 ≤14 字）。
5. **7 源免费无水印素材 & 质量去重硬门槛**：
   - 统一通过 `python3 -m pipeline media fetch` 从 7 源拉取：`flow-clips` → `self-shot` → `pixabay` → `mixkit` → `wikimedia`（默认仅 CC0/PD）→ `nasa` → `internet-archive`（默认仅 PD/CC0）。已淘汰 Pexels 与 Coverr。
   - **硬质检**：1080p 优先、灰度均值 **≥95/255**、暗像素（<60）占比 **<35%**、零水印/零绿幕/零暗调夜景、**7 天 `data/media-history.json` 资产 ID 与 dHash 去重**、**连续 2 天禁同 `sceneType`**、同批 3–4 段动作/景别/色调两两不同。
   - **宁缺勿滥**：任一槽位筛不出达标素材或当天无值得出的稿件时，**立刻跳过本平台并如实汇报**，绝不硬凑。
6. **敏感词脱敏 & 画面/文案纯净 & D9 熔断**：
   - 涉政机构、具体药品/治疗宣称、刑事细节、币圈爆仓、极限词必须前置脱敏；
   - 画面与 `*-交付配套.md` / `README-copy.txt` **严禁**出现栏目角标、分辨率/帧率/编码参数、「AI 生成」「AI 合成」「画面示意」、「Nano Banana」、「Prompt 1/2」、「rclone」或合规声明（封面提示词只允许存在 `cover-prompts.internal.txt` 中）；
   - 遇任何限流/配额报错（CLI 退出码 `42`）立即停机汇报；收尾清空全部临时媒体与抽帧，大体积音视频不入 Git，不自动 commit/push。

---

## 跨平台标准执行流程

1. **编写任务声明** `jobs/<yyyy-mm-dd>-<slug>-xhs.json`（含 `platform: "xhs"`、`topic`、`title`（≤14 字）、`seed`、`statCards`、`media.slots`（3–4 个不重复 `sceneType`）、`bgm.mood`、`narration.sentences`、`altTitles`、`tags`），校验：
   ```bash
   python3 -m pipeline job validate jobs/<yyyy-mm-dd>-<slug>-xhs.json
   ```
2. **一键端到端执行**（7 源抓取+QC+去重 → `edge-tts` 配音 → BGM 池/合成 → `FengsKBJobVideo` 渲染 → 产出纯净 `-交付配套.md` & 独立 `cover-prompts.internal.txt` → 直传 Google Drive）：
   ```bash
   python3 -m pipeline render run \
     --job jobs/<yyyy-mm-dd>-<slug>-xhs.json \
     --record-history \
     --strict-duration \
     --upload
   ```
3. **收尾清理**：确认 `video/public/media/clips-<slug>/` 下临时媒体与抽帧已清理、`git status --short` 无大体积音视频；交付目录包含成片、纯净发布配套和独立 `cover-prompts.internal.txt`（由作者看额度手动生图）。
