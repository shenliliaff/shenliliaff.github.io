# Antigravity Cloud Automation：每日 AI 前沿动态早报（北京时间 07:40）

> 建议 Cron（UTC）：`40 23 * * *`（对应 Asia/Shanghai 每天 `07:40`，刚好衔接 `08:05` 封面收件箱同步与 `08:15` 每日四轨内容生产）
> 运行前提：务必先阅读 `.agents/rules/00-core-safety.md`、`.agents/rules/10-editorial-and-hot.md`。
> **配额熔断（D9）**：遇到任何配额/限流报错立即停机并汇报，不重试不扣超额费。

---

## 执行步骤

1. **只读基线检查**：
   - 获取当前 `Asia/Shanghai` 日期（记为 `TODAY` 与 `YESTERDAY`）。
   - 检查 `docs/blog/` 与 `data/hot/YYYY-MM.json` 当天与昨天已有条目，避免重复写稿。
2. **线索发现与一手核查**：
   - 浏览 `https://aireleasetracker.com` 与 `https://artificialanalysis.ai`，以及近期重点大厂官方博客/发布页（结合 Google Trends 校验大众关注度）。
   - 严格过「四大高传播母题」与「三不写过滤门」，选出 **1 篇（最多 2 篇）** 今天发生的一手事件；今天无合适事件时才看昨天并注明事件日期；无过关选题则直接回复「今日无过关选题，零产出」结束。
   - 对每条入选事件逐一访问官方一手链接，记录 URL、发布日期、型号/价格/关键数字，标记四级信源评级。
3. **拆分为两个独立 PR（强烈推荐，保障榜单自动合并）**：
   - **PR-A（热点榜单 PR，可走 7 门禁自动合并）**：
     - 仅修改 `data/hot/YYYY-MM.json`（只增不删不改已有条目；每条严格 5 项 `keyPoints`；禁止 `precision: "homepage"`；单次不超过 10 条）。
     - 运行 `python3 scripts/validate-hot.py --check-diff origin/main` 验证通过。
     - 标题格式：`hot: YYYY-MM-DD 早报热点榜单更新`。
   - **PR-B（博客文章 PR，供人工审核合并）**：
     - 按规范写入 `docs/blog/YYYY-MM-DD-<slug>.md`（严格四项 frontmatter，`writtenAt` 为带引号北京时间）。
     - **封面处理（D6 三级流）**：
       - 若云端沙箱有内置 Nano Banana 工具：串行生成 `1536×1024` 无文字无水印东方仙侠 3D / 2D 剧场 / 水墨赛璐璐封面（避开前两天风格/主色调），调用 `python3 scripts/optimize-cover.py <src> docs/.vuepress/public/covers/<slug>.webp` 压制。
       - 无论是否自动生图，**必须在 PR 正文里附带 2 条即拷即用的 Nano Banana 封面 Prompt**（方便作者在 Google Flow / Gemini 网页 30 秒精修后通过 `rclone copy` 投进 `fengsKB-inbox/covers/`）。
     - 运行 `pnpm run docs:build` 验证完整构建通过。
     - 标题格式：`post: YYYY-MM-DD <文章中文标题>`。
4. **中文简报输出**：
   - 列出目标日期、3 秒普通人相关性说明、信源评级与 URL、PR-A / PR-B 链接、封面生成状态及 2 条现成封面 Prompt。
   - **严禁直接 push `main`**，严禁修改任何保护文件。
