import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import { HookTitle } from "../components/HookTitle";
import { LowerThird } from "../components/LowerThird";

export type LongFormTemplateProps = {
  title: string;
  subtitle: string;
  handle: string;
  accentColor?: string;
}

export const LongFormTemplate: React.FC<LongFormTemplateProps> = ({
  title,
  subtitle,
  handle,
  accentColor = "#38D9FF",
}) => {
  return (
    <AbsoluteFill
      style={{
        background: "linear-gradient(135deg, #070B14 0%, #102038 55%, #06090F 100%)",
      }}
    >
      <Sequence from={0} durationInFrames={150}>
        <HookTitle text={title} subtitle={subtitle} accentColor={accentColor} topOffset={320} />
      </Sequence>
      <Sequence from={90} durationInFrames={210}>
        <LowerThird handle={handle} label="YouTube Channel" accentColor={accentColor} bottomOffset={90} />
      </Sequence>
    </AbsoluteFill>
  );
};
