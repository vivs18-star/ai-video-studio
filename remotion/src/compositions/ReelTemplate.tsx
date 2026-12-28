import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import { AnimatedCaption } from "../components/AnimatedCaption";
import { HookTitle } from "../components/HookTitle";
import { LowerThird } from "../components/LowerThird";
import { ProgressBar } from "../components/ProgressBar";

export type ReelTemplateProps = {
  hookText: string;
  captionText: string;
  highlightWord?: string;
  handle: string;
  accentColor?: string;
}

export const ReelTemplate: React.FC<ReelTemplateProps> = ({
  hookText,
  captionText,
  highlightWord,
  handle,
  accentColor = "#FFD938",
}) => {
  return (
    <AbsoluteFill
      style={{
        background: "linear-gradient(160deg, #0D1117 0%, #161B2A 50%, #090C12 100%)",
      }}
    >
      <Sequence from={0} durationInFrames={150}>
        <HookTitle text={hookText} subtitle="INSTAGRAM REEL" accentColor={accentColor} />
      </Sequence>
      <Sequence from={120} durationInFrames={630}>
        <AnimatedCaption text={captionText} highlightWord={highlightWord} accentColor={accentColor} />
      </Sequence>
      <Sequence from={690} durationInFrames={210}>
        <LowerThird handle={handle} label="Follow for more reels" accentColor={accentColor} />
      </Sequence>
      <ProgressBar color={accentColor} />
    </AbsoluteFill>
  );
};
