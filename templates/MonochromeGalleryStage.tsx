import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

/**
 * hybrid-cinema-video-skill v2.0 — Monochrome Luxury Gallery Design Tokens
 * Pure Black RGB(0,0,0) Obsidian Stage × Warm Linen #DBD2C5
 * Zero blue/purple ambient fog, zero rainbow borders, zero neon pills, zero macOS traffic lights.
 */
export const GALLERY_TOKENS = {
  obsidianBg: "#000000", // Strict RGB(0,0,0) pure black corners
  obsidianSurface: "#0C0C0D",
  warmLinenBg: "#DBD2C5",
  hairline: "rgba(255, 255, 255, 0.11)",
  porcelain: "#F4F3EF",
  silverMuted: "rgba(244, 243, 239, 0.56)",
  champagneGold: "#B89B72",
  emeraldPass: "#34D399",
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
  targetXPercent: number;
  targetYPercent: number;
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
