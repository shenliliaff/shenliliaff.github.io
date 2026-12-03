# 编校说明

## 标题与摘要

首选标题：去国会作证，英伟达 CEO 先承认了婚外情

摘要：2026年12月1日，英伟达 CEO 黄仁勋出席美国国会闭门问询。众议院外交事务委员会新闻稿显示，他承认与 Megaspeed 前高管有婚外情并曾让对方无监控接触存有敏感信息的设备，同时不否认芯片走私存在，并将大量合规细节推给总法律顾问。

## 原文

- 标题：去国会解释 133 亿美元，他先承认了婚外情
- 日期：2026-12-02
- 本地原稿：[docs/blog/2026-12-02-huang-admits-and-denies.md](../../../docs/blog/2026-12-02-huang-admits-and-denies.md)
- 原稿读取日期：2026-12-03

## 主要校订

- 主标题与正文删去“133 亿美元”“110 份合同”“21.2 亿美元定金（615 套系统）”“15.2 亿美元 Blackwell 订单（440 套系统）”及 Apex 隶属阿里巴巴新加坡子公司的具体说法：本次核查尝试访问路透社独家报道原文未成功（提取失败），缺少直接访问的一手或权威文本依据，按保守校订原则暂不写入正文。如作者已自行核对路透原文，可决定是否补回。
- 删去 5 页书面陈述中的精确逐字引语（「我在私生活中犯下严重错误，我对妻子不忠」「我们遵守规定的义务是无条件的」）、上午 8:25 抵达、十一天前辞职十一天后复职、Denny's 洗碗等传记细节，以及“屋里只剩四个议员”、众议院情报委员会主席 Rick Crawford 退出与民主党首席议员 Jim Himes 回应：CNBC、中央社、Politico 原文页面在本次核查中均无法提取内容，未见可直接引用的一手记录。
- 删去特朗普会见阿塞拜疆总统时的原话、贝比·鲁斯比喻，以及“英伟达股价 11 月跌 25%、12 月 1 日涨超 4%”：本次未访问到白宫实录或对应行情数据源核实。
- 修正闭门问询时长与相对时间：原文写于 12 月 2 日早间，按会前预期写为“今天这七个小时”；依据 12 月 2 日后续媒体报道，实际问询持续近 12 小时，且转发日期为 12 月 3 日，已统一改为绝对日期“12 月 1 日”“12 月 2 日”“12 月 3 日”。
- 补充经一手官方文件证实的核心细节：包括众议院外交事务委员会官网新闻稿中提到的“27 天准备时间”“至少一次在华期间 Alice Huang 无监控接触手机与电脑”“不否认芯片走私存在并称之为复杂问题”，以及《联邦公报》中 BIS 实体清单规则的准确生效日期（2026 年 11 月 23 日）与刊登日期（11 月 25 日）。
- 保留原文收尾视角（私德与芯片合规被迫在同一场国会质询中一起交代），去掉博客封面引用与 VuePress 排版元素，按最新 `wechat-editor` 规范仅交付 `article.md`（首行带唯一标题），不生成 `article.html`。

## 核查来源

1. 美国众议院外交事务委员会官方新闻稿，*Top Five Takeaways From Jensen Huang's Transcribed Interview With The House Foreign Affairs Committee*，发布日期 2026-12-01，访问日期 2026-12-03：https://foreignaffairs.house.gov/news/press-releases/top-five-takeaways-from-jensen-huang-s-transcribed-interview-with-the-house-foreign-affairs-committee 。证实 12 月 1 日闭门逐字记录问询、黄仁勋对 Megaspeed 销售与尽调细节回答不记得/不知道、婚外情及 Alice Huang 在华无监控接触手机电脑、不认识 Kang Wei、不否认芯片走私存在，以及将合规职责多次指向 Tim Teter。
2. 美国众议院外交事务委员会官方媒体通知，*MEDIA ADVISORY: NVIDIA General Counsel Tim Teter To Appear Before House Foreign Affairs and Select Committee on CCP*，发布日期 2026-11-30，访问日期 2026-12-03：https://foreignaffairs.house.gov/news/press-releases/media-advisory-nvidia-general-counsel-tim-teter-to-appear-before-house-foreign-affairs-and-select-committee-on-ccp 。证实 Tim Teter 安排于 2026 年 12 月 2 日上午 9:00（美东时间）接受两委员会闭门问询。
3. 美国《联邦公报》（Federal Register）BIS 最终规则，*Additions to the Entity List*（91 FR 76148 / FR Doc. 2026-23999），刊登日期 2026-11-25，生效日期 2026-11-23，访问日期 2026-12-03：https://www.federalregister.gov/documents/2026/11/25/2026-23999/additions-to-the-entity-list 。证实 Megaspeed 相关实体及 Apex Enterprise Solutions (Singapore) Private Limited 自 2026 年 11 月 23 日起列入实体清单。
4. 腾讯新闻转载报道，*黄仁勋出席国会听证会闭门作证近12小时，一文看懂六大要点*，发布日期 2026-12-02，访问日期 2026-12-03：https://news.qq.com/rain/a/20261202A0G23I00 。作为非官方媒体报道参考，支持近 12 小时闭门问询、书面声明否认泄密、议员转述万斯致电董事会与 2500 万美元白宫宴会厅捐款，以及 12 月 3 日参议院银行委员会公开听证安排。

## 封面

- 文件：`cover.png`，1800 × 766（2.35:1），PNG/RGB。
- 方式：本地未安装扩散生图模型（`diffusers` 不可用），经用户授权后使用本地 Python（NumPy + Pillow）脚本从零程序化绘制，未调用在线服务，未复用、裁切、描摹或改造原文封面及历史公众号封面。画面为电影级写实科技编辑风插画（非实拍）：深色虚化国会听证厅柱廊与暖琥珀/冷青体积光背景、抛光深色会议桌镜面倒影，居中安全区内放置黑曜石金属封装 AI 芯片与暗色玻璃智能手机，兼顾 2.35:1 横栏与 1:1 居中方形缩略图裁切。
- 生成脚本：[generate_cover.py](generate_cover.py)
- SHA-256：`928C5F2837B523335CECD424218D2D1CF724197D8C5262782A271AAD1349B85A`
- 视觉验收：已逐帧核对，与原文博客封面及既有三张公众号封面在主题、构图和色调上均无重复；成图无文字、水印、Logo 或品牌标识。

## 发布状态

`article.md`、`cover.png` 与 `editor-notes.md` 已备妥。尚未在公众号后台或插件粘贴、预览或发布；本次未修改原博客文件，未执行构建、提交或推送。