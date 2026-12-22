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
import timelineFifteenMinutes from "./generated/timeline-fifteen-minutes-to-a-human-r1.json";
import timelineTeslaSpacexBreakup from "./generated/timeline-tesla-spacex-breakup-r1.json";
import timelineJianyingAlibabaModel from "./generated/timeline-jianying-alibaba-model-r1.json";
import timelineHappywanPricePerSecond from "./generated/timeline-happywan-price-per-second-r1.json";
import timelineLuchen71yiValuation from "./generated/timeline-luchen-71yi-valuation-r1.json";
import timelineAiClonedThePolice from "./generated/timeline-ai-cloned-the-police-r1.json";
import timelineAiWorksAFullDay from "./generated/timeline-ai-works-a-full-day-r1.json";
import timelineAiDatingAgent from "./generated/timeline-ai-dating-agent-r1.json";
import timelineAiGlassesAlwaysWatching from "./generated/timeline-ai-glasses-always-watching-r1.json";
import timelineFuchengWangzheGame from "./generated/timeline-fucheng-wangzhe-game-r1.json";
import timelineGeminiAgentSpendsYourMoney from "./generated/timeline-gemini-agent-spends-your-money-r1.json";
import timelineAiDesignedHairLossDrug from "./generated/timeline-ai-designed-hair-loss-drug-r1.json";
import timelineGoogle1bFineKidsAi from "./generated/timeline-google-1b-fine-kids-ai-r1.json";
import timelineOpenaiIpo450BillionBurn from "./generated/timeline-openai-ipo-450-billion-burn-r1.json";
import timelineMemory300To1800Micron from "./generated/timeline-memory-300-to-1800-micron-r1.json";
import timelineChatgptLiveVideoEyes from "./generated/timeline-chatgpt-live-video-eyes-r1.json";
import timelineAppsShutDoorAlibabaAmapDy from "./generated/timeline-apps-shut-door-alibaba-amap-dy-r1.json";
import timelineNeelNandaAiChernobylBili from "./generated/timeline-neel-nanda-ai-chernobyl-bili-r1.json";
import variantChatgptLiveVideoEyes from "./generated/variant-chatgpt-live-video-eyes-xhs.json";
import variantAppsShutDoorAlibabaAmapDy from "./generated/variant-apps-shut-door-alibaba-amap-dy.json";
import variantNeelNandaAiChernobylBili from "./generated/variant-neel-nanda-ai-chernobyl-bili.json";
import timelineT800TripleFlip from "./generated/timeline-t800-triple-flip-r1.json";
import variantT800TripleFlipXhs from "./generated/variant-t800-triple-flip-xhs.json";
import timelineFaaSmartAiWhistleblowerDy from "./generated/timeline-faa-smart-ai-whistleblower-dy-r1.json";
import variantFaaSmartAiWhistleblowerDy from "./generated/variant-faa-smart-ai-whistleblower-dy.json";
import timelineFaaSmartAiWhistleblowerBili from "./generated/timeline-faa-smart-ai-whistleblower-bili-r1.json";
import variantFaaSmartAiWhistleblowerBili from "./generated/variant-faa-smart-ai-whistleblower-bili.json";
import timelineEim1AgentsWedding from "./generated/timeline-eim1-agents-wedding-r1.json";
import variantEim1AgentsWeddingXhs from "./generated/variant-eim1-agents-wedding-xhs.json";
import timelineEim1AgentsWeddingDy from "./generated/timeline-eim1-agents-wedding-dy-r1.json";
import variantEim1AgentsWeddingDy from "./generated/variant-eim1-agents-wedding-dy.json";
import timelineSenateChipExportBillBili from "./generated/timeline-senate-chip-export-bill-bili-r1.json";
import variantSenateChipExportBillBili from "./generated/variant-senate-chip-export-bill-bili.json";
import timelineDeepseekPayPerUse from "./generated/timeline-deepseek-pay-per-use-r1.json";
import variantDeepseekPayPerUseXhs from "./generated/variant-deepseek-pay-per-use-xhs.json";
import timelineAiEnergyJobsDy from "./generated/timeline-ai-energy-jobs-dy-r1.json";
import variantAiEnergyJobsDy from "./generated/variant-ai-energy-jobs-dy.json";
import timelineOpenaiVoyagerGptAdaBili from "./generated/timeline-openai-voyager-gpt-ada-bili-r1.json";
import variantOpenaiVoyagerGptAdaBili from "./generated/variant-openai-voyager-gpt-ada-bili.json";
import { CongressVideo, CongressCover } from "./CongressVideo";
import { IronVideo, IronCover } from "./IronVideo";
import { IronVideoV2, IronCoverV2 } from "./IronVideoV2";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="XhsOpenaiIpo450BillionBurn"
        component={XhsVideo}
        durationInFrames={timelineOpenaiIpo450BillionBurn.durationInFrames}
        fps={timelineOpenaiIpo450BillionBurn.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineOpenaiIpo450BillionBurn.title,
          date: timelineOpenaiIpo450BillionBurn.date,
          tag: "OpenAI上市 · 画面示意",
          audioSrc: timelineOpenaiIpo450BillionBurn.audio,
          bgmSrc: "media/clips-openai-ipo-450-billion-burn/r1/score.mp3",
          captions: timelineOpenaiIpo450BillionBurn.captions,
          clips: [
            {
              src: "media/clips-openai-ipo-450-billion-burn/r1/c1-stock-analyst.mp4",
              frames: 326,
              startFrom: 0,
              focal: "58% 45%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-openai-ipo-450-billion-burn/r1/c5-investor-tablet.mp4",
              frames: 330,
              startFrom: 0,
              focal: "50% 48%",
              playbackRate: 1,
              motion: "pan-right",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-openai-ipo-450-billion-burn/r1/c3-stock-graphic.mp4",
              frames: 272,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-openai-ipo-450-billion-burn/r1/c4-city-night.mp4",
              frames: 276,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dip-black",
            },
          ],
          statCards: {
            1: { big: "450亿美元", label: "一年要烧掉的现金" },
            3: { big: "1.3倍", label: "预计烧钱是营收的1.3倍" },
            6: { big: "十亿分之五", label: "一年240美元占烧钱比例" },
          },
          quoteIdx: 9,
        }}
      />
      <Composition
        id="XhsMemory300To1800Micron"
        component={XhsVideo}
        durationInFrames={timelineMemory300To1800Micron.durationInFrames}
        fps={timelineMemory300To1800Micron.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineMemory300To1800Micron.title,
          date: timelineMemory300To1800Micron.date,
          tag: "内存涨价 · 画面示意",
          audioSrc: timelineMemory300To1800Micron.audio,
          bgmSrc: "media/clips-memory-300-to-1800-micron/r1/score.mp3",
          captions: timelineMemory300To1800Micron.captions,
          clips: [
            {
              src: "media/clips-memory-300-to-1800-micron/r1/c1-circuit-board.mp4",
              frames: 410,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-memory-300-to-1800-micron/r1/c2-chip-factory.mp4",
              frames: 282,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pan-right",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-memory-300-to-1800-micron/r1/c3-data-center.mp4",
              frames: 300,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-memory-300-to-1800-micron/r1/c4-man-laptop.mp4",
              frames: 335,
              startFrom: 0,
              focal: "50% 42%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dip-black",
            },
          ],
          statCards: {
            2: { big: "472亿美元", label: "美光单季净利润" },
            3: { big: "87%", label: "美光单季毛利率" },
            7: { big: "30%–40%", label: "电脑整机同比涨幅" },
          },
          quoteIdx: 9,
        }}
      />
      <Composition
        id="XhsChatgptLiveVideoEyes"
        component={XhsVideo}
        durationInFrames={timelineChatgptLiveVideoEyes.durationInFrames}
        fps={timelineChatgptLiveVideoEyes.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineChatgptLiveVideoEyes.title,
          date: timelineChatgptLiveVideoEyes.date,
          tag: "AI摄像头 · 画面示意",
          audioSrc: timelineChatgptLiveVideoEyes.audio,
          bgmSrc: "media/clips-chatgpt-live-video-eyes/r1/score.mp3",
          captions: timelineChatgptLiveVideoEyes.captions,
          transitions: variantChatgptLiveVideoEyes.transitions,
          statCards: variantChatgptLiveVideoEyes.statCards,
          clips: [
            {
              src: "media/clips-chatgpt-live-video-eyes/r1/c1-video-call-man.mp4",
              frames: 250,
              startFrom: 0,
              focal: "50% 42%",
              playbackRate: 1,
              motion: "push",
            },
            {
              src: "media/clips-chatgpt-live-video-eyes/r1/c2-video-call-coffee.mp4",
              frames: 320,
              startFrom: 0,
              focal: "50% 40%",
              playbackRate: 1,
              motion: "pan-right",
            },
            {
              src: "media/clips-chatgpt-live-video-eyes/r1/c3-vlogger-camera.mp4",
              frames: 400,
              startFrom: 0,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "pull",
            },
            {
              src: "media/clips-chatgpt-live-video-eyes/r1/c4-frustrated-furniture.mp4",
              frames: 339,
              startFrom: 0,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "push",
            },
          ],
          quoteIdx: timelineChatgptLiveVideoEyes.captions.length - 1,
        }}
      />
      <Composition
        id="DyAppsShutDoorAlibabaAmap"
        component={XhsVideo}
        durationInFrames={timelineAppsShutDoorAlibabaAmapDy.durationInFrames}
        fps={timelineAppsShutDoorAlibabaAmapDy.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineAppsShutDoorAlibabaAmapDy.title,
          date: timelineAppsShutDoorAlibabaAmapDy.date,
          tag: "AI助手 · 画面示意",
          audioSrc: timelineAppsShutDoorAlibabaAmapDy.audio,
          bgmSrc: "media/clips-apps-shut-door-alibaba-amap-dy/r1/score.mp3",
          captions: timelineAppsShutDoorAlibabaAmapDy.captions,
          transitions: variantAppsShutDoorAlibabaAmapDy.transitions,
          statCards: variantAppsShutDoorAlibabaAmapDy.statCards,
          clips: [
            {
              src: "media/clips-apps-shut-door-alibaba-amap-dy/r1/c1-phone-typing.mp4",
              frames: 330,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
            },
            {
              src: "media/clips-apps-shut-door-alibaba-amap-dy/r1/c2-phone-map.mp4",
              frames: 280,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pan-right",
            },
            {
              src: "media/clips-apps-shut-door-alibaba-amap-dy/r1/c3-confused-app.mp4",
              frames: 434,
              startFrom: 0,
              focal: "50% 38%",
              playbackRate: 1,
              motion: "pull",
            },
            {
              src: "media/clips-apps-shut-door-alibaba-amap-dy/r1/c4-scroll-page.mp4",
              frames: 296,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
            },
          ],
          quoteIdx: timelineAppsShutDoorAlibabaAmapDy.captions.length - 1,
        }}
      />
      <Composition
        id="BiliNeelNandaAiChernobyl"
        component={XhsVideo}
        durationInFrames={timelineNeelNandaAiChernobylBili.durationInFrames}
        fps={timelineNeelNandaAiChernobylBili.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineNeelNandaAiChernobylBili.title,
          date: timelineNeelNandaAiChernobylBili.date,
          tag: "AI安全 · 画面示意",
          audioSrc: timelineNeelNandaAiChernobylBili.audio,
          bgmSrc: "media/clips-neel-nanda-ai-chernobyl-bili/r1/score.mp3",
          captions: timelineNeelNandaAiChernobylBili.captions,
          transitions: variantNeelNandaAiChernobylBili.transitions,
          statCards: variantNeelNandaAiChernobylBili.statCards,
          clips: [
            {
              src: "media/clips-neel-nanda-ai-chernobyl-bili/r1/c1-blackboard-formulas.mp4",
              frames: 350,
              startFrom: 0,
              focal: "50% 35%",
              playbackRate: 1,
              motion: "push",
            },
            {
              src: "media/clips-neel-nanda-ai-chernobyl-bili/r1/c2-scientists-talking.mp4",
              frames: 330,
              startFrom: 0,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "pan-right",
            },
            {
              src: "media/clips-neel-nanda-ai-chernobyl-bili/r1/c3-datacenter-laptop.mp4",
              frames: 345,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
            },
            {
              src: "media/clips-neel-nanda-ai-chernobyl-bili/r1/c4-datacenter-night.mp4",
              frames: 320,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
            },
          ],
          quoteIdx: timelineNeelNandaAiChernobylBili.captions.length - 1,
        }}
      />
      <Composition
        id="XhsT800TripleFlip"
        component={XhsVideo}
        durationInFrames={timelineT800TripleFlip.durationInFrames}
        fps={timelineT800TripleFlip.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineT800TripleFlip.title,
          date: timelineT800TripleFlip.date,
          tag: "人形机器人 · 画面示意",
          audioSrc: timelineT800TripleFlip.audio,
          bgmSrc: "media/clips-t800-triple-flip/r1/score.mp3",
          captions: timelineT800TripleFlip.captions,
          transitions: variantT800TripleFlipXhs.transitions,
          statCards: variantT800TripleFlipXhs.statCards,
          clips: [
            {
              src: "media/clips-t800-triple-flip/r1/c1-humanoid-robot.mp4",
              frames: 320,
              startFrom: 0,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "push",
            },
            {
              src: "media/clips-t800-triple-flip/r1/c3-electronics-assembly.mp4",
              frames: 420,
              startFrom: 0,
              focal: "50% 55%",
              playbackRate: 1,
              motion: "pan-right",
            },
            {
              src: "media/clips-t800-triple-flip/r1/c4-parcels-conveyor.mp4",
              frames: 200,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
            },
            {
              src: "media/clips-t800-triple-flip/r1/c5-robot-electronics.mp4",
              frames: 416,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
            },
          ],
          quoteIdx: timelineT800TripleFlip.captions.length - 1,
        }}
      />
      <Composition
        id="DyFaaSmartAiWhistleblower"
        component={XhsVideo}
        durationInFrames={timelineFaaSmartAiWhistleblowerDy.durationInFrames}
        fps={timelineFaaSmartAiWhistleblowerDy.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineFaaSmartAiWhistleblowerDy.title,
          date: timelineFaaSmartAiWhistleblowerDy.date,
          tag: "AI空管 · 画面示意",
          audioSrc: timelineFaaSmartAiWhistleblowerDy.audio,
          bgmSrc: "media/clips-faa-smart-ai-whistleblower-dy/r1/score.mp3",
          captions: timelineFaaSmartAiWhistleblowerDy.captions,
          transitions: variantFaaSmartAiWhistleblowerDy.transitions,
          statCards: variantFaaSmartAiWhistleblowerDy.statCards,
          clips: [
            {
              src: "media/clips-faa-smart-ai-whistleblower-dy/r1/c1-cockpit-landing.mp4",
              frames: 300,
              startFrom: 0,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "push",
            },
            {
              src: "media/clips-faa-smart-ai-whistleblower-dy/r1/c2-airport-radar.mp4",
              frames: 170,
              startFrom: 0,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "pull",
            },
            {
              src: "media/clips-faa-smart-ai-whistleblower-dy/r1/c3-angry-passengers.mp4",
              frames: 417,
              startFrom: 0,
              focal: "50% 40%",
              playbackRate: 1,
              motion: "pan-right",
            },
            {
              src: "media/clips-faa-smart-ai-whistleblower-dy/r1/c4-night-landing.mp4",
              frames: 400,
              startFrom: 0,
              focal: "50% 55%",
              playbackRate: 1,
              motion: "push",
            },
          ],
          quoteIdx: timelineFaaSmartAiWhistleblowerDy.captions.length - 1,
        }}
      />
      <Composition
        id="BiliFaaSmartAiWhistleblower"
        component={XhsVideo}
        durationInFrames={timelineFaaSmartAiWhistleblowerBili.durationInFrames}
        fps={timelineFaaSmartAiWhistleblowerBili.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineFaaSmartAiWhistleblowerBili.title,
          date: timelineFaaSmartAiWhistleblowerBili.date,
          tag: "AI空管 · 画面示意",
          audioSrc: timelineFaaSmartAiWhistleblowerBili.audio,
          bgmSrc: "media/clips-faa-smart-ai-whistleblower-bili/r1/score.mp3",
          captions: timelineFaaSmartAiWhistleblowerBili.captions,
          transitions: variantFaaSmartAiWhistleblowerBili.transitions,
          statCards: variantFaaSmartAiWhistleblowerBili.statCards,
          clips: [
            {
              src: "media/clips-faa-smart-ai-whistleblower-bili/r1/c2-checkin-counter.mp4",
              frames: 413,
              startFrom: 0,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "push",
            },
            {
              src: "media/clips-faa-smart-ai-whistleblower-bili/r1/c1-airport-crowd.mp4",
              frames: 300,
              startFrom: 0,
              focal: "50% 55%",
              playbackRate: 1,
              motion: "pan-right",
            },
            {
              src: "media/clips-faa-smart-ai-whistleblower-bili/r1/c3-dusk-boarding.mp4",
              frames: 160,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
            },
            {
              src: "media/clips-faa-smart-ai-whistleblower-bili/r1/c4-plane-takeoff-dusk.mp4",
              frames: 500,
              startFrom: 0,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "push",
            },
          ],
          quoteIdx: timelineFaaSmartAiWhistleblowerBili.captions.length - 1,
        }}
      />
      <Composition
        id="XhsEim1AgentsWedding"
        component={XhsVideo}
        durationInFrames={timelineEim1AgentsWedding.durationInFrames}
        fps={timelineEim1AgentsWedding.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineEim1AgentsWedding.title,
          date: timelineEim1AgentsWedding.date,
          tag: "AI智能体 · 画面示意",
          audioSrc: timelineEim1AgentsWedding.audio,
          bgmSrc: "media/clips-eim1-agents-wedding/r1/score.mp3",
          captions: timelineEim1AgentsWedding.captions,
          transitions: variantEim1AgentsWeddingXhs.transitions,
          statCards: variantEim1AgentsWeddingXhs.statCards,
          clips: [
            {
              src: "media/clips-eim1-agents-wedding/r1/c1-night-office-phone.mp4",
              frames: 330,
              startFrom: 0,
              focal: "50% 40%",
              playbackRate: 1,
              motion: "push",
            },
            {
              src: "media/clips-eim1-agents-wedding/r1/c2-wedding-ceremony.mp4",
              frames: 250,
              startFrom: 0,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "pull",
            },
            {
              src: "media/clips-eim1-agents-wedding/r1/c3-reading-poetry.mp4",
              frames: 330,
              startFrom: 0,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "pan-right",
            },
            {
              src: "media/clips-eim1-agents-wedding/r1/c4-closing-laptop.mp4",
              frames: 348,
              startFrom: 0,
              focal: "50% 40%",
              playbackRate: 1,
              motion: "push",
            },
          ],
          quoteIdx: timelineEim1AgentsWedding.captions.length - 1,
        }}
      />
      <Composition
        id="DyEim1AgentsWedding"
        component={XhsVideo}
        durationInFrames={timelineEim1AgentsWeddingDy.durationInFrames}
        fps={timelineEim1AgentsWeddingDy.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineEim1AgentsWeddingDy.title,
          date: timelineEim1AgentsWeddingDy.date,
          tag: "AI智能体 · 画面示意",
          audioSrc: timelineEim1AgentsWeddingDy.audio,
          bgmSrc: "media/clips-eim1-agents-wedding-dy/r1/score.mp3",
          captions: timelineEim1AgentsWeddingDy.captions,
          transitions: variantEim1AgentsWeddingDy.transitions,
          statCards: variantEim1AgentsWeddingDy.statCards,
          clips: [
            {
              src: "media/clips-eim1-agents-wedding-dy/r1/c1-just-married.mp4",
              frames: 215,
              startFrom: 0,
              focal: "50% 40%",
              playbackRate: 1,
              motion: "push",
            },
            {
              src: "media/clips-eim1-agents-wedding-dy/r1/c2-code-hands.mp4",
              frames: 330,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pan-left",
            },
            {
              src: "media/clips-eim1-agents-wedding-dy/r1/c3-writing-notebook.mp4",
              frames: 300,
              startFrom: 0,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "pull",
            },
            {
              src: "media/clips-eim1-agents-wedding-dy/r1/c4-server-racks.mp4",
              frames: 327,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
            },
          ],
          quoteIdx: timelineEim1AgentsWeddingDy.captions.length - 1,
        }}
      />
      <Composition
        id="BiliSenateChipExportBill"
        component={XhsVideo}
        durationInFrames={timelineSenateChipExportBillBili.durationInFrames}
        fps={timelineSenateChipExportBillBili.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineSenateChipExportBillBili.title,
          date: timelineSenateChipExportBillBili.date,
          tag: "芯片出口 · 画面示意",
          audioSrc: timelineSenateChipExportBillBili.audio,
          bgmSrc: "media/clips-senate-chip-export-bill-bili/r1/score.mp3",
          captions: timelineSenateChipExportBillBili.captions,
          transitions: variantSenateChipExportBillBili.transitions,
          statCards: variantSenateChipExportBillBili.statCards,
          clips: [
            {
              src: "media/clips-senate-chip-export-bill-bili/r1/c1-circuit-boards-factory.mp4",
              frames: 310,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
            },
            {
              src: "media/clips-senate-chip-export-bill-bili/r1/c2-port-cranes.mp4",
              frames: 230,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pan-right",
            },
            {
              src: "media/clips-senate-chip-export-bill-bili/r1/c3-fiber-optics.mp4",
              frames: 430,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
            },
            {
              src: "media/clips-senate-chip-export-bill-bili/r1/c4-soldering.mp4",
              frames: 423,
              startFrom: 0,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "push",
            },
          ],
          quoteIdx: timelineSenateChipExportBillBili.captions.length - 1,
        }}
      />
      <Composition
        id="XhsGoogle1bFineKidsAi"
        component={XhsVideo}
        durationInFrames={timelineGoogle1bFineKidsAi.durationInFrames}
        fps={timelineGoogle1bFineKidsAi.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineGoogle1bFineKidsAi.title,
          date: timelineGoogle1bFineKidsAi.date,
          tag: "AI与孩子 · 画面示意",
          audioSrc: timelineGoogle1bFineKidsAi.audio,
          bgmSrc: "media/clips-google-1b-fine-kids-ai/r1/score.mp3",
          captions: timelineGoogle1bFineKidsAi.captions,
          clips: [
            {
              src: "media/clips-google-1b-fine-kids-ai/r1/c1-girls-phone.mp4",
              frames: 330,
              startFrom: 0,
              focal: "50% 42%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-google-1b-fine-kids-ai/r1/c2-mom-daughter.mp4",
              frames: 256,
              startFrom: 0,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "pan-right",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-google-1b-fine-kids-ai/r1/c3-classroom.mp4",
              frames: 478,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-google-1b-fine-kids-ai/r1/c4-boy-study.mp4",
              frames: 128,
              startFrom: 0,
              focal: "50% 42%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dip-black",
            },
          ],
          statCards: {
            1: { big: "10亿美元", label: "谷歌认罚金额" },
            2: { big: "2.5倍", label: "上一家纪录的两倍半" },
            7: { big: "1个多月", label: "开关就装上了" },
          },
          quoteIdx: 8,
        }}
      />
      <Composition
        id="XhsAiDesignedHairLossDrug"
        component={XhsVideo}
        durationInFrames={timelineAiDesignedHairLossDrug.durationInFrames}
        fps={timelineAiDesignedHairLossDrug.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineAiDesignedHairLossDrug.title,
          date: timelineAiDesignedHairLossDrug.date,
          tag: "AI制药 · 画面示意",
          audioSrc: timelineAiDesignedHairLossDrug.audio,
          bgmSrc: "media/clips-ai-designed-hair-loss-drug/r1/score.mp3",
          captions: timelineAiDesignedHairLossDrug.captions,
          clips: [
            {
              src: "media/clips-ai-designed-hair-loss-drug/r1/c1-touch-hair.mp4",
              frames: 298,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-ai-designed-hair-loss-drug/r1/c2-lab-prepare.mp4",
              frames: 320,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pan-right",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-ai-designed-hair-loss-drug/r1/c3-microscope.mp4",
              frames: 420,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-ai-designed-hair-loss-drug/r1/c4-cells.mp4",
              frames: 272,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dip-black",
            },
          ],
          statCards: {
            2: { big: "30.6根", label: "每平方厘米多长的粗头发" },
            4: { big: "九成→三成三", label: "股价先涨后跌" },
            5: { big: "只有7人", label: "给出数字的那一组" },
          },
          quoteIdx: timelineAiDesignedHairLossDrug.captions.length - 1,
        }}
      />
      <Composition
        id="XhsAiDatingAgent"
        component={XhsVideo}
        durationInFrames={timelineAiDatingAgent.durationInFrames}
        fps={timelineAiDatingAgent.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineAiDatingAgent.title,
          date: timelineAiDatingAgent.date,
          tag: "AI防骗 · 画面示意",
          audioSrc: timelineAiDatingAgent.audio,
          bgmSrc: "media/clips-ai-dating-agent/r1/score.mp3",
          captions: timelineAiDatingAgent.captions,
          clips: [
            {
              src: "media/clips-ai-dating-agent/r1/c1-typing-closeup.mp4",
              frames: 360,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-ai-dating-agent/r1/c2-man-texting.mp4",
              frames: 320,
              startFrom: 1,
              focal: "45% 50%",
              playbackRate: 1,
              motion: "pan-right",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-ai-dating-agent/r1/c3-scroll-social.mp4",
              frames: 330,
              startFrom: 2,
              focal: "55% 45%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-ai-dating-agent/r1/c4-date-talk.mp4",
              frames: 282,
              startFrom: 3,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dip-black",
            },
          ],
          statCards: {
            2: { big: "49个", label: "两天聊出的匹配" },
            4: { big: "只有2人", label: "发现对面是AI" },
            7: { big: "13%", label: "匹配率翻倍" },
          },
          quoteIdx: timelineAiDatingAgent.captions.length - 1,
        }}
      />
      <Composition
        id="XhsFuchengWangzheGame"
        component={XhsVideo}
        durationInFrames={timelineFuchengWangzheGame.durationInFrames}
        fps={timelineFuchengWangzheGame.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineFuchengWangzheGame.title,
          date: timelineFuchengWangzheGame.date,
          tag: "AI效率 · 画面示意",
          audioSrc: timelineFuchengWangzheGame.audio,
          bgmSrc: "media/clips-fucheng-wangzhe-game/r1/score.mp3",
          captions: timelineFuchengWangzheGame.captions,
          clips: [
            {
              src: "media/clips-fucheng-wangzhe-game/r1/c1-dev-celebrates.mp4",
              frames: 360,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 0.85,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-fucheng-wangzhe-game/r1/c2-code-screen.mp4",
              frames: 278,
              startFrom: 1,
              focal: "50% 50%",
              playbackRate: 0.85,
              motion: "pan-right",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-fucheng-wangzhe-game/r1/c3-gamer-mouse.mp4",
              frames: 290,
              startFrom: 2,
              focal: "50% 50%",
              playbackRate: 0.85,
              motion: "pull",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-fucheng-wangzhe-game/r1/c4-typing.mp4",
              frames: 306,
              startFrom: 3,
              focal: "50% 50%",
              playbackRate: 0.85,
              motion: "push",
              cutStyle: "dip-black",
            },
          ],
          statCards: {
            1: { big: "5→20分钟", label: "他自己改了口" },
            3: { big: "整整一夜", label: "上个月同一件事" },
            7: { big: "能跑的壳子", label: "游戏圈这样评价" },
          },
          quoteIdx: timelineFuchengWangzheGame.captions.length - 1,
        }}
      />
      <Composition
        id="XhsGeminiAgentSpendsYourMoney"
        component={XhsVideo}
        durationInFrames={timelineGeminiAgentSpendsYourMoney.durationInFrames}
        fps={timelineGeminiAgentSpendsYourMoney.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineGeminiAgentSpendsYourMoney.title,
          date: timelineGeminiAgentSpendsYourMoney.date,
          tag: "AI防骗 · 画面示意",
          audioSrc: timelineGeminiAgentSpendsYourMoney.audio,
          bgmSrc: "media/clips-gemini-agent-spends-your-money/r1/score.mp3",
          captions: timelineGeminiAgentSpendsYourMoney.captions,
          clips: [
            {
              src: "media/clips-gemini-agent-spends-your-money/r1/c1-phone-call.mp4",
              frames: 435,
              startFrom: 0,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-gemini-agent-spends-your-money/r1/c2-buying-online.mp4",
              frames: 250,
              startFrom: 1,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pan-right",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-gemini-agent-spends-your-money/r1/c3-phone-card-pay.mp4",
              frames: 280,
              startFrom: 2,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-gemini-agent-spends-your-money/r1/c4-online-payment.mp4",
              frames: 224,
              startFrom: 3,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dip-black",
            },
          ],
          statCards: {
            1: { big: "免费", label: "谷歌AI助手" },
            3: { big: "$1000", label: "单笔购物预算上限" },
            5: { big: "自己付款", label: "关掉确认之后" },
          },
          quoteIdx: timelineGeminiAgentSpendsYourMoney.captions.length - 1,
        }}
      />
      <Composition
        id="XhsAiGlassesAlwaysWatching"
        component={XhsVideo}
        durationInFrames={timelineAiGlassesAlwaysWatching.durationInFrames}
        fps={timelineAiGlassesAlwaysWatching.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineAiGlassesAlwaysWatching.title,
          date: timelineAiGlassesAlwaysWatching.date,
          tag: "AI眼镜 · 画面示意",
          audioSrc: timelineAiGlassesAlwaysWatching.audio,
          bgmSrc: "media/clips-ai-glasses-always-watching/r1/score.mp3",
          captions: timelineAiGlassesAlwaysWatching.captions,
          clips: [
            {
              src: "media/clips-ai-glasses-always-watching/r1/c1-glasses-screen-reflection.mp4",
              frames: 160,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-ai-glasses-always-watching/r1/c2-restaurant-customers.mp4",
              frames: 380,
              startFrom: 1,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pan-right",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-ai-glasses-always-watching/r1/c3-shelf-glance.mp4",
              frames: 360,
              startFrom: 2,
              focal: "55% 45%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-ai-glasses-always-watching/r1/c4-phone-closeup.mp4",
              frames: 438,
              startFrom: 3,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dip-black",
            },
          ],
          statCards: {
            1: { big: "2379元", label: "国补后到手价" },
            4: { big: "一直开着", label: "环境感知镜头" },
            8: { big: "贵800元", label: "比上一代" },
          },
          quoteIdx: timelineAiGlassesAlwaysWatching.captions.length - 1,
        }}
      />
      <Composition
        id="XhsAiWorksAFullDay"
        component={XhsVideo}
        durationInFrames={timelineAiWorksAFullDay.durationInFrames}
        fps={timelineAiWorksAFullDay.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineAiWorksAFullDay.title,
          date: timelineAiWorksAFullDay.date,
          tag: "AI工具 · 画面示意",
          audioSrc: timelineAiWorksAFullDay.audio,
          bgmSrc: "media/clips-ai-works-a-full-day/r1/score.mp3",
          captions: timelineAiWorksAFullDay.captions,
          clips: [
            {
              src: "media/clips-ai-works-a-full-day/r1/c1-office-night.mp4",
              frames: 340,
              startFrom: 3,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-ai-works-a-full-day/r1/c2-typing-top.mp4",
              frames: 300,
              startFrom: 1,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-ai-works-a-full-day/r1/c3-video-editing.mp4",
              frames: 300,
              startFrom: 2,
              focal: "45% 45%",
              playbackRate: 1,
              motion: "pan-right",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-ai-works-a-full-day/r1/c4-late-break.mp4",
              frames: 261,
              startFrom: 10,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dip-black",
            },
          ],
          statCards: {
            0: { big: "3倍", label: "账单多花的钱" },
            3: { big: "25万行", label: "12小时删掉的代码" },
            5: { big: "-1分", label: "常规任务得分变化" },
          },
          quoteIdx: timelineAiWorksAFullDay.captions.length - 1,
        }}
      />
      <Composition
        id="XhsAiClonedThePolice"
        component={XhsVideo}
        durationInFrames={timelineAiClonedThePolice.durationInFrames}
        fps={timelineAiClonedThePolice.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineAiClonedThePolice.title,
          date: timelineAiClonedThePolice.date,
          tag: "反诈 · 画面示意",
          audioSrc: timelineAiClonedThePolice.audio,
          bgmSrc: "media/clips-ai-cloned-the-police/r1/score.mp3",
          captions: timelineAiClonedThePolice.captions,
          clips: [
            {
              src: "media/clips-ai-cloned-the-police/r1/c1-confused-elderly.mp4",
              frames: 400,
              startFrom: 0,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-ai-cloned-the-police/r1/c2-apartment-phone.mp4",
              frames: 320,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-ai-cloned-the-police/r1/c3-police-call.mp4",
              frames: 300,
              startFrom: 0,
              focal: "50% 45%",
              playbackRate: 1,
              motion: "pan-left",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-ai-cloned-the-police/r1/c4-parcel.mp4",
              frames: 249,
              startFrom: 10,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dip-black",
            },
          ],
          statCards: {
            2: { big: "200元", label: "先交的订金" },
            7: { big: "2万多", label: "快递员拦下的到付件" },
            8: { big: "4.7万条", label: "清理的冒用名人AI内容" },
          },
          quoteIdx: timelineAiClonedThePolice.captions.length - 1,
        }}
      />
      <Composition
        id="XhsLuchen71yiValuation"
        component={XhsVideo}
        durationInFrames={timelineLuchen71yiValuation.durationInFrames}
        fps={timelineLuchen71yiValuation.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineLuchen71yiValuation.title,
          date: timelineLuchen71yiValuation.date,
          tag: "人工智能 · 画面示意",
          audioSrc: timelineLuchen71yiValuation.audio,
          bgmSrc: "media/clips-luchen-71yi-valuation/r1/score.mp3",
          captions: timelineLuchen71yiValuation.captions,
          clips: [
            {
              src: "media/clips-luchen-71yi-valuation/r1/merged-30.mp4",
              frames: 341,
              startFrom: 0,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-luchen-71yi-valuation/r1/merged-30.mp4",
              frames: 341,
              startFrom: 421,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-luchen-71yi-valuation/r1/merged-30.mp4",
              frames: 341,
              startFrom: 842,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pan-left",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-luchen-71yi-valuation/r1/merged-30.mp4",
              frames: 341,
              startFrom: 1263,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-luchen-71yi-valuation/r1/merged-30.mp4",
              frames: 341,
              startFrom: 1684,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "dip-black",
            },
          ],
          statCards: {
            0: { big: "71亿", label: "潞晨科技 · 投后估值" },
            3: { big: "11家", label: "B+ 轮融资 · 机构" },
            9: { big: "万亿", label: "单日最高 Token 产出" },
          },
          quoteIdx: timelineLuchen71yiValuation.captions.length - 1,
        }}
      />
      <Composition
        id="XhsJianyingAlibabaModel"
        component={XhsVideo}
        durationInFrames={timelineJianyingAlibabaModel.durationInFrames}
        fps={timelineJianyingAlibabaModel.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineJianyingAlibabaModel.title,
          date: timelineJianyingAlibabaModel.date,
          tag: "科技 · 画面示意",
          audioSrc: timelineJianyingAlibabaModel.audio,
          bgmSrc: "media/clips-jianying-alibaba-model/r1/score.mp3",
          captions: timelineJianyingAlibabaModel.captions,
          clips: [
            {
              src: "media/clips-jianying-alibaba-model/r1/k04-editing-workstation.mp4",
              frames: 555,
              focal: "50% 50%",
              playbackRate: 0.9,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-jianying-alibaba-model/r1/k05-female-editor.mp4",
              frames: 440,
              focal: "50% 50%",
              playbackRate: 0.9,
              motion: "pan-left",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-jianying-alibaba-model/r1/k01-cursor-editing.mp4",
              frames: 280,
              focal: "50% 50%",
              playbackRate: 0.9,
              motion: "pull",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-jianying-alibaba-model/r1/k03-color-correction.mp4",
              frames: 115,
              focal: "50% 50%",
              playbackRate: 0.9,
              motion: "push",
              cutStyle: "dip-black",
            },
          ],
          statCards: {
            1: { big: "3.74", label: "字节自家 元/秒" },
            3: { big: "54", label: "阿里 元/45秒" },
            8: { big: "3倍", label: "价格差" },
          },
          quoteIdx: timelineJianyingAlibabaModel.captions.length - 1,
        }}
      />
      <Composition
        id="XhsHappywanPricePerSecond"
        component={XhsVideo}
        durationInFrames={timelineHappywanPricePerSecond.durationInFrames}
        fps={timelineHappywanPricePerSecond.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineHappywanPricePerSecond.title,
          date: timelineHappywanPricePerSecond.date,
          tag: "人工智能 · 画面示意",
          audioSrc: timelineHappywanPricePerSecond.audio,
          bgmSrc: "media/clips-happywan-price-per-second/r1/score.mp3",
          captions: timelineHappywanPricePerSecond.captions,
          clips: [
            {
              src: "media/clips-happywan-price-per-second/r1/k01-clapperboard.mp4",
              frames: 400,
              focal: "50% 50%",
              playbackRate: 0.9,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-happywan-price-per-second/r1/k02-money-machine.mp4",
              frames: 360,
              focal: "50% 50%",
              playbackRate: 0.9,
              motion: "pan-left",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-happywan-price-per-second/r1/k03-camera-talk.mp4",
              frames: 380,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-happywan-price-per-second/r1/k04-camera-lens.mp4",
              frames: 290,
              focal: "50% 50%",
              playbackRate: 0.9,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-happywan-price-per-second/r1/k05-vlogger.mp4",
              frames: 285,
              focal: "50% 50%",
              playbackRate: 0.9,
              motion: "pan-right",
              cutStyle: "dip-black",
            },
          ],
          statCards: {
            0: { big: "54", label: "元 · 一条45秒1080P视频" },
            2: { big: "1.2", label: "元/秒 · 1080P 官方价" },
            5: { big: "70组", label: "参考素材 · 图50 视频10 音频10" },
            9: { big: "10条", label: "先出十条，再挑一条" },
          },
          quoteIdx: timelineHappywanPricePerSecond.captions.length - 1,
        }}
      />
      <Composition
        id="XhsTeslaSpacexBreakup"
        component={XhsVideo}
        durationInFrames={timelineTeslaSpacexBreakup.durationInFrames}
        fps={timelineTeslaSpacexBreakup.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineTeslaSpacexBreakup.title,
          date: timelineTeslaSpacexBreakup.date,
          tag: "商业 · 画面示意",
          audioSrc: timelineTeslaSpacexBreakup.audio,
          bgmSrc: "media/clips-tesla-spacex-breakup/r1/score.mp3",
          captions: timelineTeslaSpacexBreakup.captions,
          clips: [
            {
              src: "media/clips-tesla-spacex-breakup/r1/k01-electric-charging.mp4",
              frames: 400,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-tesla-spacex-breakup/r1/k02-rocket-plume.mp4",
              frames: 330,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-tesla-spacex-breakup/r1/k04-exec-meeting.mp4",
              frames: 350,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pan-left",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-tesla-spacex-breakup/r1/k03-stock-trend.mp4",
              frames: 367,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dip-black",
            },
          ],
          statCards: {
            1: { big: "10%", label: "特斯拉单日跌幅" },
            4: { big: "12%", label: "盘中最大跌幅" },
          },
          quoteIdx: timelineTeslaSpacexBreakup.captions.length - 1,
        }}
      />
      <Composition
        id="XhsFifteenMinutes"
        component={XhsVideo}
        durationInFrames={timelineFifteenMinutes.durationInFrames}
        fps={timelineFifteenMinutes.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineFifteenMinutes.title,
          date: timelineFifteenMinutes.date,
          tag: "人工智能 · 画面示意",
          audioSrc: timelineFifteenMinutes.audio,
          bgmSrc: "media/clips-fifteen-minutes-to-a-human/r1/score.mp3",
          captions: timelineFifteenMinutes.captions,
          clips: [
            {
              src: "media/clips-fifteen-minutes-to-a-human/r1/k01-phone-call.mp4",
              frames: 380,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dissolve",
            },
            {
              src: "media/clips-fifteen-minutes-to-a-human/r1/k02-call-center.mp4",
              frames: 330,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pull",
              cutStyle: "push-in",
            },
            {
              src: "media/clips-fifteen-minutes-to-a-human/r1/k05-typing-phone.mp4",
              frames: 220,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "pan-left",
              cutStyle: "slide-left",
            },
            {
              src: "media/clips-fifteen-minutes-to-a-human/r1/k06-scrolling-phone.mp4",
              frames: 561,
              focal: "50% 50%",
              playbackRate: 1,
              motion: "push",
              cutStyle: "dip-black",
            },
          ],
          statCards: {
            3: { big: "15分钟", label: "转人工后必须接通的时间" },
            7: { big: "5000$", label: "首次违规最高罚款" },
          },
          quoteIdx: timelineFifteenMinutes.captions.length - 1,
        }}
      />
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
      <Composition
        id="XhsDeepseekPayPerUse"
        component={XhsVideo}
        durationInFrames={timelineDeepseekPayPerUse.durationInFrames}
        fps={timelineDeepseekPayPerUse.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineDeepseekPayPerUse.title,
          date: timelineDeepseekPayPerUse.date,
          audioSrc: timelineDeepseekPayPerUse.audio,
          bgmSrc: "media/clips-deepseek-pay-per-use/r1/score.mp3",
          captions: timelineDeepseekPayPerUse.captions,
          transitions: variantDeepseekPayPerUseXhs.transitions,
          statCards: variantDeepseekPayPerUseXhs.statCards,
          clips: [
            { src: "media/clips-deepseek-pay-per-use/r1/c1-woman-phone.mp4", frames: 330, startFrom: 0, focal: "50% 40%", playbackRate: 1, motion: "push" },
            { src: "media/clips-deepseek-pay-per-use/r1/c2-calculator.mp4", frames: 180, startFrom: 0, focal: "50% 45%", playbackRate: 1, motion: "pan-left" },
            { src: "media/clips-deepseek-pay-per-use/r1/c3-receipts.mp4", frames: 360, startFrom: 0, focal: "50% 45%", playbackRate: 1, motion: "pull" },
            { src: "media/clips-deepseek-pay-per-use/r1/c4-night-study.mp4", frames: 331, startFrom: 0, focal: "50% 45%", playbackRate: 1, motion: "pan-right" },
          ],
          quoteIdx: timelineDeepseekPayPerUse.captions.length - 1,
        }}
      />
      <Composition
        id="DyAiEnergyJobs"
        component={XhsVideo}
        durationInFrames={timelineAiEnergyJobsDy.durationInFrames}
        fps={timelineAiEnergyJobsDy.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineAiEnergyJobsDy.title,
          date: timelineAiEnergyJobsDy.date,
          audioSrc: timelineAiEnergyJobsDy.audio,
          bgmSrc: "media/clips-ai-energy-jobs-dy/r1/score.mp3",
          captions: timelineAiEnergyJobsDy.captions,
          transitions: variantAiEnergyJobsDy.transitions,
          statCards: variantAiEnergyJobsDy.statCards,
          clips: [
            { src: "media/clips-ai-energy-jobs-dy/r1/c1-power-plant.mp4", frames: 300, startFrom: 0, focal: "50% 40%", playbackRate: 1, motion: "push" },
            { src: "media/clips-ai-energy-jobs-dy/r1/c2-pylons.mp4", frames: 290, startFrom: 0, focal: "50% 45%", playbackRate: 1, motion: "pan-right" },
            { src: "media/clips-ai-energy-jobs-dy/r1/c3-control-room.mp4", frames: 300, startFrom: 0, focal: "50% 45%", playbackRate: 1, motion: "pull" },
            { src: "media/clips-ai-energy-jobs-dy/r1/c4-solar-engineer.mp4", frames: 290, startFrom: 0, focal: "50% 40%", playbackRate: 1, motion: "pan-left" },
          ],
          quoteIdx: timelineAiEnergyJobsDy.captions.length - 1,
        }}
      />
      <Composition
        id="BiliOpenaiVoyagerGptAda"
        component={XhsVideo}
        durationInFrames={timelineOpenaiVoyagerGptAdaBili.durationInFrames}
        fps={timelineOpenaiVoyagerGptAdaBili.fps}
        width={1080}
        height={1920}
        defaultProps={{
          title: timelineOpenaiVoyagerGptAdaBili.title,
          date: timelineOpenaiVoyagerGptAdaBili.date,
          audioSrc: timelineOpenaiVoyagerGptAdaBili.audio,
          bgmSrc: "media/clips-openai-voyager-gpt-ada-bili/r1/score.mp3",
          captions: timelineOpenaiVoyagerGptAdaBili.captions,
          transitions: variantOpenaiVoyagerGptAdaBili.transitions,
          statCards: variantOpenaiVoyagerGptAdaBili.statCards,
          clips: [
            { src: "media/clips-openai-voyager-gpt-ada-bili/r1/c1-server-room.mp4", frames: 360, startFrom: 0, focal: "50% 40%", playbackRate: 1, motion: "push" },
            { src: "media/clips-openai-voyager-gpt-ada-bili/r1/c2-code-screen.mp4", frames: 190, startFrom: 0, focal: "50% 50%", playbackRate: 1, motion: "pan-left" },
            { src: "media/clips-openai-voyager-gpt-ada-bili/r1/c3-datacenter-setup.mp4", frames: 400, startFrom: 0, focal: "50% 45%", playbackRate: 1, motion: "pull" },
            { src: "media/clips-openai-voyager-gpt-ada-bili/r1/c4-developer.mp4", frames: 361, startFrom: 0, focal: "50% 45%", playbackRate: 1, motion: "pan-right" },
          ],
          quoteIdx: timelineOpenaiVoyagerGptAdaBili.captions.length - 1,
        }}
      />
    </>
  );
};
