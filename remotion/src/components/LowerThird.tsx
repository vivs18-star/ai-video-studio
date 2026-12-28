import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";

export interface LowerThirdProps {
  handle: string;
  label?: string;
  accentColor?: string;
  bottomOffset?: number;
}

export const LowerThird: React.FC<LowerThirdProps> = ({
  handle,
  label = "Follow for more",
  accentColor = "#FFD938",
  bottomOffset = 220,
}) => {
  const frame = useCurrentFrame();
  const translateY = interpolate(frame, [0, 14], [30, 0], { extrapolateRight: "clamp" });
  const opacity = interpolate(frame, [0, 12], [0, 1], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill
      style={{
        justifyContent: "flex-end",
        alignItems: "center",
        paddingBottom: bottomOffset,
        opacity,
      }}
    >
      <div
        style={{
          transform: `translateY(${translateY}px)`,
          display: "flex",
          alignItems: "center",
          gap: 16,
          background: "rgba(15, 15, 22, 0.85)",
          borderLeft: `6px solid ${accentColor}`,
          borderRadius: 14,
          padding: "14px 28px",
          fontFamily: "Segoe UI, Arial, sans-serif",
        }}
      >
        <span style={{ color: "#FFFFFF", fontWeight: 800, fontSize: 34 }}>{handle}</span>
        <span style={{ color: accentColor, fontWeight: 600, fontSize: 28 }}>{label}</span>
      </div>
    </AbsoluteFill>
  );
};
