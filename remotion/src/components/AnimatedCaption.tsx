import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export interface AnimatedCaptionProps {
  text: string;
  highlightWord?: string;
  accentColor?: string;
  bottomOffset?: number;
}

export const AnimatedCaption: React.FC<AnimatedCaptionProps> = ({
  text,
  highlightWord,
  accentColor = "#FFD938",
  bottomOffset = 460,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const pop = spring({ frame, fps, config: { damping: 16, stiffness: 200 } });
  const fade = interpolate(frame, [0, 6], [0, 1], { extrapolateRight: "clamp" });
  const words = text.split(" ");

  return (
    <AbsoluteFill
      style={{
        justifyContent: "flex-end",
        alignItems: "center",
        paddingBottom: bottomOffset,
        paddingLeft: 80,
        paddingRight: 80,
        opacity: fade,
      }}
    >
      <div
        style={{
          transform: `scale(${0.92 + pop * 0.08})`,
          background: "rgba(10, 10, 16, 0.72)",
          borderRadius: 24,
          padding: "22px 34px",
          maxWidth: 900,
          boxSizing: "border-box",
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: "6px 14px",
          textAlign: "center",
          fontFamily: "Segoe UI, Arial, sans-serif",
          fontWeight: 800,
          fontSize: 50,
          lineHeight: 1.22,
          color: "#FFFFFF",
          border: `2px solid ${accentColor}44`,
          boxShadow: "0 14px 40px rgba(0,0,0,0.45)",
        }}
      >
        {words.map((word, idx) => {
          const isMatch =
            highlightWord &&
            word.toLowerCase().replace(/[^a-z0-9]/g, "") ===
              highlightWord.toLowerCase().replace(/[^a-z0-9]/g, "");
          return (
            <span
              key={`${word}-${idx}`}
              style={{
                color: isMatch ? accentColor : "#FFFFFF",
                whiteSpace: "nowrap",
              }}
            >
              {word}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
