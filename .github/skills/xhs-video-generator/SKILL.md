---
name: xhs-video-generator
description: "从 fengsKB 博客文章生成写实风格竖屏口播短视频，专供小红书平台（1080×1920，30fps）。Use when: 小红书视频、xhs 视频、竖屏口播视频、XhsVideo、Remotion 竖屏成片，或需要将新文章转为写实短片投放小红书。"
argument-hint: "博客文章路径或 URL（如 docs/blog/2026-11-28-iron-clocks-in.md）"
---

# 小红书竖屏写实视频生成（XhsVideo）

基于 [video/src/XhsVideo.tsx](../../../video/src/XhsVideo.tsx)、[video/src/Root.tsx](../../../video/src/Root.tsx) 与 [video/scripts/voice-xhs.py](../../../video/scripts/voice-xhs.py)，将博客文章转化为 1080×1920 竖屏写实口播视频。

**平台定位**：本 skill 只负责**小红书**平台，产出一条小红书竖屏成片与一份小红书交付配套。抖音见 `dy-video-generator`，B 站见 `bili-video-generator`；三平台各自独立选稿、独立脚本、独立成片，禁止一键分发同一 mp4。小红书首句直击钱包/家人场景，结尾用报数型互动引导，封面大字 ≤14 字。

## 硬性约束（Agent 必须遵守）

1. **成片命名规则（强制）**：`<yyyy-mm-dd>` 必须取自**材料源文章的日期**（即博客文件名日期或 frontmatter `date`，如 `docs/blog/2026-11-28-iron-clocks-in.md` 对应 `2026-11-28`）。小红书成片输出到 `video/out/<yyyy-mm-dd>-xhs-<slug>.mp4`，配套 `video/out/<yyyy-mm-dd>-xhs-<slug>-交付配套.md`。禁止复用抖音或 B 站的 mp4 改名重编码。
2. **黄金时长（强制）**：最终口播成片必须控制在 **38–52 秒**；目标优先 **42 秒左右**，单次成片不得短于 38 秒或超过 52 秒（优先保障新号完播率以突破初级流量池）。脚本、配音、字幕和时间轴需围绕这个时长范围逐项实测，不得以文稿篇幅或素材总长度自动决定成片时长。以 30fps 为准，成片帧数必须落在 `1140–1560` 帧之间。
3. **最多十个图片（严格 ≤ 10 张）**：整个任务周期内收集的候选图片/素材封面、抽帧预览图、关键帧预检图、封面导出图与成片验收图，**累计最多 10 张图片**（不多收集、不多提供、不多使用）。
   - **收尾时全部清空**：所有候选图、抽帧预览图、关键帧预检图和封面导出帧均为临时文件，不保留、不交付、不在输出目录留任何图片文件（见硬性约束第 9 条）。
4. **零水印与平台敏感词脱敏（硬门槛，零容忍）**：最终交付的成片与封面必须完全无任何第三方水印、角标、台标、频道名、账号名、点赞提示、二维码、字幕贴纸、广告、日期戳、生成软件水印、AIGC 标签或平台 UI。优先选用原片干净、无任何标识的素材；**若生成的素材或渲染后的视频带有水印、角标或生成软件标记，生成后必须执行去水印处理**（如通过 `ffmpeg` 裁切、边缘缩放、区域修复 `delogo` 或重生成替换彻底去掉水印），并抽帧验收确认无残留后再交付。只允许本片作者设置的口播字幕、日期标签、数字卡和必要场景标注，不得误植平台 Logo 或第三方媒体标识。使用生成场景时，提示词和参数尽量要求画面内不出现水印、Logo、角标、二维码、字幕、品牌名或界面 UI。**此外，口播文稿、字幕、标题及封面大字严禁出现小红书高危限流词**：海外涉政机构（国会/参议院/总统/法案）、具体药品名与疾病治疗宣称、血腥/色情/判刑罪名细节、加密货币爆仓炒作词，以及“最/第一/绝对”等广告极限词；遇相关背景须改为中性生活化表述，或提前预警改选安全稿件。
5. **大体积媒体不推 Git**：[video/.gitignore](../../../video/.gitignore) 已忽略 `*.mp4`、`*.mp3`、`*.wav`、`out/` 与 `public/media/**/*.jsonl`。禁止 `git add -f` 任何大体积音视频；仅代码逻辑、脚本配置与 `src/generated/*.json` 可入库；未经用户明确授权不得 `git commit` 或 `git push`。
6. **先核查原文再写文案**：所有数字、时间、人物、金额、结论必须来自仓库内真实文章（如 `docs/blog/*.md`），禁止编造或跨篇串用数据。
7. **写实与小红书原生观感**：禁止 PPT 式顶栏/底栏/进度条与 3D 塑料动漫风；采用写实动态镜头、`XhsVideo` 35mm 轻量胶片颗粒、四角暗角、微运镜与跨段叠化，字幕居中偏下且右侧预留小红书互动栏安全区（`right: 92`）。合规声明（“画面示意”“AI 合成”等）只写进发布配套，不叠加到画面上；不得冒充案件或新闻现场。
8. **每次全部换新，且不得与历史镜头雷同**：新选题、同篇返工均是独立批次。允许下载本项目从未使用过的实拍原片，也允许本地原创生成，标准是真实感和新内容。**「没用过同一条」还不够——与已发视频看起来差不多的镜头同样禁止**：同一场景（如同样的手机特写、同样的数据中心走廊、同样的办公桌视频通话）、同一动作（同样的打字/滑动/走路）、同一构图、同一光线色调或同一人物，都算雷同，必须换掉。下载前先查历史素材清单与已用 ID，下载后抽帧与最近几批成片比对；题材相近时改为不同镜头类型（手部特写→环境远景→屏幕录制→人物侧面），让观众一眼看出是新片。同一批次内 3–4 段镜头也必须动作、景别、构图各不相同，禁止把同一场景连拍拆成两段充数。所有镜头、背景、配音、配乐及使用的音效均为本批次新素材；同一原片在片内也不得重复使用。代码程序生成的图像必须从零绘制，不得复用、描摹或拼接历史素材；脚本、生成参数和 SHA-256 纳入素材清单。候选图、程序生成图、预览图和验收图都计入最多 10 张图片的总量。可沿用组件、声音人选和音乐风格，不沿用媒体文件。重新下载同一作品、旧片截取、改名、重编码、镜像或照搬旧分镜均不算新。无合格素材时报告缺项并保留旧片，不擅自安装、付费或使用登录态。
9. **输出与清理（强制，每次执行后必须完成）**：每次执行完成后，必须自动清理本批次产生的全部中间产物。`video/out/` 中本批次只保留两个文件：成品视频 `video/out/<yyyy-mm-dd>-xhs-<slug>.mp4` 与交付配套 `video/out/<yyyy-mm-dd>-xhs-<slug>-交付配套.md`，不新增其它文件或子目录。抖音与 B 站的成片由各自 skill 负责，不写入本批次。
   - **必须删除**：`video/public/media/clips-<slug>/` 下已下载的片段视频/音频素材（`*.mp4`、`*.mp3`、`*.wav`、`*.jsonl` 等大体积媒体）及未被 Git 跟踪的候选清单/空壳目录；`video/out/xhs-<slug>-frames/` 等抽帧/封面图子目录及其中所有主页图片/封面图（如 `cover-still-30.png`）；分段渲染中间文件 `seg-*.mp4` / `_seg-*.mp4`、`concat-*.txt` 以及任何验收抽帧图片、临时截帧、日志等临时文件。**例外**：`clips-<slug>/` 下已被 Git 跟踪的溯源清单（如 `candidates.json`、`sources.json`、`manifest.json`）保留，不产生受跟踪文件的删除变更。
   - **保留但不得放入 out**：`video/src/generated/timeline-<slug>-*.json`、`captions-<slug>-*.json` 与 `video/scripts/xhs-<slug>.json`、`fetch-clips-<slug>.py`、`generate-bgm-<slug>.py` 属代码/配置，可留在原目录；`video/src/Root.tsx` 中已注册的 Composition 不回滚。
   - **收尾验收**：清理后执行 `ls -1 video/out/` 确认本批次仅剩上述 2 个文件、无子目录；执行 `ls video/public/media/clips-<slug>/`（若目录仍在）确认已无 `*.mp4`/`*.mp3`/`*.wav` 等下载媒体、只可能剩 Git 跟踪的溯源清单；抽帧/封面图已全部移除。未完成清理不得宣称本批次交付完成。
10. **结尾互动引导（强制，提升粘性）**：每片**最后一句必须是具体、可回答的互动引导**，不得用空泛的“你觉得呢/欢迎讨论”。优先“报数型/二选一/晒经历型”：如“你上次换电脑花了多少，评论区报个数”“先别买还是现在冲，评论区打个 1 或 2”。引导句计入 8–10 句总篇幅、计入 160–220 字、计入 38–52 秒时长，且必须落在字幕里（占用最后一帧金句位）。三个平台的引导句必须不同（见第 11 条）。
11. **小红书差异化（强制，禁止一键分发）**：小红书**首句直击钱包/家人场景**，封面大字 ≤14 字，结尾引导「评论区报个数/晒经历」。抖音见 `dy-video-generator`，B 站见 `bili-video-generator`，三平台各自独立选稿、独立脚本、独立成片，禁止同一 mp4 改名分发。数据依据：同一选题生发药在小红书 211 观看 / B 站 77 播放，王者荣耀反过来 B 站 97 / 小红书 11，平台首句不同可显著改变表现。
12. **去模板化随机（强制，降低 AI 感）**：不得每片都用同一套结构/音色/转场/数字卡。每次执行必须至少满足：① 数字卡 1–3 张浮动、位置按下标随机分布，不再固定 3 张；② 转场从 `dissolve/push-in/slide-left/dip-black` 之外补充 `fade/slide-up`，按种子随机排序；③ 配音音色在 `zh-CN-XiaoxiaoNeural / zh-CN-YunxiNeural / zh-CN-XiaoyiNeural` 中轮换（仍须符合题材调性，防骗题材用稳重音色）；④ 首句钩子按平台改写而非沿用同一句。固定套路是 AI 感主因，优先级高于换素材源。
13. **素材源扩容（推荐，提升真实感）**：除 Mixkit 外，按顺序新增免费可商用实拍源：`Pexels Videos`（pexels.com/videos，真人/生活场景多）、`Pixabay Videos`（自然/人文）、`Coverr`（电影感循环短片）；并鼓励**自录屏（软件操作/账单页）+ 手机实拍空镜**（真实感最高、零版权风险）。所有源同样遵守第 4 条零水印、第 8 条每次换新、下载后抽帧验内容。下载仍用 `curl --max-time 60`，Mixkit id 必须抓真实 slug-id 不瞎猜。图片总量仍受第 3 条 ≤10 张约束。
14. **画面纯净（强制）**：成片画面只保留正常内容——主标题、口播字幕、基于原文事实的数字卡。禁止栏目角标与编号（如「AI夜读 01」「AI钱包账本 01」）、系列标语、口号、水印式标注或任何与内容无关的标签；发布配合文本也不要硬塞栏目标号。`XhsVideo` 不再渲染 `seriesLabel`/`notice`，`Root.tsx` 不要传这两个属性；`build-variants.py` 的 `--series` 仅作旧自动化命令的兼容占位，不生成任何角标。

## 标准执行流程

### Step 1：风控筛查、核查文章并编写高完播口播脚本
1. 读取目标博客 Markdown（若用户给的是线上 URL，先定位本地 `docs/blog/<yyyy-mm-dd>-<slug>.md`），记录**材料源日期 `<yyyy-mm-dd>`** 与 `<slug>`。**先做敏感词与限流风险扫描**；命中硬性规则第 4 条红线且无法中性改写时，先预警并建议改选安全篇目。提取核心冲突、2–3 个经原文核实的关键数字与结尾钩子/金句。
2. 编写 `video/scripts/xhs-<slug>.json`（默认使用温暖自然的 `zh-CN-XiaoxiaoNeural`，也可按句指定 `pauseAfterMs`、`rate`、`pitch` 强化口语停顿感）：
   - **前 3 秒生死钩子（第 1 句铁律）**：严禁第 1 句报日期、报外媒名字或平铺直叙（禁止“12月4日华尔街日报报道…”）；第 1 句必须在 2.5 秒内直接抛出**切身利害、反常识暴击或防坑警告**。
   - **黄金篇幅**：`8–10` 句紧凑短句（总字数约 `160–220` 字，单句 `<= 28` 字），砍掉次要支线与慢铺垫；配音总时长实测落在 `38–52` 秒（目标约 `42` 秒）。
   - **结尾互动引导（倒数第 1 句，即最后一句）**：必须是具体可回答的引导句（报数/二选一/晒经历），不得空泛；计入总句数与总时长，绑定字幕末帧与 `quoteIdx`。脚本 JSON 为 `xhs-<slug>.json`；首句直击钱包/家人场景，结尾用报数型引导；音色/转场/数字卡按第 12 条轮换。
3. **小红书脚本生成（强制）**：脚本 `xhs-<slug>.json` 必须包含 `slug`、`seed`、`series`、`variants.xhs`（`hook`/`cta`/`title`）、`statCardCandidates`（2–4 个候选数字卡）。若用 `build-variants.py` 一次性生成三平台脚本，执行：
   ```bash
   .venv/Scripts/python.exe video/scripts/build-variants.py --base video/scripts/xhs-<slug>.json
   ```
   脚本产出 `xhs-<slug>.json` 及 `video/src/generated/variant-<slug>-xhs.json`（含 seed、音色、转场顺序、数字卡下标；不再生成栏目角标）；同时产出 dy/bili 脚本供对应 skill 使用。**禁止手工复制脚本当多平台脚本**；随机由 seed 确定性生成，可复现。
   ```json
   {
     "title": "封面与开场大字短标题（<=14字，建议可分两行、一眼看懂痛点）",
     "date": "MM.DD",
     "voice": "zh-CN-XiaoxiaoNeural",
     "fps": 30,
     "audio": "media/clips-<slug>/<batch>/narration.mp3",
     "captions": "generated/captions-<slug>-<batch>.json",
     "timeline": "generated/timeline-<slug>-<batch>.json",
     "sentences": [
       "8~10 句口语短句，第 1 句直接抛利害或反常识钩子，配音总时长实测落在 38~52 秒，目标约 42 秒",
       { "text": "转折或金句可单独微调停顿和语速。", "pauseAfterMs": 420, "rate": "-4%", "pitch": "-2Hz" }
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
1. 先查本篇上一版分镜、已有组合和制作记录；历史素材清单看 `video/scripts/fetch-clips-*.py` 的 `TARGETS` 与 `.workbuddy/memory/` 每日日志，逐条排除相似场景、动作、构图和色调。围绕本篇口播选 3–4 个动作与构图各不相同的新分镜，下载未用过且单条授权适用的实拍，或本地生成写实动态镜头，存入 `video/public/media/clips-<slug>/<batch>/`；单段时长建议 ≥ 12 秒，且保证开场画面在深色渐变遮罩下与白字大标题形成强明暗反差。不把静态图平移、放大或素材拼贴当成新生成的动态镜头。
2. **亚洲/华人面孔优先（软约束，用户 2026-12-08 提出）**：目标用户多为中文用户，商务/会议/办公/街拍等**含人物的镜头**优先挑选带东亚/华人面孔的素材，观感更贴合。执行要点：① 在 Mixkit 用关键词 `asian` / `chinese` / `asian-woman` / `asian-man` / `asian-business` 抓真实 slug-id 备选（注意 `asian-business` 类目返回极少甚至为空，别指望它）；② 很多带东亚面孔的商务镜头 slug 里**并不标注 asian**（如多人会议/讨论类），这类靠下载后抽帧人肉确认面孔；③ **题材匹配优先于面孔**——绝不为了凑亚洲脸硬塞时尚模特摆拍、台球/黑帮西装、抽烟等与内容调性无关或偏负面的镜头；当某个镜头位没有合适的亚洲脸素材时，正常用通用素材即可，不降级画面质量。
3. 用 Remotion 内置 `ffprobe.exe` / `ffmpeg.exe`（位于 `video/node_modules/@remotion/compositor-win32-x64-msvc/`）检查分辨率、帧率与时长；**整套流程仅抽取并查看关键预览图（含候选图与成片抽帧总计不超过 10 张）**。逐条播放或逐帧巡检候选素材的开头、中段、结尾及镜头移动过程，确认画面无水印、角标、Logo、二维码、字幕贴纸、账号名、平台 UI 或版权遮罩；若生成或下载素材存在水印/角标，必须先用 `ffmpeg` 去水印（裁切、缩放、`delogo` 修复）或淘汰替换，确保入片素材干净无残留。确认无卡通假面感后保留最终 3–4 段主镜头。
4. **流畅度硬规范**：禁止使用 `ffmpeg` `setpts` 慢放，也**不要在组件里使用 `< 0.78` 的低倍速慢放**（25fps 素材慢放会明显卡顿）；保持 `playbackRate` 在 `0.85 ~ 1.0`，并确保 `clipDurationSec >= (frames + crossfadeFrames) / 30 * playbackRate` 避免尾部定格。
5. 在本批次保留可追溯清单：角色、分镜或编配、文件路径、SHA-256。下载项记录平台、作品 ID、作品页及单条授权；生成项记录工具和任务 ID 或本地参数。渲染前与本批次及历史清单、已有媒体比对；来源 ID 或哈希重复均退回。哈希不同不证明内容不同，还需核查分镜和画面；未通过不渲染。

### Step 4：注册 Composition 并配置 `XhsVideo`
1. 在 [video/src/Root.tsx](../../../video/src/Root.tsx) 导入本批次时间轴；新增同名 Composition，返工时只更新目标 Composition，不重复注册 ID。
2. 在 `defaultProps` 中配置：
   - `title`、`date`、`tag`、`audioSrc`、`captions` 和本批次专属 `bgmSrc`；所有媒体引用均指向本批次。
   - `clips`：各段 `frames` 之和严格等于 `timeline.durationInFrames`，配合 `focal`（`objectPosition`）、`motion`（`push` / `pull` / `pan-left` / `pan-right`）与 `cutStyle`（`dissolve` / `push-in` / `slide-left` / `slide-up` / `dip-black` 转场）
   - `statCards`：读取 `video/src/generated/variant-<slug>-<platform>.json` 的 `statCards`（1–3 张、下标已随机），不要每片固定同一位置；`quoteIdx` 指向结尾互动引导句（默认最后一句）
   - `transitions`：从同一 variant JSON 读取 `transitions` 并传入实现随机转场；**不要传 `seriesLabel` / `notice`**，画面上不放栏目角标或标语。
   - 读取示例：在 Root.tsx 顶部 `import variantXhs from "./generated/variant-<slug>-xhs.json";`，Composition 中 `transitions: variantXhs.transitions`、`statCards: variantXhs.statCards`

### Step 5：静态检查、关键帧预检与标题封面导出
1. 在 `video/` 目录运行类型与代码检查：
   ```powershell
   npx tsc --noEmit
   npx eslint src/Root.tsx src/XhsVideo.tsx
   ```
2. **封面 A/B（强制）**：渲染前先为每平台确定 2 种封面大字方案（A：数字+痛点；B：反常识+悬念，均 ≤14 字）。成片后用 `video/scripts/cover-ab.py` 从各平台成片抽取候选帧（frame=30 与另一个数字卡帧）到临时目录供人工比对：
   ```bash
   .venv/Scripts/python.exe video/scripts/cover-ab.py --video video/out/<date>-xhs-<slug>.mp4 --frames 30 90 --out-dir video/out/_tmp_<slug>-frames
   ```
   在交付配套的「封面选取说明」写明每平台选了哪一版、对应 frame 号与大字文案；候选图属临时文件，Step 7 必须清理。多平台时每平台各抽各的封面，禁止共用同一帧。
3. 抽取少数关键帧（含 `frame=30` 等开场大字完全显现的帧作为**手动上传封面参考帧**，避免默认抓首帧黑图无字导致平台降权；再抽数字卡与结尾金句帧，与素材预览图、封面候选合计仍 **≤ 10 张**）确认文字不溢出、亮背景不吃字、双列缩略图 0.5 秒看清核心字眼。此帧与 `xhs-<slug>-frames/` 子目录仅为临时文件，Step 7 收尾必须连同子目录一起删除：
   ```powershell
   .\node_modules\.bin\remotion.cmd still Xhs<PascalSlug> out\xhs-<slug>-frames\cover-still-30.png --frame=30 --browser-executable="C:/Program Files/Google/Chrome/Application/chrome.exe"
   ```

### Step 6：渲染成片、最终验收与发布文案交付
1. 按命名规范 `yyyy-mm-dd-xhs-<slug>.mp4`（`<yyyy-mm-dd>` 为材料源日期）渲染完整 1080×1920 MP4：
   ```powershell
   .\node_modules\.bin\remotion.cmd render Xhs<PascalSlug> out\<yyyy-mm-dd>-xhs-<slug>.mp4 --crf=20 --concurrency=2 --browser-executable="C:/Program Files/Google/Chrome/Application/chrome.exe"
   ```
2. 用 `ffprobe` 校验输出为 `1080x1920`、`30fps`、`h264` + `aac`（48kHz 双声道），且时长与音频一致并落在 **38.00–52.00 秒**；帧数必须在 `1140–1560` 帧之间。若成片不足 38 秒或超过 52 秒，不得交付，需先调整口播文本、停顿或时间轴后重渲染。用 ffmpeg 按等间距抽帧，覆盖开场、每个镜头切换、数字卡、结尾金句及片尾，抽帧数量与候选图、预览图、封面图合计仍不得超过 10 张。逐帧肉眼核查全片的任意位置不得出现任何第三方水印、角标、Logo、二维码、账号名、字幕贴纸、平台 UI、广告、版权遮罩或生成软件标记；作者自己的口播字幕、日期标签和数字卡不属于水印。**若视频生成后发现仍有水印或生成软件标记，必须立即执行去水印处理（如针对素材或成片做 `ffmpeg` 裁切、边缘放大或区域修复 `delogo` 后重新导出），并再次抽帧验收直至完全无水印残留**。未经零水印全片验收不得交付成片，不得声称已完成“小红书视频”。
3. 同篇返工先渲染到本批次暂存路径，通过上述验收后才替换规范命名的成片。运行 `git status --short` 确认大体积媒体文件未被列入变更。素材清单必须逐条记录来源作品、授权页、文件路径与 SHA-256，并明确标记最终验收状态；未经零水印全片验收不得交付成片，不得声称已完成“小红书视频”。
4. **交付小红书发布配套包（禁止裸发或空白标题）**：写入 `<yyyy-mm-dd>-xhs-<slug>-交付配套.md`，按「封面选取说明（含 A/B 选择结果）→ 3 组备选标题（≤18 字）→ 60–100 字笔记正文与结尾提问 → 3–5 个话题标签 → 文本剧本」组织，随验收报告一并输出。抖音与 B 站的发布配套由各自 skill 产出，不写入本文件。
   - **封面选取说明**：不保留/不交付封面图片文件——`cover-still-30.png` 属临时验收帧，已按第 9 条清理；提醒上传时手动从成片选取 frame=30（约 1.0 秒）「开场大字完全显现」帧为封面，避免默认抓首帧黑图无字。
   - **笔记正文**：3 组备选标题（≤18 字，突出痛点/数字/生活场景）；60–100 字笔记正文与结尾提问；3–5 个话题标签。
   - **文本剧本要求（画面与口播必须分离，按模型分别给出）**：写入配套文件「四、文本剧本」一节，基于**实际入片内容**（以最终渲染的 timeline/captions 为准，不用被回写的旧脚本 json）整理，按四小节组织：
     - **4.1 通用故事梗概**：一段式讲清情节，标注"给人看，不直接喂模型"。
     - **4.2 HappyWan 版**（阿里，单次最长 45 秒，可一次讲完整场戏）：竖屏 `1080*1920`、时长 `45`、watermark 关闭；给一条**画面专用 prompt**（约 200–300 字，按场景顺序写清主体/动作/运镜/光线/风格，正向描述"画面干净、不加字幕标题标识"）；口播走 audio 输入，不进 prompt。
     - **4.3 Seedance 版**（火山，单段 5–30 秒，需分段生成后拼接）：`ratio=9:16`、`resolution=720p/1080p`、`duration=5`（1.0 pro）或按 2.5 flash 上限 30 秒、`watermark=false`、`camera_fixed=false`、固定 seed；按镜头拆 3–4 条 prompt，**每条 50–150 字**，按「主体 + 可见动作 + 镜头运动 + 场景 + 光线 + 风格 + 时长 + 约束」组织，只用正向描述，严禁"不要出现文字/Logo"等否定句；生成后拼接并与字幕时间轴对齐。
     - **4.4 口播文本**：仅作音频/字幕来源，**严禁写进任何画面 prompt**——HappyWan 支持画面内文字会把台词画进画面，Seedance 官方建议只写可见动作；台词一律走模型 audio 输入或生成后配音。
   - **铁律**：口播文本与画面 prompt 混写是硬错误；两个模型默认可能加水印，prompt 与参数两处都要显式关闭。

### Step 7：收尾清理（强制，每次执行结束前必须做）
1. **清理范围（本批次全部中间产物）**：
   - 删除 `video/public/media/clips-<slug>/` 下下载的片段视频、音频（`*.mp4`/`*.mp3`/`*.wav`/`*.jsonl` 等）及未跟踪清单；若其中存在已被 Git 跟踪的溯源清单（`candidates.json`/`sources.json`/`manifest.json` 等）则保留，避免产生 tracked 删除；
   - 删除 `video/out/xhs-<slug>-frames/`（含 `cover-still-30.png` 等主页图片/封面图）及 `video/out/_tmp_<slug>-frames/`（封面 A/B 候选）及任何 `out/` 下的验收抽帧图片、`xhs-<slug>-*.png`；
   - 删除分段渲染临时文件 `video/out/seg-*.mp4`、`video/out/_seg-*.mp4`、`video/out/concat-*.txt` 及本次产生的同类临时文件（含 `video/out/_tmp_multi/` 等）；**清理时必须终止渲染父脚本进程链**，否则 `bash` 父脚本会重启分段渲染、临时文件无法删除。
2. **最终输出（唯一保留，两个文件、同一目录）**：
   - `video/out/<yyyy-mm-dd>-xhs-<slug>.mp4`（成品视频）
   - `video/out/<yyyy-mm-dd>-xhs-<slug>-交付配套.md`（三平台发布配套）
   - 输出目录不新增任何其他文件或子目录；历史批次既有的成片与配套文件不得误删。
3. **验收命令**（Git Bash，在工作区根目录执行）：
   - `ls -1 video/out/`：核对本批次只有上述 2 个文件，无 `seg-*`/`_seg-*`/`concat-*`/`*-frames/`/`*.png` 等残留；
   - `ls video/public/media/clips-<slug>/`：核对已无 `*.mp4`/`*.mp3`/`*.wav` 等下载媒体（Git 跟踪的溯源清单可保留）；
   - `git status --short`：确认无大体积媒体误入版本控制（不 commit、不 push）。
4. **未清理不得宣称交付完成**。若清理失败（文件被占用等），必须重试至清理成功并在汇报中写明。
