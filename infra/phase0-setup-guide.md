# Phase 0 本机工具、外部凭据与 Google Drive 详细配置手册

> 本清单全部 **\$0 额外费用**（不绑信用卡、不消费付费 API）。
> 切勿把任何真实密钥提交到本仓库；全部写入 GitHub Repository Secrets。

---

## 0. 配额熔断红线（务必最先确认）

1. 登录 [antigravity.google](https://antigravity.google) → **Settings / Billing**，确认 **AI Credit Overages 为关闭状态**（额度用完直接停，绝不自动扣超额费）。
2. 所有云端与本地自动化严格遵守：**任一 Google Plan 额度（Antigravity Pro 5 小时/周配额、Colab 200 CCU、Google Flow 1,000 积分、Google Drive 空间）或外部免费源限额触顶时，立即停止任务并通知用户。**

---

## 1. Intel Mac 安装 `rclone`（无需 Homebrew）

> 注：新版 Homebrew 已不再支持 Intel macOS（仅支持 Apple Silicon）。你现在走全云端方案，**本机只需要装一个单文件二进制 `rclone` 即可**，直接用官方预编译 Intel 版（`osx-amd64`），5 秒装完：

```bash
# 挂上你的本地代理（把 7890 换成你的实际端口；已配置可跳过）
export https_proxy=http://127.0.0.1:7890 http_proxy=http://127.0.0.1:7890

# 下载并安装官方 Intel macOS 版 rclone
cd /tmp
curl -fLO https://downloads.rclone.org/rclone-current-osx-amd64.zip
unzip -o rclone-current-osx-amd64.zip
sudo mkdir -p /usr/local/bin
sudo install -m 755 rclone-*-osx-amd64/rclone /usr/local/bin/rclone
rm -rf rclone-current-osx-amd64.zip rclone-*-osx-amd64

# 验证
rclone version
```

> 可选：如果以后偶尔想在 Intel Mac 本地建站，直接去 [nodejs.org](https://nodejs.org/) 下载 Node 20 LTS macOS `.pkg` 安装包即可，无需 Homebrew。

---

## 2. 创建 GitHub App（用于热点榜单自动合并并触发部署）

> 默认 `GITHUB_TOKEN` 合并 PR 不会触发 `main.yml` 自动部署，因此用最小权限 GitHub App。

1. 打开 GitHub → **Settings → Developer settings → GitHub Apps → New GitHub App**。
2. 填写：
   - **GitHub App name**：例如 `fengskb-hot-automerge`
   - **Homepage URL**：`https://ai.upcloudtech.cn`
   - **Webhook**：取消勾选 *Active*
3. **Repository permissions**（最小权限）：
   - `Contents`：**Read and write**
   - `Pull requests`：**Read and write**
   - 其余全部保持 `No access`
4. **Where can this GitHub App be installed?**：选 **Only on this account** → **Create GitHub App**。
5. 记下 **App ID**；下拉到 **Private keys** 点 **Generate a private key** 下载 `.pem` 文件。
6. 左侧点 **Install App** → 仅安装到 **`shenliliaff/shenliliaff.github.io`**。
7. 到仓库 **Settings → Secrets and variables → Actions** 新增：
   - `BOT_APP_ID`：App ID
   - `BOT_APP_PRIVATE_KEY`：`.pem` 文件完整内容

---

## 3. 申请免费无水印素材源 API Key（仅需 1 个 Key）

> 注：Pexels 已暂停新 Key 发放，Coverr 免费 API 入口不再采用。现定为 **7 源组合**——其中 **6 个源完全免 API Key**（Mixkit、Wikimedia Commons、NASA、Internet Archive、自有实拍库、Google Flow 专属池），只需申请 **Pixabay 1 个免费 Key**：

1. **Pixabay Videos API**（免费，100 req/min，直出 1080p MP4 零水印）：
   - 打开 [pixabay.com/api/docs](https://pixabay.com/api/docs/) 注册并登录账号
   - 登录后在文档页的 **Parameters → `key`** 一栏会直接显示你的个人 API Key
   - 存入仓库 Secret：**`PIXABAY_API_KEY`**

---

## 4. Google Drive 配置保姆级步骤（`rclone` + 最小权限 `drive.file`）

> 为什么必须选 `scope = drive.file`（选项 `3`）：你的仓库是公开仓库，选 `drive.file` 后，即使极端情况 Token 泄露，也**只能看到 `rclone` 自己创建的文件夹**，绝对碰不到你 Google Drive 里的任何私人照片和文档。

### 第 1 步：启动交互配置（先保证终端有代理能连 Google）

```bash
rclone config
```

### 第 2 步：逐行照下面敲（共 13 步）

| 步骤 | 终端提示内容 | 你要输入什么 | 说明 |
|---|---|---|---|
| 1 | `n) New remote ... n/s/q>` | 输入 **`n`** 回车 | 新建远端配置 |
| 2 | `name>` | 输入 **`gdrive`** 回车 | 远端名字固定叫 `gdrive`，后续脚本按此名调用 |
| 3 | `Storage>` | 输入 **`drive`** 回车 | 直接打单词 `drive`（不用数编号） |
| 4 | `client_id>` | **直接回车留空** | 先用 rclone 内置 OAuth，无需 GCP（注：2027-04-01 起公共 ID 将限速，届时免费补个人 OAuth `client_id` 即可，不绑信用卡） |
| 5 | `client_secret>` | **直接回车留空** | 同上 |
| 6 | `scope>` | 输入 **`3`** 回车 | **最关键！** 选 `drive.file`（仅访问 rclone 自建文件） |
| 7 | `root_folder_id>` | **直接回车留空** | 默认根目录 |
| 8 | `service_account_file>` | **直接回车留空** | 个人账号不用 Service Account |
| 9 | `Edit advanced config? y/n>` | 输入 **`n`** 回车 | 不改高级配置 |
| 10 | `Use auto config? y/n>` | 输入 **`y`** 回车 | 自动弹浏览器！登录你的 Google AI Pro 账号并点「允许」 |
| 11 | `Configure this as a Shared Drive? y/n>` | **务必输入 `n`** 回车 | 选 `y` 会因 `drive.file` 权限不足直接报 `403 listing Team Drives failed` |
| 12 | 显示配置预览 `y/e/d>` | 确认含 `scope = drive.file`，输入 **`y`** 回车 | 保存配置 |
| 13 | `e/n/d/r/c/s/q>` | 输入 **`q`** 回车 | 退出配置 |

> 常见排查：
> - 第 10 步浏览器转圈连不上：检查代理是否放行 `127.0.0.1`（回调地址 `http://127.0.0.1:53682/auth`）。
> - 报 `403 listing Team Drives failed`：说明第 11 步误选了 `y`，删掉重配并选 `n` 即可。
> - 出现 `shared Google Drive client_id ... 1st April 2027` 的 NOTICE 提示：当前可忽略，2027 年 4 月前免费自建个人 OAuth `client_id` 替换即可。

### 第 3 步：创建标准目录并验证权限隔离

在终端依次执行：

```bash
# 创建交付包、手动封面收件箱、以及素材/BGM 蓄水池
rclone mkdir gdrive:fengsKB-publish
rclone mkdir gdrive:fengsKB-inbox/covers
rclone mkdir gdrive:fengsKB-assets/flow-clips/wallet
rclone mkdir gdrive:fengsKB-assets/flow-clips/ai-tech
rclone mkdir gdrive:fengsKB-assets/flow-clips/workplace
rclone mkdir gdrive:fengsKB-assets/flow-clips/privacy
rclone mkdir gdrive:fengsKB-assets/bgm-pool
rclone mkdir gdrive:fengsKB-assets/self-shot

# 验收：应当只看到刚建的 3 个顶层目录，看不到你 Drive 里的任何其他私人文件夹！
rclone lsd gdrive:
```

同时你现在打开网页版 [drive.google.com](https://drive.google.com) 或手机 Google Drive App，就能直接看到这三个目录。

### 第 4 步：把配置导入 GitHub Secret

```bash
rclone config show gdrive
```

终端会打印出类似下面这样的一整段（包含 `[gdrive]`、`type = drive`、`scope = drive.file`、`token = {...}`）：

```ini
[gdrive]
type = drive
scope = drive.file
token = {"access_token":"...","token_type":"Bearer","refresh_token":"...","expiry":"..."}
```

1. 复制上面**整段文本**（从 `[gdrive]` 到最后一行，不要漏括号）。
2. 打开 GitHub 仓库 → **Settings → Secrets and variables → Actions → New repository secret**：
   - Name：**`RCLONE_CONFIG_GDRIVE`**
   - Secret：粘贴整段文本 → **Add secret**。

### ⚠️ 必看避坑：`drive.file` 权限的双向读写规则

- **云端 → 你（单向下载，直接用手机/网页）**：云端 GitHub Actions 用 `rclone` 上传成片到 `fengsKB-publish/`，你直接在手机/网页 Google Drive 看和下载，**100% 正常**。
- **你 → 云端（反向喂素材给云端读）**：因为 `drive.file` 只让 `rclone` 看到“由 `rclone` 上传的文件”，**如果你用网页浏览器把 Google Flow 视频或 Nano Banana 封面直接拖进 Drive，云端 Actions 里的 `rclone` 会看不见它**！
- **极简正确上传法（1 行命令，零麻烦）**：把浏览器下载好的 Flow 空镜或封面，在本机终端用 `rclone copy` 传上去即可：
  ```bash
  # 上传手动精修封面到收件箱
  rclone copy ~/Downloads/2027-01-01-cover.png gdrive:fengsKB-inbox/covers/

  # 上传 Google Flow 生成的 9:16 专属空镜（按母题放）
  rclone copy ~/Downloads/flow-wallet-01.mp4 gdrive:fengsKB-assets/flow-clips/wallet/

  # 上传 Google Flow Music 生成的无版权 BGM
  rclone copy ~/Downloads/bgm-tech-01.mp3 gdrive:fengsKB-assets/bgm-pool/
  ```
  只要是用 `rclone` 传上去的，云端 Actions 就能立刻读到并自动处理！

---

## 5. 在 Antigravity Web 绑定仓库并做只读冒烟测试

1. 打开 [antigravity.google](https://antigravity.google)，用个人 **Google AI Pro** 登录。
2. 新建项目 → **Attach GitHub repositories** → 选 `shenliliaff/shenliliaff.github.io`、分支选 `GeminiNeonV2`。
3. 确认已关闭 **AI Credit Overages**。
4. 发一条只读指令做冒烟测试（不改代码）：
   > `读取 scripts/phase0-check.py 并运行 python3 scripts/phase0-check.py，同时告诉我当前云端沙箱是否具备内置生图工具。若任何配额不足请立即停止并告诉我。`
