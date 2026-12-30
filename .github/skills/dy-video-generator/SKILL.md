---
name: dy-video-generator
description: "从 fengsKB 博客文章生成写实风格竖屏口播短视频，专供抖音平台（1080×1920，30fps）。Use when: 抖音视频、dy 视频、竖屏口播视频、DyVideo、Remotion 竖屏成片，或需要将新文章转为写实短片投放抖音。"
argument-hint: "博客文章路径或 URL（如 docs/blog/2026-11-28-iron-clocks-in.md）"
---

# 抖音竖屏写实视频生成（DyVideo）

基于 [video/src/XhsVideo.tsx](../../../video/src/XhsVideo.tsx)、[video/src/Root.tsx](../../../video/src/Root.tsx) 与 [video/scripts/voice-xhs.py](../../../video/scripts/voice-xhs.py)，将博客文章转化为 1080×1920 竖屏写实口播短视频。本 skill 只负责**抖音**平台，小红书见 `xhs-video-generator`，B 站见 `bili-video-generator`。

## 抖音平台定位

- 首句必须是**反常识暴击或 2 秒防坑警告**（决定 2 秒跳出率），不是平铺直叙。
- 结尾互动引导用**二选一打字**（"打 1 或 2"），强化评论与完播。
- 标题抖音语感，可带话题或 @，≤18 字。
- 投稿页勾选「内容由 AI 生成」属平台侧操作，不写进画面或发布配套文本；原始 mp4 直传，禁止从任何平台下载回传。

## 硬性约束（Agent 必须遵守）

1. **成片命名规则（强制）**：`<yyyy-mm-dd>` 取自材料源文章日期（博客文件名或 frontmatter `date`）。抖音成片输出到 `video/out/<yyyy-mm-dd>-dy-<slug>.mp4`。禁止复用小红书或 B 站的 mp4 改名重编码。
2. **黄金时长（强制，抖音专属）**：成片 **35–42 秒**，目标约 **38 秒**；30fps 下帧数落在 `1050–1260`。依据近 30 天数据：有效日平均播放仅 10.48s、2 秒跳出 46.39%、5 秒完播 32.36%，后半段播放下滑 31.9%，必须收紧节奏、去掉句间长停顿。
3. **最多十个图片（严格 ≤10 张）**：候选图、抽帧预览、封面候选、验收抽帧累计 ≤10 张，收尾全部删除（见第 9 条）。
4. **零水印与敏感词脱敏（硬门槛）**：成片与封面无任何第三方水印、角标、Logo、二维码、平台 UI、AIGC 标签。命中高危词（涉政机构/具体药品疾病/刑事细节/币圈爆仓/极限词）脱敏改写后再配音。避免选用含「民警/警察/制服/执法机关/公职身份」的表述或画面，直接换中性素材，不在画面或文案中标注「画面为示意素材」。
5. **大体积媒体不推 Git**：`*.mp4/*.mp3/*.wav/out/` 已被忽略；禁止 `git add -f`；未经授权不 commit/push。
6. **先核查原文再写文案**：所有数字、时间、人物、金额、结论必须来自仓库内真实文章，禁止编造或跨篇串用。
7. **写实原生观感**：禁止 PPT 式顶栏/底栏/进度条与 3D 塑料动漫风；采用写实动态镜头、35mm 轻量胶片颗粒、微运镜与跨段叠化，**前 10 秒内至少 2 次镜头切换**、句间停顿 ≤220ms，字幕走 `captionAnchor: "middle"`。
8. **每次全部换新，且不得与历史镜头雷同**：新选题或返工均为独立批次；镜头、配音、配乐、音效全部本批次新素材；不复用历史原片、不镜像重编码。与已发视频「看着差不多」的镜头同样禁止：同一场景、同一动作、同一构图、同一色调或同一人物都要换掉；下载前核对历史清单与已用 ID，下载后抽帧比对最近几批成片，题材相近时改换镜头类型（手部特写→环境远景→屏幕录制→人物侧面）。同批 3–4 段之间也必须动作、景别、构图各不相同，不得把同一场景连拍拆成两段充数。
9. **输出与清理（强制）**：本批次 `video/out/` 只保留 `video/out/<yyyy-mm-dd>-dy-<slug>.mp4` 与 `video/out/<yyyy-mm-dd>-dy-<slug>-发布配套.md`。删除 `video/public/media/clips-<slug>-dy/` 下媒体、`_tmp_<slug>-frames/`、分段 `seg-*.mp4`/`concat-*.txt`。**清理前必须终止渲染父脚本进程链**，否则分段渲染会重启、临时文件无法删除。
10. **结尾互动引导（强制）**：最后一句必须是具体、可回答的二选一提问（如"现在冲还是再等一年，评论区打 1 或 2"），计入 8–10 句与总时长，绑定字幕末帧与 `quoteIdx`。
11. **去模板化随机（强制）**：数字卡 1–3 张浮动、位置按下标分布；转场从 `dissolve/push-in/slide-left/slide-up/dip-black` 随机排序；音色按 seed 轮换（抖音默认 `zh-CN-YunxiNeural`）；首句按平台反常识钩子改写。由 `video/scripts/build-variants.py` 确定性生成。
12. **画面纯净与配套文本纯净（强制）**：画面**只允许**主标题、口播字幕与基于原文事实的数字卡；禁止栏目角标与编号（如「AI夜读 01」）、标语口号、水印式标注或与内容无关的标签；**尤其禁止在画面上标注分辨率、帧率、编码、画质参数、「AI 生成」「AI 合成」「视频由 AI 生成」「画面示意」等与主题无关的信息**。发布配套文本同样不出现上述元信息、不写合规声明；分辨率/亮度/水印等质量门槛只作内部验收记录，不进入画面与配套。`XhsVideo` 不再渲染 `seriesLabel`/`notice`，`Root.tsx` 不要传这两个属性。
12.1 **字幕位置（强制）**：抖音投稿页底部会叠加作者昵称、正文文案与话题，遮住 `bottom: 305` 的默认字幕位。抖音 Composition 必须传 `captionAnchor: "middle"`（字幕落在 y≈880–1060，约 46%–55% 高度），既避开底部文案，也不撞顶部导航与开场大标题（top:235）和数字卡（top:575）。小红书/B站保持默认 `bottom`。
13. **素材源扩容（推荐）**：Mixkit 外可加 Pexels Videos / Pixabay Videos / Coverr / 自拍录屏。下载用 `curl --max-time 60`，Mixkit id 必须抓真实 slug-id。
14. **素材亮度与画质硬门槛（强制，2026-12-30 新增）**：针对「画面发暗」与同质化限流，下载与入选必须同时过以下门槛：
    - **分辨率**：优先 `1080p ≥1920×1080`（先试 1080 源，失败再退 720）；720p 仅在题材高度匹配且无 1080 源时可用并在 `candidates.json` 标注；拒绝 480p、模糊、压缩伪影、绿幕、纯色背景、过曝与暗调夜景。
    - **亮度与色彩（量化）**：抽帧后用 Pillow `ImageStat` 估算灰度均值，**均值 ≥ 95/255、暗像素（<60）占比 <35%**；肉眼复核「人物面部与主体清晰可辨、画面明亮通透不发闷」。夜景/暗调镜头仅在剧情必需且主体被明确照亮时可用，且整片 ≤1 段。
    - **构图与可读性**：主体占比合适、镜头稳定、无亮窗/高光与字幕抢焦点；字幕居中后须复核背景不过亮、黑描边仍清晰。
    - **去同质化（反平台制裁）**：下载前对照最近 **7 天**已发成片的镜头指纹（场景类型 + 动作 + 景别 + 主色调 + 人物），每段须逐段错开；同一场景类型（手机特写 / 键盘打字 / 数据中心走廊 / 办公桌会议 / 夜间笔记本）连续 2 天不得复用；同批 3–4 段动作、景别、色调两两不同；封面大字模板与色调连续 2 天不得雷同。
15. **质量不达标处理（强制，宁缺勿滥）**：若当天筛不出符合第 4、8、14 条的 3–4 段全新合格素材，或无法保证画面明亮、去同质化与零水印，**不得硬凑、不得复用历史片段、不得交付低质成片**；如实汇报该平台缺口与具体卡点，其余平台照常生产。

## 标准执行流程

### Step 1：风控筛查、核查文章并编写脚本
1. 读取目标博客 Markdown，记录材料源日期与 slug；先做敏感词与限流风险扫描。
2. 写 `video/scripts/dy-<slug>.json`（8–10 句、140–190 字、单句 ≤26 字、首句 ≤12 字且 2.5 秒内抛反常识钩子、句间停顿 ≤220ms、末句二选一「打1或2」互动引导）。
3. 若用 `build-variants.py` 批量生成：`base` 脚本必须含 `slug`/`seed`/`series`/`variants.dy`（hook/cta/title）/`statCardCandidates`，执行：
   ```bash
   .venv/Scripts/python.exe video/scripts/build-variants.py --base video/scripts/xhs-<slug>.json
   ```
   脚本产出 `dy-<slug>.json` 与 `video/src/generated/variant-<slug>-dy.json`（含音色/转场/数字卡；不再生成栏目角标）。

### Step 2：配音、字幕与配乐
```bash
.venv/Scripts/python.exe video/scripts/voice-xhs.py video/scripts/dy-<slug>.json
```
复制 `generate-bgm-*.py` 改输出路径到 `media/clips-<slug>-dy/r1/score.mp3` 与 seed，生成本批次配乐。

### Step 3：全新镜头
先查历史素材清单（`video/scripts/fetch-clips-*.py` 的 `TARGETS` 与 `.workbuddy/memory/` 日志），排除相似场景/动作/构图/色调；再选 3–4 个动作与构图不同的新分镜，下载未用过的实拍存 `video/public/media/clips-<slug>-dy/r1/`；抽帧验水印与内容；`playbackRate` 保持 0.85–1.0，`clipDurationSec >= (frames + crossfadeFrames) / 30 * playbackRate`。

### Step 4：注册 Composition
在 `video/src/Root.tsx` import 本批次 timeline 与 `variant-<slug>-dy.json`，新增：
```tsx
<Composition id="Dy<PascalSlug>" component={XhsVideo} durationInFrames={timeline.durationInFrames} fps={30} width={1080} height={1920}
  defaultProps={{
    title, date, tag: "抖音 · 画面示意",
    audioSrc, bgmSrc, captions,
    transitions: variant.transitions, statCards: variant.statCards,
    clips: [/* frames 之和严格等于 durationInFrames */],
    quoteIdx: captions.length - 1,
    captionAnchor: "middle",
  }} />
```

### Step 5：静态检查与封面 A/B
```bash
cd video && npx tsc --noEmit && npx eslint src/Root.tsx src/XhsVideo.tsx
```
渲染前定两版封面大字（A：数字+痛点；B：反常识+悬念，≤14 字）。成片后：
```bash
.venv/Scripts/python.exe video/scripts/cover-ab.py --video video/out/<date>-dy-<slug>.mp4 --frames 30 90 --out-dir video/out/_tmp_<slug>-frames
```
在发布配套写明选了哪版与 frame 号；候选图 Step 7 清理。

### Step 6：渲染与验收
```bash
cd video && node_modules/.bin/remotion.cmd render Dy<PascalSlug> out/<yyyy-mm-dd>-dy-<slug>.mp4 --crf=20 --concurrency=2 --browser-executable="C:/Program Files/Google/Chrome/Application/chrome.exe"
```
长渲染建议分段（每段约 300 帧、`--concurrency=1`）后用 ffmpeg concat 拼接；concat 文件必须写 Windows 路径（`C:/Users/...`）。ffprobe 校验 1080×1920/30fps/h264+aac/35–42 秒（1050–1260 帧）；抽帧查零水印、画面明亮通透、字幕居中可读、数字卡与金句正常。

### Step 7：抖音发布配套与清理
写 `video/out/<yyyy-mm-dd>-dy-<slug>-发布配套.md`：3 组备选标题（≤18 字）、60–100 字正文+结尾提问、3–5 个话题标签、封面选取说明（A/B 大字文案与取帧时间点，封面文字 ≤8 字且不与发布正文重复）。**配套文本禁止出现分辨率、帧率、编码、画质参数、「AI 生成」「AI 合成」「视频由 AI 生成」「画面示意」、合规声明或投稿勾选说明等与主题无关信息。** 清理范围见第 9 条，`ls -1 video/out/` 确认本批次仅 2 个文件。

## 平台出品策略（抖音，基于 2026-11-30–12-29 数据）

- **现状**：22 条投稿、2,615 播放，有效 18 天日均 145.3；有效日后半段下滑 31.9%；2 秒跳出 46.39%、5 秒完播 32.36%、平均播放 10.48s；点赞率 1.64%、评论 0.23%。封面点击率 28/30 天为 0.00%，属导出/口径异常，需先核查再据此优化封面。
- **时长**：35–42s（目标 38s），前 10 秒至少 2 次镜头切换，句间停顿 ≤220ms。
- **字幕**：`captionAnchor: "middle"` 固定，避开发布页底部文案区；验收时复核字幕背景不过亮。
- **首句**：≤12 字，2.5 秒内反常识暴击或 2 秒防坑警告；结尾二选一「打 1 或 2」。
- **封面**：大字 ≤8 字，高对比明亮画面，连续 2 天不复用同色调同构图；A/B 在 frame=30 与数字卡帧间选。
- **素材**：生活实景与清晰动作优先，避免暗调与长时间静态特写；去同质化与亮度门槛见第 14 条。
- **质量优先**：素材不达标时如实说明缺口并跳过本平台，不硬凑低质片。
