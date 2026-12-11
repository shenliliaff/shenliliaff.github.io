---
name: jarvis-daily-dualtrack
description: "每日双轨内容生产：公众号 + 小红书视频，自动选稿、自动生产，无人值守。"
agent: Jarvis
---

阅读 [项目约定](../copilot-instructions.md) 和 [项目知识](../jarvis/knowledge.md)，处理每日双轨内容生产任务。本入口为定时任务（每天北京时间 7:15 触发），**全程无人值守：选稿后不等待人工确认，自动采纳最优组合并一路生产到底**。

## 硬性目标（每日必达）

- **双轨必发**：每天产出「公众号稿 1 篇」+「小红书视频 1 篇」，缺一不可，禁止空轨。
- **题材可重复**：同一事件可同时发公众号（写深）+ 小红书（取钩子出片），也可错开，由当天素材决定。
- **内容落本地，不推 GitHub**：文章落 `output/wechat/`，视频落 `video/out/`，均已被 `.gitignore` 覆盖，**禁止 commit / push**。

## 选题时间窗

以北京时间当天 7:15 为界，回溯 24 小时（即前一天 7:15 → 当天 7:15）。候选仅限 `docs/blog/` 中 `date` 落在该窗口内的文章，按 frontmatter 的 `date` 与 `writtenAt` 判断，不按文件修改时间。窗口内无新文章时，允许从「最近已发布文章」里选一篇脱敏改造后出视频，保证双轨不断。

## 第零步：环境核对（每次必做）

1. 执行 `date +"%Y-%m-%d %H:%M %A"` 取当天真实日期时间，记下 TODAY 与选题窗口起止。
2. 检查仓库根目录与 Git 状态（只读，不 commit、不 push）。
3. 列出窗口内候选文章（`ls docs/blog/2026-12-0[67]-*.md` 等，按实际日期），逐篇读 frontmatter 的 title/date/writtenAt 与正文首段。

## 第一步：自动选稿（无人值守，不询问）

对每篇候选按四维打分（各 1–5 分）：
- **3 秒相关性**：普通读者能否 3 秒看出与钱包/手机/工作/家人的关系；
- **认知锚点**：是否含大众熟知的品牌/人物（苹果、微信、腾讯、马斯克、钟南山等）；
- **社交货币**：是否有「转给家人防骗」「转给同事吐槽」的传播冲动；
- **平台风控安全度**：筛查敏感词。

**自动拍板规则（不等待确认）**：
1. **公众号篇** = 风控可发的综合评分最高者（可含敏感/深度题材，公众号耐受度高）。
2. **小红书视频篇** = 「安全 + 吸人」综合最优者；优先选防骗、省钱、生活化、品牌动作、反常识冷知识类。若最优篇命中高危词（涉政机构/具体药品疾病/刑事细节/币圈爆仓/极限词），**脱敏改写后仍要发**，不许因敏感空发。
3. 两篇可同可异；若公众号篇与小红书篇重复，直接同篇双发（公众号写深、小红书取钩子）。
4. 记录选稿结论与理由，直接进入生产。

## 第二步：路 A 公众号（wechat-editor）

读取并执行 [wechat-editor](../skills/wechat-editor/SKILL.md)，产出到 `output/wechat/<YYYY-MM-DD>-<slug>/`：
- `article.md`（唯一正文，首行 `# <公众号标题>`，移除 frontmatter/VuePress 语法，短段落，首屏 80 字钩子，2-3 句独立成段短金句）
- `editor-notes.md`（标题、摘要、原文位置、核查来源、删改理由、发布状态）
- **封面**：AI 生图（走当前会话获准的生图工具）→ **必须去水印**（发现「AI生成」「WorkBuddy」等角标即用去水印脚本清除，再抽帧确认无残留）→ Pillow 用 `scripts/make_cover.py` 压成 1800×766 PNG 存为 `cover.png`。带水印原图与中间图删除，目录内只保留 cover.png。

## 第三步：路 B 小红书视频（xhs-video-generator）

读取并执行 [xhs-video-generator](../skills/xhs-video-generator/SKILL.md)，产出 `video/out/<yyyy-mm-dd>-xhs-<slug>.mp4`：
1. 先做敏感词/限流风险前置扫描；命中高危词则脱敏改写为中性生活化表述（改口播脚本，不改原文），再配音渲染。
2. 写口播脚本 `video/scripts/xhs-<slug>.json`：8–10 句、160–220 字、第 1 句 2.5 秒内抛利害/反常识钩子，目标配音时长 38–52 秒（约 42 秒）。
3. 配音：`.venv/Scripts/python.exe video/scripts/voice-xhs.py video/scripts/xhs-<slug>.json`，生成 narration.mp3 + captions + timeline。
4. 素材：写 `fetch-clips-<slug>.py` 下载 Mixkit 免费素材（每次换新，不复用历史镜头），`probe` 确认分辨率/时长，选 3–4 段。
5. 配乐：写 `generate-bgm-<slug>.py`（可复制既有脚本改输出路径与 seed），生成 `score.mp3`。
6. 注册 Composition：在 `video/src/Root.tsx` import timeline 并新增 `<Composition>`，配置 title/date/tag/audioSrc/bgmSrc/captions/clips/statCards/quoteIdx。
7. 渲染：`node_modules/.bin/remotion.cmd render Xhs<Slug> out/<yyyy-mm-dd>-xhs-<slug>.mp4 --crf=20 --concurrency=2 --browser-executable="C:/Program Files/Google/Chrome/Application/chrome.exe"`。
8. 校验：ffprobe 确认 1080×1920、30fps、h264+aac、时长 38–52 秒；抽帧核查无水印/角标/Logo。
9. 交付配套：封面图（标题显现帧）、3 组备选标题（≤18 字）、60–100 字正文+结尾互动提问、3–5 个话题标签，写入 `video/out/` 旁的交付说明。

## 第四步：汇报

中文简洁汇报，覆盖：TODAY、选题窗口、选稿结论（公众号哪篇、小红书哪篇、是否同篇、为什么）、公众号产物（article/cover/editor-notes 路径）、视频产物（mp4 路径、时长、封面）、是否脱敏、各步骤状态（配音/素材/BGM/渲染/验收）。不 commit、不 push。

## 边界

- 不 commit、不 push（内容落本地即可）。
- 不改 README、client.ts、sidebar.ts、theme.ts 评论配置、Waline 组件、optimize-cover.py、prepare-blog.mjs 等保护文件。
- 小红书视频「零水印 + 敏感词脱敏」是硬门槛，未通过验收不得交付。
- 公众号封面「AI 生图 → 去水印 → Pillow 压图」三件套缺一不可。
