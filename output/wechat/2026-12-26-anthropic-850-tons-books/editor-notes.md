# 编校说明

## 标题

- 首选（已用于 article.md）：851吨旧书被切掉书脊，扫完就扔
- 备选① 切身利益/避坑型：你卖掉的旧书，可能被切掉书脊喂了AI
- 备选② 强反差数字对比型：15亿赔款之后，它改用几美元一本扫书
- 备选③ 大厂动作型：做Claude的美国公司，从东亚买走851吨书

首选理由：前置后果与数字，0.5 秒看懂主题，不拿生僻海外公司名作主语，克制不标题党。

## 摘要

一家美国AI公司从东亚成吨买旧书，切掉书脊扫描后销毁原件，用几美元一本的成本替代高价授权；多数卖书人事后才知买家是谁。对作者和出版社来说，按吨卖与按授权卖差着几十倍价钱，出货前得先问清去向。

## 原文位置

`docs/blog/2026-12-26-anthropic-850-tons-books.md`（date 2026-12-26，writtenAt 07:45）

## 核查

- 澎湃新闻《AI巨头全球"扫书"：超850吨纸质书运往美国，扫完即销毁》https://www.thepaper.cn/newsDetail_forward_34785703
- 腾讯新闻/财联社《Anthropic从东亚采购逾850吨图书，扫描后销毁原件》https://news.qq.com/rain/a/20261225A0BYSY00
- 凤凰网科技《AI巨头全球扫书：Anthropic买850吨纸书拆脊扫描后销毁》https://tech.ifeng.com/c/8z7HerLLYwf
- 虎嗅《A厂焚书记》https://www.huxiu.com/article/4917130.html

核对一致：851 吨、31 批、中国台湾地区 563.14 吨 / 韩国 165.69 吨 / 日本 122.16 吨、按 400 克折算逾 212 万册；韩国出版文化协会 121 家中 28 家接单 / 22 家发货 / 8 家猜到 AI 用途、学术专业类 55.6%；2025 年 6 月裁定中「纸质原件被销毁了。一份取代了另一份」；盗版电子书 700 多万份、15 亿美元和解、约 48 万部、平均约 3000 美元；授权平台指导价 30–50 倍、另有合同约 4 倍；12 月 18 日外部预训练限制。

## 删改与合规

- 原文「12 月 25 日冲上微博热搜第一」因各媒体口径为 12 月 24–25 日，改为「这两天……冲上热搜」，避免日期硬伤。
- 略去具体法官姓名与法院全称，保留「美国一家联邦法院」「合理使用」等法律事实，降低公域推荐风险。
- 地域表述统一为「中国台湾地区」，删去「别国」等易生歧义的笼统说法并保留「东亚」。
- 保留原文两处限定：网传销毁大量孤本公开记录无法证实、发言人否认涉及珍稀或古旧书籍；补充「现有航运记录尚无法确认是否全部进入训练流程」。
- 移除 frontmatter、日期分类行、博客配图相对路径；补设 4 个 `##` 二级小标题；正文拆为短段落，保留第一人称与结尾轻提问。

## 封面

- 生成方式：ImageGen AI 文生图（3:2，2496×1664，电影级写实）→ Pillow 缩至 1536×1024 → buddy image-edit `erase` 去水印 → `make_cover.py` 中心裁切重采样至 1800×766 PNG。
- 主体与构图：旧书堆与平板扫描仪近景，暖琥珀侧光、暗背景，与最近几篇（雪夜礼盒、芯片、眼镜、手机）主体与色调明显错开。
- 提示词：Cinematic photorealistic editorial photograph, close-up of a pile of worn secondhand hardcover books with a few spines cleanly sliced off and loose paper pages feeding into an industrial flatbed document scanner in a dim warehouse, warm amber directional side light, visible paper fiber and dust motes, deep charcoal background, shallow depth of field, 35mm lens, high contrast, serious documentary mood, no people, no text, no letters, no logos, no watermark, no UI.
- 去水印处理：erase 任务 `1439661065-ProcessImageAsync-3a36527c88d33c539c618674a0a0a250t` 完成，目视核验成品无角标与平台标识；中间图已全部删除，目录仅留 cover.png。
- SHA-256：`5bf493bb0c6f4a43df7b3319cc0243fe5bd7f1f18c7d983ec4f3ef45340e5d40`（1800×766，约 1.92 MB）。

## 发布状态

已产出本地稿件与封面，待作者预览后自行填入公众号后台发布；未 commit、未 push。
