# 编校说明

## 标题与摘要

首选标题：两秒开口：谷歌把 70 多种语言的实时翻译带进手机

摘要：谷歌称，新一代实时翻译已开始向 Google 翻译的 Android 和 iOS 版推出，支持 70 多种语言，起始等待缩短到两秒以内。实际体验仍要看语言、环境和对话本身。

## 原文

- 标题：两秒钟开口：70 种语言的同传，免费塞进手机
- 日期：2026-12-03
- 本地原稿：[docs/blog/2026-12-03-translate-in-two-seconds.md](../../../docs/blog/2026-12-03-translate-in-two-seconds.md)
- 线上原文：https://ai.upcloudtech.cn/blog/2026-12-03-translate-in-two-seconds.html
- 原稿访问日期：2026-12-03

## 主要校订

- 标题删去“免费”：已访问的 Google 公告确认了 Google 翻译 Android/iOS 版的全球推出范围，但没有明确说明这项功能的收费政策。
- 删除原稿中的 Meta AI 挂件及 299 美元价格：原稿未附来源，本次访问的一手页面未能核实该项。
- 将 Tau Voice v2 的 79.6% / 65.1% 明确限定为 Gemini Live 对话模型的任务测试分数，不将其表述为翻译准确率。
- 为 0.39 秒、两秒以内、70 多种语言及语音测试规模补上“谷歌称/谷歌公布”的归因，说明这些是厂商公布的基准测试结果，不是独立复现。
- 保留日内瓦湖和东京便利店两段第一人称经历，未独立核实；将对未来设备普及的判断明确写成“我猜”。
- 修正 SynthID 水印范围：只指模型生成的音频，不泛化为所有现实语音。

## 核查来源

1. Google 官方公告，*Introducing Gemini 4 Live and Gemini 4 Live Translate*，发布日期 2026-12-02，访问日期 2026-12-03：https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-live-gemini-4-live-translate/ 。公告支持模型名称、70 多种语言、初始翻译延迟降至两秒以内、0.39 秒首段音频延迟、Tau Voice v2 分数、1500 段语音/12 组语言对、Google 翻译移动端全球推出、回声处理及 SynthID 水印等表述。所有性能指标均按谷歌自报数据处理。
2. Google 官方公告，*See our intelligent eyewear lineup and pre-order your pair*，发布日期 2026-11-12，访问日期 2026-12-03：https://blog.google/innovation-and-ai/technology/xr-ar/google-intelligent-eyewear-collections-pre-order/ 。支持智能眼镜 2026-12-10 开售、美国和韩国首发，以及眼镜支持实时语音翻译。

## 封面

- 文件：`cover.png`，1920 × 1080，PNG/RGB。
- 方式：使用本地 Pillow 脚本从零程序化绘制手机、耳机、环境光和声波；未调用在线图像服务，未读取、拼接、描摹或修改原文封面及历史封面。画面为带写实光影的科技产品场景插画，非实拍。
- 生成脚本：[generate_cover.py](generate_cover.py)
- SHA-256：`E12A91ED01B1CE43EE9530D259CB7E09C4CC8A197E8702CF2CE81D1A6235CBE6`
- 已查看原文博客封面及两张既有公众号封面，主题和构图不同；成图未见文字、水印、Logo 或可识别品牌标识。

## 发布状态

正文和封面已备妥，尚未粘贴到公众号插件、预览或发布。请在插件中检查排版与实际裁切后再发布；本次没有登录或操作公众号账号。