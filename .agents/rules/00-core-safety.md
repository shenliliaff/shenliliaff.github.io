# fengsKB 核心安全与架构红线（单一真相源）

> 本目录 `.agents/rules/` 为 **fengsKB** 全项目统一规则真相源，取代分散维护的旧文档。
> 适用于 Antigravity（Web Cloud Automations / IDE / CLI）、Copilot Jarvis 与所有自动化脚本。

---

## 1. 不可触碰的 5 条硬红线

1. **绝不碰任何内容平台登录态（D8）**：
   - 小红书、抖音、B站、微信公众号全部由作者**纯人工发布**。
   - 严禁读取浏览器 Cookie、登录态、自动化操作发布后台或绕过终端安全策略。
2. **零额外 API 费用 & 配额熔断（D2 / D9）**：
   - 仅使用已购 **Google AI Pro** 权益与 **GitHub 公开仓库免费额度**，不绑定付费 API Key（刻意不启用 \$10/月 API 额度）。
   - Antigravity **AI Credit Overages 必须保持关闭**。
   - 任一额度（Antigravity Pro 5 小时/周配额、Colab 200 CCU、Google Flow 1,000 积分、Drive 空间、Pixabay 等外部免费源限额）一旦触顶或遇到 `429 / 402 / quota exceeded`，**立即停止当前任务并通知用户**（`pipeline` CLI 固定以退出码 `42` 停机并打印 `[QUOTA-STOP]`）。
3. **Google Drive 最小权限（D7）**：
   - `rclone` 远端 `gdrive` 严限 `scope = drive.file`（仅访问工具自建的 `fengsKB-publish/`、`fengsKB-inbox/`、`fengsKB-assets/`）。
   - **反向喂图/空镜规则**：`drive.file` 权限下浏览器网页拖入 Drive 的文件对云端不可见，用户侧统一用 `rclone copy <文件> gdrive:<目标目录>/` 上传。
4. **严格保护文件清单（未经明确维护授权禁止修改）**：
   - `README.md`
   - `docs/.vuepress/client.ts`、`docs/.vuepress/sidebar.ts`
   - `docs/.vuepress/components/BlogPostList.vue`、`WalineCommentService.ts`
   - `docs/.vuepress/theme.ts` 的评论配置、`docs/.vuepress/styles/index.scss` 的 `.waline-wrapper`
   - `docs/.vuepress/public/vendor/emojis`、音乐相关文件（`docs/music/`）
   - `docs/reading/index.html`、`docs/comment-deploy.md`
   - `scripts/optimize-cover.py`（只读调用，严禁修改）
   - 严禁删除历史文章、严禁修改历史文章 frontmatter、严禁顺手重构评论/导航/部署配置。
5. **Git 纪律与发布边界**：
   - **严禁配置全局 Git 身份**、严禁强推（`--force`）、严禁重写历史、严禁关闭 SSH/TLS 校验。
   - 不使用无差别 `git add -A` 夹带无关文件（如 `.DS_Store` 或用户未提交的读书笔记草稿）。
   - 推送 `main` 会触发 `.github/workflows/main.yml` 自动部署 **GitHub Pages + 国内 FTP**，任何推向 `main` 的操作均视作线上发布：
     - 热点榜单 PR（仅修改 `data/hot/YYYY-MM.json`）通过 **7 条门禁** 后由 GitHub App 自动合并；
     - 文章/代码/规则改动一律提 PR，由用户审核后合并。

---

## 2. 跨平台与仓库环境原则

- 禁止在任何脚本中硬编码 `C:/...`、`/Users/...` 或 Windows `.exe` 路径；所有 `ffmpeg` / `ffprobe` / `Chrome` 探测统一调用 `video/scripts/platform_utils.py`。
- **完整构建命令**（严禁使用 `docs:clean-dev`，避免跳过 `prepare-reading` 破坏 `/reading/` 与搜索）：
  ```bash
  pnpm run docs:build
  ```
  或分步执行（任一步失败立即停止）：
  ```bash
  node scripts/prepare-reading.mjs
  node scripts/prepare-blog.mjs
  node scripts/prepare-hot.mjs
  node node_modules/vuepress/bin/vuepress.js build docs
  ```
- `docs/.vuepress/data/hot-ranking.generated.ts`、`docs/.vuepress/data/blog-posts.ts`、`docs/.vuepress/public/reading/` 为构建期自动生成物，**严禁手工修改**。
- 课程内容 `docs/course` 已迁出公开站点并由 `.gitignore` 忽略，不得引入公开仓库。
