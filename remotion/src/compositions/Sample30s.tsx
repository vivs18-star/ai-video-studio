import React from "react";
import { AbsoluteFill, interpolate, Sequence, useCurrentFrame } from "remotion";
import { AnimatedCaption } from "../components/AnimatedCaption";
import { HookTitle } from "../components/HookTitle";
import { LowerThird } from "../components/LowerThird";
import { ProgressBar } from "../components/ProgressBar";

const BeatBadge: React.FC<{ step: string; label: string; accent: string }> = ({ step, label, accent }) => {
  const frame = useCurrentFrame();
  const y = interpolate(frame, [0, 12], [28, 0], { extrapolateRight: "clamp" });
  const opacity = interpolate(frame, [0, 10], [0, 1], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        opacity,
      }}
    >
      <div
        style={{
          transform: `translateY(${y}px)`,
          padding: "38px 54px",
          borderRadius: 32,
          background: "rgba(255,255,255,0.06)",
          border: `2px solid ${accent}66`,
          textAlign: "center",
          fontFamily: "Segoe UI, Arial, sans-serif",
        }}
      >
        <div style={{ color: accent, fontWeight: 900, fontSize: 38, letterSpacing: 4 }}>{step}</div>
        <div style={{ color: "#FFFFFF", fontWeight: 900, fontSize: 66, marginTop: 14 }}>{label}</div>
      </div>
    </AbsoluteFill>
  );
};

export const Sample30s: React.FC = () => {
  const frame = useCurrentFrame();
  const hueShift = interpolate(frame, [0, 900], [0, 35]);

  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(${145 + hueShift}deg, #090D16 0%, #162447 50%, #1F1135 100%)`,
      }}
    >
      {/* 0s - 5s: Opening Hook */}
      <Sequence from={0} durationInFrames={150}>
        <HookTitle
          text="AI Video Studio Is Live"
          subtitle="LOCAL PIPELINE TEST"
          accentColor="#FFD938"
          topOffset={520}
        />
        <AnimatedCaption
          text="100% local editing with Remotion and FFmpeg"
          highlightWord="local"
          accentColor="#FFD938"
          bottomOffset={440}
        />
      </Sequence>

      {/* 5s - 12s: Analysis & Transcription */}
      <Sequence from={150} durationInFrames={210}>
        <BeatBadge step="STEP 01" label="Analyze & Transcribe" accent="#38D9FF" />
        <AnimatedCaption
          text="FFprobe metadata scene cuts and local Whisper SRT"
          highlightWord="Whisper"
          accentColor="#38D9FF"
          bottomOffset={440}
        />
      </Sequence>

      {/* 12s - 19s: Motion Graphics & Captions */}
      <Sequence from={360} durationInFrames={210}>
        <BeatBadge step="STEP 02" label="Edit & Animate" accent="#FFD938" />
        <AnimatedCaption
          text="Reusable React components with safe-zone captions"
          highlightWord="React"
          accentColor="#FFD938"
          bottomOffset={440}
        />
      </Sequence>

      {/* 19s - 25s: Normalize & QC */}
      <Sequence from={570} durationInFrames={180}>
        <BeatBadge step="STEP 03" label="Normalize & QC" accent="#4ADE80" />
        <AnimatedCaption
          text="Audio normalized to -14 LUFS and checked automatically"
          highlightWord="LUFS"
          accentColor="#4ADE80"
          bottomOffset={440}
        />
      </Sequence>

      {/* 25s - 30s: CTA Outro */}
      <Sequence from={750} durationInFrames={150}>
        <HookTitle
          text="Ready to Create!"
          subtitle="REELS • SHORTS • YOUTUBE"
          accentColor="#FF4D4D"
          topOffset={580}
        />
        <LowerThird
          handle="@vivs18_  |  @vivs-1892"
          label="AI Video Studio"
          accentColor="#FF4D4D"
          bottomOffset={360}
        />
      </Sequence>

      <ProgressBar color="#FFD938" height={12} />
    </AbsoluteFill>
  );
};
