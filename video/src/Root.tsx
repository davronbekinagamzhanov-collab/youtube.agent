import React from "react";
import { Composition } from "remotion";
import { Episode } from "./Episode";
import { WhatIf } from "./WhatIf";
import data from "./data.json";
export const Root: React.FC = () => (
  <Composition id="Episode" component={(data as any).format === "whatif" ? WhatIf : Episode} durationInFrames={data.total} fps={30} width={1080} height={1920} />
);
