import React from "react";
import { Composition } from "remotion";
import { Episode } from "./Episode";
import { WhatIf } from "./WhatIf";
import data from "./data.json";
import { Avatar, Banner } from "./Brand";
import { Pilot3D } from "./Pilot3D";
import { CharTest } from "./three/CharTest";
import { Episode3D } from "./three/Episode3D";
import { Toon3D } from "./three/Toon3D";
export const Root: React.FC = () => (
  <>
  <Composition id="Avatar" component={Avatar} durationInFrames={1} fps={30} width={800} height={800} />
  <Composition id="Banner" component={Banner} durationInFrames={1} fps={30} width={2048} height={1152} />
  <Composition id="Episode" component={(data as any).format === "whatif" ? WhatIf : Episode} durationInFrames={data.total} fps={30} width={1080} height={1920} />
  <Composition id="Episode3D" component={Episode3D} durationInFrames={data.total} fps={30} width={1080} height={1920} />
  <Composition id="Toon3D" component={Toon3D} durationInFrames={data.total} fps={30} width={1080} height={1920} />
  <Composition id="CharTest" component={CharTest} durationInFrames={90} fps={30} width={1080} height={1920} />
  <Composition id="Pilot3D" component={Pilot3D} durationInFrames={180} fps={30} width={1080} height={1920} />
  </>
);
