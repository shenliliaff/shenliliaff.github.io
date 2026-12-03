# 手机里的工作文件归谁？短片制作稿

## 第二版：门卡交了，草图呢？

素材根为 `video/public/media/clips-openai-countersues-apple/r2/`。五条下载原片逐条核验为 Mixkit Stock Video Free License，画面仅作示意。以下记录须供后续选片排除；第一版记录也保留。

| 文件 | 来源或生成参数 | SHA-256 |
| --- | --- | --- |
| m31218.mp4 | [封箱 / Mixkit 31218](https://mixkit.co/free-stock-video/man-in-his-living-room-finishes-packing-a-box-to-31218/) | `9C6564B55679ED17BD812B4C38CB14D89B512AE1084545C5B00670423D958657` |
| m1439.mp4 | [指图 / Mixkit 1439](https://mixkit.co/free-stock-video/pointing-to-blueprints-1439/) | `1A715022282B8B79A9F40BCE0A4628244D5CCF11E1728A4FF395ACE264EA4982` |
| m2381.mp4 | [电路板微距 / Mixkit 2381](https://mixkit.co/free-stock-video/circuit-board-2381/) | `A4AFF9A6D6BD564B21852FCA0EF27E8BAD0B1D88D5E38A2397F89E41545D2A8F` |
| m29994.mp4 | [维修工作台 / Mixkit 29994](https://mixkit.co/free-stock-video/engineer-repairing-a-circuit-board-in-his-workshop-29994/) | `242DA597BE576731DB6AC75499223F07E05CA76B62AE7A5C7D5CEDC4F713EFB2` |
| m4208.mp4 | [楼层间移动 / Mixkit 4208](https://mixkit.co/free-stock-video/moving-between-floors-4208/) | `22AE3E10E5EB867926A1FF33F3B98D91C90B8C7B0C386DC8CEF819764216A66E` |
| narration.mp3 | Microsoft Huihui Desktop，System.Speech，Rate=1，按 r2 文案逐句合成，去静音后计时 | `D4D5B687680D6977C3746B940A1F4050F6AB4AB866D26BEF576F69F5B042D7FF` |
| score.mp3 | [本地合成脚本](../../../video/scripts/apple-r2-audio.mjs)，68 BPM，八小节钢琴低音与分解和弦 | `282378E80058A8A8B467D2DC7DC70BE302A68A6A543417F504A6894556C2DBDB` |

## 第一版（历史，不复用）

材料：[11 月 28 日博客原文](../../blog/2026-11-28-openai-countersues-apple.md)。改编立足原文，不作为对案件的独立调查。

| 镜头（均为示意实拍） | 口播 |
| --- | --- |
| 手机、手指停在屏幕上 | 离职那天，你手机里的工作文件，该跟谁走？ / 放在私人账号里的设计草图，就算你自己的吗？ |
| 办公桌上的文件 | 七月十号，苹果起诉，称前员工带走了机密工程资料。 / 苹果说，这些资料去了OpenAI的硬件团队。 / OpenAI否认这个说法。 |
| 工厂产线 | 十一月二十七号，OpenAI等几方反过来告苹果。 / 这回争的是工厂。它说，苹果向两边都接单的供应商施压。 / 原型做出来了，也得有人给你排产。 |
| 工位、收起的手机 | 还有个细节：OpenAI称，苹果鼓励员工用私人账号存文件。 / 昨天为了方便，今天却得说清草图为什么在手机里。 / 这都是双方在官司里的说法，还不是法院的结论。 / 文件存在哪儿，是一回事；文件是谁的，是另一回事。 |

沿用现有 XhsVideo、晓晓配音和个人配乐，成片 55 至 72 秒。两处日期卡分别标为“苹果起诉”和“OpenAI 等反诉”。转场和镜头长度以实际配音为准，不使用未经验证的案件现场影像。

实际选材（均来自 Mixkit，逐项核对为 Stock Video Free License）：[手机近景](https://mixkit.co/free-stock-video/hands-of-a-person-typing-on-a-cell-phone-4915/)、[桌面签字](https://mixkit.co/free-stock-video/signing-a-contract-241/)、[机器运转](https://mixkit.co/free-stock-video/industrial-machine-working-2230/)、[工位上的手机](https://mixkit.co/free-stock-video/programmer-using-his-cell-phone-while-working-at-his-desk-41638/)、[俯拍办公桌](https://mixkit.co/free-stock-video/young-man-sitting-scrolling-on-his-cell-phone-4801/)。五段均使用原速，片内标注“画面示意”。

图片预算：五段素材各一张，合成预检两张，成片验收两张，余下一张仅供替换或复核。发现水印直接换素材。输出为 `video/out/2026-11-28-xhs-openai-countersues-apple.mp4`，验证帧数、格式、音轨和 Git 忽略状态，不发布。