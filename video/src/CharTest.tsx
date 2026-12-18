import React, { useEffect, useMemo, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { FBXLoader } from "three/examples/jsm/loaders/FBXLoader.js";

// Loads a CC0 Quaternius FBX, plays a named clip at the current frame (deterministic for rendering).
export const useFBX = (file: string, recolor?: Record<string, string>) => {
  const [obj, setObj] = useState<THREE.Group | null>(null);
  const [h] = useState(() => delayRender("fbx " + file));
  useEffect(() => {
    new FBXLoader().loadAsync(staticFile(file)).then((g) => {
      g.traverse((o: any) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; const conv = (m: any) => { const c = (recolor && recolor[m.name]) || '#' + m.color.getHexString(); return new THREE.MeshStandardMaterial({ color: c, roughness: 0.62, metalness: 0, name: m.name }); }; o.material = Array.isArray(o.material) ? o.material.map(conv) : conv(o.material); } });
      // eslint-disable-next-line no-console
      console.log("CLIPS " + file + ": " + g.animations.map((a) => a.name).join(", "));
      setObj(g); continueRender(h);
    });
  }, []);
  return obj;
};

export const Actor: React.FC<{ obj: THREE.Group | null; clip: string; pos: [number, number, number]; rotY?: number; scale?: number; t0?: number }> = ({ obj, clip, pos, rotY = 0, scale = 0.0037, t0 = 0 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const mixer = useMemo(() => (obj ? new THREE.AnimationMixer(obj) : null), [obj]);
  if (obj && mixer) {
    const c = obj.animations.find((a) => a.name.toLowerCase().includes(clip.toLowerCase())) || obj.animations[0];
    if (c) { mixer.stopAllAction(); const a = mixer.clipAction(c); a.play(); mixer.setTime((f - t0) / fps); }
  }
  return obj ? <primitive object={obj} position={pos} rotation={[0, rotY, 0]} scale={scale} /> : null;
};

const Cam: React.FC = () => {
  const { camera } = useThree();
  const f = useCurrentFrame();
  camera.position.set(Math.sin(f / 90) * 1.5, 1.6, 6.5);
  camera.lookAt(0, 1.0, 0);
  return null;
};

export const CharTest: React.FC = () => {
  const { width, height } = useVideoConfig();
  const m1 = useFBX("models/Smooth_Male_Casual.fbx", { Shirt: "#d2462f", Pants: "#2b3a55", Skin: "#b9805a" });
  const m2 = useFBX("models/Smooth_Male_Suit.fbx", { Skin: "#9a6a45" });
  const dog = useFBX("models/Dog.fbx", { Dog: "#c9935a" });
  if (!m1 || !m2 || !dog) return null;
  return (
    <AbsoluteFill>
      <ThreeCanvas width={width} height={height} shadows camera={{ fov: 35 }}>
        <Cam />
        <color attach="background" args={["#e9823d"]} />
        <ambientLight intensity={0.6} />
        <hemisphereLight args={["#ffe2c4", "#7a3a1a", 0.7]} />
        <directionalLight position={[3, 7, 5]} intensity={1.8} castShadow shadow-mapSize={[1024, 1024]} />
        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[40, 40]} /><meshStandardMaterial color="#d26f33" /></mesh>
        <Actor obj={m1} clip="idle" pos={[-0.9, 0, 0]} rotY={0.4} />
        <Actor obj={m2} clip="idle" pos={[0.9, 0, 0]} rotY={-0.4} />
        <Actor obj={dog} clip="idle" pos={[0.1, 0, 1.3]} rotY={0.3} scale={0.0012} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
