---
name: xhs-video-generator
description: "从 fengsKB 博客文章生成写实风格的小红书竖屏口播短视频（1080×1920，30fps）。Use when: 用户要求为博客文章生成小红书视频、竖屏口播视频、XhsVideo、Remotion 竖屏成片，或需要将新文章转为写实短片。"
argument-hint: "博客文章路径或 URL（如 docs/blog/2026-11-28-iron-clocks-in.md）"
---

# 小红书竖屏写实视频生成（XhsVideo）

基于 [video/src/XhsVideo.tsx](../../../video/src/XhsVideo.tsx)、[video/src/Root.tsx](../../../video/src/Root.tsx) 与 [video/scripts/voice-xhs.py](../../../video/scripts/voice-xhs.py)，将博客文章转化为 1080×1920 竖屏写实口播视频。

## 硬性约束（Agent 必须遵守）

1. **成片命名规则（强制）**：最终渲染视频统一输出到 `video/out/<yyyy-mm-dd>-xhs-<slug>.mp4`，其中 `<yyyy-mm-dd>` 必须取自**材料源文章的日期**（即博客文件名日期或 frontmatter `date`，如 `docs/blog/2026-11-28-iron-clocks-in.md` 对应 `video/out/2026-11-28-xhs-iron-clocks-in.mp4`）。
2. **成片时长（强制）**：最终口播成片必须控制在 **60–70 秒**；目标优先 64 秒左右，单次成片不得短于 60 秒或超过 70 秒。脚本、配音、字幕和时间轴需围绕这个时长范围逐项实测，不得以文稿篇幅或素材总长度自动决定成片时长。以 30fps 为准，成片帧数必须落在 `1800–2100` 帧之间。
3. **最多十个图片（严格 ≤ 10 张）**：整个任务周期内收集的候选图片/素材封面、抽帧预览图、关键帧预检图与成片验收图，**累计最多 10 张图片**（不多收集、不多提供、不多使用）。
4. **零水印（硬门槛，零容忍）**：只用原片干净、可验证、许可适用且无任何第三方标识的素材。禁止图库 Logo、平台角标、台标、频道名、账号名、点赞提示、二维码、字幕贴纸、广告、日期戳、生成软件水印、AIGC 标签、版权遮罩、提示词残留、UI 截图及由下载页叠加的播放控件或分享按钮。发现任何形式的标记、图标、文字角标或嵌入式签名，整条素材直接淘汰；不得裁切、放大、镜像、换色、遮罩、覆盖或重编码来“去掉”水印。不得把平台首页、APP 截图、带 UI 的压缩预览或来自账号转载页的二次转载当成素材。只允许本片作者设置的口播字幕、日期标签、数字卡和必要场景标注，不得误植平台 Logo 或第三方媒体标识。使用生成场景时，提示词和参数必须明确要求画面内不出现水印、Logo、角标、二维码、字幕、品牌名或界面 UI；成片发现残留时整批重做素材，不贴补遮盖。
5. **大体积媒体不推 Git**：[video/.gitignore](../../../video/.gitignore) 已忽略 `*.mp4`、`*.mp3`、`*.wav`、`out/` 与 `public/media/**/*.jsonl`。禁止 `git add -f` 任何大体积音视频；仅代码逻辑、脚本配置与 `src/generated/*.json` 可入库；未经用户明确授权不得 `git commit` 或 `git push`。
6. **先核查原文再写文案**：所有数字、时间、人物、金额、结论必须来自仓库内真实文章（如 `docs/blog/*.md`），禁止编造或跨篇串用数据。
7. **写实与小红书原生观感**：禁止 PPT 式顶栏/底栏/进度条与 3D 塑料动漫风；采用写实动态镜头、`XhsVideo` 35mm 轻量胶片颗粒、四角暗角、微运镜与跨段叠化，字幕居中偏下且右侧预留小红书互动栏安全区（`right: 92`）。图库实拍标注“画面示意”，生成场景标注“生成画面示意”，不得冒充案件或新闻现场。
8. **每次全部换新**：新选题、同篇返工均是独立批次。允许下载本项目从未使用过的实拍原片，也允许本地原创生成，标准是真实感和新内容。所有镜头、背景、配音、配乐及使用的音效均为本批次新素材；同一原片在片内也不得重复使用。代码程序生成的图像必须从零绘制，不得复用、描摹或拼接历史素材；脚本、生成参数和 SHA-256 纳入素材清单。候选图、程序生成图、预览图和验收图都计入最多 10 张图片的总量。可沿用组件、声音人选和音乐风格，不沿用媒体文件。重新下载同一作品、旧片截取、改名、重编码、镜像或照搬旧分镜均不算新。无合格素材时报告缺项并保留旧片，不擅自安装、付费或使用登录态。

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
       "10~13 句口语短句，单句 <=30 字，可用冒号/破折号制造自然停顿；配音总时长必须实测落在 60~70 秒，目标约 64 秒",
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
2. 用 Remotion 内置 `ffprobe.exe` / `ffmpeg.exe`（位于 `video/node_modules/@remotion/compositor-win32-x64-msvc/`）检查分辨率、帧率与时长；**整套流程仅抽取并查看关键预览图（含候选图与成片抽帧总计不超过 10 张）**。逐条播放或逐帧巡检候选素材的开头、中段、结尾及镜头移动过程，确认画面无任何水印、角标、Logo、二维码、字幕贴纸、账号名、平台 UI 或版权遮罩。全片只保留清晰干净的原片或从零生成的镜头；裁掉角标、遮住标记、修改画面边缘或镜像素材均不视为去水印，直接淘汰。确认无卡通假面感后保留最终 4–5 段主镜头。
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
2. 用 `ffprobe` 校验输出为 `1080x1920`、`30fps`、`h264` + `aac`（48kHz 双声道），且时长与音频一致并落在 **60.00–70.00 秒**；帧数必须在 `1800–2100` 帧之间。若成片不足 60 秒或超过 70 秒，不得交付，需先调整口播文本、停顿或时间轴后重渲染。用 ffmpeg 按等间距抽帧，覆盖开场、每个镜头切换、数字卡、结尾金句及片尾，抽帧数量与候选图、预览图合计仍不得超过 10 张。逐帧肉眼核查全片的任意位置不得出现任何第三方水印、角标、Logo、二维码、账号名、字幕贴纸、平台 UI、广告、版权遮罩或生成软件标记；作者自己的口播字幕、日期标签和数字卡不属于水印。只要任一帧存在可疑标识，就判定整批未通过，退回素材筛选或重生成，禁止裁切、遮盖、模糊、二次打码或局部修补后继续交付。
3. 同篇返工先渲染到本批次暂存路径，通过上述验收后才替换规范命名的成片。运行 `git status --short` 确认大体积媒体文件未被列入变更。素材清单必须逐条记录来源作品、授权页、文件路径与 SHA-256，并明确标记最终验收状态；未经零水印全片验收不得交付成片，不得声称已完成“小红书视频”。
