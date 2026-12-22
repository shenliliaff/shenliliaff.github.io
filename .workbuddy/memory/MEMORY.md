# 项目长期约定（shenliliaff.github.io）

## 视频内容生产

- 三条视频线（小红书 / 抖音 / B站）必须独立选稿、独立脚本、独立配音、独立配乐、独立 Composition、独立成片，禁止同一 mp4 改名分发。
- 成片画面只保留正常内容：主标题、口播字幕、基于原文事实的数字卡。禁止栏目角标与编号（如「AI夜读 01」）、标语口号、水印式标注或与内容无关的标签；合规声明只写发布配套，不叠在画面上。
- `XhsVideo` 不再渲染 `seriesLabel` / `notice`；`Root.tsx` 不要传这两个属性；`build-variants.py` 的 `--series` 只是兼容旧自动化命令的空操作。
- 首句须在 2.5 秒内落地（小红书/抖音）；结尾按平台分别引导（报数晒经历 / 打1或2 / 投币收藏追问）。
- 素材零水印、敏感词脱敏是硬门槛；使用 Mixkit 新 slug-id，下载加 `--max-time 60`，抽帧人肉验水印与动作。
- 素材不只「没用过同一条」：与历史成片看着相似的镜头（同一场景/动作/构图/色调/人物）同样禁止；下载前核对历史清单与已用 ID，下载后抽帧比对近期成片；同批 3–4 段动作与景别也必须错开。公众号封面同样要求主体/构图/色调与最近几篇明显不同。
- 渲染分段用 `--frames=start-end`，concat 列表写 Windows 路径；清理前确保渲染父脚本进程已结束。
- `cover-ab.py` 的 `select=eq(n\,30)` 在 Remotion 精简版 ffmpeg 报错，改用 `ffmpeg -ss <时间点> -frames:v 1` 抽帧。

## 博客与发布

- 启动/构建只用 `pnpm docs:dev` / `pnpm docs:build`，严禁 `docs:clean-dev`（会跳过 prepare-reading，破坏 /reading/ 与搜索）。
- 首页保持原样式不加配图；文章配图放 title 后、大小和谐；存量文章批量补齐封面图。
- 不 commit / push，改 README、client.ts、sidebar.ts、theme.ts 评论配置、Waline 组件、optimize-cover.py、prepare-blog.mjs 等保护文件前必须确认。
