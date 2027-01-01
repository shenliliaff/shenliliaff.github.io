# fengsKB 三平台视频生产、7 源素材与 Drive 交付规范

---

## 1. 四轨按质择优与独立生产铁律

- **值得出再出（0–4 轨均可，宁缺毋滥）**：不必确保每日四轨全出！仅当 24 小时选题窗内的文章达到对应平台质量门槛（由 `scripts/select-daily-candidates.py` 校验）时才生产该轨，不达标即直接跳过，绝不强凑旧稿或低质稿。
- **小红书（`xhs`）/ 抖音（`dy`）/ B站（`bili`）三条视频线必须完全独立**：独立选稿（或独立视角）、独立口播脚本、独立配音、独立 BGM、独立成片与独立 `cover-prompts.internal.txt`，**严禁同一条 MP4 改名跨平台分发**。
- **时长与排版硬指标**：
  - 小红书：`30–40s`，字幕 `captionAnchor: "bottom"`（默认 `bottom: 305`），首句 2.5 秒内落地，结尾引导「报数/晒经历」。
  - 抖音：`35–42s`，字幕**强制 `captionAnchor: "middle"`**（`top: 880`，避开底部文案区），前 10 秒至少 2 次切镜、停顿 ≤200ms，结尾引导「打 1 或 2」。
  - B站：`42–50s`，字幕默认底部，数字卡上限 2 张，结尾引导「投币/收藏/追问」。
- **零杂质画面与零冗余文案红线**：
  - 画面只保留：主标题、口播字幕、基于原文事实的数字卡。
  - **严禁**栏目角标/编号（如「AI夜读 01」）、标语口号、水印、分辨率/帧率/编码信息；**画面、公众号封面、`article.md`、`editor-notes.md` 与所有发布配套文案（`*-交付配套.md` / `*-发布配套.md` / `README-copy.txt`）中，一律不写「AI 生成」「AI 合成」「画面示意」「Nano Banana」「Prompt 1/2」「rclone」或合规声明**（AI 标注由作者手动发布时在平台投稿页勾选）。
  - `XhsVideo` 不传 `seriesLabel` / `notice`；`playbackRate` 锁定 `0.90–1.0` 且切点对齐字幕句子边界。
- **敏感词与限流前置扫描**：制作前检查涉政机构、医疗/药品背书、刑事犯罪或擦边词，命中即先预警脱敏后再渲染。

---

## 2. 统一 `pipeline/` 与 `jobs/*.json` 工作流

- **禁止再按 slug 复制粘贴 `fetch-clips-*.py` 或 `generate-bgm-*.py`**（历史 109 个脚本已归档至 `video/scripts/_archive/`）。
- 新视频任务一律声明为 `jobs/<YYYY-MM-DD>-<slug>-<platform>.json`（符合 `data/schema/video-job.schema.json`），通过统一 CLI 驱动：
  - 按质择优选稿：`python3 scripts/select-daily-candidates.py`
  - 公众号打包校验：`python3 scripts/build-wechat-from-blog.py --blog <md> --upload`
  - 任务校验：`python3 -m pipeline job validate jobs/<file>.json`
  - 7 源素材检索与抓取：`python3 -m pipeline media search|fetch ...`
  - 视频画质与去重质检：`python3 -m pipeline qc ...`
  - BGM 拉取/合成：`python3 -m pipeline bgm generate --out <path> --mood <alert|tech|daily|deep>`

---

## 3. 7 源免费无水印素材与质量门禁

### 素材源优先级（零水印、仅 Pixabay 需 1 个免费 Key）
1. `flow-clips`：Google Drive `fengsKB-assets/flow-clips/<topic>/`（作者用 Pro 1,000 Flow 积分异步蓄水池预制的 9:16 专属高质感镜头，每条视频推荐混剪 1–2 段 + 2 段真实实拍，避免纯 AI 塑料味）
2. `self-shot`：Google Drive `fengsKB-assets/self-shot/`（作者自拍实景库）
3. `pixabay`：Pixabay Videos API（`PIXABAY_API_KEY`）
4. `mixkit`：Mixkit 无水印实拍（内置已验证类目回退）
5. `wikimedia`：Wikimedia Commons（**默认仅限 CC0 / Public Domain**，避免 CC-BY 署名冲突）
6. `nasa`：NASA Images & Video Library（公有领域）
7. `internet-archive`：Internet Archive（**默认仅限 Public Domain / CC0**）

### 质量与 7 天去同质化门禁
- 1080p 优先、灰度均值 **≥ 95/255**、暗像素比例 **< 35%**，拒绝绿幕、暗调夜景与水印。
- 所有采用的镜头（含 Flow 专属镜头）统一登记到 `data/media-history.json`：
  - **7 天内**禁止复用同一 `asset_id` 或视觉 dHash 汉明距离过近的相似镜头；
  - **连续 2 天**禁止复用同一 `sceneType`；
  - 同条视频内 3–4 段镜头景别与动作须错开。
- 质量优先于数量：素材不达标时如实报告缺口，绝不硬凑或复用历史片段。

---

## 4. Linux 渲染与 Google Drive 标准化交付包

- 云端 Linux Runner 渲染必须确保已安装 **`fonts-noto-cjk`** 且中文字体回退栈包含 `"Noto Sans CJK SC"`，杜绝中文字幕方块乱码。
- 成片与发布配套按轨道上传至 `gdrive:fengsKB-publish/<YYYY-MM-DD>/<track>-<slug>/`：
  - 公众号（`wechat-<slug>/`）：`article.md`、`editor-notes.md`、`cover.png`（1800×766 洁净占位）与**微信专属 `cover-prompts.internal.txt`**（1800×766 / 2.35:1 写实科技头图）；
  - 小红书（`xhs-<slug>/`）：`<date>-xhs-<slug>.mp4`、纯净 `*-交付配套.md` / `README-copy.txt` 与**小红书专属 `cover-prompts.internal.txt`**（1200×1600 / 3:4 生活写实杂志风）；
  - 抖音（`dy-<slug>/`）：`<date>-dy-<slug>.mp4`、纯净 `*-发布配套.md` / `README-copy.txt` 与**抖音专属 `cover-prompts.internal.txt`**（1080×1920 / 9:16 强焦点特写纪实风）；
  - B站（`B-<slug>/`）：`<date>-B-<slug>.mp4`（大写 `B`）、纯净 `*-发布配套.md` / `README-copy.txt` 与**B站专属 `cover-prompts.internal.txt`**（1920×1080 / 16:9 科技纪录片横屏风）。
- 每条管线的 `cover-prompts.internal.txt` 严格根据本管线文章/视频内容生成且互不重复，供作者看额度手动生图，严禁混入发布正文；不再使用封面收件箱热替换流程。
- 仓库 `video/out/` 等大体积音视频由 `.gitignore` 排除，**绝不提交进 Git 仓库**。
