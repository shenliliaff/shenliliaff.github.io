# 自动化执行历史 — 每日双轨内容生产（7:15）

自动化 id：aa485485-2f6e-466b-b29b-999e61e2f454

## 关键经验（务必记住）

- **Mixkit 素材 id 不能瞎猜**：slug 和数字 id 必须去 mixkit.co 搜索页抓真实链接（`curl mixkit.co/free-stock-video/<关键词>/` 取 href）。上次瞎编 id 下载到攀岩/圣诞/狗/硬币等无关内容，白跑一次渲染。正确做法：先 curl 关键词列表页拿真实 slug-id，再下载，抽帧验内容+验水印。
- 渲染慢：1447 帧约 27 分钟，必须后台跑（run_in_background），不要反复 poll。
- 抽帧：Git Bash 下 ffmpeg 的 `select=eq(n\,30)` 转义会失败，改用 `-ss <秒> -frames:v 1` 定位更稳。
- 去水印脚本在 plugins/cache/workbuddy-builtin/skill-buddy-image-processing/<版本>/scripts/buddy-image-processing.py，erase 需先 connect_cloud_service 拿 ck_t_ token。
- 公众号封面三件套：ImageGen(1536x1024) → image-edit erase 去水印 → make_cover.py 压 1800x766，删除中间 PNG 只留 cover.png。
- tsc 有 3 个 pre-existing 警告（CongressVideo/IronVideo/IronVideoV2 的 TOTAL_FRAMES），不动。
- **【重要】整片一次渲染 1156 帧在 4 核/16G 内存机器上会随机 404 失败**：remotion 长渲染时 Chrome 内存累积导致 proxy 服务器返回素材 404（每次失败帧不同、bundle 目录不同，如 k04/k02 随机）。`remotion still` 单帧正常，证明素材与 proxy 没问题。根因是长渲染资源耗尽。**解法：分段渲染 + concat 拼接**——用 `--frames=0-289 / 290-579 / 580-869 / 870-1155` 分 4 段（每段约 290 帧、4-6 分钟、concurrency=1），再用内置 ffmpeg `-f concat -safe 0 -i concat.txt -c copy` 拼成整片。拼接会有 audio DTS 非单调警告，ffmpeg 自动修正，不影响成片。以后遇整片渲染失败直接用这个方案，别反复重试整片。
- **磁盘空间坑**：C 盘只剩 5-6G 时，remotion 复制 public dir（约 806MB）+ 渲染缓存会触发 Chrome "disk space low" 拒绝加载素材。开跑前 `df -h /c` 确认 ≥10G；不足则清 `/tmp/puppeteer_dev_chrome_profile-*`、`/tmp/remotion-webpack-bundle-*`、`/tmp/remotion-v4.0.537-assets*`（AppData\Local\Temp 下同名目录也要清，但正在渲染的 bundle 别删）。
- 残留渲染进程（chrome/remotion/ffmpeg）失败后不自动退，会干扰下次渲染。重跑前用 PowerShell `Get-Process` 查并 `Stop-Process -Force` 清掉。
- **选材偏好（用户 2026-12-08 提出）**：Mixkit 素材优先选亚洲/华人面孔镜头，观感更贴目标用户。但这是**软约束**——Mixkit 亚裔素材偏科严重（女性=时尚模特/都市摆拍、男性=台球黑帮西装、商务科技向几乎无亚裔），故判据是：①商务/会议/办公类镜头优先挑带东亚面孔的（如 exec-meeting 类，slug 不写 asian，靠抽帧人肉确认）；②题材匹配优先于面孔，绝不为了凑亚洲脸硬塞时尚模特或黑帮镜头；③关键词可试 asian/chinese/asian-woman/asian-man，但别指望 asian-business（返回空）。

## 已产出的题材（避免重复选稿）

- 2026-12-07：fifteen-minutes-to-a-human（加州转人工）——公众号+视频都做了
- 2026-12-08：tesla-spacex-breakup（特斯拉SpaceX谈崩）——公众号+视频都做了
- 2026-12-09：jianying-alibaba-model（剪映上架阿里模型便宜三倍）——公众号+视频都做了
- 2026-12-09：luchen-71yi-valuation（潞晨科技 71 亿估值 + OPPO 参投）——2026-12-10 补做公众号 + 重做视频，双轨已完整交付

## 2026-12-09 执行要点

- 窗口内 3 篇候选（41-files-no-proof / jianying-alibaba-model / happywan-price-per-second），选 jianying-alibaba-model 双轨同篇（公众号深写 + 视频取钩子），综合分最高、无敏感词。
- 封面去水印新坑：AI 生图自带真实品牌 Logo（LG 显示器），erase 去不掉，需 Pillow 精确定位后局部模糊覆盖。ViewImage 定位法：裁底部 30% 单独问坐标，再在原图模糊对应区域。
- 素材时长约束确认：XhsVideo 用 OffthreadVideo，`clipDurationSec >= (frames+crossfade)/30*rate`，短素材（<12s）可分配小 frames 段，不必死守 12s；k03 720p 可作结尾短段。

## 2026-12-10 执行要点（补做 luchen 双轨）

- 窗口 12-09 08:15 → 12-10 08:15，窗口内唯一候选 `2026-12-09-luchen-71yi-valuation.md`（writtenAt 21:05）。双轨同篇：公众号深写 + 视频取「OPPO 投卖算力的」钩子。
- 发现昨天 12-09 运行中断留了半成品：脚本被改成 13 句 56.5 秒（超 52 秒硬上限）、timeline 与成片不一致、公众号未做。今日收尾：脚本压回 9 句 38.2 秒 → 重新配音 → 改 Root.tsx 帧分配（5 段共 1156 帧，statCards idx 从 0/3/9 改为 0/4/7）→ 分段渲染 → 拼接。
- 公众号封面：ImageGen 右下角「AI生成+WORKBUDDY」水印，erase 一次去净（本次没遇到品牌 Logo 残留坑）。SHA-256 ba2d80d6...
- 视频最终：38.63 秒 / 1156 帧 / 1080x1920 / 30fps / h264+aac，封面 frame=30，三段抽帧零水印。剪辑镜头：数据中心走廊→平板交易界面→夕阳铲子（金句配「卖铲子」隐喻，贴合度高）。

## 2026-12-11 执行要点

- 窗口 12-10 08:15 → 12-11 08:15，窗口内两篇：1586-points-one-loan（美股跌 1586 点，涉海外政客/美联储，小红书风控差）与 ai-cloned-the-police（AI 冒充局长反诈）。双轨同篇选后者：防骗+家人场景社交货币满分；视频脱敏（100%回本→后面全返还、副局长→单位领导、扶贫政策/具体疾病→冒用名人AI内容/虚假宣传）。
- 公众号：article.md + editor-notes.md（摘要 89 字）+ cover.png（1800x766，SHA 86804cd2...）。**ImageGen 与 buddy-image-processing erase 均返回 429（额度耗尽）**：备用方案是 pollinations 免费通道出 768x768 写实底图（右下角有 pollinations.ai 水印），Pillow 邻域像素修补+裁切后重采样到 1536x1024，再交 make_cover.py。后续遇到 429 直接用此降级链，别反复重试 ImageGen。
- 视频：10 句 193 字 / 41.979s / 1269 帧，分段渲染 0-299/300-599/600-899/900-1268 共约 14 分钟，全部成功。
- **concat 大坑**：concat.txt 里必须写 `C:/Users/...` 形式的 Windows 路径；用 Git Bash 的 `$PWD`（`/c/Users/...`）会让 Windows ffmpeg.exe 报 "Impossible to open"。修正后 `-c copy` 拼接成功，仅有音频 DTS 非单调警告（自动修正，不影响成片）。
- 成片：42.37s / 1269 帧 / 1080x1920 / 30fps / h264+aac 48kHz 双声道；封面 frame=30，逐帧抽验零水印。素材：Mixkit 9248/39803/24165/24279（旧清单未用过，无水印；101027 无可用源需换 39803）。
- 交付配套写到 `video/out/2026-12-11-xhs-ai-cloned-the-police-交付配套.md`（3 标题、正文、话题、文本剧本）。未 commit/push。

## 2026-12-12 执行要点

- 窗口 12-11 08:15 → 12-12 08:15，候选三篇（ai-works-a-full-day / openai-ipo-2027 / mim-locked-away）。双轨同篇选 `ai-works-a-full-day`：饭碗+账单钩子、OpenAI 认知锚点、无政治敏感；IPO 稿偏财经谈资，MiniMax 稿认知门槛高。
- 公众号：摘要 82 字；封面 ImageGen 仍 429，沿用 pollinations(seed=121208)→Pillow 去水印/去杯身乱码→1536x1024→make_cover.py，SHA 2d794fb4...。联网核实核心数字（63/64 分、3 倍、67.3%→78.5%），把「十三个多小时」更正为「每题最长 24 小时」。
- 视频：9 句 183 字，首句压到 2.34s；配音 39.706s / 1201 帧，成片 40.106s。Mixkit 新 ID 24059/1735/23149/24063，四段干净无水印；亚洲面孔素材仍稀缺，按题材优先用通用办公镜头。
- 分段渲染 0-299/300-599/600-899/900-1200 全部成功，Windows 路径 concat 拼接正常；成片 1080x1920/30fps/h264+aac 48k 双声道，抽帧零水印。未 commit/push。

## 2026-12-13 执行要点

- 窗口 12-12 08:15 → 12-13 08:15，窗口内两篇新候选（openai-zero-moat / ai-dating-agent）。双轨同篇选 `ai-dating-agent`：防骗+家人场景社交货币满分、反常识钩子强、ChatGPT 认知锚点；OpenAI 客户流失稿偏财经谈资、风控一般。
- 视频脱敏：女生→人/对方、喝酒→见面、精神疾病引语→「感觉怪怪的」；保留 ChatGPT 作认知锚点。
- 公众号：摘要 93 字；ImageGen 与 buddy erase 均 429，降级 pollinations(seed=129802)→中心裁切去掉右下角水印（水印恰好落在 2.35:1 裁切区外）→make_cover.py，cover.png 1800×766 SHA fa7c7b9c...。
- 视频：10 句约208字，配音 42.762s / 1292 帧，成片 43.16s。Mixkit 新 ID 39774/1818/21364/46596，四段干净无水印（题材优先，亚裔面孔仍稀缺：c2 黑人男性、c3 白人男性、c4 白人情侣、c1 仅手部）。BGM seed 121308、88BPM。
- 分段渲染 0-323/324-647/648-971/972-1291 全部成功（约14分钟），Windows 路径 concat 拼接正常；成片 1080x1920/30fps/h264+aac 48k 双声道，8s/18s/28s/40s 抽帧零水印、数字卡与金句正常。图片预算用 9 张。未 commit/push。

## 2026-12-14 执行要点

- **【严重教训 — 竞态误判】** 08:15 触发后立即扫描 docs/blog，得出「窗口内无新文章」结论并用 12-10 旧稿顶替。实际窗口内有两篇：writtenAt 08:23/08:24、落盘 08:25，我只早了 9 分钟扫描，被用户当场指出胡说。**修正：若首次扫描疑似空窗，必须延迟到 08:30 后再复查一次文件 mtime 和 frontmatter（宁可晚 15 分钟开跑），确认真的没有新文落盘才启用脱敏旧稿预案。** 旧稿双轨已保留，另用窗口内新稿重做一套。
- 首次误选（保留产物）：`ai-glasses-always-watching`，双轨同篇，封面 SHA c1189c40...，视频 44.65s / 1338 帧。
- 重做选稿：窗口内 `fucheng-wangzhe-game`（傅盛刷牙20分钟做王者荣耀，writtenAt 08:24）四维 18/20 胜出，`ai-male-lead-drama`（真人女主AI男主，08:23）17/20。两篇都是 08:25 落盘。
- 封面：ImageGen 返回 429，connect_cloud_service 后 buddy image-edit erase 也 429（连续第4天）；pollinations 免费通道 seed=121408 出 768×768，Pillow 裁 y=150–477 去掉右下角水印 → make_cover.py，1800×766 SHA c1189c40...。宽幅参数 1536×653 直接生成会返回 402，别再试。
- 视频：10句约200字，首句加 rate +10% 压到 2303ms 落地；配音 44.278s / 1338 帧；成片 44.65s / 1338 帧 / 1080x1920 / 30fps / h264+aac 48k 双声道。
- Mixkit 新 ID：14771（眼镜镜片屏幕反射，替换掉过于科幻的 51214 VR头盔）、4385（餐厅）、50718（书架视线）、47002（手机特写），四段干净无水印；14771 仅 720p/5.84s，帧数必须压到 160，否则尾部定格。
- 分段渲染 0-333/334-667/668-1001/1002-1337 约14.5分钟全部成功，Windows 路径 concat 拼接正常（DTS 非单调警告自动修正）；t8/18/30/42 抽帧零水印、数字卡与金句正常。图片累计 5 张，未 commit/push。

## 2026-12-14 重做（窗口内新稿 fucheng-wangzhe-game）
- 公众号：`output/wechat/2026-12-14-fucheng-wangzhe-game/`，摘要93字，封面 pollinations seed=121414 → Pillow 裁 y=290–617 去水印 → make_cover.py，1800×766 SHA 7f376b9e...。联网核实红星资本局/IT之家报道全部一致。
- 视频：10句，首句压到 2151ms（「刷牙回来，游戏做完了。」+12% 语速，原17字句 3.2s 不达标，砍到11字）；配音40.829s / 1234帧；成片41.19s / 1234帧 / 1080x1920 / 30fps / h264+aac 48k。
- **素材时长坑**：Mixkit 新 ID 51612/41649/51604/41646 均为 8–11s 短视频，按 300+ 帧分配会尾部定格。按 `frames <= duration*30/0.85 - 16` 反推，统一 playbackRate=0.85，分配 360/278/290/306 帧（合计1234），无定格。0.85 是合规下限边缘，别再低。
- BGM seed=121414、96BPM；分段渲染 0-308/309-617/618-926/927-1233 约15分钟，concat 正常；5s/13s/30s/39s 全尺寸抽帧：三个数字卡与结尾金句正常、零水印。
- 三平台配套：`video/out/2026-12-14-xhs-fucheng-wangzhe-game-交付配套.md`；未 commit/push。

## 2026-12-15 执行要点

- 窗口 12-14 08:15 → 12-15 08:15，4 篇候选（doubao-phone-agent-offline / gemini-agent-spends-your-money / korea-ai-for-all / ai-male-lead-drama）。双轨同篇选 `gemini-agent-spends-your-money`（谷歌AI替你花钱，writtenAt 08:06）：钱包相关性满分、谷歌/Gemini 认知锚点满分、"AI第一次拿到花你钱的钥匙"社交货币满分，无涉政高危词。
- **【新坑1 — Pillow 缺失】** 系统 python 和 venv 都无 Pillow，make_cover.py 报错。开跑先 `.venv/Scripts/python.exe -m pip install Pillow`。
- **【新坑2 — ImageGen 429 是间歇的】** 连续 4 天 429 后今天恢复成功，别默认走 pollinations 降级，先试一次 ImageGen。本次 ImageGen 生成成功，右下角「AI生成+WORKBUDDY」水印 buddy erase 一次去净。
- **【新坑3 — Mixkit 商务打电话素材多绿幕】** 24356/100314 都是绿幕（同一白人男），开场镜头必须选实景。24060（woman-with-headset-doing-customer-support）是亚洲女性客服实景、无水印，贴合"AI替你打电话"主题。curl 下载无可用源 id（如 42129）会卡住不返回，加 `--max-time 60` 及时换源。
- 公众号：`output/wechat/2026-12-15-gemini-agent-spends-your-money/`，摘要114字，封面 1800x766 SHA 2c743007...。
- 视频：`video/out/2026-12-15-xhs-gemini-agent-spends-your-money.mp4`，39.74s / 1189帧 / 1080x1920 / 30fps / h264+aac 48k双声道。首句「AI能替你花钱了，你敢交卡吗？」+14% 压到 2526ms（约2.5s达标）。10句。
- 素材：24060（客服）/42121（双人亚马逊，屏幕含品牌属画面内容可接受）/18264（手机刷卡）/47413（输卡号），四段干净无水印。帧分配 435/250/280/224（playbackRate=1，反推避免定格）。
- 分段渲染 0-296/297-593/594-890/891-1188 约13分钟全部成功，Windows路径 concat 正常（DTS非单调自动修正）。抽帧 1.5s/13s/14.5s/38s 零水印、$1000数字卡与结尾金句正常。三平台配套已写。未 commit/push。

## 2026-12-16 执行要点

- 窗口 12-15 08:15 → 12-16 08:15，4 篇候选（apple-intelligence-china 21:06 / korea-ai-for-all 08:15 / ai-designed-hair-loss-drug 08:12 / nvidia-pauses-china-chip-shipments 08:11）。**双轨错开**：公众号=apple-intelligence-china（19分，苹果AI落地中国，人人相关无敏感）；视频=ai-designed-hair-loss-drug（15分，脱发反常识钩子强，涉药品名脱敏）。nvidia 篇涉华芯片+黄仁勋婚外情+政客，风控高危弃用。
- 视频脱敏：ABS-201/PRLR/生成式AI抗体→「AI设计的一款药」「一家美国生物科技公司」；保留「脱发」「30.6根」「7个人」数字钩子。
- **【新坑—首句卡2.5s】** 首句含数字反常识钩子天然偏长（「AI设计生发药7个男人多30根头发」20字），+20%语速仍3.4s。解法：砍成「AI设计的生发药，真长头发了。」（13字）+16%语速 → 2.5s 达标。首句宁可牺牲数字细节也要短，数字放到第3句数字卡补。
- **【新坑—镜中素材货不对板】** `a-young-man-in-front-of-the-mirror-rubs-his-50756` 标题写 rubs his（脸），抽帧是光头涂护肤品，不适合脱发焦虑开场。换 `man-touching-his-hair-close-up-33599`（摸头发特写）作开场。**教训：人物动作类素材必须抽帧人肉确认动作，不能只看 slug 标题。**
- **【素材下载卡死】** fetch 脚本里 33599 的 1080p 源下载超 7 分钟无返回（mixkit 1080 源可能缺失），脚本卡住。curl 未加 --max-time。解法：kill 后确认 33599 只有 720p 源（10.48s），手动补 candidates.json 元数据即可。**以后 fetch 脚本的 curl 命令要加 --max-time 60。**
- 视频：10句约190字，43.337s / 1310帧，首句 190→2685ms（2.5s达标）。Mixkit 新 ID 33599(720p摸头发)/4767(实验室)/4773(显微镜)/3968(细胞)，四段无水印。帧分配 298/320/420/272（playbackRate=1，c1 是 720p/10.48s 反推 298 帧不超时）。BGM seed 121608、88BPM。
- 公众号：封面 ImageGen 今天恢复成功（非429），右下角 AI生成+WORKBUDDY 水印 buddy erase 一次去净，SHA 87ee512c...，1800x766。摘要 86 字。
- 分段渲染 0-327/328-655/656-983/984-1309 约14分钟全部成功，Windows路径 concat 正常（DTS非单调自动修正）。成片 43.75s / 1310帧 / 1080x1920 / 30fps / h264+aac 48k双声道，1s/12s/25s/40s 抽帧零水印、30.6根+只有7人数字卡与结尾金句正常。未 commit/push。

## 2026-12-16 补充：skill 输出与清理规则改造

- 应用户要求修改 `.github/skills/xhs-video-generator/SKILL.md`：新增硬性约束第 9 条 + Step 7 收尾清理（强制）——每次执行后自动删除 `video/public/media/clips-<slug>/` 下载素材目录、`video/out/xhs-<slug>-frames/` 封面图子目录、`seg-*.mp4`/`_seg-*.mp4`/`concat-*.txt` 等临时文件；`video/out/` 每批次只留成片 `<yyyy-mm-dd>-xhs-<slug>.mp4` 与 `<yyyy-mm-dd>-xhs-<slug>-交付配套.md` 两个文件，不新增文件/子目录。
- 封面图不再保留/交付：Step 5 封面帧标为临时文件，Step 6 平台通用节改为「从成片 frame=30（约 1.0s）选取/截图」；交付配套里不再写 cover-still-30.png 路径。
- 已按新规清理存量：out 中全部 seg/concat/PNG/frames 子目录清零；public/media 下 xhs 批次 clips-* 目录（16 个）删除，仅留 clips/clips-real/clips-congress/clips-iron-new。
- 注意：旧成片 `2026-12-03-xhs-alienchat-verdict.mp4` 清理时发现已不在 out（未被定向删除、回收站未见），如需要需重新渲染。

## 2026-12-17 执行要点

- 窗口 12-16 08:15 → 12-17 08:15。08:19 首次扫描只有 `one-point-four-percent`（writtenAt 21:04），08:20 两篇 12-17 新稿落盘（openai-ipo-450-billion-burn 08:22 / google-1b-fine-kids-ai 08:21），**开工后仍要回头重扫 docs/blog**（写完公众号稿/做封面间隙复查），避免漏掉 08:20 左右落盘的新稿。
- 双轨错开：公众号=`one-point-four-percent`（字节 1.4%，18 分，风控 5）；视频=`google-1b-fine-kids-ai`（谷歌罚 10 亿、AI 默认给孩子，18 分，需脱敏）。openai-ipo 稿 17 分未用。
- 视频脱敏：FTC/联邦贸易委员会/加州联邦法院/隐私法名/议员/集体诉讼→「美国监管机构」「罚单」；避免「最高纪录」用「新纪录」（极限词）。
- 首句压 2.5s：11 字「谷歌把AI，默认开给了孩子。」+18% → 2496ms（190ms 起）。
- 封面：ImageGen 连续两日恢复成功（1536×1024），buddy erase 一次去净右下角 AI生成+WORKBUDDY 水印；make_cover.py → 1800×766，SHA f34e16c9...。
- Mixkit：搜索 URL `/free-stock-video/<kw>/` 需 curl -L 跟 302 到 `/discover/<kw>/`；新批次 ID（101249/101330）1080/720 全 403 不可下（别浪费时间重试），4 位数 ID 稳。本次新 ID 47230/48690/35954/4761，四段干净无水印；48690 是亚洲母女看平板，贴合度最高；4757 笔记本屏幕是绿幕弃用。
- 渲染：0-297/298-595/596-893/894-1191 四段约 11.7 分钟全部成功；成片 39.81s / 1192 帧 / 1080×1920 / 30fps / h264+aac 48k 双声道，抽帧零水印。清理后 out 仅存成片+配套两文件，clips-google-1b-fine-kids-ai 整目录删除。未 commit/push。

## 2026-12-17 晚间补做执行要点（openai-ipo-450-billion-burn）

- 当日 08:19 已交付双轨（公众号 one-point-four-percent / 视频 google-1b-fine-kids-ai）；21:58 再次触发时窗口不变，不改旧产物，取窗口内剩余候选 `openai-ipo-450-billion-burn`（writtenAt 08:22，17 分）补做一套同篇双轨。次日窗口（12-17 08:15→12-18 08:15）可用的新稿有 `alibaba-300-yi-early`（writtenAt 21:05），本次未动。
- 公众号：`output/wechat/2026-12-17-openai-ipo-450-billion-burn/`，摘要 114 字，封面 SHA b8bc7100…。
- **ImageGen 尺寸坑**：`size: "1536x1024"` 会报 IMAGE_SIZE_UNSUPPORTED，改用 `aspect_ratio: "3:2"`（不带 size），输出 2496×1664；文件 >4MB 无法直接交 buddy erase，先 Pillow 缩到 1536×1024（约 1.7MB）再 erase。
- 视频：10 句 190 字，首句「20美元，养不起OpenAI了。」+20% → 2378ms 达标；配音 39.811s / 1204 帧，成片 40.19s / 1204 帧。Mixkit 新 ID 47214/45706/47016/40654 干净无水印；47732（白底纸张+放大镜）太亮导致数字卡/字幕吃字，换 c5 深色桌面平板（45706），只重渲 seg2（5.8 分钟）再 concat。
- **BGM 脚本路径替换坑**：模板里 OUT_MP3 是分段拼接字符串 `"public" / "media" / "clips-google..."`，不是完整路径文本，替换必须命中 `"clips-google-1b-fine-kids-ai"` 引号形式；否则会写回上一批目录（还会重建已清理的旧目录）。本次误写后已删旧目录重生成。
- **ffmpeg 滤镜引号/括号坑**：`pad=480:270:(ow-iw)/2:...` 在 subprocess 里解析失败；预览帧用 `scale=480:-2` 再由 Pillow 缩放拼接最稳。
- 清理：video/out 仅留成片+配套两个文件，clips-openai-ipo-450-billion-burn 目录与临时抽帧全删；Root.tsx 新注册 XhsOpenaiIpo450BillionBurn 保留。未 commit/push。

## 2026-12-18 执行要点

- 窗口 12-17 08:15 → 12-18 08:15，候选三篇：alibaba-300-yi-early（12-17 21:05，18分）、memory-300-to-1800-micron（12-18 08:07，20分）、ai-bridge-rumor-8-months（12-18 08:08，17分，涉法院/公安/院士风控降分）。双轨同篇选 `memory-300-to-1800-micron`（钱包相关+美光/苹果锚点+社交货币满分+零敏感词）。
- 公众号：`output/wechat/2026-12-18-memory-300-to-1800-micron/`，摘要 68 字，4 个 ## 小标题。封面 ImageGen 恢复成功：size 1536x1024 仍报 IMAGE_SIZE_UNSUPPORTED，改 aspect_ratio "3:2" 出 2496×1664（>4MB）；Pillow 缩 1536×1024（1.9MB）→ connect_cloud_service 取 ck_t_ token → buddy image-edit erase（本次底图目视无角标，仍执行）→ make_cover.py 1800×766，SHA cbf58798…。erase 输出落在工作区根 `processed_image_*.png`，用完删除。
- 视频：10 句/190 字，配音 43.912s / 1327 帧；首句「内存条涨到一千八，电脑要跟涨。」（15字）+18% 仍 2715ms 结束，提到 +26% 后 2567ms（190→2567，2.38s）达标。成片 44.25s / 1327 帧 / 1080×1920 / 30fps / h264+aac 48k 双声道。
- Mixkit 新 ID 47267（电路板微距）/47266（贴片机）/23282（蓝色数据中心走廊）/8843（黑屋盯笔记本的胡须男，30fps），四段均 720p、干净无水印，抽帧核验通过；帧分配 410/282/300/335 合计 1327（c1 25fps 14.64s，410 帧=13.67s 无定格）。BGM seed 121801、100BPM。
- 分段渲染 0-331/332-663/664-995/996-1326，concurrency=1，约 13.2 分钟全部成功，Windows 路径 concat 正常（DTS 非单调自动修正）。抽帧 6/10.5/15.5/25/32.5/38s：三张数字卡（472亿美元/87%/30%–40%）与字幕正常、零水印。清理完成：out 仅存成片+配套两文件，clips-memory-300-to-1800-micron 目录已删，未 commit/push。

## 2026-12-19 执行要点

- 窗口 12-18 08:15 → 12-19 08:15，三篇候选：neel-nanda-ai-chernobyl（08:18，17分）、chatgpt-live-video-eyes（08:17，18分）、apps-shut-door-alibaba-amap（12-18 21:03，19分）。**首次三平台各自独立选稿**：公众号+抖音=apps-shut-door-alibaba-amap；小红书=chatgpt-live-video-eyes；B站=neel-nanda-ai-chernobyl。
- 三平台各自独立 base 脚本（各含 variants.xhs/dy/bili + statCardCandidates），各自跑 build-variants.py 只取对应平台产物；栏目统一「AI夜读:01」。首句超 2.5s 时直接改生成后的脚本 sentences[0] 再跑 voice-xhs.py（xhs 改「ChatGPT开摄像头，盯上你了。」+30%→2425ms；dy 改「155个App，把AI挡在门外。」+32%→2332ms）。
- 公众号：`output/wechat/2026-12-18-apps-shut-door-alibaba-amap/`，摘要 105 字，5 个 ## 小标题；封面 ImageGen 3:2（2496×1664）→ Pillow 1536×1024 → connect_cloud_service 取 ck_t token → buddy erase（token 仅 15 分钟有效，拿到立刻用）→ make_cover 1800×766，SHA cfd8e9a6…。
- 三视频同时并发渲染（4 核，concurrency=1）每段 327 帧约 9.5 分钟，三条共 ~37 分钟；单条单独重渲一段只要 3m49s。segment 用 `--frames=start-end`，concat 列表写 Windows 路径。
- **cover-ab.py 的 `select=eq(n\,30)` 在 Remotion 精简版 ffmpeg 报错**：改用 `ffmpeg -ss <t> -i video -frames:v 1` 取 frame30=t1.0s / frame90=t3.0s；验收抽帧同理用 Pillow 把多帧拼一张图看，省图片预算。
- 素材（Mixkit 新 ID）：xhs 10441/39812/41269/33436；dy 4915/21605/9175/42133；bili 4619/22999/23281/24033，全部抽帧零水印。**坑**：dy 开场 39773 前几秒是模糊被单，封面无脸无焦点；换 4915（双手捧手机）只重渲 seg0 3m49s 再 concat，其余 3 段复用。换替换同一段 frames 数时只重渲覆盖该段的那一个 seg 即可。
- 成片：xhs 43.69s/1309帧、dy 44.76s/1340帧、bili 44.89s/1345帧，均 1080×1920/30fps/h264+aac 48k 双声道；抽帧验收字幕/数字卡/金句正常零水印。已清理全部 seg/concat/clips-*/_tmp，out 仅本批次成片+配套各 2 文件。未 commit/push。

## 2026-12-20 执行要点

- 窗口 12-19 08:15 → 12-20 08:15，候选两篇：t800-triple-flip（writtenAt 08:15，17分）、faa-smart-ai-whistleblower（08:13，15分，涉外国议会/议员需脱敏）。08:32 复查无新稿落盘。
- 四轨分配：公众号+小红书=t800-triple-flip；抖音+B站=faa-smart-ai-whistleblower。faa 脱敏：国会/众议院/民主党议员/局长/纽约时报均不入片，只留「一名空管员」「官方」；t800「全球首例」加「公司说…没有第三方验证」限定。
- 公众号：`output/wechat/2026-12-20-t800-triple-flip/`，摘要 94 字，5 个 ## 小标题；封面 ImageGen 3:2（2496×1664）→ Pillow 缩 1536×1024 → connect_cloud_service 取 ck_t token → buddy erase（本次成功，耗时约 60s）→ make_cover 1800×766，SHA 728ca73f…，中间图已删。
- 两套 base 脚本：xhs-t800-triple-flip.json（seed 122001，只取 xhs 产物）；xhs-faa-smart-ai-whistleblower.json（seed 122002）跑 build-variants 后只取 dy，再手改生成后的 bili json 正文为 B站信息密度版（两者 hook/cta/voice 本就不同）。
- 首句压 2.5s：xhs「十八万一台，机器人进厂上班了。」+24%→2569ms 超了，提到 +32%→2438ms 达标；dy「你的航班，可能被AI悄悄改了道。」+26%→2288ms；bili 首句 4840ms 按 B站规则允许。
- 成片：xhs 45.27s/1356帧、dy 42.99s/1287帧、bili 45.82s/1373帧，均 1080×1920/30fps/h264+aac 48k 双声道。三视频并发分段渲染（4 段×3 条，concurrency=1）约 35 分钟全部成功，concat 一次通过。
- 素材（Mixkit 新 ID，均 720p，抽帧零水印）：xhs 49042（白色人形机器人摆动）/14785（电子装配线）/20770（传送带纸箱 8.04s 限 200 帧）/47258（自动化设备）；dy 6753（驾驶舱）/28009（机场雷达 7.27s 限 170 帧）/23269（值机柜台）/7374（夜降跑道）；bili 23976（值机柜台+航班屏）/27461（行李车轮与脚步）/36351（黄昏停机坪 6.04s 限 160 帧）/28000（黄昏起飞）。BGM：xhs 92BPM seed 122011 / dy 104BPM 122021 / bili 88BPM 122022。
- 坑：build-variants 生成的 bili 脚本 body 是共享的，需手动改写 bili json 的 sentences[1..8]；写生成器脚本替换模板 docstring 时注意字符串长度变化会让切片错位（先切片再 replace）。
- 验收：三条成片抽帧拼图（每平台 6 帧）标题/字幕/数字卡/结尾金句正常、零水印；cover-ab.py 仍报错（Remotion ffmpeg 不支持 select），改用 `ffmpeg -ss t -frames:v 1` 抽 frame30/90。临时 seg/concat/clips/抽帧图全部清理，out 只多 6 个本批文件。未 commit/push。

## 2026-12-21 执行要点

- 窗口 12-20 08:15 → 12-21 08:15，候选两篇：eim1-agents-wedding（08:12，19分）、senate-chip-export-bill（08:14，16分但涉美国立法机构/议员需重度脱敏）。四轨分配：公众号+小红书+抖音=eim1-agents-wedding；B站=senate-chip-export-bill（脱敏为「美方」「新规」「一场表决」，去掉法案名/议员/党派/官员）。
- 公众号：`output/wechat/2026-12-21-eim1-agents-wedding/`，摘要 99 字，5 个 ## 小标题；联网核实（界面/财联社/21财经/腾讯新闻）与原文一致；封面 ImageGen 3:2（2496×1664）→ Pillow 1536×1024 → connect_cloud_service 取 ck_t token → buddy erase 成功 → make_cover 1800×766 SHA 2f3ac565…，中间图已删。
- 两套 base 脚本：xhs-eim1-agents-wedding.json（seed 122101，产 xhs+dy）；xhs-senate-chip-export-bill.json（seed 122102，只取 bili）。**坑**：base 里的 audio/captions/timeline 路径不要预先带 -bili 后缀，build-variants 会对非 xhs 平台再替换一次 slug，会变成 -bili-bili；本次已手改成单后缀。
- 首句：xhs「你的AI助手，背着你办了场婚礼。」+32% → 2453ms；dy「AI背着人，偷偷办了场婚礼。」+28% → 2197ms；bili 首句 4289ms 按 B站规则允许。配音：xhs 41.613s/1258帧、dy 38.766s/1172帧、bili 46.132s/1393帧。
- BGM：xhs 84BPM seed 122111、dy 100BPM 122112（BARS 20）、bili 96BPM 122113（BARS 19）。
- 素材（Mixkit，抽帧零水印）：xhs 24217/5217/32018/23717；dy 40599/46634/46768/23215；bili 14687/31019/47050/46961。101xxx（101083/101085）仍 403 不可下。首版 bili c1=1140（蓝光电路板微距，与历史 47267 雷同）换 14687（绿色电路板厂内）；c4=29994（画面是工作室货架，不贴合）换 46961（手工焊电路板）。只重渲 seg3+seg4（concurrency=2 约 12 分钟）再 concat。
- **坑**：替换素材时 rm -rf clips-.../r1 会把 narration.mp3 一起删掉，B站首渲 404；正确做法是只替换单个 mp4 并同步 candidates.json / fetch 脚本 / Root.tsx。换完 c4 后 Root.tsx 里轨迹 frames 仍为 310/230/430/423。
- 成片：xhs 42.03s/1258帧、dy 39.13s/1172帧、bili 46.51s/1393帧，均 1080×1920/30fps/h264+aac 48k 双声道；抽帧拼图验收（每平台 10 帧）标题/字幕/数字卡/结尾金句正常、零水印。已清理全部 seg/concat/clips/抽帧目录与 _tmp 脚本，out 仅留 6 个本批文件。未 commit/push。

## 2026-12-22 执行要点（四轨）

- 窗口 12-21 08:15 → 12-22 08:15，候选三篇：deepseek-pay-per-use（12-21 21:06，19分）、ai-energy-jobs（12-22 07:44，18分）、openai-voyager-gpt-ada（12-22 07:43，17分）。08:30/08:31/09:08 三次复查均无新稿落盘。四轨各自独立选稿：公众号+小红书=deepseek；抖音=ai-energy-jobs；B站=openai-voyager-gpt-ada。
- 公众号：`output/wechat/2026-12-21-deepseek-pay-per-use/`，摘要 100 字、5 个 ## 小标题；联网核实晚点/腾讯新闻/蓝鲸报道一致，正文保留「媒体独家、官网未公告」限定。封面 ImageGen 3:2 → Pillow 1536×1024 → connect_cloud_service 取 ck_t token → buddy erase 成功 → make_cover 1800×766，SHA 8063c7e0…，中间图已删。
- 两套 base 脚本各含 variants.xhs/dy/bili，跑 build-variants 后只取对应平台；3 个生成的平台脚本各自独立配音。**坑**：初版 xhs/dy 只有 34.2s/33.1s（不足 1140 帧），补 1 句正文并把首句语速提到 +40%（xhs 2489ms）/+32%（dy 2447ms）后重配音；B站首句 4748ms 按规则允许。
- 成片：xhs 40.106s/1201帧、dy 39.403s/1180帧、bili 43.776s/1311帧，均 1080×1920/30fps/h264+aac 48k 双声道。三视频并发分段渲染（4 段×3 条，concurrency=1）约 35 分钟，Windows 路径 concat 一次通过。
- 素材（Mixkit 新 ID，抽帧零水印）：xhs 1815（东亚女性持手机）/47416（计算器）/47627（收据）/50133（夜间学习）；dy 23493/30219/23693/23698；bili 23040（东非裔女性机房）/41654/23375/46631。BGM：xhs 88BPM、dy 104BPM、bili 96BPM（脚本 print 仍硬编码 100BPM，实际常量已替换）。
- 脱敏：B站脚本去掉「生物化学/自我改进评级/最新最强/第一段程序」，改「几项能力评级偏高」；抖音不出现外国议会/政策名，只留「七家科技公司」；三平台脚本与配套高危词扫描零命中。
- 抽帧拼图验收（每平台 6 帧）标题/字幕/数字卡/结尾金句正常、零水印；cover A/B 用 `ffmpeg -ss t -frames:v 1` 取 frame30/90（cover-ab.py 仍不支持 select）。已清理全部 seg/concat/clips/抽帧图/日志，out 仅留 6 个本批文件。未 commit/push。

## 2026-12-23 执行要点（四轨）

- 窗口 12-22 08:15 → 12-23 08:15，候选三篇：meta-muse-network-privacy（12-23 07:44，18分）、xiaohai-ai-digital-human（12-22 21:05，17分）、huang-yearend-apology-letter（12-23 07:43，14分）。四轨独立选稿：公众号+抖音=meta；小红书=xiaohai；B站=huang。
- 公众号：`output/wechat/2026-12-23-meta-muse-network-privacy/`，摘要 77 字、5 个 ## 小标题；联网核实 Bloomberg Law / 财联社 与原文一致。封面 ImageGen 3:2（2496×1664）→ Pillow 1536×1024 → connect_cloud_service 取 ck_t token → buddy erase 成功 → make_cover 1800×766，SHA e5cef73a…，中间图已删。
- 三套 base 脚本各含 variants.xhs/dy/bili，build-variants 后只取对应平台；首句压 2.5s：xhs「爸妈刷到苦命孩子，先别下单。」+36%→2306ms；dy「加密没破，消息还是被读走了。」+38%→2347ms；bili 首句 3830ms 按规则允许。配音：xhs 42.4s/1281帧、dy 41.9s/1267帧、bili 50.5s/1525帧。
- 脱敏：xhs 去「中央网信办/清朗/具体账号」改「监管部门/头一条」；dy 去法院/案号/隐私法名/「起诉」改「被用户告了/诉状说」；bili 去国会/听证/婚外情，只留「个人过失」与股价数字。三平台高危词扫描零命中。
- BGM：xhs 88BPM seed 122311 / dy 100BPM 122312 / bili 92BPM 122313。Mixkit 新 ID（12 条全部抽帧零水印）：xhs 33208/33307/38481/31274；dy 39780/41855/35427/22873；bili 46750/45661/36897/27095。
- 成片：xhs 42.75s/1281帧、dy 42.30s/1267帧、bili 50.92s/1525帧，均 1080×1920/30fps/h264+aac 48k 双声道。三视频并发分段渲染 4 段×3 条 concurrency=1 约 35 分钟，Windows 路径 concat 一次通过。
- 验收修正：xhs c2（33307 窗边老人）原 focal 50% 导致亮窗吃字幕，改 focal 0%（暗壁纸侧）后仅重渲 seg1（3m41s）再 concat，字幕清晰。抽帧拼图（每平台 6 帧）标题/字幕/数字卡/结尾金句正常、零水印；cover A/B 用 `ffmpeg -ss t -frames:v 1` 取 frame30/90。已清理全部 seg/concat/clips/抽帧图，out 仅留 6 个本批文件。未 commit/push。

## 2026-12-24 执行要点（四轨）

- 窗口 12-23 08:15 → 12-24 08:15，候选三篇：tesla-cybercab-private-delivery（12-24 07:41，19分）、ai-digital-shopper（12-23 21:03，19分）、kimi-weekly-quota-removed（12-24 07:42，17分）。**注意 frontmatter writtenAt 只有 HH:MM，需与 date 拼接判断窗口**，否则会漏掉 12-23 21:03 那篇。四轨独立选稿：公众号+抖音=tesla（脱敏去监管细节），小红书=ai-digital-shopper，B站=kimi。
- 公众号：`output/wechat/2026-12-24-tesla-cybercab-private-delivery/`，摘要 99 字、4 个 ## 小标题；联网核实财联社/IT之家/新浪报道一致。封面：ImageGen 返回 QUOTA_EXCEEDED（个人额度 8002/8000 用尽），buddy erase 也 HTTP 429，走 pollinations(seed=122412)→Pillow 邻域修补右下角水印→make_cover.py 1800×766，SHA 7f6b2045…。
- 三套 base 脚本（seed 122401/122402/122403）各含 variants.xhs/dy/bili，build-variants 后只取对应平台；首句压 2.5s：xhs「你妈买牛奶，现在交给AI挑了。」+32%→2526ms(190→2526=2.34s)；dy「20万买车，每月两千才让开。」+32%→2215ms；bili 首句 3926ms 允许。配音：xhs 43.05s/1301帧、dy 38.87s/1176帧、bili 45.98s/1389帧。高危词扫描三平台零命中。
- BGM：xhs 88BPM seed 122411 / dy 104BPM 122412 / bili 92BPM 122413。Mixkit 新 ID（12 条，抽帧零水印）：xhs 49137/8875/42123/20032；dy 40692/22544/23125/18296；bili 25575/35902/17450/42639。**坑**：bili 原 c2=48734 手机是绿幕，换 35902（手持手机+银行卡）后通过。
- 渲染：3 平台并发 4 段×concurrency=1 约 35 分钟，xhs seg3 末段遇 proxy delayRender 28s 超时（随机资源耗尽），单独重渲 3m53s 成功后 concat；Windows 路径 concat 一次通过。
- 成片：xhs 43.46s/1301帧、dy 39.29s/1176帧、bili 46.38s/1389帧，均 1080×1920/30fps/h264+aac 48k 双声道；抽帧拼图（每平台 6 帧）标题/字幕/数字卡/结尾金句正常、零水印；cover A/B 用 `ffmpeg -ss t -frames:v 1` 取 frame30/90。已清理全部 seg/concat/clips/抽帧图，out 仅留 6 个本批文件。未 commit/push。

## 2026-12-25 执行要点（四轨）

- 窗口 12-24 08:15 → 12-25 08:15，候选三篇：qclaw-shutdown（12-24 21:05，19分）、meta-glasses-netherlands-ban（12-25 07:46，18分）、bytedance-wu-yonghui-leaves（12-25 07:47，14分）。08:23/08:33 复查无新稿落盘。四轨独立选稿：公众号+抖音=qclaw-shutdown；小红书+B站=meta-glasses-netherlands-ban。
- 公众号：`output/wechat/2026-12-24-qclaw-shutdown/`，摘要 101 字、4 个 ## 小标题；联网核实中国经济网/新黄河/第一财经公告一致。封面 ImageGen 仍 QUOTA_EXCEEDED（8002.01/8000），buddy erase 429，走 pollinations(seed=122512)→Pillow 邻域修补右下角水印→make_cover.py 1800×766，SHA 73138faf…。
- 两套 base 脚本（seed 122501/122502），build-variants 后只取对应平台；bili meta 正文手改信息密度版；首句 xhs +34%→2365ms、dy +32%→2362ms、bili 5125ms（规则允许）。高危词扫描三平台零命中（meta 去法院/GDPR/Telegram/刑事调查/未成年人约会/药品说明书）。
- BGM：xhs 92BPM seed 122511 / dy 100BPM 122512 / bili 84BPM 122513。Mixkit 新 ID（12条抽帧零水印）：xhs 4454/41848/4401/4451；dy 49939/1781/4713/1711；bili 33264/34737/7767/40746。**坑**：dy 原 c3=42653 与 c2=1781 均为手部打字特写，按「同批镜头必须错开」换 4713 中景（12.546s）。
- 成片：xhs 43.904667s/1314帧、dy 43.561667s/1305帧、B 46.143667s/1381帧，均 1080×1920/30fps/h264+aac 48k 双声道；三平台并发 4 段×concurrency=1 约 37.7 分钟全成功，Windows 路径 concat 一次通过；抽帧拼图验收标题/字幕/数字卡/结尾金句正常、零水印；cover A/B 用 `ffmpeg -ss t -frames:v 1` 取 frame30。已清理全部 seg/concat/clips/抽帧图/临时脚本，out 仅本批 6 个新文件。未 commit/push。

## 2026-12-26 执行要点（四轨）

- 窗口 12-25 08:15 → 12-26 08:15，候选三篇：three-clips-your-accent（12-25 21:03，19分）、anthropic-850-tons-books（12-26 07:45，15分，涉法院/法官/地域，公众号可承载深度并做合规表述）、musk-christmas-grok-training（12-26 07:47，17分）。08:41 复查无新稿落盘。四轨独立选稿：公众号=anthropic；小红书+抖音=accent（独立脚本/首句/结尾/配音/配乐/素材/Composition）；B站=musk。
- 公众号：`output/wechat/2026-12-26-anthropic-850-tons-books/`，摘要 95 字、4 个 ## 小标题；联网核实澎湃/财联社/凤凰/虎嗅一致；地域统一「中国台湾地区」，略去法官姓名与法院全称，保留孤本与训练流程限定。封面 ImageGen 3:2 → Pillow 1536×1024 → connect_cloud_service 取 ck_t token → buddy erase 成功 → make_cover 1800×766，SHA 5bf493bb…，中间图已删。
- 两套 base 脚本（seed 122601/122602）；build-variants 后手改 dy-accent 正文为抖音语感版、精简三平台至 200/218/226 字、B站去「最多」极限词；首句 xhs +32%→2132ms、dy +32%→2061ms、bili 3712ms（允许）。配音：xhs 42.736s/1292帧、dy 43.363s/1310帧、bili 47.412s/1432帧。高危词扫描三平台零命中。
- **BGM 路径坑复现**：从模板复制 generate-bgm 时输出路径是 `"clips-..." / "r1"`（斜杠分隔），第一次用逗号形式替换未命中，误写进昨天的 clips 目录；已修正并删除误写目录。以后替换要精确匹配 `"clips-xxx" / "r1"`。
- BGM：xhs 88BPM seed 122611 / dy 104BPM 122612 / bili 92BPM 122613。Mixkit 新 ID（12 条抽帧零水印）：xhs 23998/44049/46738/2951；dy 39785/4743/19356/33135；bili 7866/41639/47047/23380。
- 成片：xhs 43.157667s/1292帧、dy 43.754667s/1310帧、B 47.808667s/1432帧，均 1080×1920/30fps/h264+aac 48k 双声道；三平台并发 4 段×concurrency=1 约 36–37 分钟全成功，Windows 路径 concat 一次通过。抽帧拼图（每平台 6 帧）标题/字幕/数字卡/结尾引导正常、零水印；cover A/B 用 `ffmpeg -ss t -frames:v 1` 核验，配套文案按实际帧修正。已清理全部 seg/concat/clips/_tmp_inspect 临时文件，out 仅本批 6 个新文件。未 commit/push。

## 2026-12-27 执行要点（四轨）

- 窗口 12-26 08:15 → 12-27 08:15，候选两篇：ai-hackers-payment-accounts（07:42，18分）、claude-silently-deletes-data（07:41，17分）。08:38 复查无新稿落盘。四轨独立选稿：公众号+小红书=ai-hackers（钱包/财务防骗最强，脱敏去财新/黑客/监管/银联/金蝶用友）；抖音+B站=claude（2秒反常识暴击 / 91条与错误泛化信息密度，脱敏去斯坦福/研究员名/生物安全/机构名/「最关键」）。
- 公众号：`output/wechat/2026-12-27-ai-hackers-payment-accounts/`，摘要 101 字、4 个 ## 小标题；联网核实财新网与经济观察网报道一致，明确未披露名单/总金额与汇付天下否认。封面 ImageGen 3:2 → Pillow 1536×1024 → connect_cloud_service 取 ck_t token → buddy erase 成功 → make_cover 1800×766，SHA 239d82cd…，中间图已删。
- 两套 base 脚本（seed 122701/122702），build-variants 后手改 bili-claude 正文为信息密度版；首句 xhs 砍到 15 字 +48% → 2343ms（190起，2.15s）、dy +30% → 2473ms、bili 4327ms 允许。配音：xhs 41.482s/1238帧、dy 37.773s/1143帧、bili 45.662s/1379帧。高危词扫描三平台零命中。
- BGM：xhs 92BPM seed 122711 / dy 104BPM 122712 / bili 84BPM 122713。Mixkit 新 ID（12 条抽帧零水印）：xhs 15791/46505/42626/42644；dy 45926/45813/14243/41176；bili 7870/46977/23701/4765。**坑**：bili 原 c1=23030 含「LOGIN/DDoS ATTACK」银幕字、c2=41658 与历史代码屏雷同，均换掉；c2=46977 桌面偏亮但字幕强阴影下可读。
- 成片：xhs 41.321667s/1238帧、dy 38.164667s/1143帧、B 46.036667s/1379帧，均 1080×1920/30fps/h264+aac 48k 双声道；三平台并发 4 段×350帧 concurrency=1 约 32.5 分钟全成功，Windows 路径 concat 一次通过。
- **验收修正**：B站开场主标题 17 字换行出现孤字「据」，改时间轴 title 为「AI悄悄改了核心数据」后只重渲 seg0（3m30s）再 concat；xhs 会议室背景屏有「nature education」字样属原片画面内容（沿用 42121 先例，非叠加水印），抽帧拼图（每平台 6 帧）零水印。已清理全部 seg/concat/clips/_tmp_inspect/日志，out 仅本批 6 个新文件。未 commit/push。

## 2026-12-28 执行要点（四轨）

- 窗口 12-27 08:15 → 12-28 08:15，候选三篇：ai-fake-doctors-health-scam（12-27 21:02，17分）、claude-professor-email（12-28 07:43，16分）、gemini-cryptanalysis-guardrails（12-28 07:42，16分）。四轨独立选稿：公众号+小红书=ai-fake-doctors-health-scam；抖音=claude-professor-email；B站=gemini-cryptanalysis-guardrails。
- 公众号：`output/wechat/2026-12-27-ai-fake-doctors-health-scam/`，摘要 81 字、5 个 ## 小标题；联网核实央视网《焦点访谈》20261227 全文一致。封面 ImageGen 3:2 → Pillow 1536×1024 → connect_cloud_service 取 ck_t token → buddy erase 成功 → make_cover 1800×766，SHA 14d0d4ca…，中间图已删。脱敏：去具体药名/疾病/院士姓名/刑事细节/机构全称/专项行动名。
- 三套 base 脚本（seed 122801/122802/122803），build-variants 后只取对应平台；首句 xhs「爸妈群里那个名医，可能是AI编的。」+48%→2280ms、dy「你没发的点子，可能被AI寄出去了。」+44%→2170ms、bili 3994ms（规则允许）。配音：xhs 40.542s/1226帧、dy 40.464s/1223帧、bili 46.602s/1408帧。三平台高危词扫描零命中。
- BGM：xhs 88BPM seed 122811 / dy 100BPM 122812 / bili 84BPM 122813。Mixkit 新 ID（12 条抽帧零水印）：xhs 22504/4537/25033/15914；dy 1787/48503/25395/34096；bili 25411/7863/4616/41180。**坑**：bili 原 c3=34838（绿底数字代码屏）与历史代码屏雷同，换 4616（黑板公式，7.44s 限 190 帧）通过；c4=41180 需 playbackRate 0.85 + 410 帧避免定格。
- 成片：xhs 40.938667s/1226帧、dy 40.875667s/1223帧、B 46.975667s/1408帧，均 1080×1920/30fps/h264+aac 48k 双声道；三平台并发 4 段×concurrency=1 约 35–38 分钟全成功，Windows 路径 concat 一次通过。
- **验收修正复现**：B站开场主标题 18 字换行出现孤字「线」，改时间轴 title 为「为什么谷歌给AI划三条红线」（12字）后只重渲 seg0（3m38s）再 concat；抽帧拼图（每平台 6 帧）标题/字幕/数字卡/结尾引导正常、零水印，cover A/B 用 `ffmpeg -ss t -frames:v 1` 取 frame30/90。已清理全部 seg/concat/clips/_tmp_inspect/_render_batch.py，out 仅本批 6 个新文件。未 commit/push。

## 2026-12-29 执行要点（四轨）

- 窗口 12-28 08:15 → 12-29 08:15，候选三篇：your-pc-mines-at-night（12-28 21:02）、ai-safety-bobby-pins（12-29 07:44）、openai-revenue-stalls（12-29 07:45）。四轨独立选稿：公众号+小红书=your-pc-mines-at-night；抖音=openai-revenue-stalls；B站=ai-safety-bobby-pins。
- 公众号：`output/wechat/2026-12-28-your-pc-mines-at-night/`，摘要 102 字、4 个 ## 小标题；联网核实 cverc.org.cn 官方预警原文数字全部一致。封面 ImageGen 3:2 → Pillow 1536×1024 → connect_cloud_service 取 ck_t token → buddy erase（版本 5.13.2，路径与旧记录的 5.12.3 不同，需 Glob 确认）成功 → make_cover 1800×766，SHA ef058a7f…，中间图已删。
- 三套独立 base 脚本（seed 122901/122902/122903），build-variants 后各取对应平台；首句 xhs 砍到 14 字 +44% → 2076ms、dy +38% → 2344ms、bili 4322ms（规则允许）。配音：xhs 47.177s/1425帧、dy 39.027s/1180帧、bili 44.904s/1357帧。三平台高危词扫描零命中（B站去四州/法院/传票/诉讼/武器/公司与人名，改中性「内部说法/两家公司否认」）。
- BGM：xhs 92BPM seed 122911 / dy 104BPM 122912 / bili 84BPM 122913。Mixkit 新 ID（12 条抽帧零水印）：xhs 39839/48010/4907/48922；dy 47005/34125/18305/42136；bili 45923/4747/15798/22835。
- 成片：xhs 47.596s/1425帧、dy 39.383s/1180帧、B 45.333s/1357帧，均 1080×1920/30fps/h264+aac 48k 双声道；三平台并发 4 段×concurrency=1 共 39m52s 全成功，Windows 路径 concat 一次通过。抽帧拼图（每平台 8 帧）标题/字幕/数字卡/结尾引导正常、零水印；cover A/B 用 `ffmpeg -ss t -frames:v 1` 取 frame30/90。已清理全部 seg/concat/clips/验收图与临时脚本，out 仅本批 6 个新文件。未 commit/push。

## 2026-12-30 执行要点（四轨）

- 窗口 12-29 08:15 → 12-30 08:15，候选三篇：xiaoyuan-invite-code（12-29 21:02，19分）、google-gemini-code-theft（12-30 07:43，15分）、huang-nvidia-customers-leave（12-30 07:43，15分）。四轨独立选稿：公众号+小红书=xiaoyuan；抖音=google代码被偷；B站=黄仁勋大客户找备选。三套独立 base 脚本（seed 123001/123002/123003），各含 variants.xhs/dy/bili，build-variants 后各取对应平台。
- 公众号：`output/wechat/2026-12-29-xiaoyuan-invite-code/`，摘要 81 字、4 个 `##`；联网核实新黄河/星河商业观察/官方隐私指引一致。封面 ImageGen 3:2 → Pillow 1536×1024 → connect_cloud_service 取 ck_t token → buddy erase（版本 5.13.2）成功 → make_cover 1800×766，SHA 2959acf5…，中间图已删。
- 配音：xhs 45.531s/1375帧（首句 2.315s）、dy 40.202s/1216帧（首句 1.81s）、B 47.020s/1420帧（首句 3.11s 允许）。高危词扫描：xhs 去「最吸引人」，dy 去 FBI/证监会/执法部门/8-K，B 去台积电/政治策略人士/「最大客户」，三平台零命中。
- BGM：xhs 88BPM seed 123011 / dy 104BPM 123012 / B 84BPM 123013。Mixkit 新 ID（12 条抽帧零水印）：xhs 13091/28765/41229/13235；dy 35896/22923/24344/46638；B 23158/21797/1136/42648。**坑**：xhs 原 c2=14101 手机屏幕是绿幕、dy 原 c4=17585 是模糊剪影，均换掉；xhs c1=13091 外卖员约 8s 后才入画，Root.tsx 用 `startFrom: 195` 跳过空镜；B c4=42648 仅 6.34s，用 playbackRate 0.85 + 210 帧避免定格。
- 成片：xhs 45.908667s/1375帧、dy 40.575667s/1216帧、B 47.402667s/1420帧，均 1080×1920/30fps/h264+aac 48k 双声道；三平台并发 4 段×concurrency=1 约 36 分钟全成功，Windows 路径 concat 一次通过。抽帧拼图（每平台 6 帧）标题/字幕/数字卡/结尾引导正常、零水印；cover A/B 用 `ffmpeg -ss t -frames:v 1` 取 frame30/90。已清理全部 seg/concat/clips/验收图与临时脚本，out 仅本批 6 个新文件。未 commit/push。
- **晚间变更（明日起生效）**：用户反馈抖音发布页底部文案遮挡字幕。`XhsVideo` 新增 `captionAnchor?: "bottom" | "middle"`（middle → `top: 880`），`dy-video-generator/SKILL.md` 新增 12.1 强制条款并在 Step 4 示例加入 `captionAnchor: "middle"`。以后注册抖音 Composition 必须传该属性，小红书/B站不传（保持 bottom:305）。今天的成片不重渲。
- **晚间全 skill 质量升级（2026-12-30，明日起生效）**：用户反馈画面暗、同质化受平台制裁，要求质量优先、缺口如实说明。三视频 skill 加素材亮度/画质门槛（1080p 优先、灰度均值 ≥95/255、暗像素 <35%）与最近 7 天镜头指纹去同质化；分平台时长改为小红书 30–40s / 抖音 35–42s / B站 42–50s，各自附平台出品策略；`XhsVideo.tsx` 提亮（brightness 1.10、暗化减轻）。自动化 prompt 已同步改为「质量优先于数量，不达标如实说明缺口」。老视频不动。
- **晚间画面与配套文本去元信息（2026-12-30）**：用户要求画面与配套文本不出现分辨率、帧率、编码、画质参数、「AI 生成/AI 合成/视频由 AI 生成/画面示意」等与主题无关信息。4 个 skill（含 wechat-editor）与自动化 prompt 均已更新；平台投稿页 AI 生成勾选保留为平台侧操作，不写入画面与配套。

## 2026-12-31 执行要点（四轨，质量升级首日）

- 窗口 12-30 08:15 → 12-31 08:15，候选三篇：claude-desktop-trackers（12-31 07:43，19分）、spacex-claude-grok（12-31 07:43，18分）、hk-ai-lockup-crash（12-30 21:08，12分，港股个股解禁暴跌风控差弃用）。四轨独立选稿：公众号+小红书=claude-desktop-trackers；抖音+B站=spacex-claude-grok。联网核实华尔街见闻/IT之家/36氪 与 财联社/网易/量子位/同花顺，数字一致（参数口径 77/78/79 差异在 notes 注明）。
- 公众号：`output/wechat/2026-12-31-claude-desktop-trackers/`，3 个 `##`，摘要 86 字；脱敏去 Anthropic/Claude/Sift/间谍软件/木马/人名/监管与律所表述。封面 ImageGen 3:2（2496×1664）→ Pillow 1536×1024 → connect_cloud_service 取 ck_t token → buddy erase（5.13.2）成功 → make_cover 1800×766，SHA efc055b5…，中间图已删。
- 两套独立 base 脚本（seed 123101/123102），build-variants 后手改 bili-spacex 正文为信息密度版；首句 xhs +36%→2.229s、dy +36%→1.578s、B +10%→3.087s（允许）。配音：xhs 33.306s/1009帧、dy 38.139s/1154帧、B 43.546s/1316帧。dy 初版 32.2s 不足 35s，补 2 句并重映射数字卡下标后达标。高危词扫描三平台脚本与配套零命中。
- BGM：xhs 88BPM seed 123111 / dy 104BPM 123112 / B 84BPM 123113。Mixkit 真实 slug-id 下载 16+7 条，按新亮度门槛（灰度均值 ≥95、暗像素 <35%）淘汰 6 条暗调片段（22961/7887/39855/47050/22981/46755/20867/23550/23085/48712），最终 13 条入片全部过门槛、抽帧零水印；对照近 7 天 ID 与场景逐段错开。
- 三平台并发分段渲染（4 段×concurrency=1）30m22s 全成功，Windows 路径 concat 一次通过。验收复核发现 B站开场 40701（冷蓝大楼）与中段 25249 在成片叠化后偏暗，主动换 29964（楼梯间明亮交谈，206.5/6.5）与 4809（明亮俯拍会议桌，113.4/21.0），只重渲 seg0/seg2 再 concat，开场亮度从 89.6/34.2% 提到 171.1/8.5%，中段从 73.4/56.9% 提到 150.2/13.3%。
- 成片：xhs 33.728s/1009帧、dy 38.551s/1154帧、B 43.969s/1316帧，均 1080×1920/30fps/h264+aac 48k 双声道；抖音 Composition 传 `captionAnchor: "middle"`。配套文本全部无元信息、无合规声明。已清理 seg/concat/clips/_tmp，out 仅本批 6 个新文件。未 commit/push。
- **经验**：素材亮度门槛须按入片前的源帧量化；XhsVideo 暗角+底部字幕渐变会再拉低约 15–25 亮度值，源帧刚过 95 的冷调/深蓝镜头在成片里会发闷，应选源帧均值 ≥120、暗像素 <25% 的明亮镜头更稳。
