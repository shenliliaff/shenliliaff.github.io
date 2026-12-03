---
name: xhs-video-generator
description: "从 fengsKB 博客文章生成写实风格的小红书竖屏口播短视频（1080×1920，30fps）。Use when: 用户要求为博客文章生成小红书视频、竖屏口播视频、XhsVideo、Remotion 竖屏成片，或需要将新文章转为写实短片。"
argument-hint: "博客文章路径或 URL（如 docs/blog/2026-11-28-iron-clocks-in.md）"
---

# 小红书竖屏写实视频生成（XhsVideo）

基于 [video/src/XhsVideo.tsx](../../../video/src/XhsVideo.tsx)、[video/src/Root.tsx](../../../video/src/Root.tsx) 与 [video/scripts/voice-xhs.py](../../../video/scripts/voice-xhs.py)，将博客文章转化为 1080×1920 竖屏写实口播视频。

## 硬性约束（Agent 必须遵守）

1. **成片命名规则（强制）**：最终渲染视频统一输出到 `video/out/<yyyy-mm-dd>-xhs-<slug>.mp4`，其中 `<yyyy-mm-dd>` 必须取自**材料源文章的日期**（即博客文件名日期或 frontmatter `date`，如 `docs/blog/2026-11-28-iron-clocks-in.md` 对应 `video/out/2026-11-28-xhs-iron-clocks-in.mp4`）。
2. **最多十个图片（严格 ≤ 10 张）**：整个任务周期内收集的候选图片/素材封面、抽帧预览图、关键帧预检图与成片验收图，**累计最多 10 张图片**（不多收集、不多提供、不多使用）。
3. **零水印**：只用原生无水印输出或许可适用的无水印下载原片。发现图库标识、平台角标、字幕贴纸、二维码或生成水印时直接弃用，不裁切或遮盖标记。
4. **大体积媒体不推 Git**：[video/.gitignore](../../../video/.gitignore) 已忽略 `*.mp4`、`*.mp3`、`*.wav`、`out/` 与 `public/media/**/*.jsonl`。禁止 `git add -f` 任何大体积音视频；仅代码逻辑、脚本配置与 `src/generated/*.json` 可入库；未经用户明确授权不得 `git commit` 或 `git push`。
5. **先核查原文再写文案**：所有数字、时间、人物、金额、结论必须来自仓库内真实文章（如 `docs/blog/*.md`），禁止编造或跨篇串用数据。
6. **写实与小红书原生观感**：禁止 PPT 式顶栏/底栏/进度条与 3D 塑料动漫风；采用写实动态镜头、`XhsVideo` 35mm 轻量胶片颗粒、四角暗角、微运镜与跨段叠化，字幕居中偏下且右侧预留小红书互动栏安全区（`right: 92`）。图库实拍标注“画面示意”，生成场景标注“生成画面示意”，不得冒充案件或新闻现场。
7. **每次全部换新**：新选题、同篇返工均是独立批次。允许下载本项目从未使用过的实拍原片，也允许本地原创生成，标准是真实感和新内容。所有镜头、背景、配音、配乐及使用的音效均为本批次新素材；同一原片在片内也不得重复使用。代码程序生成的图像必须从零绘制，不得复用、描摹或拼接历史素材；脚本、生成参数和 SHA-256 纳入素材清单。候选图、程序生成图、预览图和验收图都计入最多 10 张图片的总量。可沿用组件、声音人选和音乐风格，不沿用媒体文件。重新下载同一作品、旧片截取、改名、重编码、镜像或照搬旧分镜均不算新。无合格素材时报告缺项并保留旧片，不擅自安装、付费或使用登录态。

## 标准执行流程

### Step 1：核查文章并编写口播脚本
1. 读取目标博客 Markdown（若用户给的是线上 URL，先定位本地 `docs/blog/<yyyy-mm-dd>-<slug>.md`），记录**材料源日期 `<yyyy-mm-dd>`** 与 `<slug>`，提取核心冲突、2–4 个经原文核实的关键数字与结尾金句。
2. 新建 `video/scripts/xhs-<slug>.json`（默认使用温暖自然的 `zh-CN-XiaoxiaoNeural`，也可按句指定 `pauseAfterMs`、`rate`、`pitch` 强化口语停顿感）：
   ```json
   {
     "title": "口语化短标题（<=22字）",
     "date": "MM.DD",
     "voice": "zh-CN-XiaoxiaoNeural",
     "fps": 30,
   "audio": "media/clips-<slug>/<batch>/narration.mp3",
   "captions": "generated/captions-<slug>-<batch>.json",
   "timeline": "generated/timeline-<slug>-<batch>.json",
     "sentences": [
       "10~13 句口语短句，单句 <=30 字，可用冒号/破折号制造自然停顿；总时长控制在 55~72 秒",
       { "text": "转折或金句可单独微调停顿和语速。", "pauseAfterMs": 480, "rate": "-4%", "pitch": "-2Hz" }
     ]
   }
   ```

### Step 2：本批次生成配音、实测字幕和配乐
1. 使用仓库虚拟环境执行（逐句自然停顿合成 + 呼吸间隙 + 棚内近讲暖声母带）：
   ```powershell
   .\.venv\Scripts\python.exe video\scripts\voice-xhs.py video\scripts\xhs-<slug>.json
   ```
2. 生成本批次独立编配的新配乐，输出到本批次目录，在组合中显式传 `bgmSrc`。不要直接使用组件默认配乐，不覆盖其他作品的音频。配音亦走新的批次路径；重新实测字幕和时长。

### Step 3：获取并核验本批次的全新镜头
1. 先查本篇上一版分镜、已有组合和制作记录。围绕本篇口播选 4–5 个动作与构图各不相同的新分镜，下载未用过且单条授权适用的实拍，或本地生成写实动态镜头，存入 `video/public/media/clips-<slug>/<batch>/`；单段时长建议 ≥ 14 秒。不把静态图平移、放大或素材拼贴当成新生成的动态镜头。
2. 用 Remotion 内置 `ffprobe.exe` / `ffmpeg.exe`（位于 `video/node_modules/@remotion/compositor-win32-x64-msvc/`）检查分辨率、帧率与时长；**整套流程仅抽取并查看关键预览图（含候选图与成片抽帧总计不超过 10 张）**，确认**画面无任何水印/角标/Logo**、无卡通假面感后保留最终 4–5 段主镜头。
3. **流畅度硬规范**：禁止使用 `ffmpeg` `setpts` 慢放，也**不要在组件里使用 `< 0.78` 的低倍速慢放**（25fps 素材慢放会明显卡顿）；保持 `playbackRate` 在 `0.85 ~ 1.0`，并确保 `clipDurationSec >= (frames + crossfadeFrames) / 30 * playbackRate` 避免尾部定格。
4. 在本批次保留可追溯清单：角色、分镜或编配、文件路径、SHA-256。下载项记录平台、作品 ID、作品页及单条授权；生成项记录工具和任务 ID 或本地参数。渲染前与本批次及历史清单、已有媒体比对；来源 ID 或哈希重复均退回。哈希不同不证明内容不同，还需核查分镜和画面；未通过不渲染。

### Step 4：注册 Composition 并配置 `XhsVideo`
1. 在 [video/src/Root.tsx](../../../video/src/Root.tsx) 导入本批次时间轴；新增同名 Composition，返工时只更新目标 Composition，不重复注册 ID。
2. 在 `defaultProps` 中配置：
   - `title`、`date`、`tag`、`audioSrc`、`captions` 和本批次专属 `bgmSrc`；所有媒体引用均指向本批次。
   - `clips`：各段 `frames` 之和严格等于 `timeline.durationInFrames`，配合 `focal`（`objectPosition`）、`motion`（`push` / `pull` / `pan-left` / `pan-right`）与 `cutStyle`（`dissolve` / `push-in` / `slide-left` / `slide-up` / `dip-black` 转场）
   - `statCards`：按字幕索引 `idx` 绑定 2–4 个核心数字卡
   - `quoteIdx`：指向结尾金句下标（默认最后一句 `captions.length - 1`）

### Step 5：静态检查与关键帧预检
1. 在 `video/` 目录运行类型与代码检查：
   ```powershell
   npx tsc --noEmit
   npx eslint src/Root.tsx src/XhsVideo.tsx
   ```
2. 抽取少数关键帧（如开场、数字卡、结尾金句，与素材预览图合计仍 **≤ 10 张**）确认文字不溢出、亮背景不吃字、构图主体居中：
   ```powershell
   .\node_modules\.bin\remotion.cmd still Xhs<PascalSlug> out\xhs-<slug>-frames\still-45.png --frame=45 --browser-executable="C:/Program Files/Google/Chrome/Application/chrome.exe"
   ```

### Step 6：渲染成片与最终验收
1. 按命名规范 `yyyy-mm-dd-xhs-<slug>.mp4`（`<yyyy-mm-dd>` 为材料源日期）渲染完整 1080×1920 MP4：
   ```powershell
   .\node_modules\.bin\remotion.cmd render Xhs<PascalSlug> out\<yyyy-mm-dd>-xhs-<slug>.mp4 --crf=20 --concurrency=2 --browser-executable="C:/Program Files/Google/Chrome/Application/chrome.exe"
   ```
2. 用 `ffprobe` 校验输出为 `1080x1920`、`30fps`、`h264` + `aac`（48kHz 双声道）且时长与音频一致；从成片抽 2–3 帧用视觉查看确认最终压制无误且**全程无任何水印/角标**。
3. 同篇返工先渲染到本批次暂存路径，通过上述验收后才替换规范命名的成片。运行 `git status --short` 确认大体积媒体文件未被列入变更。
