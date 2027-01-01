# Phase 2.5 上线切换（Cutover）与 Phase 4 免费运营配套手册

> 本手册涵盖 3 项关键收口操作：① 将 `GeminiNeonV2` 无损切换至 `main` 的标准 Checklist；② Phase 4 Google 免费生态配套（NotebookLM / Search Console / Colab）；③ **2027-04-01 前**免费自建 `rclone` 个人 OAuth `client_id` 的完整步骤。

---

## 1. Phase 2.5 双轨切换（Cutover）标准 Checklist

由于旧本地自动化仍持续往 `main` 写入旧单文件 `docs/.vuepress/data/hot-ranking.ts`，合并 `GeminiNeonV2 → main` 时必须严格按以下 6 步执行，确保**零数据丢失、零双写冲突**：

1. **拉取最新 `main` 并在 `GeminiNeonV2` 上同步**：
   ```bash
   git fetch origin
   ```
2. **用无损拆分脚本同步 `origin/main` 近期新增的热点榜单数据**：
   ```bash
   python3 scripts/split-hot-ranking.py --git-ref origin/main
   python3 scripts/validate-hot.py
   ```
   确认条目总数 ≥ `origin/main` 最新总数且零报错。
3. **合并近期 `origin/main` 的新博客文章与封面**（保留 `GeminiNeonV2` 的 `docs/.vuepress/data/hot-ranking.ts` 门面文件不被旧大文件覆盖）。
4. **发起 `GeminiNeonV2 → main` PR**，确认 `CI Cross-Platform Verify (Linux)` 全绿后合并。
5. **盯一次 `main.yml` 首次线上部署**：确认 GitHub Pages + 国内 FTP 均绿灯完成，访问 `https://ai.upcloudtech.cn` 热点榜单页与文章页正常展示。
6. **停用旧本地定时任务**，并在 Antigravity Web 按 `.agents/automations/SETUP-CLOUD-AUTOMATIONS.md` 启用云端早晚报任务（绑定 `main` 分支）。

---

## 2. Phase 4 Google 免费生态配套

### 2.1 NotebookLM 月度复盘 & 双人中文播客
每月末运行 1 行命令即可把当月全部文章 + 热点打包成单个 Markdown：
```bash
python3 scripts/export-notebooklm-pack.py --month 2027-01
```
将生成的 `output/notebooklm/2027-01-pack.md` 连同关键财报/白皮书 PDF 拖入 **NotebookLM（Pro）**，即可做带原文引用锚点的月度事实梳理，或一键生成中文 **Audio Overview** 播客作为 B站/充电衍生内容。

### 2.2 Google Search Console（纯后台，不影响大陆读者）
1. 登录 [search.google.com/search-console](https://search.google.com/search-console) → 添加资源 `https://ai.upcloudtech.cn`（推荐使用 DNS TXT 记录验证域名，零入侵前端代码）。
2. 在左侧 **Sitemaps** 提交站点地图 `https://ai.upcloudtech.cn/sitemap.xml`（VuePress theme-hope 自动生成）。
3. 后续可免费查看搜索展示词与自然流量来源。

### 2.3 Google Colab 200 CCU 三个按需工作台
已预置在 `colab/` 目录，按需上传到 [colab.research.google.com](https://colab.research.google.com) 运行（遵守 **D9 熔断**：用完立即断开 Runtime，绝不买超额包）：
- `colab/01_flux_backfill_covers.ipynb`：FLUX.1-schnell 批量补历史旧文 `1536×1024 WebP` 封面。
- `colab/02_tts_whisper_alignment.ipynb`：`edge-tts` 备胎 + `faster-whisper` 字级对齐导出 Remotion 帧号。
- `colab/03_clip_visual_dedup.ipynb`：OpenCLIP 语义去重扫描，排查视觉撞车镜头。

---

## 3. 2027-04-01 前必做：免费自建 `rclone` 个人 OAuth `client_id`

> 背景：rclone 官方公共 Google Drive `client_id` 将于 **2027 年 4 月 1 日** 起严格限速。
> 费用：**\$0**，无需绑定信用卡（仅借用 Google Cloud Console 免费建一个空项目启用 Drive API）。

### 关键防坑（必看）
- OAuth 同意屏幕（Consent Screen）**必须点「Publish App（发布应用）」切到 Production 状态**！
- 如果留在默认的 `Testing` 状态，Google 会在 **7 天后自动吊销 Refresh Token**，导致 GitHub Actions 无人值守在第 8 天突然报错！发布后只给自己授权使用（不提交 Google 审核，点击「高级 → 继续前往」完成个人授权即可），Refresh Token 即可长期稳定有效。

### 操作步骤（约 5 分钟）
1. 打开 [console.cloud.google.com](https://console.cloud.google.com)（不绑卡、不开通 Billing），新建项目如 `fengskb-rclone`。
2. 左侧 **APIs & Services → Library** → 搜索 **Google Drive API** → 点 **Enable**。
3. 左侧 **APIs & Services → OAuth consent screen**：
   - User Type 选 **External** → 填写应用名称（如 `fengsKB rclone`）与你的邮箱 → 保存。
   - Scopes 添加 `https://www.googleapis.com/auth/drive.file`。
   - 完成后点 **PUBLISH APP（发布应用）**（切为 Production，彻底规避 7 天过期）。
4. 左侧 **APIs & Services → Credentials → Create Credentials → OAuth client ID**：
   - Application type 选 **Desktop app** → 记下生成的 `Client ID` 和 `Client Secret`。
5. 在本机终端更新 rclone 配置：
   ```bash
   rclone config
   # 选 e (Edit) -> 选 gdrive -> 填入刚才的 client_id 与 client_secret -> 重新走一次浏览器授权（scope 保持 3 = drive.file，Shared Drive 保持 n）
   rclone config show gdrive
   ```
6. 把新输出的整段 `[gdrive]` 配置覆盖更新到 GitHub 仓库 Secret **`RCLONE_CONFIG_GDRIVE`**，手动触发一次 `CI Cross-Platform Verify (Linux)` 绿灯即切换完成。
