import React from "react";
import { Composition } from "remotion";
import { Episode } from "./Episode";
import data from "./data.json";
export const Root: React.FC = () => (
  <Composition id="Episode" component={Episode} durationInFrames={data.total} fps={30} width={1080} height={1920} />
);
