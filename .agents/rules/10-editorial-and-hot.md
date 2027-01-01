# fengsKB 选题、核查、写稿、热点榜单与封面规范

---

## 1. 选题破圈与商业价值过滤

### 四大高传播母题（按优先级）
1. **钱包与避坑**：免费新功能、订阅涨跌/砍额度、AI 灰产骗局、算力账单翻车。
2. **国民品牌与身边场景**：微信/腾讯、字节/豆包、阿里、华为、苹果、特斯拉、OpenAI/谷歌面向普通用户的新动作。
3. **饭碗与工作流**：大厂员工工具切换、岗位影响、能省手工活的新能力。
4. **隐私与伦理边界**：聊天记录归属、声音/人脸克隆防骗、普通人会踩的合规红线。

### 三不写过滤门
1. 纯海外党争或国会听证口水仗（无实质产品、价格或禁令落地）不写。
2. 纯圈内模型预训练推迟、小幅跑分刷榜、生僻海外初创人事变动不写。
3. **无法在 15 字内向非技术亲友讲清「这事跟我有什么关系」的选题弃用**。
- 独立站 `docs/music/` 仅作个人角落保留，不向公众号与主号混推纯歌单。

---

## 2. 发现入口与一手事实核查

- 两个主要线索入口：`https://aireleasetracker.com` 与 `https://artificialanalysis.ai`（仅作发现与第三方评测线索，不可访问时如实报告，绝不假装已访问）。
- **必须回溯一手源**：官方公告、财报、论文、GitHub 仓库/Commit；核对页面存在、标题、日期、型号、价格与统计口径（区分意向与承诺、会计损失与现金流、时长与工作量）。
- **四级信源评级**：`官方一手` / `官方栏目页（间接）` / `单一权威媒体` / `无法核实或有误`。无证据不得武断改写，缺证据写「无法核实」。

---

## 3. 写作风格与文章格式

- **文风**：中文短句、第一人称在场、口语自然、把抽象概念落到普通人的钱/时间/岗位/技能；克制冷幽默，单点深挖，结尾留具体画面；拒绝报告腔与虚构经历。
- **Frontmatter（严格四项，不可增删字段）**：
  ```yaml
  ---
  title: 清晰直白的中文标题
  date: YYYY-MM-DD
  writtenAt: "HH:MM"
  category:
    - 人工智能
  ---
  ```
  - `writtenAt` 必须带双引号，使用实际撰写时的北京时间（Asia/Shanghai）；禁止使用 `time` 或 `order`。
- **每日产出额度**：
  - 早报（北京时间 07:00）：优先 1 篇、最多 2 篇；仅写今天事件，今天无事才看昨天并注明日期，无过关选题可零产出。
  - 晚报（北京时间 21:00）：聚焦当天亚洲与欧洲动态，仅当天选题，最多补 1 篇，早晚合计不超过 3 篇。
  - 月度总结（每月真正最后一天 23:00）：独立于日常额度，**不更新热点榜单**。

---

## 4. 热点榜单数据规范（Phase 1 新架构）

- **唯一写入口**：`data/hot/YYYY-MM.json`（按事件 `date` 所属月份写入对应文件，降序排列）。**严禁直接手改 `docs/.vuepress/data/hot-ranking.ts` 或 `hot-ranking.generated.ts`**。
- **7 条自动合并门禁约束**（由 `scripts/validate-hot.py` 校验）：
  1. **只增不删不改**：严禁删除或修改任何已有历史条目。
  2. 每条新增事件必须通过一手回溯核查，且**严格包含 5 条 `keyPoints`**。
  3. 新增条目禁止 `precision: "homepage"`（必须为 `exact` 或 `section`）。
  4. `date` 必须与所在文件名 `YYYY-MM.json` 一致，单次 PR 新增不超过 10 条。
  5. `sourceUrl` 必须是真实可访问的 HTTPS 一手链接。
  6. 写入后必须运行 `python3 scripts/validate-hot.py` 通过。
  7. 仅含 `data/hot/*.json` 变更的 PR 将走 `.github/workflows/hot-ranking-automerge.yml` 自动合并部署。

---

## 5. Nano Banana 零 API 费三级封面规范

- **视觉规范**：
  - 博客封面：`docs/.vuepress/public/covers/<slug>.webp`（`1536×1024 WebP`，月度总结固定 `YYYY-MM-cover-monthly.webp`），通过受保护脚本 `scripts/optimize-cover.py` 压制。
  - 公众号封面：`1800×766 PNG`，通过 `.github/skills/wechat-editor/scripts/make_cover.py` 居中裁切。
  - 风格优先「东方仙侠 3D 动画」（成年人体型、动画化五官、SSS、电影级光照，`#00893D` 仅作点缀），备选「2D 剧场动画」或「水墨赛璐璐」；**同日两张封面与连续两天色调/构图不撞车**；严禁真人、Q 版、塑料感、通用科技图、文字与水印。
- **三级零费出图路径（D6）**：
  1. **L1（自动）**：若云端沙箱具备内置 Nano Banana 生图工具，串行生成并调用 `scripts/optimize-cover.py` 压入 PR。
  2. **L2（半自动，始终输出 Prompt）**：无论 L1 是否可用，每次提文章 PR 与生成交付包时，**必须在 PR 说明与 `README-copy.txt` 中附带 2 条即拷即用的 Nano Banana Prompt**（已避开前两天风格/色调，含 `3:2` 与无文字约束）。用户可在 Google Flow / Gemini 网页（Pro 不扣积分）30 秒出图后，运行 `rclone copy <原图> gdrive:fengsKB-inbox/covers/<slug>.png`，由 `python3 -m pipeline cover process-inbox` 自动裁压并归档至 `_processed/`。
  3. **L3（批量补历史旧文）**：使用 Phase 4 的 Colab 200 CCU FLUX Notebook 批处理。
- 工具缺失时如实报告阻塞，严禁拿占位图冒充完成。
