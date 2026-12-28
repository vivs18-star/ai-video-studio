import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";

export interface ProgressBarProps {
  color?: string;
  height?: number;
}

export const ProgressBar: React.FC<ProgressBarProps> = ({ color = "#FFD938", height = 10 }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const pct = Math.min(100, (frame / Math.max(durationInFrames - 1, 1)) * 100);

  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        bottom: 0,
        height,
        background: "rgba(255,255,255,0.16)",
      }}
    >
      <div
        style={{
          width: `${pct}%`,
          height: "100%",
          background: color,
        }}
      />
    </div>
  );
};
