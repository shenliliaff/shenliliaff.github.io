# 项目长期约定（shenliliaff.github.io）

## 视频内容生产

- 三条视频线（小红书 / 抖音 / B站）必须独立选稿、独立脚本、独立配音、独立配乐、独立 Composition、独立成片，禁止同一 mp4 改名分发。
- 成片画面只保留正常内容：主标题、口播字幕、基于原文事实的数字卡。禁止栏目角标与编号（如「AI夜读 01」）、标语口号、水印式标注或与内容无关的标签。**画面、公众号封面与 article.md、以及所有发布配套文本，一律不标注分辨率/帧率/编码/画质参数/「AI 生成」「AI 合成」「视频由 AI 生成」「画面示意」或合规声明等与主题无关信息**；质量门槛仅内部验收，平台投稿页 AI 生成勾选属平台侧操作、不写入画面与配套。
- `XhsVideo` 不再渲染 `seriesLabel` / `notice`；`Root.tsx` 不要传这两个属性；`build-variants.py` 的 `--series` 只是兼容旧自动化命令的空操作。
- 首句须在 2.5 秒内落地（小红书/抖音）；结尾按平台分别引导（报数晒经历 / 打1或2 / 投币收藏追问）。
- 素材零水印、敏感词脱敏是硬门槛；使用 Mixkit 新 slug-id，下载加 `--max-time 60`，抽帧人肉验水印与动作。
- 素材不只「没用过同一条」：与历史成片看着相似的镜头（同一场景/动作/构图/色调/人物）同样禁止；下载前核对历史清单与已用 ID，下载后抽帧比对近期成片；同批 3–4 段动作与景别也必须错开。公众号封面同样要求主体/构图/色调与最近几篇明显不同。
- 渲染分段用 `--frames=start-end`，concat 列表写 Windows 路径；清理前确保渲染父脚本进程已结束。
- `cover-ab.py` 的 `select=eq(n\,30)` 在 Remotion 精简版 ffmpeg 报错，改用 `ffmpeg -ss <时间点> -frames:v 1` 抽帧。
- 抖音字幕位置固定用 `captionAnchor: "middle"`（`XhsVideo` 新增 prop，top:880，约 46%–55% 高度），避开发布页底部文案区；小红书/B站保持默认 `bottom: 305`。`dy-video-generator/SKILL.md` 已写入强制条款，明日自动生产起生效。
- 2026-12-30 质量升级（明日起生效）：质量优先于数量，素材不达标时如实说明缺口，不硬凑、不复用历史片段。三视频 skill 统一硬门槛：1080p 优先、灰度均值 ≥95/255、暗像素 <35%、拒绿幕/暗调夜景、对照最近 7 天镜头指纹去同质化（同场景类型连续 2 天禁复用，封面模板色调连续 2 天不雷同）。分平台时长：小红书 30–40s / 抖音 35–42s / B站 42–50s。`XhsVideo.tsx` 已提亮（brightness 1.10、暗化遮罩减轻）。

## 博客与发布

- 启动/构建只用 `pnpm docs:dev` / `pnpm docs:build`，严禁 `docs:clean-dev`（会跳过 prepare-reading，破坏 /reading/ 与搜索）。
- 首页保持原样式不加配图；文章配图放 title 后、大小和谐；存量文章批量补齐封面图。
- 不 commit / push，改 README、client.ts、sidebar.ts、theme.ts 评论配置、Waline 组件、optimize-cover.py、prepare-blog.mjs 等保护文件前必须确认。
