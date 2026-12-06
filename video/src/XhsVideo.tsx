import { Audio } from "@remotion/media";
import {
  AbsoluteFill,
  Easing,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import captionsCopypaste from "./generated/captions-copypaste.json";

const FPS = 30;

export type XhsTransition = "dissolve" | "push-in" | "slide-left" | "slide-up" | "dip-black";

export interface XhsCaptionItem {
  text: string;
  startMs: number;
  endMs: number;
}

export interface XhsClipItem {
  src: string;
  frames: number;
  focal: string;
  playbackRate?: number;
  motion?: "push" | "pull" | "pan-left" | "pan-right" | "none";
  cutStyle?: XhsTransition;
  startFrom?: number;
}

export interface XhsStatCard {
  big: string;
  label: string;
}

export interface XhsVideoProps {
  title?: string;
  date?: string;
  tag?: string;
  audioSrc?: string;
  bgmSrc?: string;
  bgmVolume?: number;
  captions?: XhsCaptionItem[];
  clips?: XhsClipItem[];
  statCards?: Record<number, XhsStatCard>;
  quoteIdx?: number;
  crossfadeFrames?: number;
  /** Small compliance kicker shown above the captions (e.g. "画面示意"). */
  notice?: string;
}

const DEFAULT_CLIPS: XhsClipItem[] = [
  { src: "media/clips-real/r1-desk.mp4", frames: 421, focal: "50% 50%", playbackRate: 0.36 },
  { src: "media/clips-real/r2-typing.mp4", frames: 421, focal: "50% 50%", playbackRate: 0.36 },
  { src: "media/clips-real/r3-forms.mp4", frames: 421, focal: "50% 50%", playbackRate: 0.36 },
  { src: "media/clips-real/r4-dawn.mp4", frames: 424, focal: "35% 45%", playbackRate: 0.36 },
];

const DEFAULT_STAT_CARDS: Record<number, XhsStatCard> = {
  5: { big: "99%", label: "被评为临床安全" },
  6: { big: "60.7%", label: "必查项全过" },
};

const FILM_GRAIN_SVG =
  "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.82' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.55'/%3E%3C/svg%3E\")";

const DEFAULT_TRANSITIONS: XhsTransition[] = ["dissolve", "push-in", "slide-left", "dip-black", "push-in"];

const ClipLayer: React.FC<{
  clip: XhsClipItem;
  index: number;
  durationInFrames: number;
  fadeInFrames: number;
}> = ({ clip, index, durationInFrames, fadeInFrames }) => {
  const localFrame = useCurrentFrame();
  const mode =
    clip.motion ?? (index % 3 === 0 ? "push" : index % 3 === 1 ? "pull" : "pan-left");
  const cutStyle: XhsTransition =
    clip.cutStyle ?? DEFAULT_TRANSITIONS[index % DEFAULT_TRANSITIONS.length];

  const progress = interpolate(localFrame, [0, Math.max(1, durationInFrames)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.sin),
  });

  let scale = 1.02;
  let tx = 0;
  let ty = 0;
  if (mode === "push") {
    scale = 1.01 + progress * 0.045;
  } else if (mode === "pull") {
    scale = 1.055 - progress * 0.045;
  } else if (mode === "pan-left") {
    scale = 1.05;
    tx = 10 - progress * 20;
  } else if (mode === "pan-right") {
    scale = 1.05;
    tx = -10 + progress * 20;
  }

  // Subtle organic handheld breathing so live-action clips never feel locked to a tripod rail
  const driftX = Math.sin((localFrame + index * 37) * 0.036) * 2.2;
  const driftY = Math.cos((localFrame + index * 23) * 0.028) * 1.6;
  tx += driftX;
  ty += driftY;

  let opacity = 1;
  let transScale = 1;
  let transX = 0;
  let transY = 0;
  let dipDim = 0;

  if (fadeInFrames > 0) {
    const enter = interpolate(localFrame, [0, fadeInFrames], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.inOut(Easing.cubic),
    });
    opacity = enter;
    if (cutStyle === "push-in") {
      transScale = interpolate(enter, [0, 1], [1.055, 1]);
    } else if (cutStyle === "slide-left") {
      transX = interpolate(enter, [0, 1], [34, 0]);
      transScale = 1.03;
    } else if (cutStyle === "slide-up") {
      transY = interpolate(enter, [0, 1], [28, 0]);
      transScale = 1.03;
    } else if (cutStyle === "dip-black") {
      dipDim = Math.sin(enter * Math.PI) * 0.42;
      transScale = interpolate(enter, [0, 1], [1.03, 1]);
    }
  }

  const finalScale = scale * transScale;

  return (
    <AbsoluteFill style={{ opacity, overflow: "hidden" }}>
      <OffthreadVideo
        src={staticFile(clip.src)}
        startFrom={clip.startFrom}
        playbackRate={clip.playbackRate ?? 0.9}
        muted
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          objectPosition: clip.focal,
          filter: "contrast(1.04) saturate(0.93) brightness(0.97)",
          transform: `scale(${finalScale.toFixed(4)}) translate3d(${(tx + transX).toFixed(2)}px, ${(ty + transY).toFixed(2)}px, 0)`,
          transformOrigin: clip.focal,
        }}
      />
      {dipDim > 0.005 && (
        <AbsoluteFill style={{ backgroundColor: `rgba(8, 8, 10, ${dipDim.toFixed(3)})` }} />
      )}
    </AbsoluteFill>
  );
};

export const XhsVideo: React.FC<XhsVideoProps> = ({
  title = "医院里最贵的工种，是复制粘贴",
  audioSrc = "media/copy-paste.mp3",
  bgmSrc = "audio/fengskb-theme.mp3",
  bgmVolume = 0.2,
  captions = captionsCopypaste,
  clips = DEFAULT_CLIPS,
  statCards = DEFAULT_STAT_CARDS,
  quoteIdx = 11,
  crossfadeFrames = 16,
  notice,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const tMs = (frame / FPS) * 1000;

  const idx = captions.findIndex((c) => tMs >= c.startMs && tMs < c.endMs);
  const active = idx >= 0 ? captions[idx] : null;
  const startFrame = active ? Math.round((active.startMs / 1000) * FPS) : 0;
  const local = Math.max(0, frame - startFrame);

  const enter = spring({ frame: local, fps, config: { damping: 200, mass: 0.6 } });
  const capY = interpolate(enter, [0, 1], [22, 0]);
  const capOpacity = interpolate(local, [0, 7], [0, 1], { extrapolateRight: "clamp" });

  // 标题：开场 4 秒淡入淡出
  const titleOpacity = interpolate(frame, [4, 18, 96, 120], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const card = statCards[idx];
  const cardEnter = spring({ frame: local - 4, fps, config: { damping: 200, mass: 0.8 } });

  let cursor = 0;
  const bg = clips.map((c, i) => {
    const overlap = i > 0 ? Math.min(crossfadeFrames, Math.floor(c.frames / 3)) : 0;
    const from = Math.max(0, cursor - overlap);
    const seqFrames = c.frames + overlap;
    cursor += c.frames;
    return (
      <Sequence key={`${c.src}-${i}`} from={from} durationInFrames={seqFrames}>
        <ClipLayer clip={c} index={i} durationInFrames={seqFrames} fadeInFrames={overlap} />
      </Sequence>
    );
  });

  return (
    <AbsoluteFill
      style={{ background: "#0c0c0d", fontFamily: '"PingFang SC", "Microsoft YaHei", "Hiragino Sans GB", sans-serif' }}
    >
      {bg}

      {/* 中性暗化 + 四角柔光暗角：保持写实画面本色并稳住文字可读性 */}
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(circle at 50% 45%, rgba(0,0,0,0) 42%, rgba(0,0,0,0.34) 100%), linear-gradient(180deg, rgba(0,0,0,.42) 0%, rgba(0,0,0,.05) 30%, rgba(0,0,0,.18) 60%, rgba(0,0,0,.74) 100%)",
        }}
      />

      {/* 极轻 35mm 胶片颗粒，消除数码暗部色带 */}
      <AbsoluteFill
        style={{
          backgroundImage: FILM_GRAIN_SVG,
          backgroundRepeat: "repeat",
          opacity: 0.035,
          mixBlendMode: "overlay",
          pointerEvents: "none",
        }}
      />

      {/* 开场标题：居中大白字，避让主体与数字卡 */}
      <div
        style={{
          position: "absolute",
          top: 235,
          left: 72,
          right: 72,
          opacity: titleOpacity,
          textAlign: "center",
          transform: `translateY(${(1 - titleOpacity) * 16}px)`,
        }}
      >
        <div
          style={{
            fontSize: 56,
            fontWeight: 700,
            lineHeight: 1.44,
            whiteSpace: "pre-line",
            color: "#fff",
            textShadow: "0 2px 22px rgba(0,0,0,.78), 0 1px 4px rgba(0,0,0,.85)",
          }}
        >
          {title}
        </div>
        <div
          style={{
            width: 56,
            height: 4,
            borderRadius: 2,
            background: "rgba(255,255,255,.85)",
            margin: "22px auto 0",
            boxShadow: "0 2px 10px rgba(0,0,0,.5)",
          }}
        />
      </div>

      {/* 数字高亮：居中偏上，暖白，带柔和暗底光晕以防亮背景吃字 */}
      {card && (
        <div
          style={{
            position: "absolute",
            top: 575,
            left: 72,
            right: 88,
            opacity: cardEnter,
            transform: `scale(${0.88 + cardEnter * 0.12})`,
            textAlign: "center",
          }}
        >
          <div
            style={{
              display: "inline-block",
              padding: "14px 34px 18px",
              borderRadius: 24,
              background: "radial-gradient(ellipse at center, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 76%)",
            }}
          >
            <div
              style={{
                fontSize: 124,
                fontWeight: 800,
                lineHeight: 1.02,
                color: "#FFE9B8",
                textShadow: "0 4px 28px rgba(0,0,0,.72), 0 2px 4px rgba(0,0,0,.85)",
              }}
            >
              {card.big}
            </div>
            <div
              style={{
                fontSize: 30,
                fontWeight: 600,
                color: "#fff",
                marginTop: 14,
                textShadow: "0 2px 14px rgba(0,0,0,.88)",
              }}
            >
              {card.label}
            </div>
          </div>
        </div>
      )}

      {/* 字幕：居中偏下、大白字黑描边，兼顾小红书右侧互动栏安全区 */}
      {(active || notice) && (
        <div
          style={{
            position: "absolute",
            bottom: 305,
            left: 72,
            right: 92,
            minHeight: notice ? 150 : undefined,
            display: "flex",
            flexDirection: "column",
            justifyContent: "flex-end",
            textAlign: "center",
          }}
        >
          {notice && (
            <div
              style={{
                position: "absolute",
                bottom: "100%",
                left: 0,
                right: 0,
                marginBottom: 22,
                fontSize: 24,
                fontWeight: 500,
                letterSpacing: 2,
                color: "rgba(255,255,255,.74)",
                textShadow: "0 1px 10px rgba(0,0,0,.9)",
              }}
            >
              {notice}
            </div>
          )}
          {active && (
            <div
              style={{
                opacity: capOpacity,
                transform: `translateY(${capY}px)`,
                fontSize: idx === quoteIdx ? 58 : 48,
                lineHeight: 1.56,
                fontWeight: idx === quoteIdx ? 800 : 600,
                color: idx === quoteIdx ? "#FFE9B8" : "#fff",
                textShadow:
                  "0 2px 3px rgba(0,0,0,.92), 2px 0 3px rgba(0,0,0,.92), -2px 0 3px rgba(0,0,0,.92), 0 -1px 3px rgba(0,0,0,.9), 0 6px 26px rgba(0,0,0,.76)",
              }}
            >
              {active.text}
            </div>
          )}
        </div>
      )}

      {bgmSrc && bgmVolume > 0 && (
        <Audio
          src={staticFile(bgmSrc)}
          loop
          volume={(f) => {
            const fadeIn = interpolate(f, [0, 18], [0, 1], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });
            const fadeOut = interpolate(
              f,
              [Math.max(0, durationInFrames - 36), durationInFrames],
              [1, 0],
              { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
            );
            // Smooth speech-aware ducking over a +/-4 frame window
            let speechWeight = 0;
            for (let k = -4; k <= 4; k++) {
              const sampleMs = ((f + k) / FPS) * 1000;
              const speaking = captions.some(
                (c) => sampleMs >= c.startMs && sampleMs <= c.endMs - 60,
              );
              if (speaking) {
                speechWeight += 1;
              }
            }
            const duck = interpolate(speechWeight / 9, [0, 1], [0.78, 0.36]);
            return bgmVolume * fadeIn * fadeOut * duck;
          }}
        />
      )}

      <Audio src={staticFile(audioSrc)} />
    </AbsoluteFill>
  );
};
