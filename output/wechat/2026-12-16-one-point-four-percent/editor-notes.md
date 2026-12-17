# 编校说明 — one-point-four-percent

## 标题
- 首选：算力都拿去拍爽剧了？字节说视频只占 1.4%
- 备选 1（切身利益/避坑型）：排队等一条 AI 视频，它只花了字节 1.4% 的算力
- 备选 2（强反差数字对比型）：55%、10%、1.4%：三个数字说清 AI 算力去哪了
- 备选 3（国民品牌动作型）：字节 CEO 梁汝波首次算账：旧芯片 30 美元一颗，视频只占 1.4%

## 摘要（≤120 字，含标点）
字节 CEO 梁汝波披露：字节所有推理 Token 里视频生成只占 1.4%，其余用在聊天、写代码、做表格。「国内一半算力造爽剧」的说法为何站不住？算力账本变了，普通用户排队生成视频又会怎样？

## 原文位置
- docs/blog/2026-12-16-one-point-four-percent.md（date 2026-12-16，writtenAt 21:04，停在选题窗口 12-16 08:15 → 12-17 08:15 内）

## 核查（2026-12-17 联网复核，均与原文一致）
- 事件：2026-12-16 火山引擎 Force 原动力大会（上海），字节跳动 CEO 梁汝波作主题演讲。来源：证券时报网《字节跳动大模型业务账单：ARR突破500亿元》、科技日报、经济参考网、中国金融信息网、中国经济时报（中国经济新闻网）。原文写「Force 原力大会」，按官方名更正为「Force 原动力大会」。
- 核心数字：视频生成 Tokens 占字节推理 Tokens 总量 1.4%；把五年前为搜索、推荐业务设计的芯片淘汰下来，集成互联用于视频生成，单芯片成本 30 美元；视频生成不需要高带宽内存（HBM）；高性能算力几乎都用于大语言模型。五家来源一致。
- 同场数字：豆包大模型日均 Tokens 400 万亿、同比增 6 倍；截至 11 月底大模型业务 ARR 突破 500 亿元；豆包工作上线 4 个月，日活突破 1200 万（证券时报、科技日报）。
- 争议时间线：2026-06 中文在线投资者关系活动记录表（国内 Token 消耗 55% 短剧与视频生成 / 24% 电商营销 / 15% 软件开发）；10-19 豆包公关负责人刘星回应，就字节而言总算力约 10% 用于视频生成训练和推理；《上海证券报》核查该 55% 未见公开统计口径（南方+、中国新闻周刊、顶端新闻）。
- 未单独证实的点：「谭待说这数字 check 了好几遍」「刘星称不靠谱」为原文转述，公开报道未见逐字引语，保留原意、不单独作为事实主张。
- 「英伟达停四款芯片发货、三百万张订单」为同日另一篇报道内容，本文按原文一句带过，未展开，标题与摘要不涉及。

## 删改说明
- 移除 frontmatter、日期/分类行、封面相对路径 `/covers/...` 与 VuePress 语法；补设 5 个 `##` 二级小标题。
- 首屏加一句可感钩子（「你排队等一条十秒 AI 视频的时候，大概不会想到这个数。」），其后保留原文数字冲击。
- 涉华芯片表述弱化为「英伟达停了四款芯片的发货」，标题与摘要不涉及，降低公域推荐风险。
- 保留作者第一人称、比喻与结尾；保留 3 句独立成段短金句：「比很多人桌上的机械键盘便宜。」「口径不同，数就没法直接比。」「算力这件事，有时候不是不够，是得先想明白哪把椅子配哪位客人。」
- 文末保留原结尾，并补一个读者能用自身经历回答的轻问题（「你排队生成一条十秒的视频，最长等过多久？」）。

## 封面
- 生成方式：ImageGen 文生图，1536×1024（3:2 横图），电影级写实科技编辑风格：夜间机房、一排改造过的旧服务器机柜与暖色指示灯、头顶橙色线缆、远处虚化的视频画面光墙，无人物、无文字、无品牌标识。
- 提示词：Cinematic photorealistic editorial photograph, wide landscape 3:2. A vast dim data-center hall at night: long rows of aging server racks that once served search engines, now repurposed, with rows of small warm green and amber indicator LEDs and neatly bundled orange fiber cables overhead. Deep in the background, out of focus, a curved wall of softly glowing screens showing abstract blurred video frames. Shallow depth of field, 35mm lens, thin volumetric haze, directional light raking from the left, moody teal-and-amber color grade, rich metal and cable texture, filmic grain. No text, no numbers, no logos, no watermark, no people in the foreground.
- 去水印：buddy-image-processing image-edit --operation erase，一次成功去除右下角「AI生成 WORKBUDDY」水印；人工查看无残留、无品牌 Logo。
- 裁切压缩：make_cover.py 中心裁切 + LANCZOS 压成 1800×766 PNG；cover.png 约 2.0 MB，SHA-256 f34e16c982b08e45c9f47e6bb950895a91bb93a98c94c3b6d418b571f918948d。带水印原图与中间 PNG 已删除，目录仅剩 article.md / editor-notes.md / cover.png。

## 状态
待作者/插件填入标题与摘要后发表。生成不等于已发布。未 commit、未 push。
