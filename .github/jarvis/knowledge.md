# Jarvis 项目知识与使用说明

## 范围与状态

2026-11-25 第一版：只增加 Copilot 项目配置，不安装服务、不修改全局设置、不启用调度、不构建、不提交、不推送。原始 WorkBuddy 交接材料不复制到站点内容目录，也不整包变成指令。

在 VS Code 中打开本博客仓库，选择 Jarvis Agent。可以先说：“检查博客当前状态，列出今天可做的任务，不修改文件。”三个手动任务入口为 `/jarvis-morning`、`/jarvis-evening`、`/jarvis-monthly`。若没有显示，检查 Chat 的 Agent/Prompt 配置发现与组织策略，不擅自修改受管设置。

这几个提示词默认只读核查；需要落盘时明确说“允许撰稿”，需要构建时明确说“允许构建”。提交与推送另行授权。工具列表允许调用不等于文件隔离或操作授权，正常审批继续生效。尚未验证当前安装的 Agent 发现、联网与图片工具，也没有测试实际任务运行。

## 知识来源与可信度

- 用户交接材料：fengsKB 项目总结，2026-11-25。业务规则可作为迁移依据；新闻事实、技术结论、成本、体积和线上服务状态均需重新核实。
- 本机只读核对：项目清单、两个准备脚本、忽略规则和现有部署工作流。以执行时实际文件为准。
- 首次观察：main 按本地远程跟踪记录落后 4 个提交；文章索引和读书笔记有未提交修改。这不是实时状态，执行前重新检查，不自动处理。
- 旧任务 ID 和 ACTIVE 标记不代表 Copilot 已注册任务。当前没有创建任何定时任务。

## 项目与环境

- 站点：https://ai.upcloudtech.cn 。仓库：https://github.com/shenliliaff/shenliliaff.github.io 。线上内容未在此次迁移中验证。
- 技术栈：VuePress 2、vuepress-theme-hope、Vue 3；包名 fengskb。实际版本读取 package.json 和锁文件。
- 本机工作目录 C:/Code/shenliliaff.github.io；执行前确认目录和仓库身份。不使用旧用户 anfeng 下的路径或临时克隆。
- 博客位于 docs/blog，热点数据统一写入 `data/hot/YYYY-MM.json`（构建期由 `scripts/prepare-hot.mjs` 自动编译为 `docs/.vuepress/data/hot-ranking.generated.ts`，禁止手改生成物；统一规则见 `.agents/rules/`），读书原稿位于 docs/reading；课程已整体迁出公开站点，docs/course 由 `.gitignore` 忽略并独立推送到私有仓库 AICourse，不再公开展示。
- 历史架构：页面 GitHub Pages；评论 Vercel + Supabase；音乐外链展示。关于头像、登录和音乐播放的历史结论须结合代码或实际行为复核，不擅自修复。
- 公众号仍由用户通过已有同步方式半自动处理；不读取浏览器 cookie、操作登录账户或自动发布公众号。

## 写作与选题

- 中文短句、第一人称在场、口语自然、把抽象概念落到具体生活；适度反讽和克制的冷幽默，不油腻，不机械模仿特定作者措辞。
- 单点深挖，结尾留下具体画面，避免报告腔和空泛总结。涉及收益、投入、职业方向时落到钱、时间、岗位和技能；不要虚构用户的收入或经历。
- 早报：北京时间 07:00 的目标任务，每次优先 1 篇、最多 2 篇。今天无事才考虑昨天，并明确日期；更旧内容弃用，可以零产出。
- 选题优先考虑普通人的价格、额度、隐私和监管影响，再看官方发布、国产模型、研究动态、开源与模型榜单。聚合站只提供线索。
- **选题破圈与商业价值过滤**（先过漏斗再写稿）：
  - **四大高传播母题（按优先级）**：① **钱包与避坑**（免费新功能、订阅涨跌/砍额度、AI 灰产骗局、算力账单翻车）；② **国民品牌与身边场景**（微信/腾讯、字节/豆包、阿里、华为、苹果、特斯拉、OpenAI/谷歌面向普通用户的新动作）；③ **饭碗与工作流**（大厂员工工具切换、岗位影响、能省手工活的新能力）；④ **隐私与伦理边界**（聊天记录归属、声音/人脸克隆防骗、普通人会踩的合规红线）。
  - **三不写过滤门**：① 纯海外党争或国会听证口水仗（无实质产品、价格或禁令落地）不写；② 纯圈内模型预训练推迟、小幅跑分刷榜、生僻海外初创人事变动不写；③ 无法在 15 字内向非技术亲友讲清“这事跟我有什么关系”的选题弃用。
  - **纯音乐推荐不入科技主号**：独立站 `docs/music/` 仅作个人角落保留；不向公众号与小红书主号混推纯歌单，仅可将其转化成工作流场景或音画风格。
- 两个发现入口：https://aireleasetracker.com 和 https://artificialanalysis.ai 。工具或站点不可用时如实报告，不能声称已查看。
- 晚间：北京时间 21:00，聚焦当天亚洲和欧洲事件，不把美国尚未发布视为全天无新闻。仅当天选题，最多补 1 篇，全天早晚合计最多 3 篇；已有 2 篇时第 3 篇须明确说明必要性，不重复早报选题。
- 日常产出额度不含独立月度总结。历史文章是否已经发布须结合 Git/部署证据判断；本地文件存在不等于线上已发布。

## 核查

先看官方公告、财报、论文、仓库或 commit，核对页面存在、标题、日期、型号和数字。第三方评测标明评测机构与版本；不可把 Artificial Analysis 结果写成厂商参数或无条件“第一”。

区分意向与承诺、会计损失与现金流、时长与工作量。评级为“官方一手”“官方栏目页（间接）”“单一权威媒体”“无法核实或有误”。栏目页存在本身不证明具体数字。只有有证据证明错误时才写“原文 X，实为 Y”；缺证据则写无法核实。

早晚榜单只收已回溯一手来源的事件，每条 5 项 keyPoints，日期降序，保留历史，写入 `data/hot/YYYY-MM.json` 后运行 `python3 scripts/validate-hot.py` 校验。月度总结不更新热点榜单。

## 格式、图片与生成物

- 新文章 frontmatter 严格为 title、date、writtenAt、category；category 为列表，人工智能栏目使用“人工智能”。writtenAt 带引号，不能使用 time 或 order。
- 实际文章排序由 prepare-blog.mjs 控制：date 降序、writtenAt 降序、url 降序。生成的 docs/.vuepress/data/blog-posts.ts 与 hot-ranking.generated.ts 不手改。
- 图片串行生成、检查、压缩，最终放 docs/.vuepress/public/covers，只新增 .webp，文章使用 /covers/ 下对应地址。使用现有 scripts/optimize-cover.py，参数先读脚本；不得修改它。
- 图片目标为 1536x1024、高质量、无文字或水印。优先东方仙侠 3D 动画：成年人体型、动画化五官、SSS、电影级光照；拒绝真人、Q 版、玩具塑料感及通用科技图。#00893D 仅点缀。
- 其他可选风格为 2D 剧场动画或水墨赛璐璐；选用它们时不叠加三维建模硬要求。同日两张封面避免重复风格。
- 月度封面统一为 YYYY-MM-cover-monthly.webp，覆盖旧任务中的 PNG 约定。生成工具缺失时报告，不能用占位图冒充完成。优先使用获准的无水印输出，不移除来源署名或溯源标记；有强制标记时停下确认。
- 公众号封面是独立 PNG 交付，按 [wechat-editor](../skills/wechat-editor/SKILL.md) 执行。仅在 CodeBuddy / WorkBuddy 当前会话内可调用其已开放且获准的内部生图工具；其他会话、宿主不明或工具不可用时，直接用本地 Pillow 从零绘制，不另行确认。记录实际生成方式，不把 Pillow 绘制称为 AI 生图，不跨会话调用或读取凭据。该规则不改变博客 WebP 封面要求。

## 保护与构建

内容任务不得修改：README.md、docs/.vuepress/client.ts、docs/.vuepress/sidebar.ts、BlogPostList.vue、WalineCommentService.ts、theme.ts 的评论配置、styles/index.scss 的 .waline-wrapper、public/vendor/emojis、音乐相关文件、docs/reading/index.html、docs/comment-deploy.md、scripts/optimize-cover.py。这些名称相对于其现有模块，使用前确认真实路径；不因文件不存在而创建它。

不删旧文章、不改历史 frontmatter、不顺手重构评论、导航、音乐或部署配置。保护文件需要修复时，另开明确授权的维护任务。

获准构建后，推荐直接运行 `pnpm run docs:build`；若分步执行，在仓库根按顺序执行，任一步失败即停止：

```powershell
node scripts/prepare-reading.mjs
node scripts/prepare-blog.mjs
node scripts/prepare-hot.mjs
node node_modules/vuepress/bin/vuepress.js build docs
```

PowerShell 不以分号连接上述命令后无条件继续，逐条检查退出码。不从旧环境复制清空 NODE_OPTIONS 的绕过做法，遇到保护拦截即报告。

prepare-reading 会删除重建 public/reading 和 _reading-search；prepare-blog 会覆盖文章索引。即便这些目录被忽略，也不能在只读模式运行。索引已有用户修改时先确认处理方式，不能覆盖后用恢复操作掩盖。

要求完整命令退出成功，并检查目标 HTML 的实际内容；不能仅凭日志中的成功片段判断。热点 SSR 只展示第一页，不应据后页事件不在 HTML 就认定缺失；不要用 Vue key 作为渲染证据。旧记忆中的 verify_pagination_ui.cjs 当前不存在，不能声称运行过。

## 提交与部署

推送 main 触发 GitHub Actions 构建并部署 gh-pages；配置了 FTP secret 时还可能触发 FTP 同步。任何 push 都按发布操作处理。

早晚任务历史上要求榜单先单独提交；保留为获准发布后的分阶段策略，不在试跑自动提交。只暂存明确产物，保留用户改动；工作区存在无法区分的混合改动时停止确认。不配置全局 Git 身份、不关闭 SSH 校验、不强推、不重写历史。

## 下一阶段

当前阶段只做配置结构、YAML 与链接检查。手动只读验证通过后，单独授权撰稿及构建；最后讨论定时执行和发布权限。目标时区 Asia/Shanghai：早报 07:00、晚间 21:00、月度 28-31 日 23:00 且先判断真正月末。机器休眠或退出宿主可能漏跑；补跑须重新核对目标日期、额度和发布状态，不自动发布过期内容。