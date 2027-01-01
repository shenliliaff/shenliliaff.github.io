# Antigravity Cloud Automation：每日四轨内容生产（北京时间 08:15）

> 建议 Cron（UTC）：`15 0 * * *`（对应 Asia/Shanghai 每天 `08:15`；紧接 `07:40` 早报写稿与 `08:05` 前置封面收件箱清空）
> 运行前提：先阅读 `.agents/rules/` 全部规则与 4 个平台 Skill（`wechat-editor`、`xhs-video-generator`、`dy-video-generator`、`bili-video-generator`）。
> **核心铁律**：四平台独立选稿、独立脚本、独立配音、独立配乐、独立成片，严禁同一 MP4 改名分发；**质量优先于数量**，不 commit、不 push，不碰平台登录态；遇任何 Google Plan / 免费源配额触顶立刻停机汇报（D9）。

---

## 第零步：环境核对 + 前置清空 Nano Banana 封面收件箱

1. **只读基线检查**：
   - 取北京时间当前时间 `TODAY` 与 24 小时选题窗（昨天 `08:15` → 今天 `08:15`）。
   - 执行 `git status --short` 只读检查（不 commit/push，不覆盖已有修改，不动老视频）。
2. **前置封面收件箱（Step 0.5，必须在生产任何物料之前执行）**：
   - 若环境已配置 `rclone`，先执行：
     ```bash
     python3 -m pipeline cover process-inbox
     ```
     将作者提前上传到 `gdrive:fengsKB-inbox/covers/` 的手动 Nano Banana 原图一次性压好：博客 `1536×1024 WebP` 进 `docs/.vuepress/public/covers/`，公众号 `1800×766 PNG` 进 `output/wechat/<YYYY-MM-DD>-<slug>/cover.png`，原图自动归档至 `_processed/`。
3. **24 小时窗口候选扫描**：
   - 运行跨平台窗口扫描器（自动拼接 frontmatter `date` + `writtenAt` 校验）：
     ```bash
     python3 scripts/select-daily-candidates.py
     ```
   - 若 `emptyWindow == true`（首次扫描疑似空窗，可能早报尚未合并落盘），延迟到北京时间 `08:30` 后复查一次。
   - 窗口内文章不足 4 篇时，允许同一文章服务多个平台（但脚本、首句钩子、结尾引导必须按平台完全重写），或从 `recentFallback`（近 7 天已发文章）里挑选脱敏改造。

---

## 第一步：四维自动打分选稿（无人值守，不询问用户）

对窗口内每篇候选读取全文首段与核心事实，按四维各打 `1–5` 分：
1. **3 秒相关性**：普通人能否 3 秒看出与钱包/手机/工作/家人的关系；
2. **认知锚点**：是否含大众熟知国民品牌或知名人物；
3. **社交货币**：有无「转给家人防骗 / 转给同事吐槽」冲动；
4. **平台风控安全度**：结合 `select-daily-candidates.py` 的 `riskKeywords` 筛查敏感词。

按平台各自拍板 1 篇并记录理由，直接进入生产（不停下等确认）：
- **路 A · 公众号**：风控可发的综合最高分者（可含深度或结构化分析题材）。
- **路 B · 小红书**：钱包/家人场景最强、防骗/省钱/生活化/品牌动作/反常识冷知识优先，安全可发。
- **路 C · 抖音**：反常识暴击或 2 秒防坑钩子最强、二选一互动空间大、完播潜力高。
- **路 D · B站**：信息密度高、可深挖「为什么 / 真相 / 怎么算」、适合投币收藏追问。
- 命中高危词（涉政机构/具体药品疾病/刑事细节/币圈爆仓/极限词）须先脱敏改写后再产出，不许空发。

---

## 第二步：路 A · 微信公众号生产

严格按 `.github/skills/wechat-editor/SKILL.md` 执行，产物落盘 `output/wechat/<YYYY-MM-DD>-<slug>/`（目录仅留 3 个正式文件，清理一切中间图）：
1. **`article.md`**：UTF-8 纯 Markdown，首行唯一 `# <标题>`，**严禁**任何 HTML 标签、VuePress `:::` 指令、frontmatter `---`、博客相对图链或占位符；首屏 80 字钩子；**3–6 个 `##` 二级小标题**；保留 2–3 句独立成段 ≤30 字短金句。
2. **`editor-notes.md`**：含 3 组备选标题、**≤120 字单段「摘要」**（含标点，直说「发生了什么 + 对读者意味着什么」）、核查来源与删改说明、2 条即拷即用的 Nano Banana 精修封面 Prompt。
3. **`cover.png`（`1800×766 PNG`，≤2 MB，零水印）** 按三级优先级获取（**彻底淘汰旧通义万相 / `ck_t_` 流程**）：
   - ① 若第零步 `cover process-inbox` 已为本篇产出 `output/wechat/<YYYY-MM-DD>-<slug>/cover.png`，直接复用；
   - ② 否则若当前 Antigravity 沙箱支持内置 Nano Banana 生图，串行生成 3:2 电影级写实底图，检查无水印后调用 `.github/skills/wechat-editor/scripts/make_cover.py` 裁成 `1800×766 PNG`；
   - ③ 否则使用本地 Pillow 从零原创绘制并在 `editor-notes.md` 如实标注「Pillow 原创绘制」+ 附 2 条 Nano Banana Prompt 供作者 30 秒手动替换。
4. **自动验收并直传 Google Drive**：
   ```bash
   python3 -m pipeline wechat validate --dir output/wechat/<YYYY-MM-DD>-<slug>
   # 若已配置 rclone，自动送达手机 Google Drive：
   python3 -m pipeline wechat deliver --dir output/wechat/<YYYY-MM-DD>-<slug>
   ```

---

## 第三步：路 B / C / D · 三条视频生产线（各自独立执行）

严禁再写一次性 `fetch-clips-*.py` / `generate-bgm-*.py`，也严禁手改 `Root.tsx`！全部使用统一 `jobs/<YYYY-MM-DD>-<slug>-<platform>.json` + 动态 `FengsKBJobVideo` + 跨平台 `pipeline` CLI：

- **路 B · 小红书**（按 `.github/skills/xhs-video-generator/SKILL.md`）：
  - 编写 `jobs/<date>-<slug>-xhs.json`：**30–40 秒（目标 34s）**，前 15 秒甩完核心数字与结论，首句 2.5 秒内直击钱包/家人，结尾报数/晒经历，封面大字 ≤14 字，字幕默认底部。
  - 执行 `python3 -m pipeline render run --job jobs/<date>-<slug>-xhs.json --record-history --upload`
  - 产出 `<date>-xhs-<slug>.mp4` + `<date>-xhs-<slug>-交付配套.md` 并直传 `gdrive:fengsKB-publish/<date>/xhs-<slug>/`。
- **路 C · 抖音**（按 `.github/skills/dy-video-generator/SKILL.md`）：
  - 编写 `jobs/<date>-<slug>-dy.json`：**35–42 秒（目标 38s）**，首句 ≤12 字 2.5 秒内反常识暴击或防坑警告，**前 10 秒至少 2 次镜头切换**，**句间停顿 ≤220ms**，**字幕强制 `captionAnchor: "middle"`**，结尾二选一「打 1 或 2」，封面大字 ≤8 字。
  - 执行 `python3 -m pipeline render run --job jobs/<date>-<slug>-dy.json --record-history --upload`
  - 产出 `<date>-dy-<slug>.mp4` + `<date>-dy-<slug>-发布配套.md` 并直传 `gdrive:fengsKB-publish/<date>/dy-<slug>/`。
- **路 D · B站**（按 `.github/skills/bili-video-generator/SKILL.md`）：
  - 编写 `jobs/<date>-<slug>-bili.json`：**42–50 秒（目标 46s）**，信息密度前置，数字卡减量至 1–2 张，中后段 65–75% 处设一次三连/投票提问点，结尾投币收藏 + 深度追问，配套含 20–35 字标题与 **16:9 横版投稿封面取帧时间点**。
  - 执行 `python3 -m pipeline render run --job jobs/<date>-<slug>-bili.json --record-history --upload`
  - 产出 **`<date>-B-<slug>.mp4`（大写 `B`）** + `<date>-B-<slug>-发布配套.md` 并直传 `gdrive:fengsKB-publish/<date>/B-<slug>/`。

> **宁缺勿滥硬红线**：若任一平台 7 源素材筛不出满足 `1080p 优先 / 灰度均值 ≥95 / 暗像素 <35% / 7 天 dHash 去重 / 连续 2 天不重 sceneType / 零水印` 的新镜头（`media fetch` 返回非 0），**立刻跳过该平台并在汇报中如实写明缺口与卡点**，绝不硬凑低质片，其余平台照常交付。

---

## 第四步：收尾清理与中文汇报

- 清理 `video/public/media/clips-*` 下临时下载媒体与抽帧缓存；严禁 `git commit` / `git push`。
- 中文简洁汇报：
  1. `TODAY` 与 24 小时选题窗范围、前置 `cover process-inbox` 处理数；
  2. 四平台各自选稿结果、是否同篇及打分理由、是否敏感词脱敏；
  3. 公众号交付路径（本地 + Google Drive）与纯 Markdown / 摘要 / 封面校验结论；
  4. 三条视频成片路径、时长、素材亮度/去同质化验收结果、以及未能出片平台的真实缺口原因。
