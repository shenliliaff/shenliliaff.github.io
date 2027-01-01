# Antigravity Web Cloud Automations 配置手册（Plan A）

> 目标：让你在 **Mac 关机** 状态下，靠 **Google AI Pro 自带的 Antigravity Cloud Automations** 零额外 API 费定时跑早报、晚报与月度复盘。

---

## 0. 前置条件（务必确认）

1. 登录 [antigravity.google](https://antigravity.google) → **Settings / Billing**，确认 **AI Credit Overages = OFF**（D9 熔断底线）。
2. 已在 Antigravity Web 中成功绑定个人 GitHub 仓库 `shenliliaff/shenliliaff.github.io`：
   - 若遇到「连不上 GitHub」常见排查：
     1. 代理软件开启 TUN/系统代理并对 `antigravity.google`、`accounts.google.com`、`github.com` 走同一境外节点；
     2. 用浏览器无痕窗口登录个人 `@gmail.com`（Google AI Pro 账号）重新点击 **Attach GitHub repositories**（组织账号不支持，需个人账号）；
     3. 若已完成 Phase 2.5 合并，绑定分支选 **`main`**；切换前调试阶段可选 **`GeminiNeonV2`**。

---

## 1. 创建 3 条定时云端任务（默认先建为 Paused，手动跑通 1 次后再启用）

在 Antigravity Web → **Automations → New Automation** 依次新建：

| 任务名称 | 触发频率（Cron / 时区） | 分支 | 指令提示词（直接粘贴） |
|---|---|---|---|
| `fengsKB-morning-brief` | 每日 `07:00`（`Asia/Shanghai` / UTC `0 23 * * *`） | `main`（试跑选 `GeminiNeonV2`） | `读取 .agents/rules/ 下全部规则文件，并严格按照 .agents/automations/morning-brief.md 执行今日早报任务。绝不直推 main；遇任何配额上限立即停止并通知我。` |
| `fengsKB-evening-brief` | 每日 `21:00`（`Asia/Shanghai` / UTC `0 13 * * *`） | `main`（试跑选 `GeminiNeonV2`） | `读取 .agents/rules/ 下全部规则文件，并严格按照 .agents/automations/evening-brief.md 执行今日晚间亚欧补跑任务。绝不直推 main；遇任何配额上限立即停止并通知我。` |
| `fengsKB-monthly-review` | 每月 28–31 日 `23:00`（`Asia/Shanghai` / UTC `0 15 28-31 * *`） | `main`（试跑选 `GeminiNeonV2`） | `读取 .agents/rules/ 下全部规则文件，并严格按照 .agents/automations/monthly-review.md 执行月末复盘任务（先判断今天是否真正月末）。绝不直推 main；遇任何配额上限立即停止并通知我。` |

---

## 2. 推荐试跑与开启节奏

1. 先对 `fengsKB-morning-brief` 点一次 **Run Now** 手动试跑，确认它能：
   - 正确读取 `data/hot/YYYY-MM.json`；
   - 分别提出 **热点榜单 PR**（若仅改 `data/hot/*.json` 将自动触发 `.github/workflows/hot-ranking-automerge.yml` 7 门禁校验）与 **文章 PR**（附 2 条现成 Nano Banana 封面 Prompt）；
   - 同时确认云端沙箱是否内置生图工具（有则走 L1 自动出图；无则自动无缝切 L2 附 Prompt）。
2. 试跑通过后，再将 3 条 Automation 从 **Paused** 切为 **Active**。
3. **关于 Plan B（备选兜底）**：若后续因网络环境无法长期使用 Antigravity Web，本地 IDE 仍可直接调用 `.agents/automations/*.md`，或按规划 v7 Q1 切换至 GitHub Actions 定时 + 无绑卡 Free Tier。
