import React, { useMemo } from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

/**
 * hybrid-cinema-video-skill v2.0 — Pure-Code 3D/WebGL2 PBR Dark-Studio Stage Template
 *
 * Design principles (distilled from EP14/EP15 pure-code PBR production):
 * 1. Outer stage is ALWAYS pure black RGB(0,0,0) (#000000) — zero blue/purple ambient fog.
 * 2. Parametric hotfix ready: edit `cameraStartSec`, `wipeProgress`, or `metricLabel`
 *    and re-render ONLY the target frame range via `scripts/render_safe_4k.sh --frames`.
 * 3. Deterministic frame-driven math (zero `Math.random()` or `Date.now()` so headless renders
 *    are 100% frame-reproducible and zero-flicker).
 */

export interface PureCode3DPBRProps {
  /** Label shown in crisp 4K titanium HUD overlay (100% Arabic numerals) */
  metricValue: string;
  metricUnit: string;
  eyebrow?: string;
  /** Parametric push-in start time in seconds (editable in 1 line for 30s hotfixes) */
  cameraStartSec?: number;
  /** Shader wipe transition from blueprint wireframe to brushed PBR metal */
  wipeStartSec?: number;
  wipeDurationSec?: number;
  /** Optional real WebGL2/Three.js canvas or pre-rendered pure-code PBR plate */
  renderViewport?: (params: {
    cameraPush: number;
    wipeRatio: number;
    orbitAngleDeg: number;
  }) => React.ReactNode;
}

export const PureCode3DPBRStage: React.FC<PureCode3DPBRProps> = ({
  metricValue,
  metricUnit,
  eyebrow = "PURE-CODE 3D PBR · RGB(0,0,0) STUDIO",
  cameraStartSec = 1.5,
  wipeStartSec = 0.6,
  wipeDurationSec = 2.2,
  renderViewport,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sec = frame / fps;

  const pushSpring = spring({
    frame: Math.max(0, frame - Math.round(cameraStartSec * fps)),
    fps,
    config: { damping: 26, stiffness: 88, mass: 1 },
  });

  const wipeRatio = interpolate(
    sec,
    [wipeStartSec, wipeStartSec + wipeDurationSec],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const orbitAngleDeg = interpolate(sec, [0, 10], [-14, 18], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const scale = interpolate(pushSpring, [0, 1], [1.0, 1.18]);

  const hudOpacity = useMemo(
    () => interpolate(frame, [4, 16], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
    [frame]
  );

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#000000", // Strict RGB(0,0,0) corners
        overflow: "hidden",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      {/* Parametric 3D dark-studio viewport */}
      <div
        style={{
          width: "84%",
          height: "74%",
          position: "relative",
          borderRadius: 20,
          overflow: "hidden",
          border: "1px solid rgba(255,255,255,0.12)",
          backgroundColor: "#000000",
          transform: `scale(${scale})`,
          transformOrigin: "50% 50%",
        }}
      >
        {renderViewport ? (
          renderViewport({ cameraPush: pushSpring, wipeRatio, orbitAngleDeg })
        ) : (
          <div
            style={{
              width: "100%",
              height: "100%",
              backgroundColor: "#000000",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              color: "#B89B72",
              fontFamily: "monospace",
              fontSize: 28,
            }}
          >
            [Mount Three.js / WebGL2 PBR Viewport Here]
          </div>
        )}

        {/* Optical edge melt vignette */}
        <div
          style={{
            position: "absolute",
            inset: 0,
            boxShadow: "inset 0 0 90px 28px rgba(0,0,0,0.88)",
            pointerEvents: "none",
          }}
        />

        {/* Crisp 4K titanium metric HUD (100% Arabic numerals, zero clutter) */}
        <div
          style={{
            position: "absolute",
            left: 40,
            top: 36,
            opacity: hudOpacity,
            padding: "18px 26px",
            backgroundColor: "rgba(0,0,0,0.84)",
            border: "1px solid rgba(255,255,255,0.14)",
            borderRadius: 14,
          }}
        >
          <div
            style={{
              fontFamily: "monospace",
              fontSize: 16,
              letterSpacing: "0.18em",
              color: "#B89B72",
            }}
          >
            {eyebrow}
          </div>
          <div
            style={{
              marginTop: 8,
              display: "flex",
              alignItems: "baseline",
              gap: 10,
              color: "#F4F3EF",
            }}
          >
            <span style={{ fontSize: 56, fontWeight: 700, fontFamily: "monospace" }}>
              {metricValue}
            </span>
            <span style={{ fontSize: 24, color: "rgba(244,243,239,0.62)" }}>
              {metricUnit}
            </span>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
