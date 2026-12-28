import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export interface HookTitleProps {
  text: string;
  subtitle?: string;
  accentColor?: string;
  topOffset?: number;
}

export const HookTitle: React.FC<HookTitleProps> = ({
  text,
  subtitle,
  accentColor = "#FFD938",
  topOffset = 280,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const scale = spring({ frame, fps, config: { damping: 14, stiffness: 160 } });
  const opacity = interpolate(frame, [0, 10], [0, 1], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill
      style={{
        alignItems: "center",
        paddingTop: topOffset,
        paddingLeft: 80,
        paddingRight: 80,
        opacity,
      }}
    >
      <div
        style={{
          transform: `scale(${scale})`,
          textAlign: "center",
          fontFamily: "Segoe UI, Arial, sans-serif",
          fontWeight: 900,
          fontSize: 78,
          lineHeight: 1.08,
          color: "#FFFFFF",
          textShadow: "0 6px 24px rgba(0,0,0,0.65)",
          letterSpacing: -1,
        }}
      >
        {text}
      </div>
      {subtitle ? (
        <div
          style={{
            marginTop: 22,
            padding: "10px 26px",
            borderRadius: 999,
            background: accentColor,
            color: "#0D0D12",
            fontFamily: "Segoe UI, Arial, sans-serif",
            fontWeight: 800,
            fontSize: 34,
            letterSpacing: 1,
          }}
        >
          {subtitle}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
