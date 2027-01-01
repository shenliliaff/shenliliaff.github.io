# Antigravity Web Cloud Automations 配置手册（4 条定时任务 · 1:1 承接原 WorkBuddy 全部任务）

> 目标：让你在 **Mac 关机** 状态下，靠 **Google AI Pro 自带的 Antigravity Cloud Automations + GitHub Actions** 零额外 API 费全自动承接全部 **4 条定时任务**（按质择优、值得出再出，每条产出的管线自带独立写实科技封面提示词 `cover-prompts.internal.txt`，由你之后按 Nano Banana 额度手动生图即可，不再维护复杂的封面收件箱热替换流程）。

---

## 0. 每日自动运行时间轴（Asia/Shanghai）

```text
07:40  [Antigravity Cloud #1] 每日 AI 前沿动态（按质写 0–2 篇博客 + 热点榜单 PR）
08:15  [Antigravity Cloud #2] 每日按质择优内容生产（值得出再出 0–4 轨：公众号/小红书/抖音/B站各自独立生成 + 独立写实 cover-prompts.internal.txt → 直传 Drive）
21:00  [Antigravity Cloud #3] AI 动态·晚间补跑（亚欧当天值得写才补最多 1 篇 + 热点榜单 PR）
月末23:00 [Antigravity Cloud #4] 每月 AI 时事总结（28–31 日先判真正月末，核查撰稿 + NotebookLM 打包清单）
```

---

## 1. 前置条件（务必确认）

1. 登录 [antigravity.google](https://antigravity.google) → **Settings / Billing**，确认 **AI Credit Overages = OFF**（D9 熔断底线）。
2. 在 Antigravity Web 绑定个人 GitHub 仓库 `shenliliaff/shenliliaff.github.io`：
   - 切换上线（Phase 2.5）前调试选分支 **`GeminiNeonV2`**；切换完成后切 **`main`**。
   - 若遇到网页连不上 GitHub：代理开启系统/TUN 代理让 `antigravity.google` / `accounts.google.com` / `github.com` 走同一节点，用无痕窗口登录个人 `@gmail.com` 重试。

---

## 2. 在 Antigravity Web 创建 4 条定时任务（先建 Paused，逐条 Run Now 跑通后启用）

在 Antigravity Web → **Automations → New Automation** 依次新建：

| # | 任务名称 | 北京时间（UTC Cron） | 粘贴指令（直接复制） |
|---|---|---|---|
| 1 | `fengsKB-morning-brief` | 每天 `07:40`（`40 23 * * *`） | `读取 .agents/rules/ 全部规则与 .github/skills/morning-brief/SKILL.md，严格按照 .agents/automations/morning-brief.md 执行今日早报任务（榜单与文章分 PR，无过关选题直接零产出）。绝不直推 main；遇任何配额上限立刻停机并通知我。` |
| 2 | `fengsKB-daily-four-track` | 每天 `08:15`（`15 0 * * *`） | `读取 .agents/rules/ 全部规则与 .github/skills/ 下 4 个平台 skill，严格按照 .agents/automations/daily-four-track.md 执行每日按质择优内容生产（不必强求四轨全出，值得出的轨道才出；每个产出管线自带独立不重复的写实科技感 cover-prompts.internal.txt，不 commit/push）。遇配额上限立刻停机通知我。` |
| 3 | `fengsKB-evening-brief` | 每天 `21:00`（`0 13 * * *`） | `读取 .agents/rules/ 全部规则与 .github/skills/evening-brief/SKILL.md，严格按照 .agents/automations/evening-brief.md 执行晚间亚欧补跑任务（仅限 TODAY、榜单与文章分 PR、宁缺毋滥）。绝不直推 main；遇任何配额上限立刻停机并通知我。` |
| 4 | `fengsKB-monthly-review` | 每月 28–31 日 `23:00`（`0 15 28-31 * *`） | `读取 .agents/rules/ 全部规则，严格按照 .agents/automations/monthly-review.md 执行月末复盘任务（先判断今天是否真正月末）。绝不直推 main；遇任何配额上限立刻停机并通知我。` |

> 说明：热点榜单 7 门禁自动合并（`.github/workflows/hot-ranking-automerge.yml`）与云端视频渲染交付（`.github/workflows/render-and-deliver.yml`）由 **GitHub Actions 自动托管**，合入 `main` 后零配置自动运行；原 `cover-inbox-sync.yml` 已移除，所有平台封面改为各轨自带独立 `cover-prompts.internal.txt` 供作者按额度手动生图。
