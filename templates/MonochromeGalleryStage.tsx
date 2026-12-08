import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

/**
 * Monochrome Luxury Gallery Design Tokens (Obsidian #030304 × Warm Linen #DBD2C5)
 * Zero rainbow borders, zero neon pills, zero unnecessary macOS traffic-light chrome.
 */
export const GALLERY_TOKENS = {
  obsidianBg: "#030304",
  obsidianSurface: "#08080A",
  warmLinenBg: "#DBD2C5",
  hairline: "rgba(255, 255, 255, 0.12)",
  porcelain: "#F4F3EF",
  silverMuted: "rgba(255, 255, 255, 0.52)",
  champagneGold: "#B89B72",
  mutedCrimson: "#B84A39",
} as const;

export const MonochromeGalleryStage: React.FC<{
  mode?: "dark" | "warm";
  children: React.ReactNode;
}> = ({ mode = "dark", children }) => {
  const bg = mode === "dark" ? GALLERY_TOKENS.obsidianBg : GALLERY_TOKENS.warmLinenBg;
  return (
    <AbsoluteFill
      style={{
        backgroundColor: bg,
        color: mode === "dark" ? GALLERY_TOKENS.porcelain : "#141414",
        fontFamily: '"PingFang SC", "Noto Sans SC", -apple-system, sans-serif',
        overflow: "hidden",
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

/**
 * Establish → Guided Push-In → Pull-Back Hold container (eliminates static distant grids).
 */
export const GuidedPushInCamera: React.FC<{
  focusStartFrame: number;
  focusEndFrame: number;
  targetXPercent: number; // 0..100
  targetYPercent: number; // 0..100
  maxScale?: number;
  children: React.ReactNode;
}> = ({
  focusStartFrame,
  focusEndFrame,
  targetXPercent,
  targetYPercent,
  maxScale = 1.55,
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const pushIn = spring({
    frame: Math.max(0, frame - focusStartFrame),
    fps,
    config: { damping: 24, stiffness: 90, mass: 1 },
  });
  const pullOut = spring({
    frame: Math.max(0, frame - focusEndFrame),
    fps,
    config: { damping: 24, stiffness: 80, mass: 1 },
  });

  const amount = Math.max(0, Math.min(1, pushIn - pullOut));
  const scale = interpolate(amount, [0, 1], [1, maxScale]);
  const tx = interpolate(amount, [0, 1], [0, (50 - targetXPercent) * (maxScale - 1) * 0.85]);
  const ty = interpolate(amount, [0, 1], [0, (50 - targetYPercent) * (maxScale - 1) * 0.85]);

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        transform: `translate3d(${tx}%, ${ty}%, 0) scale(${scale})`,
        transformOrigin: "50% 50%",
      }}
    >
      {children}
    </div>
  );
};

/**
 * Mathematically exact pixel-centered outro lockup (0px horizontal/vertical drift).
 */
export const ExactCenterOutro: React.FC<{
  eyebrow: string;
  brandTitle: string;
  tagline: string;
  backdrop?: React.ReactNode;
}> = ({ eyebrow, brandTitle, tagline, backdrop }) => {
  return (
    <AbsoluteFill
      style={{
        backgroundColor: GALLERY_TOKENS.obsidianBg,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      {backdrop && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          {backdrop}
        </div>
      )}
      <div
        style={{
          position: "relative",
          zIndex: 2,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          textAlign: "center",
          gap: 18,
        }}
      >
        <div
          style={{
            fontSize: 22,
            letterSpacing: "0.28em",
            color: GALLERY_TOKENS.champagneGold,
            textTransform: "uppercase",
          }}
        >
          {eyebrow}
        </div>
        <div
          style={{
            fontSize: 96,
            fontWeight: 700,
            letterSpacing: "0.08em",
            color: GALLERY_TOKENS.porcelain,
            lineHeight: 1.05,
          }}
        >
          {brandTitle}
        </div>
        <div style={{ width: 72, height: 1, backgroundColor: GALLERY_TOKENS.champagneGold }} />
        <div
          style={{
            fontSize: 28,
            letterSpacing: "0.14em",
            color: GALLERY_TOKENS.silverMuted,
          }}
        >
          {tagline}
        </div>
      </div>
    </AbsoluteFill>
  );
};
