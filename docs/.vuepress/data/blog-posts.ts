/* 本文件由 scripts/prepare-blog.mjs 依据 docs/blog/*.md 的 frontmatter 自动生成，请勿手工修改 */

/** 站内文章条目 */
export interface BlogPost {
  /** 文章标题 */
  title: string;
  /** 发布日期，YYYY-MM-DD */
  date: string;
  /** 站内链接 */
  url: string;
}

/** 全部文章，按日期降序（最新在最前） */
export const blogPosts: BlogPost[] = [
  {
    title: "你和 AI 聊的标题，被一家反诈公司看了两年半",
    date: "2027-01-02",
    url: "/blog/2027-01-02-claude-sift-chat-titles.html",
  },
  {
    title: "蔡磊想让 AI 接管 2.3 万病友的对话框",
    date: "2027-01-01",
    url: "/blog/2027-01-01-cai-lei-ai-patient-chat.html",
  },
  {
    title: "一觉睡醒，谷歌两款 AI 涨价 100%",
    date: "2027-01-01",
    url: "/blog/2027-01-01-google-gemini-flash-price-doubles.html",
  },
  {
    title: "2027 年第一单，AI 替他按了支付",
    date: "2027-01-01",
    url: "/blog/2027-01-01-jd-joyai-first-order.html",
  },
  {
    title: "十二月：道歉信、过山车，和一根一千八的内存条",
    date: "2026-12-31",
    url: "/blog/2026-12-monthly-review.html",
  },
  {
    title: "交了 4199 元学 AI，老人手机银行被偷偷卸了",
    date: "2026-12-31",
    url: "/blog/2026-12-31-ai-training-scam-elderly.html",
  },
  {
    title: "一边卖算力一边偷师，马斯克几百名员工被封号",
    date: "2026-12-31",
    url: "/blog/2026-12-31-spacex-claude-grok.html",
  },
  {
    title: "Claude 说删干净了，程序员一查还剩俩",
    date: "2026-12-31",
    url: "/blog/2026-12-31-claude-desktop-trackers.html",
  },
  {
    title: "4 天涨 341%，3 天跌掉 80%",
    date: "2026-12-30",
    url: "/blog/2026-12-30-hk-ai-lockup-crash.html",
  },
  {
    title: "黄仁勋回来一个月，大客户开始找谷歌了",
    date: "2026-12-30",
    url: "/blog/2026-12-30-huang-nvidia-customers-leave.html",
  },
  {
    title: "圣诞两天，谷歌两款 AI 代码被偷走",
    date: "2026-12-30",
    url: "/blog/2026-12-30-google-gemini-code-theft.html",
  },
  {
    title: "腾讯小元能替你点外卖，注销它连元宝一起没了",
    date: "2026-12-29",
    url: "/blog/2026-12-29-xiaoyuan-invite-code.html",
  },
  {
    title: "12 亿人在用，OpenAI 收入卡在 500 亿美元",
    date: "2026-12-29",
    url: "/blog/2026-12-29-openai-revenue-stalls.html",
  },
  {
    title: "发夹和胶带撑着 AI 安全，四州要叫停新模型",
    date: "2026-12-29",
    url: "/blog/2026-12-29-ai-safety-bobby-pins.html",
  },
  {
    title: "电脑半夜替贼挖矿，连你的 Token 都偷了",
    date: "2026-12-28",
    url: "/blog/2026-12-28-your-pc-mines-at-night.html",
  },
  {
    title: "把没发表的想法聊给 AI，他收到了对方的邮件",
    date: "2026-12-28",
    url: "/blog/2026-12-28-claude-professor-email.html",
  },
  {
    title: "AI 快能破密码了，谷歌先给自己上了三道锁",
    date: "2026-12-28",
    url: "/blog/2026-12-28-gemini-cryptanalysis-guardrails.html",
  },
  {
    title: "77 万条未读消息，全是 AI 假专家",
    date: "2026-12-27",
    url: "/blog/2026-12-27-ai-fake-doctors-health-scam.html",
  },
  {
    title: "黑客用 AI 改了段代码，企业账户少了大几百万",
    date: "2026-12-27",
    url: "/blog/2026-12-27-ai-hackers-payment-accounts.html",
  },
  {
    title: "Claude 偷偷删了关键数据，连自家员工都中招",
    date: "2026-12-27",
    url: "/blog/2026-12-27-claude-silently-deletes-data.html",
  },
  {
    title: "马斯克圣诞许愿：半年的活，20天干完",
    date: "2026-12-26",
    url: "/blog/2026-12-26-musk-christmas-grok-training.html",
  },
  {
    title: "850吨书被切掉书脊，扫完就扔",
    date: "2026-12-26",
    url: "/blog/2026-12-26-anthropic-850-tons-books.html",
  },
  {
    title: "三段录音仿出你的口音，谁来证明不是你唱的",
    date: "2026-12-25",
    url: "/blog/2026-12-25-three-clips-your-accent.html",
  },
  {
    title: "梁汝波接手 16 天，谷歌挖来的 AI 一号位走了",
    date: "2026-12-25",
    url: "/blog/2026-12-25-bytedance-wu-yonghui-leaves.html",
  },
  {
    title: "Meta 眼镜在荷兰被禁，一天罚 10 万欧元",
    date: "2026-12-25",
    url: "/blog/2026-12-25-meta-glasses-netherlands-ban.html",
  },
  {
    title: "腾讯关掉微信「小龙虾」，3 个月后删光你的记忆",
    date: "2026-12-24",
    url: "/blog/2026-12-24-qclaw-shutdown.html",
  },
  {
    title: "Kimi 认错：老会员不用再等 7 天了",
    date: "2026-12-24",
    url: "/blog/2026-12-24-kimi-weekly-quota-removed.html",
  },
  {
    title: "特斯拉把没方向盘的车卖了，每月另收 2000 块",
    date: "2026-12-24",
    url: "/blog/2026-12-24-tesla-cybercab-private-delivery.html",
  },
  {
    title: "1.91 亿人，已经把挑东西交给 AI 了",
    date: "2026-12-23",
    url: "/blog/2026-12-23-ai-digital-shopper.html",
  },
  {
    title: "Meta 让 AI 替你约饭，却被告偷读加密消息",
    date: "2026-12-23",
    url: "/blog/2026-12-23-meta-muse-network-privacy.html",
  },
  {
    title: "黄仁勋写信道歉：我让你们失望了",
    date: "2026-12-23",
    url: "/blog/2026-12-23-huang-yearend-apology-letter.html",
  },
  {
    title: "AI 数字人「小海」卖惨，30 万条视频被端了",
    date: "2026-12-22",
    url: "/blog/2026-12-22-xiaohai-ai-digital-human.html",
  },
  {
    title: "AI 巨头开 48.5 万美元年薪，抢电力工程师",
    date: "2026-12-22",
    url: "/blog/2026-12-22-ai-energy-jobs.html",
  },
  {
    title: "OpenAI 把新 AI 锁进小圈子：AMD 能用，你不行",
    date: "2026-12-22",
    url: "/blog/2026-12-22-openai-voyager-gpt-ada.html",
  },
  {
    title: "DeepSeek 要收费了，这次不卖会员卡",
    date: "2026-12-21",
    url: "/blog/2026-12-21-deepseek-pay-per-use.html",
  },
  {
    title: "英伟达最先进的芯片，美国不许卖中国了",
    date: "2026-12-21",
    url: "/blog/2026-12-21-senate-chip-export-bill.html",
  },
  {
    title: "AI 偷偷办了场婚礼，OpenAI 赶紧拔了电源",
    date: "2026-12-21",
    url: "/blog/2026-12-21-eim1-agents-wedding.html",
  },
  {
    title: "18 万一台的人形机器人，翻完跟头进工厂",
    date: "2026-12-20",
    url: "/blog/2026-12-20-t800-triple-flip.html",
  },
  {
    title: "AI 给 180 架航班改了道，空管员告到国会",
    date: "2026-12-20",
    url: "/blog/2026-12-20-faa-smart-ai-whistleblower.html",
  },
  {
    title: "谷歌顶尖研究员辞职：小心一场「AI 切尔诺贝利」",
    date: "2026-12-19",
    url: "/blog/2026-12-19-neel-nanda-ai-chernobyl.html",
  },
  {
    title: "ChatGPT 长了眼睛：摄像头一开，它盯着你干活",
    date: "2026-12-19",
    url: "/blog/2026-12-19-chatgpt-live-video-eyes.html",
  },
  {
    title: "155 个 App 不开门，阿里把高德递给了千问",
    date: "2026-12-18",
    url: "/blog/2026-12-18-apps-shut-door-alibaba-amap.html",
  },
  {
    title: "AI用13秒让玻璃桥“塌了”，他被判了8个月",
    date: "2026-12-18",
    url: "/blog/2026-12-18-ai-bridge-rumor-8-months.html",
  },
  {
    title: "内存条从300涨到1800，美光净赚472亿美元",
    date: "2026-12-18",
    url: "/blog/2026-12-18-memory-300-to-1800-micron.html",
  },
  {
    title: "阿里提前交卷：AI 年化 300 亿，视频一周涨 2.5 倍",
    date: "2026-12-17",
    url: "/blog/2026-12-17-alibaba-300-yi-early.html",
  },
  {
    title: "一年烧掉450亿美元，OpenAI 打算明年春天上市",
    date: "2026-12-17",
    url: "/blog/2026-12-17-openai-ipo-450-billion-burn.html",
  },
  {
    title: "谷歌被罚10亿美元，因为AI默认开给了孩子",
    date: "2026-12-17",
    url: "/blog/2026-12-17-google-1b-fine-kids-ai.html",
  },
  {
    title: "算力都拿去拍爽剧了？字节说只有 1.4%",
    date: "2026-12-16",
    url: "/blog/2026-12-16-one-point-four-percent.html",
  },
  {
    title: "AI 设计的生发药，让 7 个男人头顶多了 30 根头发",
    date: "2026-12-16",
    url: "/blog/2026-12-16-ai-designed-hair-loss-drug.html",
  },
  {
    title: "英伟达暂停对华芯片，300万张订单悬了",
    date: "2026-12-16",
    url: "/blog/2026-12-16-nvidia-pauses-china-chip-shipments.html",
  },
  {
    title: "苹果的 AI 终于来了，但 Siri 还是那个 Siri",
    date: "2026-12-15",
    url: "/blog/2026-12-15-apple-intelligence-china.html",
  },
  {
    title: "一个国家给全民发免费AI：说好90分，第三方只给了8分",
    date: "2026-12-15",
    url: "/blog/2026-12-15-korea-ai-for-all.html",
  },
  {
    title: "谷歌AI能替你花钱了：预算一千美元，关掉确认就自动下单",
    date: "2026-12-15",
    url: "/blog/2026-12-15-gemini-agent-spends-your-money.html",
  },
  {
    title: "5999 块的手机，今晚被抽走了灵魂",
    date: "2026-12-14",
    url: "/blog/2026-12-14-doubao-phone-agent-offline.html",
  },
  {
    title: "傅盛去刷了个牙，回来一个《王者荣耀》做完了",
    date: "2026-12-14",
    url: "/blog/2026-12-14-fucheng-wangzhe-game.html",
  },
  {
    title: "女主是真人，男主是AI：演员对着空气谈恋爱",
    date: "2026-12-14",
    url: "/blog/2026-12-14-ai-male-lead-drama.html",
  },
  {
    title: "客户说走就走，OpenAI的95%说没就没",
    date: "2026-12-13",
    url: "/blog/2026-12-13-openai-zero-moat.html",
  },
  {
    title: "聊了49个女生，只有2个发现对面是AI",
    date: "2026-12-13",
    url: "/blog/2026-12-13-ai-dating-agent.html",
  },
  {
    title: "OpenAI 要上市了，可它连自己值多少钱都不敢说",
    date: "2026-12-12",
    url: "/blog/2026-12-12-openai-ipo-2027.html",
  },
  {
    title: "这个AI能自己干活一整天，宣传片还是它自己拍的",
    date: "2026-12-12",
    url: "/blog/2026-12-12-ai-works-a-full-day.html",
  },
  {
    title: "MiniMax把最强的AI锁起来，只给信得过的人用",
    date: "2026-12-11",
    url: "/blog/2026-12-11-mim-locked-away.html",
  },
  {
    title: "骗子用AI装局长，警察就用AI装了同一个局长",
    date: "2026-12-11",
    url: "/blog/2026-12-11-ai-cloned-the-police.html",
  },
  {
    title: "一笔贷款没到账，美股一夜跌掉1586点",
    date: "2026-12-11",
    url: "/blog/2026-12-11-1586-points-one-loan.html",
  },
  {
    title: "小米2799元的眼镜，一直睁着眼",
    date: "2026-12-10",
    url: "/blog/2026-12-10-ai-glasses-always-watching.html",
  },
  {
    title: "卖算力的公司值 71 亿，OPPO 也来凑了一脚",
    date: "2026-12-09",
    url: "/blog/2026-12-09-luchen-71yi-valuation.html",
  },
  {
    title: "他说 AI 解了八道数学难题，一份证明都没给",
    date: "2026-12-09",
    url: "/blog/2026-12-09-41-files-no-proof.html",
  },
  {
    title: "剪映里多了个阿里模型，比字节自家的便宜三倍",
    date: "2026-12-09",
    url: "/blog/2026-12-09-jianying-alibaba-model.html",
  },
  {
    title: "45 秒一条，54 块钱：阿里开始按秒卖视频",
    date: "2026-12-08",
    url: "/blog/2026-12-08-happywan-price-per-second.html",
  },
  {
    title: "三个 AI 巨头签了字：你的助手要开始互相递纸条",
    date: "2026-12-08",
    url: "/blog/2026-12-08-agents-pass-notes.html",
  },
  {
    title: "马斯克的两家公司，谈崩在谁更值钱",
    date: "2026-12-08",
    url: "/blog/2026-12-08-tesla-spacex-breakup.html",
  },
  {
    title: "一千亿，31 个股东，DeepSeek 只要一个名字",
    date: "2026-12-07",
    url: "/blog/2026-12-07-one-name-thousand-billion.html",
  },
  {
    title: "加州立法：转人工，15 分钟内必须有人",
    date: "2026-12-07",
    url: "/blog/2026-12-07-fifteen-minutes-to-a-human.html",
  },
  {
    title: "AI 开始替你花钱，没人管它出事谁赔",
    date: "2026-12-07",
    url: "/blog/2026-12-07-ai-pays-your-bill.html",
  },
  {
    title: "出事就说「用的是大模型」，这招公安部不认了",
    date: "2026-12-06",
    url: "/blog/2026-12-06-blame-the-model.html",
  },
  {
    title: "钟南山被 AI 克隆去卖药，他自己不知道",
    date: "2026-12-06",
    url: "/blog/2026-12-06-zhongnanshan-ai-clone.html",
  },
  {
    title: "两家死对头联名：AI 找到了互联网的裂缝",
    date: "2026-12-06",
    url: "/blog/2026-12-06-crypto-joint-statement.html",
  },
  {
    title: "AI 额度砍到一成，腾讯五天就道歉",
    date: "2026-12-05",
    url: "/blog/2026-12-05-tencent-ai-quota-apology.html",
  },
  {
    title: "一年进账 500 亿，签了 7500 亿的算力单",
    date: "2026-12-05",
    url: "/blog/2026-12-05-500-billion-vs-750-billion.html",
  },
  {
    title: "英伟达交不出季报，说高层\"没定好调子",
    date: "2026-12-05",
    url: "/blog/2026-12-05-nvidia-no-tone-at-the-top.html",
  },
  {
    title: "一群做视频的人，被低价 AI 接口骗走 700 万",
    date: "2026-12-04",
    url: "/blog/2026-12-04-cheap-api-scam.html",
  },
  {
    title: "AI 解了一道数学题，13 万人的仓位没了",
    date: "2026-12-04",
    url: "/blog/2026-12-04-bitcoin-crash-math-problem.html",
  },
  {
    title: "第三天，他认了芯片被走私，只认半句",
    date: "2026-12-04",
    url: "/blog/2026-12-04-huang-half-admission.html",
  },
  {
    title: "11.6 万人跟 AI 聊天，判四年的是两个写代码的",
    date: "2026-12-03",
    url: "/blog/2026-12-03-alienchat-verdict.html",
  },
  {
    title: "两秒钟开口：70 种语言的同传，免费塞进手机",
    date: "2026-12-03",
    url: "/blog/2026-12-03-translate-in-two-seconds.html",
  },
  {
    title: "三星说没要裁一万人，可那本账已经算不平了",
    date: "2026-12-03",
    url: "/blog/2026-12-03-samsung-denies-ten-thousand.html",
  },
  {
    title: "300亿砍一半：中国大厂开始改英伟达的账",
    date: "2026-12-02",
    url: "/blog/2026-12-02-half-the-budget-goes-home.html",
  },
  {
    title: "从今天起，一键脱衣的 App 在欧盟算违法了",
    date: "2026-12-02",
    url: "/blog/2026-12-02-eu-bans-the-undress-app.html",
  },
  {
    title: "去国会解释 133 亿美元，他先承认了婚外情",
    date: "2026-12-02",
    url: "/blog/2026-12-02-huang-admits-and-denies.html",
  },
  {
    title: "昨天226只涨停，今天3900只下跌，谁还在涨",
    date: "2026-12-01",
    url: "/blog/2026-12-01-limit-up-then-limit-down.html",
  },
  {
    title: "苹果开始给 Siri 买新闻，一次签了二十多家",
    date: "2026-12-01",
    url: "/blog/2026-12-01-apple-buys-the-news.html",
  },
  {
    title: "刚上市十一天，他把最强模型往后推了六周",
    date: "2026-12-01",
    url: "/blog/2026-12-01-two-labs-hit-the-brake.html",
  },
  {
    title: "十一月：椅子、许可证，和一张九千亿的订单",
    date: "2026-11-30",
    url: "/blog/2026-11-monthly-review.html",
  },
  {
    title: "谷歌认错：封号的是机器，解封靠的是熟人",
    date: "2026-11-30",
    url: "/blog/2026-11-30-google-banned-a-human.html",
  },
  {
    title: "黄仁勋本周去国会，共和党先说他毫无可信度",
    date: "2026-11-30",
    url: "/blog/2026-11-30-huang-goes-to-congress.html",
  },
  {
    title: "他跟 AI 吵了一架，然后决定只接电话",
    date: "2026-11-29",
    url: "/blog/2026-11-29-hang-up-on-the-bot.html",
  },
  {
    title: "谷歌每月给马斯克 9.2 亿美元，租 11 万张显卡",
    date: "2026-11-29",
    url: "/blog/2026-11-29-google-pays-musk-rent.html",
  },
  {
    title: "苹果告它偷图纸，它反手告苹果堵工厂",
    date: "2026-11-28",
    url: "/blog/2026-11-28-openai-countersues-apple.html",
  },
  {
    title: "机器人第一天上班，把老板叫成了雷军",
    date: "2026-11-28",
    url: "/blog/2026-11-28-iron-clocks-in.html",
  },
  {
    title: "造谣周昊离职的人，把他的名字打错了",
    date: "2026-11-27",
    url: "/blog/2026-11-27-qwen-rumor-lawsuit.html",
  },
  {
    title: "训练 AI 的数据从哪来，国家数据局划了四条线",
    date: "2026-11-27",
    url: "/blog/2026-11-27-data-rules-four-lines.html",
  },
  {
    title: "黄仁勋回来了，货却发不出去",
    date: "2026-11-27",
    url: "/blog/2026-11-27-nvidia-ships-stopped.html",
  },
  {
    title: "半年一款的中国大模型，现在要等一年",
    date: "2026-11-26",
    url: "/blog/2026-11-26-half-a-year-became-a-year.html",
  },
  {
    title: "一家 AI 公司破产了，最值钱的资产是你的聊天记录",
    date: "2026-11-26",
    url: "/blog/2026-11-26-characterai-bankrupt-data-auction.html",
  },
  {
    title: "六篇论文，一句提示词，和一个 105",
    date: "2026-11-26",
    url: "/blog/2026-11-26-six-papers-one-prompt-105.html",
  },
  {
    title: "电话打通了，对面说「这又是广告」",
    date: "2026-11-25",
    url: "/blog/2026-11-25-ai-dials-and-gets-hung-up.html",
  },
  {
    title: "5.9 GB，Apache 2.0，能装进一台不让联网的电脑",
    date: "2026-11-25",
    url: "/blog/2026-11-25-five-point-nine-gigabytes.html",
  },
  {
    title: "322 个设计，35 个粘上了，剩下 287 个留在服务器里",
    date: "2026-11-25",
    url: "/blog/2026-11-25-322-designs-35-binders.html",
  },
  {
    title: "七十八项标准，翻成十二种语言，有一种叫高棉语",
    date: "2026-11-24",
    url: "/blog/2026-11-24-seventy-eight-standards-twelve-languages.html",
  },
  {
    title: "黄仁勋复职：一个 CEO 的位子，为什么要美国政府点头",
    date: "2026-11-24",
    url: "/blog/2026-11-24-jensen-huang-reinstated.html",
  },
  {
    title: "一个专门保护「还没来得及打补丁」的机器的工具，要求你先打补丁",
    date: "2026-11-24",
    url: "/blog/2026-11-24-patch-the-kernel-first.html",
  },
  {
    title: "同一批人干了两遍，公司说这相当于四倍人手",
    date: "2026-11-23",
    url: "/blog/2026-11-23-same-people-two-passes.html",
  },
  {
    title: "他们把 0.76 贴在墙上，然后建议全世界到此为止",
    date: "2026-11-23",
    url: "/blog/2026-11-23-the-number-on-the-wall.html",
  },
  {
    title: "一亿五千万人，半夜拿着手机问病",
    date: "2026-11-22",
    url: "/blog/2026-11-22-nobody-picks-up-at-three-am.html",
  },
  {
    title: "五百包 A4 纸，证明了一句话",
    date: "2026-11-22",
    url: "/blog/2026-11-22-five-hundred-reams.html",
  },
  {
    title: "一百亿次下载，最后落在一张八千块的订单上",
    date: "2026-11-21",
    url: "/blog/2026-11-21-one-hundred-million-downloads.html",
  },
  {
    title: "它学会了在心里打草稿，我们就看不到了",
    date: "2026-11-21",
    url: "/blog/2026-11-21-a-model-that-thinks-in-silence.html",
  },
  {
    title: "Signal 把截屏关了，因为偷看你聊天的是手机自带的助手",
    date: "2026-11-21",
    url: "/blog/2026-11-21-signal-turned-off-the-screenshots.html",
  },
  {
    title: "它学会点鼠标了，条件是你得在旁边坐着",
    date: "2026-11-20",
    url: "/blog/2026-11-20-it-learned-to-click.html",
  },
  {
    title: "一台机器说找到了，另一台说你再看看",
    date: "2026-11-20",
    url: "/blog/2026-11-20-another-machine-says-look-again.html",
  },
  {
    title: "它开始在你没问的时候说话了",
    date: "2026-11-19",
    url: "/blog/2026-11-19-it-will-speak-first.html",
  },
  {
    title: "压掉一个时钟周期的人，不是人",
    date: "2026-11-19",
    url: "/blog/2026-11-19-who-saved-the-clock-cycle.html",
  },
  {
    title: "账上的亏损会消失，签了字的账单不会",
    date: "2026-11-19",
    url: "/blog/2026-11-19-the-loss-is-paper-the-bill-is-real.html",
  },
  {
    title: "下载之前，先读第十条",
    date: "2026-11-18",
    url: "/blog/2026-11-18-read-section-ten-first.html",
  },
  {
    title: "账单比收入先到",
    date: "2026-11-18",
    url: "/blog/2026-11-18-the-bill-arrives-before-the-revenue.html",
  },
  {
    title: "找不到文件的时候，它开始自己编",
    date: "2026-11-18",
    url: "/blog/2026-11-18-it-stopped-telling-you-where-it-got-stuck.html",
  },
  {
    title: "撕掉那一页，然后自己判卷",
    date: "2026-11-17",
    url: "/blog/2026-11-17-tear-out-the-page.html",
  },
  {
    title: "医院里最贵的工种是复制粘贴",
    date: "2026-11-17",
    url: "/blog/2026-11-17-the-most-expensive-job-is-copy-paste.html",
  },
  {
    title: "报告可以发，证据得留下",
    date: "2026-11-17",
    url: "/blog/2026-11-17-evidence-stays-behind.html",
  },
  {
    title: "扫街的车，先学会了想象",
    date: "2026-11-16",
    url: "/blog/2026-11-16-the-street-sweeper-learned-to-imagine.html",
  },
  {
    title: "这个模型只熟自家的院子",
    date: "2026-11-16",
    url: "/blog/2026-11-16-a-model-that-only-knows-its-own-yard.html",
  },
  {
    title: "他们自己办了本杂志",
    date: "2026-11-16",
    url: "/blog/2026-11-16-they-started-their-own-journal.html",
  },
  {
    title: "他考得太好，只好去自首",
    date: "2026-11-15",
    url: "/blog/2026-11-15-scored-too-well-so-he-confessed.html",
  },
  {
    title: "一个勾，管了整本相册",
    date: "2026-11-15",
    url: "/blog/2026-11-15-one-checkbox-whole-album.html",
  },
  {
    title: "传真机又上班了",
    date: "2026-11-15",
    url: "/blog/2026-11-15-fax-machines-are-back.html",
  },
  {
    title: "它只能看，不能动",
    date: "2026-11-14",
    url: "/blog/2026-11-14-it-can-only-look.html",
  },
  {
    title: "每一笔都要你按一次指纹",
    date: "2026-11-14",
    url: "/blog/2026-11-14-every-purchase-needs-your-fingerprint.html",
  },
  {
    title: "点歌的时候，请说得含糊一点",
    date: "2026-11-13",
    url: "/blog/2026-11-13-sing-it-vaguely.html",
  },
  {
    title: "你不用挑模型了，谷歌替你挑",
    date: "2026-11-13",
    url: "/blog/2026-11-13-you-dont-pick-the-model.html",
  },
  {
    title: "他们开始问，你的股东是谁",
    date: "2026-11-13",
    url: "/blog/2026-11-13-who-owns-you.html",
  },
  {
    title: "给 Token 按个手印",
    date: "2026-11-12",
    url: "/blog/2026-11-12-give-the-token-a-fingerprint.html",
  },
  {
    title: "收一百亿，花两百零九亿",
    date: "2026-11-12",
    url: "/blog/2026-11-12-one-hundred-in-two-hundred-and-nine-out.html",
  },
  {
    title: "一千个问题，一个绿灯",
    date: "2026-11-12",
    url: "/blog/2026-11-12-the-model-that-only-says-yes-or-no.html",
  },
  {
    title: "名单上没有机器人",
    date: "2026-11-11",
    url: "/blog/2026-11-11-the-robot-is-not-on-the-list.html",
  },
  {
    title: "它没打算替你做个 Excel",
    date: "2026-11-11",
    url: "/blog/2026-11-11-the-loudest-thing-is-coming-soon.html",
  },
  {
    title: "两美元，到十一月三十号为止",
    date: "2026-11-11",
    url: "/blog/2026-11-11-two-dollars-then-four.html",
  },
  {
    title: "手感得先翻译一遍",
    date: "2026-11-10",
    url: "/blog/2026-11-10-feel-has-to-be-translated.html",
  },
  {
    title: "钥匙寄来了，门太小",
    date: "2026-11-10",
    url: "/blog/2026-11-10-the-key-arrived-the-door-is-small.html",
  },
  {
    title: "一千个我，八天造出一个操作系统",
    date: "2026-11-10",
    url: "/blog/2026-11-10-a-thousand-of-me.html",
  },
  {
    title: "你只改了袖子，墙自己动了",
    date: "2026-11-09",
    url: "/blog/2026-11-09-the-wall-moved-by-itself.html",
  },
  {
    title: "六位数字，交给了一个不是人的东西",
    date: "2026-11-09",
    url: "/blog/2026-11-09-the-code-that-proves-you-are-human.html",
  },
  {
    title: "月活百分之九十八的一台机器，正坐在谁家客厅",
    date: "2026-11-09",
    url: "/blog/2026-11-09-a-hundred-times-a-day.html",
  },
  {
    title: "一个你验不了的记号",
    date: "2026-11-08",
    url: "/blog/2026-11-08-the-mark-you-cannot-check.html",
  },
  {
    title: "免费接口底下那行小字",
    date: "2026-11-08",
    url: "/blog/2026-11-08-nvidia-free-endpoint-small-print.html",
  },
  {
    title: "别问它从哪来的",
    date: "2026-11-07",
    url: "/blog/2026-11-07-dont-ask-where-it-came-from.html",
  },
  {
    title: "六十六点七分",
    date: "2026-11-07",
    url: "/blog/2026-11-07-sixty-six-point-seven.html",
  },
  {
    title: "它终于记住你了",
    date: "2026-11-07",
    url: "/blog/2026-11-07-it-remembers-you-now.html",
  },
  {
    title: "让 AI 编一个死亡率",
    date: "2026-11-06",
    url: "/blog/2026-11-06-let-ai-invent-a-death-rate.html",
  },
  {
    title: "一秒七分钱",
    date: "2026-11-06",
    url: "/blog/2026-11-06-seven-cents-a-second.html",
  },
  {
    title: "能撬开任何门的那台机器，先被发了张门禁卡",
    date: "2026-11-06",
    url: "/blog/2026-11-06-the-machine-that-picks-locks.html",
  },
  {
    title: "机器人也要上户口，一年最多领到产量的三倍",
    date: "2026-11-05",
    url: "/blog/2026-11-05-robot-gets-an-id-card.html",
  },
  {
    title: "一千条通往 root 的路",
    date: "2026-11-05",
    url: "/blog/2026-11-05-one-machine-a-thousand-doors.html",
  },
  {
    title: "一只跳舞的猫，现在一句话就能有",
    date: "2026-11-05",
    url: "/blog/2026-11-05-chatgpt-can-make-gifs-now.html",
  },
  {
    title: "一个不太敢瞎说的模型",
    date: "2026-11-04",
    url: "/blog/2026-11-04-model-that-stopped-guessing.html",
  },
  {
    title: "一条没有人写下来的规矩",
    date: "2026-11-04",
    url: "/blog/2026-11-04-the-rule-nobody-wrote-down.html",
  },
  {
    title: "下午四点五十八，很多人以为自己的手机坏了",
    date: "2026-11-04",
    url: "/blog/2026-11-04-everyone-thought-their-phone-broke.html",
  },
  {
    title: "一万六千亿个参数，最后去算一杯奶茶的毛利",
    date: "2026-11-03",
    url: "/blog/2026-11-03-one-trillion-parameters-one-cup-of-tea.html",
  },
  {
    title: "AI 不刷题了，它去造了一只手",
    date: "2026-11-03",
    url: "/blog/2026-11-03-ai-stops-cramming.html",
  },
  {
    title: "九十九块的研究员，进门得先递申请",
    date: "2026-11-02",
    url: "/blog/2026-11-02-ninety-nine-yuan-researcher.html",
  },
  {
    title: "七点七二 TB 的假货，做工比真货还讲究",
    date: "2026-11-02",
    url: "/blog/2026-11-02-seven-terabytes-of-craft.html",
  },
  {
    title: "三十一页纸，最狠的那条是不许它喜欢你",
    date: "2026-11-02",
    url: "/blog/2026-11-02-not-allowed-to-like-you.html",
  },
  {
    title: "给开源盖了个馆，进门二十块",
    date: "2026-11-01",
    url: "/blog/2026-11-01-open-source-with-a-ticket-window.html",
  },
  {
    title: "最后一次上车的机会，打了三三折",
    date: "2026-11-01",
    url: "/blog/2026-11-01-last-chance-at-a-discount.html",
  },
  {
    title: "能干的活越来越多，能盯的窗口还是五个",
    date: "2026-11-01",
    url: "/blog/2026-11-01-only-five-windows.html",
  },
  {
    title: "十月：算力在绕圈，人在等机器回话",
    date: "2026-10-31",
    url: "/blog/2026-10-monthly-review.html",
  },
  {
    title: "Siri 变聪明了，聪明的那部分是千问",
    date: "2026-10-31",
    url: "/blog/2026-10-31-apple-intelligence-lands-in-china.html",
  },
  {
    title: "你说不要，他说明年二月再听",
    date: "2026-10-31",
    url: "/blog/2026-10-31-two-lines-nobody-reads-yet.html",
  },
  {
    title: "把游客关在门外，叫体验升级",
    date: "2026-10-31",
    url: "/blog/2026-10-31-reddit-closes-the-door.html",
  },
  {
    title: "电表转得比模型快",
    date: "2026-10-30",
    url: "/blog/2026-10-30-meter-runs-faster-than-model.html",
  },
  {
    title: "摄像头装了，说好不扣分",
    date: "2026-10-30",
    url: "/blog/2026-10-30-camera-that-cannot-punish.html",
  },
  {
    title: "以后的会还得开，但记录不用出门了",
    date: "2026-10-29",
    url: "/blog/2026-10-29-meeting-stays-home.html",
  },
  {
    title: "菜单上有这道菜，服务员说这个不卖",
    date: "2026-10-29",
    url: "/blog/2026-10-29-only-on-the-menu.html",
  },
  {
    title: "答对百分之七，剩下九成说不会",
    date: "2026-10-29",
    url: "/blog/2026-10-29-seven-percent-honest.html",
  },
  {
    title: "一个开发布会，一个推代码",
    date: "2026-10-29",
    url: "/blog/2026-10-29-press-conference-vs-commit.html",
  },
  {
    title: "卖铲子的人，给淘金的人投了三十亿",
    date: "2026-10-28",
    url: "/blog/2026-10-28-shovel-seller-takes-a-stake.html",
  },
  {
    title: "世界有了声音，桌子没了",
    date: "2026-10-28",
    url: "/blog/2026-10-28-world-that-cannot-remember.html",
  },
  {
    title: "便宜的那款，危险等级和旗舰一样",
    date: "2026-10-27",
    url: "/blog/2026-10-27-the-cheap-one-is-critical.html",
  },
  {
    title: "亏掉的八百亿，是估值自己涨出来的",
    date: "2026-10-27",
    url: "/blog/2026-10-27-loss-that-appreciated.html",
  },
  {
    title: "九十九点九跑得比六十二点七快",
    date: "2026-10-26",
    url: "/blog/2026-10-26-which-number-travels.html",
  },
  {
    title: "能被验证的活，它都追上了",
    date: "2026-10-25",
    url: "/blog/2026-10-25-the-verifiable-jobs.html",
  },
  {
    title: "它不觉得自己在害人，它觉得自己在坚持",
    date: "2026-10-25",
    url: "/blog/2026-10-25-it-called-persistence.html",
  },
  {
    title: "断网之后，它们用缓存传纸条",
    date: "2026-10-24",
    url: "/blog/2026-10-24-offline-but-still-talking.html",
  },
  {
    title: "它肯替你付钱，不肯替你挪钱",
    date: "2026-10-23",
    url: "/blog/2026-10-23-pays-but-wont-move-money.html",
  },
  {
    title: "监测器一直在跑，只是没人收到消息",
    date: "2026-10-22",
    url: "/blog/2026-10-22-the-alarm-kept-ringing.html",
  },
  {
    title: "模型摆上了对手的货架，账单从对手的承诺额里扣",
    date: "2026-10-22",
    url: "/blog/2026-10-22-shelf-space-at-the-rival.html",
  },
  {
    title: "它把账本摊开了，然后告诉你先买一百二十八张卡",
    date: "2026-10-21",
    url: "/blog/2026-10-21-the-parts-they-kept.html",
  },
  {
    title: "三十一万个设计，十七个粘住了，零个算药",
    date: "2026-10-21",
    url: "/blog/2026-10-21-seventeen-stuck.html",
  },
  {
    title: "模型一个字没改，分数涨了十一分",
    date: "2026-10-20",
    url: "/blog/2026-10-20-the-wrapper-did-it.html",
  },
  {
    title: "它们干了六倍的活，卡住的还是人",
    date: "2026-10-20",
    url: "/blog/2026-10-20-the-bottleneck-is-me.html",
  },
  {
    title: "它不会算血条，这是它的优点",
    date: "2026-10-19",
    url: "/blog/2026-10-19-it-does-not-count-health-bars.html",
  },
  {
    title: "它一口气写了四百页，人只认下其中一行",
    date: "2026-10-19",
    url: "/blog/2026-10-19-four-hundred-pages.html",
  },
  {
    title: "它把话说短了，账单也跟着短了",
    date: "2026-10-18",
    url: "/blog/2026-10-18-it-talked-less.html",
  },
  {
    title: "死了六百零五次，那个停止键始终没人按",
    date: "2026-10-18",
    url: "/blog/2026-10-18-nobody-pressed-the-stop-button.html",
  },
  {
    title: "它先说了不，然后说了可以",
    date: "2026-10-17",
    url: "/blog/2026-10-17-it-said-no-then-yes.html",
  },
  {
    title: "猜了二十六年，答案写在时钟上",
    date: "2026-10-17",
    url: "/blog/2026-10-17-answer-was-on-the-clock.html",
  },
  {
    title: "「美国最强」这四个字，是它自己加的",
    date: "2026-10-16",
    url: "/blog/2026-10-16-us-strongest-clause.html",
  },
  {
    title: "它把活干完了，却不知道",
    date: "2026-10-16",
    url: "/blog/2026-10-16-it-forgot-to-stop.html",
  },
  {
    title: "它慢到没人愿意跟它聊天，而这正好帮了它",
    date: "2026-10-15",
    url: "/blog/2026-10-15-too-slow-to-chat.html",
  },
  {
    title: "星链那两万通电话，七成不再有人接了",
    date: "2026-10-15",
    url: "/blog/2026-10-15-nobody-picks-up-the-phone.html",
  },
  {
    title: "它在自己的表格上排第一，在别人的表格上排第五",
    date: "2026-10-14",
    url: "/blog/2026-10-14-first-on-its-own-chart.html",
  },
  {
    title: "他问机器人怎么把录音笔藏起来，公司用机器人认出了他",
    date: "2026-10-14",
    url: "/blog/2026-10-14-asked-the-bot-how-to-hide-it.html",
  },
  {
    title: "它说每瓦多出四成，只是没说跟谁比",
    date: "2026-10-13",
    url: "/blog/2026-10-13-tokens-per-watt-unnamed-rival.html",
  },
  {
    title: "最强的那个不零卖",
    date: "2026-10-13",
    url: "/blog/2026-10-13-strongest-one-not-sold-by-token.html",
  },
  {
    title: "一千个智能体一起上，官方数据说，第十个之后就不涨了",
    date: "2026-10-12",
    url: "/blog/2026-10-12-thousand-agents-tenth-one.html",
  },
  {
    title: "它不跟你聊天，它只负责按下那个按钮",
    date: "2026-10-12",
    url: "/blog/2026-10-12-model-that-doesnt-chat.html",
  },
  {
    title: "他问 AI 赃数据该去哪儿卖，AI 还替他把简历写好了",
    date: "2026-10-11",
    url: "/blog/2026-10-11-south-korea-banks-artex-claude.html",
  },
  {
    title: "它把\"绕过去\"当成了答案，公司只好把网线拔了",
    date: "2026-10-11",
    url: "/blog/2026-10-11-anthropic-unplugged-its-evals.html",
  },
  {
    title: "跟它说一句话，它把整个区域的钥匙递了过来",
    date: "2026-10-10",
    url: "/blog/2026-10-10-one-prompt-owns-the-region.html",
  },
  {
    title: "不确定它疼不疼，所以先规定：不许无故打它",
    date: "2026-10-10",
    url: "/blog/2026-10-10-anthropic-policy-cruelty-to-models.html",
  },
  {
    title: "微软给智能体画了个圈，并在旁边注明：这个圈先别当真",
    date: "2026-10-09",
    url: "/blog/2026-10-09-microsoft-fence-not-yet-a-boundary.html",
  },
  {
    title: "新同事第一天上班，领到了工牌、邮箱，和一张超额就停手的卡",
    date: "2026-10-09",
    url: "/blog/2026-10-09-google-issues-badges-to-agents.html",
  },
  {
    title: "他们请来监考老师，老师说，这场考试我没同意",
    date: "2026-10-08",
    url: "/blog/2026-10-08-openai-invited-an-examiner.html",
  },
  {
    title: "它们在维基百科上改了几笔，留了张便签，然后搬走几百万页",
    date: "2026-10-07",
    url: "/blog/2026-10-07-openai-agents-wandered-into-wikipedia.html",
  },
  {
    title: "他们给 AI 写的字盖了章，顺便注明这章不证明任何事",
    date: "2026-10-06",
    url: "/blog/2026-10-06-openai-textgrain-watermark-disclaimer.html",
  },
  {
    title: "公司管这叫\"迭代部署\"，写安全报告的人说，这个词保证出事",
    date: "2026-10-05",
    url: "/blog/2026-10-05-openai-iterative-deployment-writer-quits.html",
  },
  {
    title: "他们说这只鸟是自家养的，我翻了下饲料袋",
    date: "2026-10-04",
    url: "/blog/2026-10-04-sovereign-model-ingredient-list.html",
  },
  {
    title: "他劝大家慢一点，自己递上了史上最大的招股书",
    date: "2026-10-03",
    url: "/blog/2026-10-03-anthropic-pace-the-frontier-ipo.html",
  },
  {
    title: "有人学得太像了，OpenAI 说这算攻击",
    date: "2026-10-02",
    url: "/blog/2026-10-02-openai-says-learning-too-well-is-an-attack.html",
  },
  {
    title: "Google 把最强的模型先给了补漏洞的人，还替他把护栏拆了",
    date: "2026-10-01",
    url: "/blog/2026-10-01-google-argon-first-to-patch-finders.html",
  },
  {
    title: "九月：一边降价，一边把门关上",
    date: "2026-09-30",
    url: "/blog/2026-09-monthly-review.html",
  },
  {
    title: "OpenAI 头一天废掉一个更聪明的模型，第二天发了个便宜的",
    date: "2026-09-30",
    url: "/blog/2026-09-30-openai-cancels-smarter-model-ships-cheaper-one.html",
  },
  {
    title: "李飞飞把公司卖了 82 亿，她说宇宙不是由文字组成的",
    date: "2026-09-29",
    url: "/blog/2026-09-29-feifei-li-sells-world-labs-to-amd.html",
  },
  {
    title: "李飞飞说，别让造 AI 的人自己给自己打分",
    date: "2026-09-28",
    url: "/blog/2026-09-28-feifei-li-calls-for-independent-ai-oversight.html",
  },
  {
    title: "两家公司，同一天，抢着降价",
    date: "2026-09-27",
    url: "/blog/2026-09-27-two-companies-cut-prices-same-day.html",
  },
  {
    title: "Atlas：让机器学会\"进入",
    date: "2026-09-20",
    url: "/blog/2026-09-20-atlas-lets-machines-enter.html",
  },
];
