import { Composition } from "remotion";
import { FengsKBVideo } from "./Composition";
import script from "../script.json";
import { BloggerSample } from "./BloggerSample";
import auditions from "./generated/auditions.json";
import { BloggerFull } from "./BloggerFull";
import fullVideo from "./generated/full-video.json";
import { TalkingVideo } from "./TalkingVideo";
import { XhsVideo } from "./XhsVideo";
import captionsGoogleMusk from "./generated/captions-google-musk.json";
import nvidiaXhs from "./generated/nvidia-xhs.json";
import timelineDataRules from "./generated/timeline-data-rules-four-lines.json";
import timelineIronClocksIn from "./generated/timeline-iron-clocks-in.json";
import timelineApple from "./generated/timeline-openai-countersues-apple-r2.json";
import timelineCheapApiScam from "./generated/timeline-cheap-api-scam-r1.json";
import timelineZhongnanshanAiClone from "./generated/timeline-zhongnanshan-ai-clone-r1.json";
import timelineTencentQuota from "./generated/timeline-tencent-ai-quota-apology-r1.json";
import { CongressVideo, CongressCover } from "./CongressVideo";
import { IronVideo, IronCover } from "./IronVideo";
import { IronVideoV2, IronCoverV2 } from "./IronVideoV2";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="XhsTencentAiQuotaApology"
        component={XhsVideo}
        durationInFrames={timelineTencentQuota.durationInFrames}
        fps={timelineTencentQuota.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: "AI额度砍到一成，\n腾讯五天就道歉",
          date: timelineTencentQuota.date,
          tag: "人工智能 · 画面示意",
          audioSrc: timelineTencentQuota.audio,
          bgmSrc: "media/clips-tencent-ai-quota-apology/r1/score.mp3",
          captions: timelineTencentQuota.captions,
          clips: [
            {
              src: "media/clips-tencent-ai-quota-apology/r1/c1-screen-glasses.mp4",
              frames: 300,
              focal: "30% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-tencent-ai-quota-apology/r1/c2-highrise-silhouette.mp4",
              frames: 300,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-tencent-ai-quota-apology/r1/c3-fiber-optics.mp4",
              frames: 242,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pan-left",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-tencent-ai-quota-apology/r1/c4-hands-devices.mp4",
              frames: 398,
              focal: "95% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dip-black",
            },
            {
              src: "media/clips-tencent-ai-quota-apology/r1/c5-coworkers-meeting.mp4",
              frames: 661,
              focal: "73% 50%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "dissolve",
            },
          ],
          statCards: {
            0: { big: "10%", label: "12月1日 · 外部模型额度只剩一成" },
            4: { big: "5天", label: "12月1日通知 → 12月5日道歉" },
            5: { big: "100万亿", label: "混元 Hy4 系列单日 Token 调用量" },
          },
          quoteIdx: timelineTencentQuota.captions.length - 1,
        }}
      />
      <Composition
        id="XhsZhongnanshanAiClone"
        component={XhsVideo}
        durationInFrames={timelineZhongnanshanAiClone.durationInFrames}
        fps={timelineZhongnanshanAiClone.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: "院士的脸被AI复制去卖药，\n他事先不知情",
          date: timelineZhongnanshanAiClone.date,
          tag: "人工智能 · 画面示意",
          audioSrc: timelineZhongnanshanAiClone.audio,
          bgmSrc: "media/clips-zhongnanshan-ai-clone/r1/score.mp3",
          captions: timelineZhongnanshanAiClone.captions,
          clips: [
            {
              src: "media/clips-zhongnanshan-ai-clone/r1/c1-stage.mp4",
              frames: 169,
              focal: "48% 46%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-zhongnanshan-ai-clone/r1/c2-phone-night.mp4",
              frames: 288,
              focal: "86% 55%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-zhongnanshan-ai-clone/r1/c3-call-laugh.mp4",
              frames: 323,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pan-left",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-zhongnanshan-ai-clone/r1/c4-doctor.mp4",
              frames: 610,
              focal: "35% 45%",
              playbackRate: 0.9,
              motion: "push",
              cutStyle: "dip-black",
            },
            {
              src: "media/clips-zhongnanshan-ai-clone/r1/c5-family-call.mp4",
              frames: 340,
              focal: "40% 45%",
              playbackRate: 1,
              motion: "pan-left",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-zhongnanshan-ai-clone/r1/c6-call-think.mp4",
              frames: 402,
              focal: "48% 50%",
              playbackRate: 0.92,
              motion: "pull",
              cutStyle: "push-in",
            },
          ],
          statCards: {
            0: { big: "12.05", label: "广州 · 一场医学AI大会" },
            7: { big: "3条", label: "医疗AI落地前的三条标准" },
            14: { big: "在哪儿拍的", label: "看到熟脸在卖东西，先问这一句" },
          },
          quoteIdx: timelineZhongnanshanAiClone.captions.length - 1,
        }}
      />
      <Composition
        id="XhsCheapApiScam"
        component={XhsVideo}
        durationInFrames={timelineCheapApiScam.durationInFrames}
        fps={timelineCheapApiScam.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineCheapApiScam.title,
          date: timelineCheapApiScam.date,
          tag: "人工智能 · 画面示意",
          audioSrc: timelineCheapApiScam.audio,
          bgmSrc: "media/clips-cheap-api-scam/r1/score.mp3",
          captions: timelineCheapApiScam.captions,
          clips: [
            {
              src: "media/clips-cheap-api-scam/r1/c1-editing.mp4",
              frames: 562,
              focal: "56% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-cheap-api-scam/r1/c2-phone.mp4",
              frames: 420,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-cheap-api-scam/r1/c3-money.mp4",
              frames: 270,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pan-left",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-cheap-api-scam/r1/c4-server.mp4",
              frames: 400,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dip-black",
            },
            {
              src: "media/clips-cheap-api-scam/r1/c5-papers.mp4",
              frames: 270,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "dissolve",
            },
          ],
          statCards: {
            3: { big: "700余万", label: "买非官方接口被骗" },
            5: { big: "5家", label: "声明点名 · 半年追责100余起" },
            10: { big: "9毛9", label: "720p 官方价一秒 · 六折后仍贴钱" },
          },
          quoteIdx: 12,
        }}
      />
      <Composition
        id="XhsDataRulesFourLines"
        component={XhsVideo}
        durationInFrames={timelineDataRules.durationInFrames}
        fps={timelineDataRules.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineDataRules.title,
          date: timelineDataRules.date,
          tag: "人工智能",
          audioSrc: timelineDataRules.audio,
          captions: timelineDataRules.captions,
          clips: [
            {
              src: "media/clips-data-rules-four-lines/m4915-phone.mp4",
              frames: 276,
              focal: "52% 52%",
              playbackRate: 0.92,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-data-rules-four-lines/m241-contract.mp4",
              frames: 486,
              focal: "52% 50%",
              playbackRate: 0.88,
              motion: "pan-left",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-data-rules-four-lines/m24033-datacenter.mp4",
              frames: 336,
              focal: "42% 50%",
              playbackRate: 0.92,
              motion: "push",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-data-rules-four-lines/m1728-code.mp4",
              frames: 374,
              focal: "38% 50%",
              playbackRate: 0.9,
              motion: "pull",
              cutStyle: "dip-black",
            },
            {
              src: "media/clips-data-rules-four-lines/m3826-pages.mp4",
              frames: 599,
              focal: "50% 50%",
              playbackRate: 0.92,
              motion: "push",
              cutStyle: "dissolve",
            },
          ],
          statCards: {
            2: { big: "12条", label: "国家数据局征求意见稿" },
            4: { big: "4条线", label: "确权 · 带走 · 定价 · 担责" },
            9: { big: "10天", label: "11月26日至12月6日征求意见" },
          },
          quoteIdx: timelineDataRules.captions.length - 1,
        }}
      />
      <Composition
        id="XhsOpenaiCountersuesApple"
        component={XhsVideo}
        durationInFrames={timelineApple.durationInFrames}
        fps={timelineApple.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineApple.title,
          date: timelineApple.date,
          tag: "人工智能 · 画面示意",
          audioSrc: timelineApple.audio,
          bgmSrc: "media/clips-openai-countersues-apple/r2/score.mp3",
          captions: timelineApple.captions,
          clips: [
            { src: "media/clips-openai-countersues-apple/r2/m31218.mp4", frames: 279, focal: "52% 50%", playbackRate: 1, motion: "pull", cutStyle: "dissolve" },
            { src: "media/clips-openai-countersues-apple/r2/m1439.mp4", frames: 310, focal: "31% 56%", playbackRate: 1, motion: "pan-right", cutStyle: "dissolve" },
            { src: "media/clips-openai-countersues-apple/r2/m2381.mp4", frames: 395, focal: "50% 50%", playbackRate: 1, motion: "push", cutStyle: "push-in" },
            { src: "media/clips-openai-countersues-apple/r2/m29994.mp4", frames: 422, focal: "23% 60%", playbackRate: 1, motion: "pan-left", cutStyle: "dissolve" },
            { src: "media/clips-openai-countersues-apple/r2/m4208.mp4", frames: 432, focal: "50% 50%", playbackRate: 1, motion: "pull", cutStyle: "dissolve" },
          ],
          statCards: {
            2: { big: "7月10日", label: "苹果起诉" },
            4: { big: "11月27日", label: "OpenAI 等反诉" },
          },
          quoteIdx: timelineApple.captions.length - 1,
        }}
      />
      <Composition
        id="XhsIronClocksIn"
        component={XhsVideo}
        durationInFrames={timelineIronClocksIn.durationInFrames}
        fps={timelineIronClocksIn.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineIronClocksIn.title,
          date: timelineIronClocksIn.date,
          tag: "人工智能",
          audioSrc: timelineIronClocksIn.audio,
          captions: timelineIronClocksIn.captions,
          clips: [
            {
              src: "media/clips-iron-clocks-in/m49042-humanoid.mp4",
              frames: 420,
              focal: "55% 45%",
              playbackRate: 0.92,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-iron-clocks-in/m47258-robotline.mp4",
              frames: 410,
              focal: "50% 50%",
              playbackRate: 0.95,
              motion: "pan-left",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-iron-clocks-in/m23989-showroom.mp4",
              frames: 380,
              focal: "50% 55%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-iron-clocks-in/m23125-evcharge.mp4",
              frames: 385,
              focal: "38% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dip-black",
            },
            {
              src: "media/clips-iron-clocks-in/m23476-dealer.mp4",
              frames: 490,
              focal: "46% 45%",
              playbackRate: 0.92,
              motion: "pan-right",
              cutStyle: "push-in",
            },
          ],
          statCards: {
            2: { big: "8台", label: "广州车展直接站店当导购" },
            4: { big: "52分贝", label: "走路噪音，约等于空调声" },
            6: { big: "30亿元", label: "小鹏机器人研发投入" },
          },
          quoteIdx: 11,
        }}
      />
      <Composition
        id="XhsNvidiaShipsStopped"
        component={XhsVideo}
        durationInFrames={nvidiaXhs.durationInFrames}
        fps={nvidiaXhs.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: nvidiaXhs.title,
          date: nvidiaXhs.date,
          audioSrc: nvidiaXhs.audio,
          captions: nvidiaXhs.captions,
          clips: [
            {
              src: "media/nvidia-xhs/c1-port-night-vertical.mp4",
              frames: 507,
              focal: "50% 50%",
              playbackRate: 0.36,
            },
            {
              src: "media/nvidia-xhs/c2-port-logistics-vertical.mp4",
              frames: 507,
              focal: "50% 50%",
              playbackRate: 0.36,
            },
            {
              src: "media/nvidia-xhs/c3-files-vertical.mp4",
              frames: 507,
              focal: "50% 50%",
              playbackRate: 0.36,
            },
            {
              src: "media/nvidia-xhs/c4-office-vertical.mp4",
              frames: 507,
              focal: "50% 50%",
              playbackRate: 0.36,
            },
          ],
          statCards: {
            4: { big: "90天", label: "许可窗口" },
            5: { big: "1040亿", label: "美元，新加坡一年流水" },
            6: { big: "72%", label: "一年增长" },
            7: { big: "AA", label: "评级被列入负面观察" },
          },
          quoteIdx: 11,
        }}
      />
      <Composition
        id="XhsGoogleMusk"
        component={XhsVideo}
        durationInFrames={1744}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          title: "谷歌每月给马斯克 9.2 亿美元，租 11 万张显卡",
          date: "11.29",
          audioSrc: "media/google-musk-rent.mp3",
          captions: captionsGoogleMusk,
          clips: [
            {
              src: "media/clips-google-musk/c1-hallway.mp4",
              frames: 351,
              focal: "50% 50%",
              playbackRate: 0.9,
            },
            {
              src: "media/clips-google-musk/c2-tech.mp4",
              frames: 519,
              focal: "55% 45%",
              playbackRate: 1,
            },
            {
              src: "media/clips-google-musk/c3-rocket.mp4",
              frames: 426,
              focal: "48% 50%",
              playbackRate: 0.8,
            },
            {
              src: "media/clips-google-musk/c4-power.mp4",
              frames: 448,
              focal: "50% 50%",
              playbackRate: 0.95,
            },
          ],
          statCards: {
            1: { big: "$9.2亿", label: "每月租 11 万张 GPU" },
            3: { big: "700亿+", label: "两份租约总值（美元）" },
            7: { big: "20万颗", label: "年底前每月上架新卡" },
          },
          quoteIdx: 11,
        }}
      />
      <Composition
        id="IronVideoV2"
        component={IronVideoV2}
        durationInFrames={3710}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="IronCoverV2"
        component={IronCoverV2}
        durationInFrames={90}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="IronVideo"
        component={IronVideo}
        durationInFrames={3710}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="IronCover"
        component={IronCover}
        durationInFrames={90}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="CongressVideo"
        component={CongressVideo}
        durationInFrames={2425}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="CongressCover"
        component={CongressCover}
        durationInFrames={90}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="XhsVideo"
        component={XhsVideo}
        durationInFrames={1687}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="TalkingVideo"
        component={TalkingVideo}
        durationInFrames={1687}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="FengsKBV2"
        component={BloggerFull}
        durationInFrames={fullVideo.durationInFrames}
        fps={fullVideo.fps}
        width={1920}
        height={1080}
      />
      <Composition
        id="FengsKB"
        component={FengsKBVideo}
        durationInFrames={script.durationInSeconds * script.fps}
        fps={script.fps}
        width={1920}
        height={1080}
      />
      <Composition
        id="BloggerXiaoxiao"
        component={BloggerSample}
        defaultProps={{ voice: "xiaoxiao" as const }}
        durationInFrames={auditions.xiaoxiao.durationInFrames}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="BloggerXiaoyi"
        component={BloggerSample}
        defaultProps={{ voice: "xiaoyi" as const }}
        durationInFrames={auditions.xiaoyi.durationInFrames}
        fps={30}
        width={1920}
        height={1080}
      />
    </>
  );
};
