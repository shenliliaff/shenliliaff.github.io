# Antigravity Cloud Automation：每日 AI 前沿动态早报（北京时间 07:40）

> 建议 Cron（UTC）：`40 23 * * *`（对应 Asia/Shanghai 每天 `07:40`，衔接 `08:15` 每日按质择优内容生产）
> 运行前提：务必先阅读 `.agents/rules/00-core-safety.md`、`.agents/rules/10-editorial-and-hot.md`，并**完整执行 `.github/skills/morning-brief/SKILL.md`**。
> **配额熔断（D9）**：遇到任何 Google Plan 或外部信源配额/限流报错立即停机并汇报，不重试不扣超额费。

---

## 执行步骤（核心细节以 `.github/skills/morning-brief/SKILL.md` 为准）

1. **北京时间基线核对**：
   - 运行 `TZ="Asia/Shanghai" date +"%Y-%m-%d %H:%M %A"` 确认 `TODAY` 与 `YESTERDAY`；排查 `docs/blog/` 与 `data/hot/YYYY-MM.json` 当天及昨天已有条目避免重复。
2. **先选「事」再选「技术」+ 一手核查**：
   - 扫 A0 四大高传播母题（财经/社会面 + 聚合站线索 + 固定必查 `aireleasetracker.com` 与 `artificialanalysis.ai`），严格过「三不写」过滤门与时效硬规则（TODAY 为主，TODAY 无事才看 YESTERDAY 并在首段写明日期，≥2 天弃用；无过关选题直接 0 篇）。
   - 每日最多 2 篇、优先 1 篇（写 2 篇至少 1 篇 A0/A1，纯技术 A2–A5 最多 1 篇）；每条必须回溯官方一手源并标四级信源评级。
3. **拆分为两个独立 PR（严禁直推 `main`）**：
   - **PR-A（纯热点榜单 PR，必须在写文章之前做，走 7 门禁自动合并）**：
     - 仅修改 `data/hot/YYYY-MM.json`（只增不删不改、严禁 `precision: "homepage"`、严格 5 条 `keyPoints`、单次 ≤10 条）。
     - 运行 `python3 scripts/validate-hot.py --check-diff origin/main && node scripts/prepare-hot.mjs` 验证通过。
     - 标题：`hot: YYYY-MM-DD 早报热点榜单更新`。
   - **PR-B（文章 + 追踪笔记 + 小红书短文案 PR，供人工审核合并）**：
     - 按王小波式口语聊天感 + 800–1200 字手机短段规范写入 `docs/blog/YYYY-MM-DD-<slug>.md`（严格四项 frontmatter，`writtenAt` 为带引号北京时间，禁 `time:`/`order:`）。
     - **不再生成或强插旧版 `docs/blog` 东方仙侠封面**（封面改为后续入选的公众号/小红书/抖音/B站各自管线产出写实科技感 `cover-prompts.internal.txt`）。
     - 同步更新 `docs/notes/AI 动态追踪.md`（无进展跳过）与小红书短文案 `docs/.vuepress/data/social/YYYY-MM-DD-{slug}.md`（写了文章必做，不塞进博客正文）。
     - 运行 `node scripts/prepare-hot.mjs && node scripts/prepare-reading.mjs && node scripts/prepare-blog.mjs` 与 `pnpm run docs:build`（无 `pnpm` 回退 `npx vuepress build docs`）验证通过。
     - 标题：`post: YYYY-MM-DD <文章中文标题>`。
4. **中文简报输出**：
   - 列出 `TODAY` 抓到的事件日期、篇数、所属母题/层级（A0–A5）、是否通过「三不写」过滤门、标题/路径/`writtenAt`、信源评级与 URL、小红书短文案状态、PR-A / PR-B 链接。严禁触碰 9 项保护文件或直推 `main`。
