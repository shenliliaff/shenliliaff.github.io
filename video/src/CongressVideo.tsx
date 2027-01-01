import { Audio } from "@remotion/media";
import {
  AbsoluteFill,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import captions from "./generated/captions-congress.json";

const FPS = 30;
// 2425 帧 ≈ 80.83s，完整音频 80.83s
const COVER_TITLE_1 = "出口管制，不是一堵墙";
const COVER_TITLE_2 = "是一摞补丁";
const COVER_SUB = "黄仁勋这周去国会 · 一个关于芯片的真实问题";

// 按叙事分镜（每段 421 帧 ≈ 14.03s，playbackRate 0.36 与上一版成功节奏一致）
const SEG = 421;
const CLIPS = [
  { src: "media/clips-congress/c1-livingroom.mp4", focal: "50% 50%" }, // 新闻引入 / 首尾呼应
  { src: "media/clips-congress/c4-congress.mp4", focal: "50% 50%" },    // 判词：毫无可信度
  { src: "media/clips-congress/c2-datacenter.mp4", focal: "50% 50%" },  // Blackwell / 上海数据中心
  { src: "media/clips-congress/c3-receipts.mp4", focal: "50% 50%" },    // 报销比喻 / 一摞补丁
  { src: "media/clips-congress/c4-congress.mp4", focal: "55% 50%" },    // 听证会 / 真正被审的
  { src: "media/clips-congress/c1-livingroom.mp4", focal: "50% 50%" },  // 收尾：电视上听起来差不多
];

// 文章亮点卡（克制，不营销）
const STAT_CARDS: Record<number, { big: string; label: string }> = {
  2: { big: "6 天", label: "从辞职到被扶回 CEO" },
  11: { big: "11.19", label: "新规生效 · 最新一层补丁" },
};
const QUOTE_IDX = 17; // 可在电视上，它们听起来差不多

/** 独立封面：竖屏居中 cover 裁切天然去掉左上角水印 */
export const CongressCover: React.FC = () => {
  const frame = useCurrentFrame();
  const rise = spring({ frame, fps: 30, config: { damping: 200, mass: 0.7 } });
  return (
    <AbsoluteFill
      style={{ background: "#0a0d0f", fontFamily: '"PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei", "Hiragino Sans GB", sans-serif' }}
    >
      <Img
        src={staticFile("media/congress-cover-bg.png")}
        style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 50%" }}
      />
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(0,0,0,.55) 0%, rgba(0,0,0,.30) 40%, rgba(0,0,0,.55) 72%, rgba(0,0,0,.86) 100%)",
        }}
      />
      <div
        style={{
          position: "absolute",
          top: 560,
          left: 70,
          right: 70,
          textAlign: "center",
          opacity: rise,
          transform: `translateY(${(1 - rise) * 24}px)`,
        }}
      >
        <div style={{ fontSize: 76, fontWeight: 800, color: "#fff", lineHeight: 1.45, textShadow: "0 3px 22px rgba(0,0,0,.8)" }}>
          {COVER_TITLE_1}
        </div>
        <div style={{ fontSize: 76, fontWeight: 800, color: "#FFE9B8", lineHeight: 1.45, textShadow: "0 3px 22px rgba(0,0,0,.8)" }}>
          {COVER_TITLE_2}
        </div>
        <div style={{ width: 72, height: 4, background: "rgba(255,255,255,.8)", margin: "36px auto 0" }} />
        <div style={{ fontSize: 28, color: "rgba(255,255,255,.82)", marginTop: 30, letterSpacing: 1, textShadow: "0 2px 12px rgba(0,0,0,.9)" }}>
          {COVER_SUB}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const CongressVideo: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const tMs = (frame / FPS) * 1000;

  const idx = captions.findIndex((c) => tMs >= c.startMs && tMs < c.endMs);
  const active = idx >= 0 ? captions[idx] : null;
  const startFrame = active ? Math.round((active.startMs / 1000) * FPS) : 0;
  const local = Math.max(0, frame - startFrame);

  const enter = spring({ frame: local, fps, config: { damping: 200, mass: 0.6 } });
  const capY = interpolate(enter, [0, 1], [26, 0]);
  const capOpacity = interpolate(local, [0, 8], [0, 1], { extrapolateRight: "clamp" });

  // 开场封面标题：约 4.7s 淡出，不遮挡字幕（一上一下）
  const titleOpacity = interpolate(frame, [4, 20, 110, 145], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const card = STAT_CARDS[idx];
  const cardEnter = spring({ frame: local - 4, fps, config: { damping: 200, mass: 0.8 } });

  return (
    <AbsoluteFill
      style={{ background: "#0a0d0f", fontFamily: '"PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei", "Hiragino Sans GB", sans-serif' }}
    >
      {/* 背景分镜：竖屏居中 cover，左上角 AI 角标被裁掉 */}
      {CLIPS.map((c, i) => (
        <Sequence key={`${c.src}-${i}`} from={i * SEG} durationInFrames={SEG}>
          <OffthreadVideo
            src={staticFile(c.src)}
            playbackRate={0.36}
            muted
            style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: c.focal }}
          />
        </Sequence>
      ))}

      {/* 中性暗化，不用企业色 */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(0,0,0,.42) 0%, rgba(0,0,0,.08) 32%, rgba(0,0,0,.24) 62%, rgba(0,0,0,.76) 100%)",
        }}
      />

      {/* 开场标题 */}
      <div
        style={{
          position: "absolute",
          top: 300,
          left: 60,
          right: 60,
          opacity: titleOpacity,
          textAlign: "center",
          transform: `translateY(${(1 - titleOpacity) * 18}px)`,
        }}
      >
        <div style={{ fontSize: 60, fontWeight: 700, lineHeight: 1.5, color: "#fff", textShadow: "0 2px 18px rgba(0,0,0,.8)" }}>
          {COVER_TITLE_1}
        </div>
        <div style={{ fontSize: 60, fontWeight: 700, lineHeight: 1.5, color: "#FFE9B8", textShadow: "0 2px 18px rgba(0,0,0,.8)" }}>
          {COVER_TITLE_2}
        </div>
        <div style={{ width: 64, height: 4, background: "rgba(255,255,255,.85)", margin: "22px auto 0" }} />
        <div style={{ fontSize: 24, color: "rgba(255,255,255,.8)", marginTop: 20, textShadow: "0 2px 12px rgba(0,0,0,.9)" }}>
          黄仁勋这周去国会
        </div>
      </div>

      {/* 文章亮点卡 */}
      {card && (
        <div
          style={{
            position: "absolute",
            top: 620,
            left: 0,
            right: 0,
            opacity: cardEnter,
            transform: `scale(${0.88 + cardEnter * 0.12})`,
            textAlign: "center",
          }}
        >
          <div style={{ fontSize: 120, fontWeight: 800, lineHeight: 1, color: "#FFE9B8", textShadow: "0 4px 30px rgba(0,0,0,.7)" }}>
            {card.big}
          </div>
          <div style={{ fontSize: 28, color: "#fff", marginTop: 14, textShadow: "0 2px 12px rgba(0,0,0,.9)" }}>
            {card.label}
          </div>
        </div>
      )}

      {/* 字幕：大白字黑描边，小红书原生观感 */}
      {active && (
        <div
          style={{
            position: "absolute",
            bottom: 300,
            left: 52,
            right: 52,
            opacity: capOpacity,
            transform: `translateY(${capY}px)`,
            textAlign: "center",
          }}
        >
          <div
            style={{
              fontSize: idx === QUOTE_IDX ? 58 : 50,
              lineHeight: 1.62,
              fontWeight: idx === QUOTE_IDX ? 800 : 600,
              color: idx === QUOTE_IDX ? "#FFE9B8" : "#fff",
              textShadow:
                "0 2px 2px rgba(0,0,0,.95), 2px 0 2px rgba(0,0,0,.95), -2px 0 2px rgba(0,0,0,.95), 0 6px 24px rgba(0,0,0,.8)",
            }}
          >
            {active.text}
          </div>
        </div>
      )}

      <Audio src={staticFile("media/congress.mp3")} />
    </AbsoluteFill>
  );
};
