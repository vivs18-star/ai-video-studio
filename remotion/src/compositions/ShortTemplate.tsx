import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import { AnimatedCaption } from "../components/AnimatedCaption";
import { HookTitle } from "../components/HookTitle";
import { LowerThird } from "../components/LowerThird";
import { ProgressBar } from "../components/ProgressBar";

export type ShortTemplateProps = {
  hookText: string;
  captionText: string;
  highlightWord?: string;
  handle: string;
  accentColor?: string;
}

export const ShortTemplate: React.FC<ShortTemplateProps> = ({
  hookText,
  captionText,
  highlightWord,
  handle,
  accentColor = "#FF4D4D",
}) => {
  return (
    <AbsoluteFill
      style={{
        background: "linear-gradient(165deg, #101018 0%, #24121B 52%, #0A0A0F 100%)",
      }}
    >
      <Sequence from={0} durationInFrames={120}>
        <HookTitle text={hookText} subtitle="YOUTUBE SHORT" accentColor={accentColor} />
      </Sequence>
      <Sequence from={90} durationInFrames={660}>
        <AnimatedCaption text={captionText} highlightWord={highlightWord} accentColor={accentColor} />
      </Sequence>
      <Sequence from={690} durationInFrames={210}>
        <LowerThird handle={handle} label="Subscribe for more" accentColor={accentColor} />
      </Sequence>
      <ProgressBar color={accentColor} />
    </AbsoluteFill>
  );
};
