# fengsKB 自媒体运营中台（本地监控）

零外部依赖的本地看板：Python 标准库 + `requests`，数据存 SQLite，SSE 实时推送，前端为纯静态 HTML/CSS/SVG（无 CDN）。

## 启动

```bash
.venv/Scripts/python.exe ops/dashboard/server.py --port 8765
```

浏览器打开 `http://127.0.0.1:8765`。

## 数据来源与模式

- **演示模式**：首次启动默认展示明确标注的合成数据，便于预览界面；不写入真实数据库。
- **实时模式**：添加任意 B站 BV 号或 UID 后自动切换。采集器通过 `x/web-interface/view` 与 `x/relation/stat` 公开接口定时拉取播放、点赞、投币、收藏、分享、评论、弹幕与粉丝数，写入 `data/metrics.db`，并通过 SSE 推送到页面。
- **批量导入**：「追踪视频」支持一次粘贴多条 BV 号 / 视频链接（换行分隔）；「追踪账号」可同时填 UID 与 BV 列表，并展示头像、昵称、签名、等级、粉丝与关注数。
- **自动导入投稿**：「数据源 → 导入投稿」按 WBI 签名拉取账号下全部 BV 号。无登录态时 B站接口返回风控 `-352`，可在「登录 Cookie」弹窗粘贴 B站 Cookie（仅存本机服务内存，不入库、不回传页面）后重试，或用 `BILI_COOKIE` 环境变量启动。
- **抖音 / 小红书 / 公众号**：公开接口均被签名或风控拦截，无法直接轮询。支持在「数据源 → 导入抖音 / 其他平台数据」粘贴创作者中心导出的 CSV（标题、播放量、点赞、收藏、分享、评论等列），导入后与 B站数据统一进入总览、视频分析、题材归因与实时事件流。
- **账号视角总览**：只有账号、尚无视频指标时，总览展示真实账号卡片、粉丝数/关注数与粉丝趋势曲线，不会显示空白零值图。
- **抖音 / 小红书 / 公众号**：无开放读取接口，看板中标注为「待接入」，不伪造数据。后续接入第三方数据服务或创作者后台导出后，按 `PLATFORM_META` 与 `collector_loop()` 扩展即可。

## 功能

- 总览：累计播放、综合互动率、播放增速、追踪规模、趋势面积图、平台分布、内容表现榜、题材归因
- 视频分析：按平台/关键词筛选，按热度分/播放/互动率/增速/收藏率排序，点击行展开指标明细与历史趋势
- 实时追踪：采集器状态、轮询间隔设置、突发流量/里程碑/粉丝变动事件流
- 数据源：平台连通状态、增删追踪视频与账号

## 接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/state` | 当前完整状态快照 |
| GET | `/api/stream` | SSE 实时事件流 |
| POST | `/api/videos` | `{ "ref": "BV号或URL" }` 添加并首次采集 |
| DELETE | `/api/videos?id=` | 移除追踪视频 |
| POST | `/api/accounts` | `{ "uid": "纯数字", "platform": "bilibili" }` |
| DELETE | `/api/accounts?id=` | 移除追踪账号 |
| POST | `/api/collect` | 立即触发一次采集 |
| POST | `/api/import-space` | 按 WBI 签名自动导入已追踪 UID 的全部投稿（需 Cookie） |
| POST | `/api/import` | `{ "platform": "douyin", "csv": "..." }` 导入 CSV 视频指标 |
| POST | `/api/settings` | `{ "interval_sec": 60, "demo": false, "bili_cookie": "..." }` |

运行数据位于 `ops/dashboard/data/`，已加入 `.gitignore`。
