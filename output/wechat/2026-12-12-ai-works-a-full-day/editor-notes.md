# 编校说明 — 2026-12-12 ai-works-a-full-day

## 标题

首选：`OpenAI新AI能自己干一整天，宣传片也是它自己做的`

备选标题：

1. 切身利益/避坑型：`AI能替你加班一整天？先看这笔账`
2. 强反差数字型：`AI自己干24小时，常规活分数反降1分`
3. 品牌动作型：`OpenAI新模型上线：宣传片自己拍，活自己干`

## 摘要

OpenAI新模型能连续自主工作一整天，宣传片也由它自己制作；但常规任务分数反降1分、成本翻三倍。对普通人来说，重点不是它多聪明，而是学会拆任务、给目标、验收成果。

## 原文位置

`docs/blog/2026-12-12-ai-works-a-full-day.md`（date 2026-12-12，writtenAt 08:15，落在 12-11 08:15 → 12-12 08:15 选题窗内）。

## 核查

- 2026-12-12 联网核查（访问日期 2026-12-12）：
  - 网易科技《GPT-6.3 Astra 深夜掀桌》：Artificial Analysis 持续模式综合智能指数 63 分、Max 档 64 分，任务成本为 3 倍；数学研究题 67.3% → 78.5%，每题最长 24 小时。
  - 凤凰科技、财联社同题报道：持续模式可自主工作数小时乃至超过一天；宣传片由模型用代码与动画软件制作。
  - 同花顺报道：系统卡称 Chrome 相关漏洞利用一次通过率升至 90%，高风险网络协助被收紧。
- 未单独核实项：高管个案「12 小时、70 个子代理、删 25 万行、提 9 个合并请求」为原文转述的社交平台案例，正文按「有人用它试了一把」保留，不写成官方结论。

## 删改

- 移除 frontmatter、日期分类行、博客封面相对路径与 VuePress 语法。
- 标题避开谜语式表达，直接给出主体与结果；正文按手机阅读拆短段，加三个小标题。
- 「十三个多小时」更正为「每题最长给了 24 小时」；补上 78.5% 的百分号。
- 保留原文第一人称、金句与结尾提问；未新增虚构经历或采访。
- 未出现涉政、药品疾病、刑事或币圈词；网络安全段落只写能力级别与默认收紧，不复述攻击细节。

## 封面

- 生成方式：宿主 AI 生图返回 429（额度耗尽），按既定降级链改用 pollinations 免费通道写实底图（seed=121208，flux，768×768），Pillow 裁切至 3:2、邻域模糊抹除杯身生成乱码与底边平台水印，重采样到 1536×1024，再用 `make_cover.py` 压成 1800×766 PNG。非复用历史图、非改造原文配图。
- 提示词：cinematic photorealistic editorial photo, dark modern office at 3am, empty chair in foreground, laptop and monitor with abstract amber progress bars no text no logo, coffee cups, city lights through window, blue window light and warm screen glow, shallow depth of field, 35mm film grain, no watermark, no typography.
- 验收：1800×766；逐图查看，无角标/平台水印/文字残留；主体（显示器、咖啡杯）位于中心 1:1 缩略图可视区。
- SHA-256：`2d794fb4483f278bb3c7b4aeb2e77431fda3d5dabc27d1aa8ab69c4f77ea7941`

## 状态

- 稿件：可发布（数字与结论已联网核实；高管个案按转述处理）。
- 待作者/插件验证：微信后台标题与摘要填充、预览排版、封面上传效果。
- 生成不等于已发布；本次不 commit、不 push。
