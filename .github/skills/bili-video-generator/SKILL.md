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
- **分区固定为人工智能**，稿件类型选「自制」，投稿页勾选「该视频使用人工智能合成技术」、不勾「虚构演绎」；勾选属平台侧操作，不写进画面或发布配套文本。简介禁外链、二维码、联系方式。

## 硬性约束（Agent 必须遵守）

1. **成片命名规则（强制）**：`<yyyy-mm-dd>` 取自材料源文章日期。**B 站成片输出到 `video/out/<yyyy-mm-dd>-B-<slug>.mp4`**（平台前缀大写 `B`），配套 `video/out/<yyyy-mm-dd>-B-<slug>-发布配套.md`。禁止复用其他平台 mp4 改名重编码。
2. **黄金时长（强制，B站专属）**：成片 **42–50 秒**，目标约 **46 秒**；30fps 下帧数 `1260–1500`。依据近 30 天数据：连续 17 天有播放、有效日均值 53.5、CV 59.7%，节奏已稳但互动率仅 1.32%、硬币/弹幕为 0，需在信息密度前置的基础上强化中后段互动点。
3. **最多十个图片（严格 ≤10 张）**：累计 ≤10 张，收尾全删（见第 9 条）。
4. **零水印与敏感词脱敏（硬门槛）**：无任何第三方水印、角标、Logo、二维码、平台 UI、AIGC 标签；高危词脱敏后再配音。
5. **大体积媒体不推 Git**：禁止 `git add -f` 大文件；未经授权不 commit/push。
6. **先核查原文再写文案**：数字、时间、人物、金额、结论必须来自仓库内真实文章，禁止编造或跨篇串用。
7. **写实原生观感**：禁止 PPT 式顶栏/底栏/进度条；写实动态镜头、35mm 颗粒、暗角、微运镜、跨段叠化；字幕居中偏下。
8. **每次全部换新，且不得与历史镜头雷同**：独立批次，镜头/配音/配乐/音效全新，不复用历史原片。与已发视频「看着差不多」的镜头同样禁止：同一场景、同一动作、同一构图、同一色调或同一人物都要换掉；下载前核对历史清单与已用 ID，下载后抽帧比对最近几批成片，题材相近时改换镜头类型（手部特写→环境远景→屏幕录制→人物侧面）。同批 3–4 段之间也必须动作、景别、构图各不相同，不得把同一场景连拍拆成两段充数。
9. **输出与清理（强制）**：`video/out/` 本批次只留 `video/out/<yyyy-mm-dd>-B-<slug>.mp4` 与 `video/out/<yyyy-mm-dd>-B-<slug>-发布配套.md`。删除 `video/public/media/clips-<slug>-B/` 下媒体、`_tmp_<slug>-frames/`、分段 `seg-*.mp4`/`concat-*.txt`。**清理前必须终止渲染父脚本进程链**。
10. **互动引导（强制）**：最后一句必须是投币/收藏/三连 + 深度追问，计入 8–10 句与总时长，绑定字幕末帧与 `quoteIdx`；**中后段（约 65%–75% 处）再加一次明确的三连/投票提问点**，针对 B站互动率仅 1.32%、硬币弹幕为 0 的现状。
11. **去模板化随机（强制）**：数字卡 1–3 张浮动（B 站倾向 1–2 张）；转场随机排序；音色按 seed 轮换（B 站默认 `zh-CN-XiaoyiNeural`）；首句按平台改写。由 `video/scripts/build-variants.py` 生成。
12. **画面纯净与配套文本纯净（强制）**：画面**只允许**主标题、口播字幕与基于原文事实的数字卡；禁止栏目角标与编号（如「AI夜读 01」）、标语口号、水印式标注或与内容无关的标签；**尤其禁止在画面上标注分辨率、帧率、编码、画质参数、「AI 生成」「AI 合成」「视频由 AI 生成」「画面示意」等与主题无关的信息**。发布配套文本同样不出现上述元信息、不写合规声明；分辨率/亮度/水印等质量门槛只作内部验收记录，不进入画面与配套。`XhsVideo` 不再渲染 `seriesLabel`/`notice`，`Root.tsx` 不要传这两个属性。
13. **素材源扩容（推荐）**：Mixkit 外可加 Pexels / Pixabay / Coverr / 自拍录屏；`curl --max-time 60`，Mixkit id 抓真实 slug-id。
14. **素材亮度与画质硬门槛（强制，2026-12-30 新增）**：针对「画面发暗」与同质化限流，下载与入选必须同时过以下门槛：
    - **分辨率**：优先 `1080p ≥1920×1080`（先试 1080 源，失败再退 720）；720p 仅在题材高度匹配且无 1080 源时可用并在 `candidates.json` 标注；拒绝 480p、模糊、压缩伪影、绿幕、纯色背景、过曝与暗调夜景。
    - **亮度与色彩（量化）**：抽帧后用 Pillow `ImageStat` 估算灰度均值，**均值 ≥ 95/255、暗像素（<60）占比 <35%**；肉眼复核「人物面部与主体清晰可辨、画面明亮通透不发闷」。机房/夜景镜头仅在主体被明确照亮时可用，且整片暗调镜头 ≤1 段。
    - **构图与可读性**：主体占比合适、镜头稳定、无亮窗/高光与字幕抢焦点；字幕保持默认 `bottom: 305`，验收时复核黑描边仍清晰。
    - **去同质化（反平台制裁）**：下载前对照最近 **7 天**已发成片的镜头指纹（场景类型 + 动作 + 景别 + 主色调 + 人物），每段须逐段错开；同一场景类型（手机特写 / 键盘打字 / 数据中心走廊 / 办公桌会议 / 夜间笔记本）连续 2 天不得复用；同批 3–4 段动作、景别、色调两两不同；封面大字模板与色调连续 2 天不得雷同。
15. **质量不达标处理（强制，宁缺勿滥）**：若当天筛不出符合第 4、8、14 条的 3–4 段全新合格素材，或无法保证画面明亮、去同质化与零水印，**不得硬凑、不得复用历史片段、不得交付低质成片**；如实汇报该平台缺口与具体卡点，其余平台照常生产。

## 标准执行流程

### Step 1：风控筛查、核查文章并编写脚本
1. 读取目标博客 Markdown，记录材料源日期与 slug；先做敏感词与限流风险扫描。
2. 写 `video/scripts/bili-<slug>.json`（8–10 句、170–220 字、单句 ≤28 字、信息密度前置、中后段加一次三连/投票提问点、末句投币收藏+深度追问）。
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
B 站信息流以横版为主：在发布配套中明确写出建议的 16:9 横版投稿封面取帧时间点（约 1.0 秒大字显现帧及一个数字卡帧，供上传时手动截取），不额外保留图片文件；候选图 Step 7 清理。

### Step 6：渲染与验收
```bash
cd video && node_modules/.bin/remotion.cmd render Bili<PascalSlug> out/<yyyy-mm-dd>-B-<slug>.mp4 --crf=20 --concurrency=2 --browser-executable="C:/Program Files/Google/Chrome/Application/chrome.exe"
```
长渲染建议分段后 ffmpeg concat 拼接；concat 文件用 Windows 路径。ffprobe 校验 1080×1920/30fps/h264+aac/42–50 秒（1260–1500 帧）；抽帧查零水印、画面明亮通透、字幕与数字卡、结尾金句正常。

### Step 7：B 站发布配套与清理
写 `video/out/<yyyy-mm-dd>-B-<slug>-发布配套.md`：3 组备选标题（20–35 字，带「为什么/真相/怎么算」）、100–250 字简介（含发生什么+读者意义+结尾互动提问）、5–8 个 tag（逗号分隔）、封面选取说明（A/B 大字文案与 16:9 横版投稿封面取帧时间点）、投稿设置（分区人工智能、自制、原始文件直传、简介禁外链）。**配套文本禁止出现分辨率、帧率、编码、画质参数、「AI 生成」「AI 合成」「视频由 AI 生成」「画面示意」、合规声明或投稿勾选说明等与主题无关信息。** 清理范围见第 9 条，`ls -1 video/out/` 确认本批次仅 2 个文件。

## 平台出品策略（B站，基于 2026-11-30–12-29 数据）

- **现状**：播放 909、净增粉 10；12/13 起连续 17 天有播放，近 14 天日均 54.5、有效日 CV 从 118% 降到 59.7%，后半段是前半段 6.68 倍。但互动仅 12 次（互动率 1.32%），硬币/弹幕为 0，稳定性尚未转化为社区互动。
- **时长**：42–50s（目标 46s），信息密度前置，首句可稍慢；数字卡减量至 1–2 张，把信息放在口播里。
- **互动设计**：中后段约 65%–75% 处加一次三连/投票提问点，结尾投币收藏+深度追问，目标互动率 3%、月净增粉 25+。
- **封面**：竖屏成片之外，发布配套写明 16:9 横版投稿封面取帧时间点，适配 B站主信息流；标题 20–35 字带「为什么/真相/怎么算」。
- **素材**：信息密度型清晰镜头（机房团队、工厂设备、图表、人物讲解）优先，亮度与去同质化门槛见第 14 条；复盘高播放期（12/14 111、12/17 110）的选题与封面共性做系列化。
- **质量优先**：素材不达标时如实说明缺口并跳过本平台，不硬凑低质片。
