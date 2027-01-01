# Antigravity Cloud Automation：晚间亚欧补跑（北京时间 21:00）

> 建议 Cron（UTC）：`0 13 * * *`（对应 Asia/Shanghai 每天 `21:00`）
> 运行前提：务必先阅读 `.agents/rules/00-core-safety.md`、`.agents/rules/10-editorial-and-hot.md`。
> **配额熔断（D9）**：遇到任何配额/限流报错立即停机并汇报。

---

## 执行步骤

1. **检查当天额度**：
   - 获取 `Asia/Shanghai` 当天日期 `TODAY`。
   - 统计 `docs/blog/TODAY-*.md` 及当天开放中的文章 PR 数量：
     - 已达 **3 篇** → 立即结束，汇报「今日已满 3 篇，跳过晚间补跑」。
     - 已有 **2 篇** → 仅当出现重大一线事件且说明必要性时才补第 3 篇。
2. **聚焦当天亚欧一手动态（宁缺毋滥）**：
   - **仅限今天发生**的事件（不放宽到昨天），重点关注中国/亚洲/欧洲当天白天的国民品牌、钱包/额度变动、职场工作流或隐私合规大事件。
   - 严禁与早报同一事件换角度重写；严禁为了凑数抓取冷门圈内跑分或海外口水仗。
   - 无过关事件直接零产出结束。
3. **双 PR 输出（与早报同规范）**：
   - **PR-A（仅 `data/hot/YYYY-MM.json`）**：补录一手核查通过事件，跑 `python3 scripts/validate-hot.py --check-diff origin/main` 通过后提 PR（标题 `hot: YYYY-MM-DD 晚间热点榜单更新`），由 GitHub App 7 门禁自动合并。
   - **PR-B（文章 PR，最多 1 篇）**：写入 `docs/blog/YYYY-MM-DD-<slug>.md`（已抛弃旧博客仙侠封面流程，封面统一由后续入选的各平台管线各自生成写实科技感 `cover-prompts.internal.txt`），跑 `pnpm run docs:build` 验证通过后提 PR。
4. **中文汇报**：当天累计篇数、是否补写、一手来源与评级、PR 链接。严禁直推 `main`。
