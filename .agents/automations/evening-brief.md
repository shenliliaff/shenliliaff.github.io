# Antigravity Cloud Automation：晚间亚欧补跑（北京时间 21:00）

> 建议 Cron（UTC）：`0 13 * * *`（对应 Asia/Shanghai 每天 `21:00`）
> 运行前提：务必先阅读 `.agents/rules/00-core-safety.md`、`.agents/rules/10-editorial-and-hot.md`，并**完整执行 `.github/skills/evening-brief/SKILL.md`**。
> **配额熔断（D9）**：遇到任何 Google Plan 或外部信源配额/限流报错立即停机并汇报。

---

## 执行步骤（核心细节以 `.github/skills/evening-brief/SKILL.md` 为准）

1. **核对北京时间与当天篇数上限**：
   - 运行 `TZ="Asia/Shanghai" date +"%Y-%m-%d %H:%M %A"` 取 `TODAY`，统计 `docs/blog/TODAY-*.md` 与当天开放中的文章 PR：
     - 已达 **3 篇** → 不写文章，仅把新核实事件补进榜单与追踪笔记。
     - 已有 **2 篇** → 仅当摸到真正够分量的 `TODAY` 亚欧一线大事件才补第 3 篇。
     - 早报 **0 篇** → 本轮可写 1–2 篇（仍 ≤3 篇）；通常最多补 1 篇，补位不补量。
2. **不追美国、专补 `TODAY` 亚欧白天动静（严守 0 天时效）**：
   - 仅限 `TODAY` 发生的一手事件（相差 `≥1 天` 直接弃用，绝不放宽到昨天，绝不把早报选题换角度重写）；过 A0 四大母题与「三不写」过滤门，优先级 A0 → A1（普通用户影响）→ A2（中国监管政策）→ A3（国产大模型）→ A4（欧亚官方发布）→ A5（榜单流水）→ A6（开源）；必查 `aireleasetracker.com` 与 `artificialanalysis.ai`。
   - 无过关事件直接 0 篇结束，仅把核实过的小事收进榜单与追踪笔记。
3. **拆分为两个独立 PR（严禁直推 `main`）**：
   - **PR-A（仅 `data/hot/YYYY-MM.json`，先于写文章，走 7 门禁自动合并）**：补录 `TODAY` 一手核查事件（查重、禁 `"homepage"`、严格 5 条 `keyPoints`），跑 `python3 scripts/validate-hot.py --check-diff origin/main && node scripts/prepare-hot.mjs` 通过后提 PR（标题 `hot: YYYY-MM-DD 晚间补榜`）。
   - **PR-B（文章 + 追踪笔记 + 小红书短文案，最多 1 篇，人工审合）**：写入 `docs/blog/YYYY-MM-DD-<slug>.md`（严格四项 frontmatter，`writtenAt` 为带引号北京时间，不再生成/强插旧版仙侠封面）、同步 `docs/notes/AI 动态追踪.md` 与 `docs/.vuepress/data/social/YYYY-MM-DD-{slug}.md`，跑构建校验通过后提 PR（标题 `post: YYYY-MM-DD 晚间补跑 <文章中文标题>`）。
4. **中文汇报**：当天累计篇数、本轮补到事件日期与篇数（0 篇写明原因）、所属母题/层级（A0–A6）、是否过「三不写」过滤门、标题/路径/`writtenAt`、信源评级与 URL、小红书短文案状态、PR-A / PR-B 链接。严禁触碰 9 项保护文件或直推 `main`。
