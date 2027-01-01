# Antigravity Cloud Automation：每日按质择优内容生产（北京时间 08:15）

> 建议 Cron（UTC）：`15 0 * * *`（对应 Asia/Shanghai 每天 `08:15`；紧接 `07:40` 早报写稿）
> 运行前提：先阅读 `.agents/rules/` 全部规则与 4 个平台 Skill（`wechat-editor`、`xhs-video-generator`、`dy-video-generator`、`bili-video-generator`）。
> **核心铁律**：
> 1. **宁缺毋滥、值得出再出（0–4 轨均可）**：不必确保每日四轨全出！仅当 24 小时窗口内的稿件达到对应平台质量门槛时才生产该轨，**绝不为了凑数降级凑稿或强翻旧文章**。
> 2. **四平台完全独立**：独立选稿（或独立视角）、独立脚本、独立配音、独立配乐、独立成片，**每个产出的管线都必须附带一份独自、不重复的 `cover-prompts.internal.txt`**（写实科技感、贴近本篇/本条视频内容、去 AI 味、去水印、按平台区分分辨率与样式），由作者之后看 Nano Banana 剩余额度手动生图即可（**不走自动收件箱/产后热替换器**）。
> 3. 不 commit、不 push，不碰平台登录态；遇任何 Google Plan / 免费源配额触顶立刻停机汇报（D9）。

---

## 第一步：基线检查 + 24 小时窗口按质择优（无人值守，不询问用户）

1. **只读基线检查**：
   - 取北京时间当前时间 `TODAY` 与 24 小时选题窗（昨天 `08:15` → 今天 `08:15`）。
   - 执行 `git status --short` 只读检查（不 commit/push，不覆盖已有修改，不动老视频）。
2. **24 小时窗口按质择优扫描**：
   - 运行跨平台窗口扫描器（内置各平台准入门槛，自动输出 `selectedTracks` 与 `skippedTracks`）：
     ```bash
     python3 scripts/select-daily-candidates.py
     ```
   - 若 `emptyWindow == true`（窗口内暂无文章）：若当前早于 `08:30` 可延至 `08:30` 后复查一次；仍无新稿件则**直接零产出结束**，绝不强行拉近 7 天旧稿凑数。
   - 对窗口内每篇候选结合全文首段与核心事实复核四维评分（`1–5` 分）：**3 秒相关性 / 认知锚点 / 社交货币 / 平台风控安全度**。
   - **按轨独立决策（值得出再出，0–4 轨均可）**：
     - **路 A · 公众号**：仅当有达到深度与安全门槛（总分 ≥13、安全 ≥3、适配 ≥14）的高价值稿件时才出；否则跳过。
     - **路 B · 小红书**：仅当钱包/家人/生活化痛点足够强（适配 ≥14）时才出；否则跳过。
     - **路 C · 抖音**：仅当反常识暴击或 2 秒防坑钩子足够狠（适配 ≥15）时才出；否则跳过。
     - **路 D · B站**：仅当信息密度高、真能拆出「为什么 / 真相 / 怎么算」（适配 ≥14）时才出；否则跳过。
   - 命中高危词（涉政机构/具体药品疾病/刑事细节/币圈爆仓/极限词）须先脱敏改写后再产出，不许硬发。

---

## 第二步：路 A · 微信公众号生产（仅当本轨入选时执行）

严格按 `.github/skills/wechat-editor/SKILL.md` 执行，产物落盘 `output/wechat/<YYYY-MM-DD>-<slug>/`：
1. **`article.md`**：UTF-8 纯 Markdown，首行唯一 `# <标题>`，**严禁**任何 HTML 标签、VuePress `:::` 指令、frontmatter `---`、博客相对图链或占位符；首屏 80 字钩子；**3–6 个 `##` 二级小标题**；保留 2–3 句独立成段 ≤30 字短金句。
2. **`editor-notes.md`**：含 3 组备选标题、**≤120 字单段「摘要」**（含标点，直说「发生了什么 + 对读者意味着什么」）、原文路径与洁净封面说明（**严禁**混入 AI 提示词、`Nano Banana`、`Prompt 1/2` 或技术参数）。
3. **微信专属独立 `cover-prompts.internal.txt` + 默认占位 `cover.png`（`1800×766`）**：
   - 微信最需要真实高质感封面图：`scripts/build-wechat-from-blog.py` 自动按本篇具体内容生成**微信专属 `1800×766`（`2.35:1`，主体居中 `1:1` 安全区）写实科技纪实摄影提示词**写入 `cover-prompts.internal.txt`（去 AI 味、去水印、无文字，与三条视频线完全不重复），供作者看额度手动去 Nano Banana 生图后直接上传公众号后台；同时本地 Pillow 生成一张干净无文字无水印 `1800×766` 占位 `cover.png`。
4. **自动校验并直传 Google Drive**：
   ```bash
   python3 scripts/build-wechat-from-blog.py --blog docs/blog/<YYYY-MM-DD>-<slug>.md --upload
   ```

---

## 第三步：路 B / C / D · 三条视频生产线（仅执行入选的轨道）

严禁再写一次性 `fetch-clips-*.py` / `generate-bgm-*.py`，也严禁手改 `Root.tsx`！全部使用统一 `jobs/<YYYY-MM-DD>-<slug>-<platform>.json` + 动态 `FengsKBJobVideo` + 跨平台 `pipeline` CLI；每条产出的视频管线都会自动生成**本平台专属、内容定制、绝不重复的 `cover-prompts.internal.txt`**（写实、科技感、去 AI 味、去水印）：

- **路 B · 小红书**（按 `.github/skills/xhs-video-generator/SKILL.md`，入选才跑）：
  - 编写 `jobs/<date>-<slug>-xhs.json`：**30–40 秒（目标 34s）**，前 15 秒甩完核心数字与结论，首句 2.5 秒内直击钱包/家人，结尾报数/晒经历，字幕底部；自动附带 **小红书 `1200×1600`（`3:4`）生活化写实科技杂志风** `cover-prompts.internal.txt`。
  - 执行 `python3 -m pipeline render run --job jobs/<date>-<slug>-xhs.json --record-history --upload`
  - 直传 `gdrive:fengsKB-publish/<date>/xhs-<slug>/`。
- **路 C · 抖音**（按 `.github/skills/dy-video-generator/SKILL.md`，入选才跑）：
  - 编写 `jobs/<date>-<slug>-dy.json`：**35–42 秒（目标 38s）**，首句 ≤12 字 2.5 秒内反常识暴击或防坑警告，前 10 秒至少 2 次切镜，句间停顿 ≤200ms，**字幕强制 `captionAnchor: "middle"`**，结尾打 1/2，封面大字 ≤8 字；自动附带 **抖音 `1080×1920`（`9:16`）强焦点特写写实科技风** `cover-prompts.internal.txt`。
  - 执行 `python3 -m pipeline render run --job jobs/<date>-<slug>-dy.json --record-history --upload`
  - 直传 `gdrive:fengsKB-publish/<date>/dy-<slug>/`。
- **路 D · B站**（按 `.github/skills/bili-video-generator/SKILL.md`，入选才跑）：
  - 编写 `jobs/<date>-<slug>-bili.json`：**42–50 秒（目标 46s）**，信息密度前置，数字卡 1–2 张，65–75% 处设三连/投票提问点，结尾投币收藏 + 深度追问；自动附带 **B站 `1920×1080`（`16:9`）科技纪录片级宽屏写实风** `cover-prompts.internal.txt`。
  - 执行 `python3 -m pipeline render run --job jobs/<date>-<slug>-bili.json --record-history --upload`
  - 产出大写 `B` 文件并直传 `gdrive:fengsKB-publish/<date>/B-<slug>/`。

> **宁缺勿滥硬红线**：不仅选稿宁缺毋滥，若已入选平台在 7 源素材抓取中筛不出满足 `1080p 优先 / 灰度均值 ≥95 / 暗像素 <35% / 7 天 dHash 去重 / 连续 2 天不重 sceneType / 零水印` 的镜头，**同样立刻跳过该平台并如实汇报缺口**，绝不硬凑低质片。

---

## 第四步：收尾清理与中文汇报

- 清理 `video/public/media/clips-*` 下临时下载媒体与抽帧缓存；严禁 `git commit` / `git push`。
- 中文简洁汇报：
  1. `TODAY` 与 24 小时选题窗范围、候选稿总数；
  2. 4 个平台**各自入选或跳过结论**（跳过须写明分数/理由，绝不凑数）；
  3. 已产出各轨的本地/Drive 路径、校验结论、以及各自独立 `cover-prompts.internal.txt` 生成确认（提醒作者按额度手动生图）。
