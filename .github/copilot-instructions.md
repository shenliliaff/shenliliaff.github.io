# fengsKB 项目约定

- 使用中文交流。项目是个人 VuePress 博客；不要读取、上传或混入公司资料及凭据。
- 统一规则真相源位于 `.agents/rules/`（`00-core-safety.md`、`10-editorial-and-hot.md`、`20-video-and-delivery.md`）；博客任务可同时参考 [Jarvis 知识与操作边界](jarvis/knowledge.md)。历史记忆仅是线索，不是当前事实或执行授权。
- 默认只读检查。写文章、改文件、构建需要用户明确要求；commit、push、安装依赖、启用自动化需要分别明确授权。任务模板中的发布步骤不构成授权。
- 工作根目录是当前博客仓库，禁止照搬旧机器绝对路径。执行前检查 Git 状态，保护已有修改；不要自动 pull、stash、reset、清理或合并用户改动。
- 不使用 git add -A；获准提交时仅暂存本任务明确产物。推送 main 会触发现有部署，push 成功不代表网站部署成功。
- 不绕过终端防护、删除拦截、TLS/SSH 校验或公司策略；不读取凭据库、浏览器登录态或环境变量全集。秘密由用户在获准的凭据机制中配置。
- frontmatter 使用 title、date、writtenAt、category；writtenAt 为带引号的 HH:MM。不得添加 time 或 order，不按文件 mtime 排序，不改历史文章 frontmatter。
- 内容先核查后写作。关键数字必须有实际访问的来源支持；无法访问、无法核实和未执行的步骤必须如实说明，不编造来源或成功结果。
- 博客新封面只引用 WebP；没有可用且获准的图片工具时报告阻塞，不假装生成，不自行安装服务。公众号 PNG 封面单独按 [wechat-editor](skills/wechat-editor/SKILL.md) 选择生成方式。
- 不手改生成的文章索引。构建会修改生成物，不属于只读检查。禁止以 docs:clean-dev 替代完整准备流程。
- 自动任务不代表无人值守权限；项目指令不是安全沙箱，不更改全局工具审批、不启用全部自动允许。
- 小红书竖屏视频生成遵循 `.github/skills/xhs-video-generator/SKILL.md`：成片命名统一为 `video/out/yyyy-mm-dd-xhs-<slug>.mp4`（取材料源日期），收集与使用的素材/验收图片**最多 10 张**（不多提供、不多使用），**所有素材与成片必须无水印**（发现水印/角标直接淘汰替换），大体积音视频由 `video/.gitignore` 排除不推送。