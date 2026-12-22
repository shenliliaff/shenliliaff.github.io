---
name: bili-video-generator
description: "从 fengsKB 博客文章生成写实风格竖屏口播短视频，专供 B 站平台（1080×1920，30fps）。Use when: B站视频、bili 视频、哔哩哔哩竖屏口播视频、BiliVideo、Remotion 竖屏成片，或需要将新文章转为写实短片投放 B 站。"
argument-hint: "博客文章路径或 URL（如 docs/blog/2026-11-28-iron-clocks-in.md）"
---

# B 站竖屏写实视频生成（BiliVideo）

基于 [video/src/XhsVideo.tsx](../../../video/src/XhsVideo.tsx)、[video/src/Root.tsx](../../../video/src/Root.tsx) 与 [video/scripts/voice-xhs.py](../../../video/scripts/voice-xhs.py)，将博客文章转化为 1080×1920 竖屏写实口播短视频。本 skill 只负责 **B 站**平台，小红书见 `xhs-video-generator`，抖音见 `dy-video-generator`。

## B 站平台定位

- 首句可稍慢、信息密度前置，允许更长钩子句；标题 20–35 字，带「为什么/真相/怎么算」，不标题党。
- 结尾互动引导用「投币/收藏/三连 + 深度追问」（如"你那台电脑涨了多少，评论区聊聊，顺手收藏"）。
- 数字卡刻意减量（1–2 张），把信息密度放在口播而非大字。
- **分区固定为人工智能**，稿件类型选「自制」，投稿页勾选「该视频使用人工智能合成技术」，不勾「虚构演绎」；简介禁外链、二维码、联系方式。

## 硬性约束（Agent 必须遵守）

1. **成片命名规则（强制）**：`<yyyy-mm-dd>` 取自材料源文章日期。**B 站成片输出到 `video/out/<yyyy-mm-dd>-B-<slug>.mp4`**（平台前缀大写 `B`），配套 `video/out/<yyyy-mm-dd>-B-<slug>-发布配套.md`。禁止复用其他平台 mp4 改名重编码。
2. **黄金时长（强制）**：成片 38–52 秒，目标约 42 秒；30fps 下帧数 1140–1560。
3. **最多十个图片（严格 ≤10 张）**：累计 ≤10 张，收尾全删（见第 9 条）。
4. **零水印与敏感词脱敏（硬门槛）**：无任何第三方水印、角标、Logo、二维码、平台 UI、AIGC 标签；高危词脱敏后再配音。
5. **大体积媒体不推 Git**：禁止 `git add -f` 大文件；未经授权不 commit/push。
6. **先核查原文再写文案**：数字、时间、人物、金额、结论必须来自仓库内真实文章，禁止编造或跨篇串用。
7. **写实原生观感**：禁止 PPT 式顶栏/底栏/进度条；写实动态镜头、35mm 颗粒、暗角、微运镜、跨段叠化；字幕居中偏下。
8. **每次全部换新，且不得与历史镜头雷同**：独立批次，镜头/配音/配乐/音效全新，不复用历史原片。与已发视频「看着差不多」的镜头同样禁止：同一场景、同一动作、同一构图、同一色调或同一人物都要换掉；下载前核对历史清单与已用 ID，下载后抽帧比对最近几批成片，题材相近时改换镜头类型（手部特写→环境远景→屏幕录制→人物侧面）。同批 3–4 段之间也必须动作、景别、构图各不相同，不得把同一场景连拍拆成两段充数。
9. **输出与清理（强制）**：`video/out/` 本批次只留 `video/out/<yyyy-mm-dd>-B-<slug>.mp4` 与 `video/out/<yyyy-mm-dd>-B-<slug>-发布配套.md`。删除 `video/public/media/clips-<slug>-B/` 下媒体、`_tmp_<slug>-frames/`、分段 `seg-*.mp4`/`concat-*.txt`。**清理前必须终止渲染父脚本进程链**。
10. **结尾互动引导（强制）**：最后一句必须是投币/收藏/三连 + 深度追问，计入 8–10 句与总时长，绑定字幕末帧与 `quoteIdx`。
11. **去模板化随机（强制）**：数字卡 1–3 张浮动（B 站倾向 1–2 张）；转场随机排序；音色按 seed 轮换（B 站默认 `zh-CN-XiaoyiNeural`）；首句按平台改写。由 `video/scripts/build-variants.py` 生成。
12. **画面纯净（强制）**：画面只保留正常内容——主标题、口播字幕与必要的数字卡；禁止栏目角标与编号（如「AI夜读 01」）、标语口号、水印式标注或与内容无关的标签。合规声明只写发布配套，不叠在画面上。`XhsVideo` 不再渲染 `seriesLabel`/`notice`，`Root.tsx` 不要传这两个属性。
13. **素材源扩容（推荐）**：Mixkit 外可加 Pexels / Pixabay / Coverr / 自拍录屏；`curl --max-time 60`，Mixkit id 抓真实 slug-id。

## 标准执行流程

### Step 1：风控筛查、核查文章并编写脚本
1. 读取目标博客 Markdown，记录材料源日期与 slug；先做敏感词与限流风险扫描。
2. 写 `video/scripts/bili-<slug>.json`（8–10 句、160–220 字、单句 ≤28 字、末句投币收藏提问）。
3. 用 `build-variants.py` 批量生成时，base 脚本须含 `variants.bili`（hook/cta/title）与 `statCardCandidates`：
   ```bash
   .venv/Scripts/python.exe video/scripts/build-variants.py --base video/scripts/xhs-<slug>.json
   ```
   产出 `bili-<slug>.json` 与 `video/src/generated/variant-<slug>-bili.json`。

### Step 2：配音、字幕与配乐
```bash
.venv/Scripts/python.exe video/scripts/voice-xhs.py video/scripts/bili-<slug>.json
```
复制 `generate-bgm-*.py` 改输出路径到 `media/clips-<slug>-B/r1/score.mp3` 与 seed。

### Step 3：全新镜头
先查历史素材清单（`video/scripts/fetch-clips-*.py` 的 `TARGETS` 与 `.workbuddy/memory/` 日志），排除相似场景/动作/构图/色调；再选 3–4 个新分镜，下载未用过的实拍存 `video/public/media/clips-<slug>-B/r1/`，抽帧验水印与内容；`playbackRate` 0.85–1.0。

### Step 4：注册 Composition
在 `video/src/Root.tsx` import 本批次 timeline 与 `variant-<slug>-bili.json`，新增：
```tsx
<Composition id="Bili<PascalSlug>" component={XhsVideo} durationInFrames={timeline.durationInFrames} fps={30} width={1080} height={1920}
  defaultProps={{
    title, date, tag: "B站 · 画面示意",
    audioSrc, bgmSrc, captions,
    transitions: variant.transitions, statCards: variant.statCards,
    clips: [/* frames 之和严格等于 durationInFrames */],
    quoteIdx: captions.length - 1,
  }} />
```

### Step 5：静态检查与封面 A/B
```bash
cd video && npx tsc --noEmit && npx eslint src/Root.tsx src/XhsVideo.tsx
```
渲染前定两版封面大字（A：数字+痛点；B：反常识+悬念，≤14 字）。成片后：
```bash
.venv/Scripts/python.exe video/scripts/cover-ab.py --video video/out/<date>-B-<slug>.mp4 --frames 30 90 --out-dir video/out/_tmp_<slug>-frames
```
B 站信息流以横版为主，建议另截 16:9 帧作投稿封面；候选图 Step 7 清理。

### Step 6：渲染与验收
```bash
cd video && node_modules/.bin/remotion.cmd render Bili<PascalSlug> out/<yyyy-mm-dd>-B-<slug>.mp4 --crf=20 --concurrency=2 --browser-executable="C:/Program Files/Google/Chrome/Application/chrome.exe"
```
长渲染建议分段后 ffmpeg concat 拼接；concat 文件用 Windows 路径。ffprobe 校验 1080×1920/30fps/h264+aac/38–52 秒；抽帧查零水印与数字卡、金句正常。

### Step 7：B 站发布配套与清理
写 `video/out/<yyyy-mm-dd>-B-<slug>-发布配套.md`：3 组备选标题（20–35 字）、100–250 字简介（含发生什么+读者意义+AI 合成说明+素材示意+结尾互动提问）、5–8 个 tag（逗号分隔）、投稿设置（分区人工智能、自制、勾选 AI 合成、原始文件直传、简介禁外链、封面建议横版）。清理范围见第 9 条，`ls -1 video/out/` 确认本批次仅 2 个文件。
