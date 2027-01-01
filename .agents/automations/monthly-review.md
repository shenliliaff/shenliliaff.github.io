# Antigravity Cloud Automation：月末复盘总结（北京时间 28–31 日 23:00）

> 建议 Cron（UTC）：`0 15 28-31 * *`（对应 Asia/Shanghai 每月 28–31 日 `23:00`；第 0 步先判断是否为真正月末）
> 运行前提：务必先阅读 `.agents/rules/00-core-safety.md`、`.agents/rules/10-editorial-and-hot.md`。
> **配额熔断（D9）**：遇配额触顶立刻停机并汇报。

---

## 执行步骤

1. **第零步：真正月末与去重校验**：
   - 获取 `Asia/Shanghai` 真实今天日期 `TODAY` 与明天日期 `TOMORROW`。
   - 若 `TODAY[:7] == TOMORROW[:7]`，立即回复「今天不是月末，跳过」并结束。
   - 设 `MONTH = TODAY[:7]`；若 `docs/blog/MONTH-monthly-review.md` 已存在，立即结束，不覆盖。
2. **数据收集与 4–6 组事实复核**：
   - 汇总当月 `docs/blog/MONTH-*.md`（排除月度总结本身）并挑选 6–10 篇重点阅读。
   - 读取 `data/hot/MONTH.json` 作为当月主线线索（**月度总结严禁修改 `data/hot/`**）。
   - 提炼 4–6 组核心事实，回访官方公告/财报/论文/仓库核对数字与口径，标注四级信源评级。
3. **撰写月度总结并提 PR**：
   - 文件：`docs/blog/YYYY-MM-monthly-review.md`（严格四项 frontmatter，`writtenAt: "23:00"`）。
   - 结构固定包含：一句话总结（≤150 字）、三到四件最重要的事、对你影响最大的三件事（收益/投入/职业方向）、本月数字表（6–10 行）、核查说明四列表格、人的视角收束。
   - 封面固定命名 `docs/.vuepress/public/covers/YYYY-MM-cover-monthly.webp`（走 D6 三级流，并在 PR 中附 2 条即拷即用 Nano Banana 封面 Prompt）。
   - 在 PR 正文额外附一份 **NotebookLM 导入清单**（当月文章路径列表 + 建议导入的一手 PDF 链接），方便作者月底在 NotebookLM Pro 里一键做跨文复盘与双人中文播客（Audio Overview）。
   - 运行 `pnpm run docs:build` 并确认 `dist/blog/index.html` 包含本月链接。
   - 提 PR（标题 `post: YYYY-MM 月度总结`），严禁直推 `main`。
