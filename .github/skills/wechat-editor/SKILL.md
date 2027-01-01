---
name: wechat-editor
description: "将值得出稿的 fengsKB 文章校对为纯 UTF-8 Markdown 公众号稿，配套微信专属写实科技感 1800×766（2.35:1）独立 cover-prompts.internal.txt 与洁净封面，校验直传 Google Drive。Use when: 公众号编审、微信排版、公众号转发稿、wechat editor、每日按质择优路A。"
argument-hint: "已选中的 docs/blog/YYYY-MM-DD-<slug>.md"
---

# 公众号编审（按质择优 + 微信专属写实科技封面版）

输入是一篇达到质量门槛的原文（由 08:15 定时任务按四维打分与准入门槛择优判定；**不必每日强出，窗口内无值得出稿件则直接跳过本轨**）。只要求点评时不写文件。制作前遵守 `.agents/rules/00-core-safety.md` 与 `.agents/rules/10-editorial-and-hot.md`：不改原文、不改保护文件、不操作公众号登录态/Cookie/插件/剪贴板，不自动 commit/push。

---

## 标准执行步骤

1. **锁定原稿与目录**：
   - 读取目标 `docs/blog/<YYYY-MM-DD>-<slug>.md` 全文；建立独立交付目录 `output/wechat/<YYYY-MM-DD>-<slug>/`。
   - 正文中的「今天」「下周」以原稿日期为准，转发时改成必要绝对日期；个人经历和比喻必须来自选定原文，严禁串用别篇。
2. **先核事实，再校文字**：
   - 区分消息、引语、预测和作者意见；核心数字对上日期、对象、单位与量级；若关键事实无法核实，在 `editor-notes.md` 标明待查，不把指控写成事实。
3. **面向手机阅读与微信公域推荐编辑**：
   - **纯 UTF-8 Markdown 铁律**：`article.md` 必须是**纯 UTF-8 Markdown**，**严禁**任何 HTML 标签（`<div>/<p>/<br>/<img>` 等）、VuePress `:::` 指令、YAML frontmatter `---`、日期分类行、博客相对图链（`/covers/...`）或未完成占位符。
   - **标题铁律**：拒绝谜语人与生僻海外术语作主语，规避海外涉政直白词与低俗词；在 `editor-notes.md` 给 3 组备选标题（① 切身利益/避坑 ② 强反差数字 ③ 国民品牌动作），选最清晰克制的一个作 `article.md` 首行唯一 `# <标题>`（不加副标题、不重复出现）。
   - **摘要铁律**：`editor-notes.md` 的「摘要」**算上标点不超过 120 字**，一段写完，直点「发生了什么 + 对读者意味着什么」，不堆背景。
   - **首屏 80 字钩子 & 短金句**：前两段直接放普通人具体场景、账单数字或反常识冲突；保留 2–3 句**独立成段、≤30 字的短金句**适配微信「贴图草稿（小绿书）」。
   - **小标题铁律（必须 3–6 个 `##`）**：`article.md` 正文必须包含 **3–6 个不重复的 `## ` 二级小标题**（每个 4–14 字，不加序号堆砌），确保编辑器右侧大纲导航栏始终有内容。
4. **微信专属写实科技封面与独立 `cover-prompts.internal.txt`（已抛弃旧博客仙侠/收件箱热替换逻辑）**：
   - **公众号最需要一张真实高质感封面图**：
     - 规格固定 **`1800×766`（`2.35:1` 宽横幅）**，核心视觉主体必须严格落在**中央 `1:1` 安全区内**（兼容朋友圈/聊天转发方图裁剪），左右留干净实景虚化背景。
     - 视觉风格固定为：**写实、科技感、贴近本篇文章具体内容、去 AI 味、去水印、商业科技媒体纪实摄影风**（如真实办公桌、真实硬件、真实消费/职场环境与自然光学景深；**彻底抛弃东方仙侠/动漫/赛璐璐/塑料 3D 光泽/悬浮发光大脑/文字/水印**）。
   - **独立文件 `cover-prompts.internal.txt`（每轨独自不重复）**：
     - 使用 `pipeline/cover/prompts.py`（或 `scripts/build-wechat-from-blog.py` 自动生成）为本篇公众号稿单独生成 `cover-prompts.internal.txt`（含 2 套不同景别/光线的写实摄影英文提示词，与小红书/抖音/B站提示词完全独立不重复）。
     - **零自动热替换、零额外 API 费**：交付目录默认附带 1 张 `1800×766` 洁净占位 `cover.png`（保证校验与结构完整）；作者之后按自身 Nano Banana 剩余额度，从 `cover-prompts.internal.txt` 手动生图并直接在公众号后台上传即可。
   - **洁净红线**：`article.md`、`editor-notes.md` 与 `cover.png` 中一律**严禁**出现「Nano Banana」「Prompt 1/2」「rclone」「AI 生成」「AI 合成」「画面示意」、分辨率/帧率/编码参数或合规声明；目录只保留 `article.md`、`editor-notes.md`、`cover.png`、`cover-prompts.internal.txt` 四个正式文件，清理一切中间图。
5. **自动校验与 Google Drive 交付**：
   ```bash
   # 生成纯 Markdown、编校说明、洁净占位封面与微信专属 cover-prompts.internal.txt
   python3 scripts/build-wechat-from-blog.py --blog docs/blog/<YYYY-MM-DD>-<slug>.md

   # 自动校验纯 Markdown、唯一 H1、3-6 个 H2、<=120 字摘要、零禁词、有效 PNG
   python3 -m pipeline wechat validate --dir output/wechat/<YYYY-MM-DD>-<slug>

   # 校验通过后直传 Google Drive（gdrive:fengsKB-publish/<YYYY-MM-DD>/wechat-<slug>/）
   python3 -m pipeline wechat deliver --dir output/wechat/<YYYY-MM-DD>-<slug>
   ```
   由作者手动在公众号后台粘贴标题、摘要、正文，并按额度用 `cover-prompts.internal.txt` 手动生成写实封面后发表。