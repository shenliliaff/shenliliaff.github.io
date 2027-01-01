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
import captions from "./generated/captions-iron.json";

const FPS = 30;
// 3710 帧 ≈ 123.64s，完整音频未切
const COVER_TITLE_1 = "机器人把老板叫成了雷军";
const COVER_TITLE_2 = "然后它真去上班了";
const COVER_SUB = "从像不像人，到能不能接班 · 一份岗位说明书";

// 复用上一支的写实镜头（不再生成新素材）。国会镜头与本篇无关，弃用。
// 每段 421 帧 ≈ 14.03s，playbackRate 0.36 保持同样慢镜节奏。
const SEG = 421;
const CLIPS = [
  "media/clips-congress/c1-livingroom.mp4", // 引入：看车展新闻 / 叫雷军
  "media/clips-congress/c1-livingroom.mp4", // 上班：八台 IRON 站店
  "media/clips-congress/c2-datacenter.mp4", // 参数：自由度 / 触觉 / 芯片
  "media/clips-congress/c2-datacenter.mp4", // 52 分贝：最在意的数字
  "media/clips-congress/c3-receipts.mp4",   // 日程表 / 实习
  "media/clips-congress/c3-receipts.mp4",   // 岗位说明书
  "media/clips-congress/c3-receipts.mp4",   // 考核 / KPI
  "media/clips-congress/c3-receipts.mp4",   // 数字不如人 / 销售顾问去向
  "media/clips-congress/c1-livingroom.mp4", // 收尾呼应：去看车时该说什么
];

// 文章亮点卡（复用同款样式）
const STAT_CARDS: Record<number, { big: string; label: string }> = {
  6: { big: "52 dB", label: "走路噪音 · 比聪明更早招人嫌" },
  9: { big: "2027", label: "1 月量产 · 下半年全球上市" },
};
const QUOTE_IDX = 24; // 我是该跟它砍价，还是该说一句，辛苦了

/** 独立封面：竖屏居中 cover 裁切去掉左上角水印（复用同款） */
export const IronCover: React.FC = () => {
  const frame = useCurrentFrame();
  const rise = spring({ frame, fps: 30, config: { damping: 200, mass: 0.7 } });
  return (
    <AbsoluteFill
      style={{ background: "#0a0d0f", fontFamily: '"PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei", "Hiragino Sans GB", sans-serif' }}
    >
      <Img
        src={staticFile("media/iron-cover-bg.png")}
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
        <div style={{ fontSize: 70, fontWeight: 800, color: "#fff", lineHeight: 1.45, textShadow: "0 3px 22px rgba(0,0,0,.8)" }}>
          {COVER_TITLE_1}
        </div>
        <div style={{ fontSize: 70, fontWeight: 800, color: "#FFE9B8", lineHeight: 1.45, textShadow: "0 3px 22px rgba(0,0,0,.8)" }}>
          {COVER_TITLE_2}
        </div>
        <div style={{ width: 72, height: 4, background: "rgba(255,255,255,.8)", margin: "36px auto 0" }} />
        <div style={{ fontSize: 26, color: "rgba(255,255,255,.82)", marginTop: 30, letterSpacing: 1, textShadow: "0 2px 12px rgba(0,0,0,.9)" }}>
          {COVER_SUB}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const IronVideo: React.FC = () => {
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
      {CLIPS.map((src, i) => (
        <Sequence key={`${src}-${i}`} from={i * SEG} durationInFrames={SEG}>
          <OffthreadVideo
            src={staticFile(src)}
            playbackRate={0.36}
            muted
            style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 50%" }}
          />
        </Sequence>
      ))}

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
        <div style={{ fontSize: 58, fontWeight: 700, lineHeight: 1.5, color: "#fff", textShadow: "0 2px 18px rgba(0,0,0,.8)" }}>
          {COVER_TITLE_1}
        </div>
        <div style={{ fontSize: 58, fontWeight: 700, lineHeight: 1.5, color: "#FFE9B8", textShadow: "0 2px 18px rgba(0,0,0,.8)" }}>
          {COVER_TITLE_2}
        </div>
        <div style={{ width: 64, height: 4, background: "rgba(255,255,255,.85)", margin: "22px auto 0" }} />
      </div>

      {/* 亮点卡 */}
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

      {/* 字幕 */}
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

      <Audio src={staticFile("media/iron.mp3")} />
    </AbsoluteFill>
  );
};
