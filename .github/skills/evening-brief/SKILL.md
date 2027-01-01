---
name: evening-brief
description: "每日北京时间 21:00 AI 动态晚间补跑 Skill：不追美国、专补当天亚欧白天一手动态（最多补 1 篇、全天 ≤3 篇、宁缺毋滥），按月更新 data/hot/YYYY-MM.json（PR-A 自动合并）并提文章 PR-B（人工审合），抛弃旧博客仙侠配图。Use when: 晚报、晚间补跑、evening brief、21:00 定时任务。"
argument-hint: "可选指定日期 YYYY-MM-DD（默认取 Asia/Shanghai 当天）"
---

# 每日 AI 动态·晚间补跑（21:00 · 拆分重构云端版）

> 运行前提：先阅读 `.agents/rules/00-core-safety.md`、`.agents/rules/10-editorial-and-hot.md`。
> **本轮定位**：北京时间 21:00 = 美西当天 06:00，美国厂商当天发布尚未出炉，本轮**不追美国**，专补 **`TODAY` 亚洲和欧洲白天的动静**（中国厂商下午发布、监管政策、资本与人事、港股/A股动作、开源放权重）。美国线留给明早 07:40 早报。
> **核心变化（拆分后新架构）**：跨平台仓库根目录操作（无 Windows/WorkBuddy 遗留）；榜单唯一写入口为 **`data/hot/YYYY-MM.json`** 并拆分 **PR-A（自动合并）+ PR-B（人工审合）**，**严禁直推 `main`**；**抛弃旧博客仙侠配图与去水印流程**；遵守 **D9 配额熔断**。

---

## 第零步：确认环境、北京时间日期与当天已发篇数（每次必做）

1. 确认在仓库根目录（如需提 PR，从最新 `origin/main` 切功能分支，绝不直推 `main`）。
2. 执行 `TZ="Asia/Shanghai" date +"%Y-%m-%d %H:%M %A"` 取得真实北京时间，记下 `TODAY`。
3. **开工前先数当天已发篇数**（含 `docs/blog/TODAY-*.md` 与当天开放中的文章 PR），并快速核对标题避免与早报重复：
   - **已有 3 篇** → **不写文章**，仅把新核实事件补进榜单与追踪笔记。
   - **已有 2 篇** → 仅摸到真正够分量的 `TODAY` 新线索才补第 3 篇，否则不写。
   - **早报 0 篇** → 本轮可写 1–2 篇，仍不超过全天合计 3 篇；通常补位最多 1 篇，**补位不补量**。

---

## 选题总原则：先选「事」，再选「技术」（亚欧专属）

判断标准只有一条：**这条新闻能上热搜吗？两个朋友吃饭会聊到吗？** 优先挑有热度、能传播的「人和事」，不要挑纯技术参数发布。

### A0｜四大高传播母题（本轮首选）
1. **钱包与避坑**：免费新功能、订阅降价/砍额度/涨价、AI 灰产骗局、算力账单翻车。
2. **国民品牌与身边场景**：微信/腾讯、字节/豆包、阿里、华为、苹果、特斯拉、OpenAI/谷歌面向普通用户的新动作。
3. **饭碗与工作流**：大厂员工真实工具变化、岗位替代与裁员转岗、省 1 小时手工活的新能力。
4. **隐私与伦理边界**：聊天记录归属、声音/人脸克隆防骗、普通人会踩的合规红线。
- *A0 外延仍可收*：CEO 变动/被调查、股价异动、融资 IPO 并购、监管立案罚款、突然下线/涨价/封号、行业抄袭挖角、大规模裁员。

### 「三不写」硬过滤门（命中任一条直接弃用）
1. **纯海外党争 / 国会听证口水仗**（无实质产品或价格落地）。
2. **纯圈内技术细节**（模型预训练推迟、小幅跑分刷榜、生僻海外初创人事变动）。
3. **标题讲不清关系**（15 字内无法向非技术亲友讲清「这事跟我有什么关系」）。

### 亚欧晚间优先级（从高到低）
- **A1**：对普通用户有直接影响的产品变化（价格、可用性、隐私、订阅规则）
- **A2**：中国监管与政策（网信办、工信部、数据局等公告）
- **A3**：国产大模型（DeepSeek、智谱 GLM、Kimi、通义千问、混元、MiniMax）
- **A4**：欧洲 / 亚洲其他官方发布
- **A5**：模型榜单与发布流水（Artificial Analysis 排名/价格变化、AI Release Tracker 当天登记）
- **A6**：GitHub 开源项目（最后考虑，须 3 天内新起势，核实 star/commit/许可证）
- 聚合站（机器之心、量子位、Hacker News）与财经社会面（财新/界面/晚点/黑猫投诉/微博热搜）只作发现线索，**必须回溯官方一手源核实**。

### 晚间时效硬规则（比早报更严，违反即作废）
1. **只写 `TODAY` 发生的事**（`TODAY 00:00` 至抓取时刻），**相差 `≥1 天` 直接弃用（本轮绝不放宽到昨天）**。
2. 严禁把早 07:40 已发过的选题（或美国昨日新闻）改个标题重写一遍。
3. 今天确实没有值得补的新东西 → **不写文章（0 篇）**，只把核实过的小事收进榜单与追踪笔记，如实汇报「今日无值得补的新动态」。

---

## 第一步：抓亚欧信源与一手核查

扫中国厂商官网/技术博客当天发布、政策类「今天 + 关键词」并核对公告原文日期、欧洲官方 newsroom 当天条目；每轮同样必查两个固定信源：
- `https://aireleasetracker.com/`（只当线索，成稿必须回官方页核实）；
- `https://artificialanalysis.ai/`（注明「第三方评测（Artificial Analysis）」，不写成官方参数或「第一」）。

---

## 第二步：先更新热点榜单（拆分架构 PR-A，必须在写文章之前做）

按 `date` 所属月份写入 **`data/hot/YYYY-MM.json`**（**严禁直接修改 `docs/.vuepress/data/hot-ranking.ts` 或 `hot-ranking.generated.ts`**）：
1. 只收已回溯官方一手信源的 `TODAY` 事件，逐条回访核验 `sourceUrl`；先查重（id 与标题）防重复插入；绝不拿两三天前旧闻充数。
2. 严格遵守 7 门禁：**只增不删不改已有条目**、**新增禁止 `precision: "homepage"`**（仅 `"exact"` 或 `"section"`）、**严格 5 条 `keyPoints`**、单次新增 `≤10` 条、`date` 与文件名月份一致、`authority`（`"official"` / `"verified"`）、`heat`（A0 可 80–100）、`category` 七选一、按 `date` 降序插入。
3. 运行验证：
   ```bash
   python3 scripts/validate-hot.py --check-diff origin/main
   node scripts/prepare-hot.mjs
   ```
4. **独立提交 PR-A（仅改 `data/hot/*.json`）**：标题 `hot: TODAY 晚间补榜`，由 `.github/workflows/hot-ranking-automerge.yml` 自动合并。

---

## 第三步：写文章（本轮最多 1 篇，文风最高优先级，PR-B）

与早报采用完全一致的高标准文风：
- **单点深挖**，12–22 字具体人/数字/冲突标题，通过 **15 字测试**，禁用「发布/上线/重磅/炸裂/颠覆」。
- **前三行钩子**：具体画面/反常句/数字，禁「近日，某公司宣布……」。
- **中国人聊天感**：短句、禁三层「的」定语、主动语态、说人话、阿拉伯数字、禁套话与排比小标题；手机每段 ≤4 行、每 300 字转折、800–1200 字；王小波式克制冷幽默 + 第一人称「我」在场 + 结尾留画面或问题，读出声自检。
- **Frontmatter（严格四项，不可增删字段）**：写入 `docs/blog/YYYY-MM-DD-<英文slug>.md`（slug 不与当天已有文章重复）：
  ```yaml
  ---
  title: <标题>
  date: <TODAY>
  writtenAt: "<HH:MM>"
  category:
    - 人工智能
  ---
  ```
  - `writtenAt` 用 `TZ="Asia/Shanghai" date +%H:%M` 取真实北京时间加双引号（晚间更大，自动排在当天最上面）；**严禁写 `time:` 或 `order:`**。
  - 正文开头 `# <标题>` + `YYYY-MM-DD · 人工智能`，正文写明具体日期；**不再生成或插入旧版 `/covers/*.webp` 仙侠配图**（后续若被次日 08:15 按质择优选中，由各平台管线各自生成写实科技感 `cover-prompts.internal.txt`）。

---

## 第四步：追踪笔记 & 小红书短文案存档

1. **追踪笔记**：今天确有新进展的一手动态追加到 `docs/notes/AI 动态追踪.md` 对应小节「近两周」顶部（无新进展跳过，不动顶部「追踪信源」与 `order: -9`，媒体二次解读/旧稿回流不写入）。
2. **不手工维护 `/blog/` 与 `sidebar.ts`**。
3. **小红书短文案（本轮写了文章则必做）**：写入 `docs/.vuepress/data/social/YYYY-MM-DD-{slug}.md`（`# <≤20字短标题>` + 150–250 字口语短文 + 3–5 话题标签，严禁塞进博客正文，严禁含 AI 声明或技术参数）。

---

## 第五步：构建验证、保护文件核对与提交 PR-B

1. 运行构建验证：
   ```bash
   node scripts/prepare-hot.mjs && node scripts/prepare-reading.mjs && node scripts/prepare-blog.mjs
   pnpm run docs:build  # 无 pnpm 时使用 npx vuepress build docs
   ```
2. **绝对禁止触碰 9 项保护文件**（`README.md`、`docs/.vuepress/client.ts`、`docs/.vuepress/styles/index.scss` 的 `.waline-wrapper`、`docs/.vuepress/theme.ts` 的 comment 块、`WalineCommentService.ts`、`public/vendor/emojis/`、`docs/music/` 与音乐组件、`docs/reading/index.html` 的 Waline 脚本、`scripts/optimize-cover.py`）。
3. **独立提交 PR-B（供人工审核合并，严禁直推 `main`）**：标题 `post: TODAY 晚间补跑 <文章中文标题>`。
4. **中文简洁汇报**：当天累计篇数、本轮补到的事件日期与写了几篇（0 篇写明原因）、所属母题/层级（A0–A6）、是否通过「三不写」过滤门、标题/路径/`writtenAt`、信源评级与 URL、小红书短文案是否生成、PR-A 与 PR-B 链接。无新动态如实说「无」。
