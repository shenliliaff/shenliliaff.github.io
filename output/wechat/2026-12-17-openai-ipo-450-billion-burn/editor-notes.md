# 编校说明 — openai-ipo-450-billion-burn

## 标题
- 首选：OpenAI 一年烧掉 450 亿美元，明年春天要上市了
- 备选 1（切身利益/避坑型）：你每月交的 20 美元，撑得起一年烧 450 亿美元的 OpenAI 吗
- 备选 2（强反差数字对比型）：赚 350 亿、烧 450 亿：OpenAI 要把账本摊给股民看
- 备选 3（国民品牌动作型）：ChatGPT 母公司明年春天要上市，免费版和 20 美元订阅都得写进招股书

## 摘要（114 字，含标点）
OpenAI 高管被曝讨论最早明年 2 月底递交 IPO 申请，账本显示今年要烧掉 450 亿美元现金，两年合计 850 亿。招股书会把免费额度、广告密度和 20 美元订阅摆上台面，普通用户的 ChatGPT 体验可能随之改写。

## 原文位置
- docs/blog/2026-12-17-openai-ipo-450-billion-burn.md（date 2026-12-17，writtenAt 08:22，落在选题窗口 12-16 08:15 → 12-17 08:15 内）

## 核查（2026-12-17 联网复核）
- 上市时间表：The Information 当地 12 月 16 日报道，OpenAI 部分高管讨论最早 2027 年 2 月底公开提交 IPO 申请、争取春季上市，方案未最终敲定。来源：金融界、网易、腾讯新闻、快科技，口径一致。
- 财务数字：2026 年预计营收 350 亿美元（2025 年 131 亿），2026 年现金消耗约 450 亿美元，2027 年约 400 亿美元；正推进 1.25 万亿美元估值、约 200 亿美元融资。来源：金融界、腾讯新闻、财联社、快科技，一致。
- 同行上市：Anthropic 今年 11 月完成 IPO，发行价 83 美元；SpaceX 今年 6 月上市。来源：网易、快科技。
- 信贷额度：路透社同日报道 OpenAI 寻求扩大约 52 亿美元循环信贷额度、部分银行态度谨慎；原文「3 月获批、7 月扩过一次、四家牵头行」沿用原文对路透社的转述，公开检索未逐项复核。
- 布罗克曼「时间折现营收」：快科技报道 12 月初其向员工表示改看「时间折现收入」而非用户增长，原文引述成立。
- 修正：原文「Anthropic 涨了 57%」，多家报道为约 56%，正文改为「约 56%」；原文 Polymarket 57% 概率未检索到可核来源，已删去；「美国证监会」改为中性表述「美国证券监管机构」。

## 删改说明
- 移除 frontmatter、日期/分类行、封面图相对路径与 VuePress 语法；补设 5 个 `##` 二级小标题（7/8/6/7/6 字）。
- 首屏加入与读者钱包直接相关的钩子句（「你每月交的那 20 美元，可能正在帮它填一个一年 450 亿美元的坑。」），保留原文数字冲击与「杯水车薪」的第一人称结尾。
- 保留 3 句独立成段短金句：「赚一块，花一块三。」「三年后的一块钱，今天只算几毛。」「股民不看情怀，只看账。」
- 文末保留原文结尾问句，未另加问题，避免重复提问。

## 封面
- 生成方式：ImageGen 文生图，aspect_ratio 3:2（输出 2496×1664，缩至 1536×1024 后处理），电影级写实编辑摄影风格：黎明前办公桌、一摞财务报表、冷掉的咖啡、桌面暖灯与窗外虚化城市天际线，无人物、无文字、无品牌标识。
- 提示词：Cinematic photorealistic editorial photograph, wide landscape. A quiet pre-dawn office desk seen from a low three-quarter angle: a thick stack of printed financial ledgers and spreadsheets (abstract columns, no readable text), a cup of coffee gone cold, a closed laptop, a single warm desk lamp raking across paper edges, and beyond the window a softly blurred city skyline just before sunrise. Moody teal-and-amber color grade, 35mm lens, shallow depth of field, filmic grain, rich paper and metal texture, strong foreground-to-background depth. No people, no legible text, no numbers, no logos, no watermarks.
- 去水印：buddy-image-processing image-edit --operation erase 执行一次；成图检查右下角及四角无「AI 生成」水印、角标或品牌 Logo 残留。
- 裁切压缩：make_cover.py 中心裁切 + LANCZOS 压成 1800×766 PNG；cover.png 约 1.47 MB，SHA-256 b8bc7100d47e21b82a011d739b8e90908e4043977d559382ec94fbfe37cadd30。带水印原图、中间裁剪与处理后文件均已删除，目录仅剩 article.md / editor-notes.md / cover.png。

## 状态
待作者/插件填入标题与摘要后发表。生成不等于已发布。未 commit、未 push。
