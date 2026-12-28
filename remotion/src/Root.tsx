import React from "react";
import { Composition } from "remotion";
import { LongFormTemplate } from "./compositions/LongFormTemplate";
import { ReelTemplate } from "./compositions/ReelTemplate";
import { Sample30s } from "./compositions/Sample30s";
import { ShortTemplate } from "./compositions/ShortTemplate";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="Sample30s"
        component={Sample30s}
        durationInFrames={900}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="InstagramReel"
        component={ReelTemplate}
        durationInFrames={900}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          hookText: "Stop Scrolling For 10 Seconds",
          captionText: "Late-night edits hit different when the beat drops",
          highlightWord: "beat",
          handle: "@vivs18_",
          accentColor: "#FFD938",
        }}
      />
      <Composition
        id="YouTubeShort"
        component={ShortTemplate}
        durationInFrames={900}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          hookText: "Nobody Talks About This Scene",
          captionText: "Watch how one frame changes the entire story",
          highlightWord: "changes",
          handle: "@vivs-1892",
          accentColor: "#FF4D4D",
        }}
      />
      <Composition
        id="YouTubeLongForm"
        component={LongFormTemplate}
        durationInFrames={300}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          title: "Avengers: Doomsday",
          subtitle: "MY VISION • HINGLISH",
          handle: "@vivs-1892",
          accentColor: "#38D9FF",
        }}
      />
    </>
  );
};
