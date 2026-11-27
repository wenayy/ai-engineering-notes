import React from "react";
import { Composition } from "remotion";
import { Story, StoryProps } from "./Story";

const storyDefaults: StoryProps = { title: "demo", accent: "#4c9bff", audio: "", scenes: [], cues: [], durationInFrames: 90 };

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Story"
    component={Story as any}
    durationInFrames={90}
    fps={30}
    width={1280}
    height={720}
    defaultProps={storyDefaults}
    calculateMetadata={({ props }) => ({ durationInFrames: (props as StoryProps).durationInFrames })}
  />
);
