---
name: wechat-editor
description: "将选中的 fengsKB 博客日稿校对为纯 UTF-8 Markdown 公众号稿，适配前置 Nano Banana 封面收件箱与 1800×766 PNG 封面，并校验直传 Google Drive。Use when: 公众号编审、微信排版、公众号转发稿、wechat editor、每日四轨路A。"
argument-hint: "已选中的 docs/blog/YYYY-MM-DD-<slug>.md"
---

# 公众号编审（跨平台云端 + Google 全家桶适配版）

输入是一篇已明确选中的博客原文（或由 08:15 每日四轨任务按四维打分自动选定）。只要求点评时不写文件。制作前遵守 `.agents/rules/00-core-safety.md` 与 `.agents/rules/10-editorial-and-hot.md`：不改原文、不改保护文件、不操作公众号登录态/Cookie/插件/剪贴板，不自动 commit/push。

---

## 标准执行步骤

1. **前置检查封面收件箱（Step 0，必须在编审封面之前）**：
   - 若环境已配置 `rclone`，先运行 `python3 -m pipeline cover process-inbox`，把作者提前丢进 `gdrive:fengsKB-inbox/covers/` 的手动 Nano Banana 原图自动裁成 `output/wechat/<YYYY-MM-DD>-<slug>/cover.png`（1800×766 PNG）并归档原图至 `_processed/`。
2. **锁定原稿与目录**：
   - 读取目标 `docs/blog/<YYYY-MM-DD>-<slug>.md` 全文；建立独立交付目录 `output/wechat/<YYYY-MM-DD>-<slug>/`。
   - 正文中的「今天」「下周」以原稿日期为准，转发时改成必要绝对日期；个人经历和比喻必须来自选定原文，严禁串用别篇。
3. **先核事实，再校文字**：
   - 区分消息、引语、预测和作者意见；核心数字对上日期、对象、单位与量级；若关键事实无法核实，在 `editor-notes.md` 标明待查，不把指控写成事实。
4. **面向手机阅读与微信公域推荐编辑**：
   - **纯 UTF-8 Markdown 铁律**：`article.md` 必须是**纯 UTF-8 Markdown**，**严禁**任何 HTML 标签（`<div>/<p>/<br>/<img>` 等）、VuePress `:::` 指令、YAML frontmatter `---`、日期分类行、博客相对图链（`/covers/...`）或未完成占位符。
   - **标题铁律**：拒绝谜语人与生僻海外术语作主语，规避海外涉政直白词与低俗词；在 `editor-notes.md` 给 3 组备选标题（① 切身利益/避坑 ② 强反差数字 ③ 国民品牌动作），选最清晰克制的一个作 `article.md` 首行唯一 `# <标题>`（不加副标题、不重复出现）。
   - **摘要铁律**：`editor-notes.md` 的「摘要」**算上标点不超过 120 字**，一段写完，直点「发生了什么 + 对读者意味着什么」，不堆背景。
   - **首屏 80 字钩子 & 短金句**：前两段直接放普通人具体场景、账单数字或反常识冲突；保留 2–3 句**独立成段、≤30 字的短金句**适配微信「贴图草稿（小绿书）」。
   - **小标题铁律（必须 3–6 个 `##`）**：`article.md` 正文必须包含 **3–6 个不重复的 `## ` 二级小标题**（每个 4–14 字，不加序号堆砌），确保编辑器右侧大纲导航栏始终有内容。
5. **封面 `cover.png`（1800×766 PNG，≤2 MB，零水印，三级零 API 费获取）**：
   - 已彻底淘汰旧版通义万相与 WorkBuddy 云端去水印脚本流程，改用零额外 API 费三级策略：
     1. **优先级 1（前置收件箱直用）**：若 Step 0 已生成 `output/wechat/<YYYY-MM-DD>-<slug>/cover.png`，检查尺寸与零水印后直接使用。
     2. **优先级 2（Antigravity 内置 Nano Banana）**：若当前云端/本地沙箱具备内置 Nano Banana 生图工具，按文章设计 3:2 电影级写实科技编辑底图（与近几篇主体/构图/色调错开，拒绝电路板/悬浮大脑/文字/水印），生成后检查无水印，调用 `.github/skills/wechat-editor/scripts/make_cover.py <src> --out output/wechat/<YYYY-MM-DD>-<slug> --name cover.png` 居中裁压为 `1800×766 PNG`，并删除中间原图。
     3. **优先级 3（本地 Pillow 兜底 + 必附 Prompt）**：若无内置生图工具且收件箱无对应图，用本地 Pillow 从零原创绘制 1800×766 `cover.png` 并在 `editor-notes.md` 如实标注「Pillow 原创绘制，非 AI 文生图」；同时**必附 2 条即拷即用的 Nano Banana Prompt** 供作者在 Google Flow / Gemini 网页 30 秒生成后 `rclone copy` 投进 `gdrive:fengsKB-inbox/covers/`。
   - **洁净红线**：`cover.png` 与 `article.md` 一律不出现分辨率、尺寸、帧率、画质参数、「AI 生成」「AI 合成」「画面示意」或合规声明；目录最终只保留 `article.md`、`editor-notes.md`、`cover.png` 三个文件，清除一切中间图。
6. **自动校验与 Google Drive 交付**：
   ```bash
   # 自动校验纯 Markdown、唯一 H1、3-6 个 H2、<=120 字摘要、零禁词、有效 PNG
   python3 -m pipeline wechat validate --dir output/wechat/<YYYY-MM-DD>-<slug>

   # 校验通过后直传手机/电脑 Google Drive（gdrive:fengsKB-publish/<YYYY-MM-DD>/wechat-<slug>/）
   python3 -m pipeline wechat deliver --dir output/wechat/<YYYY-MM-DD>-<slug>
   ```
   由作者手动在公众号后台粘贴标题、摘要、正文与封面并发表。