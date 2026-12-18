import React, { useMemo } from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

// Clay-style 3D pilot: warm studio, Omar (cube mascot) + Mustafa (block person), props, 3-layer text.
const clay = (c: string, r = 0.55) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: 0 });

const RBox: React.FC<{ s: [number, number, number]; r?: number; c: string; p?: [number, number, number]; rot?: [number, number, number] }> = ({ s, r = 0.12, c, p = [0, 0, 0], rot = [0, 0, 0] }) => {
  const g = useMemo(() => new RoundedBoxGeometry(s[0], s[1], s[2], 6, r), [s[0], s[1], s[2], r]);
  const m = useMemo(() => clay(c), [c]);
  return <mesh geometry={g} material={m} position={p} rotation={rot} castShadow receiveShadow />;
};

const Omar: React.FC<{ t: number; p: [number, number, number] }> = ({ t, p }) => {
  const bob = Math.sin(t / 6) * 0.04;
  const blink = (Math.floor(t) % 90) < 4 ? 0.15 : 1;
  return (
    <group position={[p[0], p[1] + bob, p[2]]} rotation={[0, Math.sin(t / 30) * 0.25 - 0.2, 0]}>
      <RBox s={[1.1, 1.0, 1.0]} r={0.22} c="#2bb3a3" />
      {/* eyes */}
      <mesh position={[-0.22, 0.12, 0.51]} scale={[1, blink, 1]}><boxGeometry args={[0.13, 0.26, 0.02]} /><meshStandardMaterial color="#10151f" /></mesh>
      <mesh position={[0.22, 0.12, 0.51]} scale={[1, blink, 1]}><boxGeometry args={[0.13, 0.26, 0.02]} /><meshStandardMaterial color="#10151f" /></mesh>
      {/* glasses bar (Omar = the one who knows) */}
      <mesh position={[0, 0.12, 0.52]}><boxGeometry args={[0.7, 0.04, 0.01]} /><meshStandardMaterial color="#10151f" /></mesh>
      {/* legs */}
      {[-0.3, -0.1, 0.1, 0.3].map((x) => (
        <mesh key={x} position={[x, -0.6, 0.15]} castShadow><capsuleGeometry args={[0.07, 0.18, 4, 8]} /><meshStandardMaterial color="#249b8d" roughness={0.6} /></mesh>
      ))}
      {/* arm holding sign */}
      <mesh position={[0.62, 0.0, 0.1]} rotation={[0, 0, -0.6]} castShadow><capsuleGeometry args={[0.08, 0.35, 4, 8]} /><meshStandardMaterial color="#249b8d" /></mesh>
    </group>
  );
};

const Mustafa: React.FC<{ t: number; p: [number, number, number]; shock: number }> = ({ t, p, shock }) => (
  <group position={p} rotation={[0, 0.35, 0]}>
    <RBox s={[0.9, 1.2, 0.6]} r={0.2} c="#e8e2d6" p={[0, 0.2, 0]} />
    <RBox s={[0.85, 0.85, 0.8]} r={0.18} c="#c98a5a" p={[0, 1.25 + shock * 0.08, 0]} />
    {/* beanie */}
    <RBox s={[0.9, 0.35, 0.85]} r={0.15} c="#d2462f" p={[0, 1.72 + shock * 0.08, 0]} />
    {/* eyes widen with shock */}
    {[-0.18, 0.18].map((x) => (
      <mesh key={x} position={[x, 1.3 + shock * 0.08, 0.41]} scale={[1 + shock * 0.6, 1 + shock * 0.6, 1]}>
        <circleGeometry args={[0.07, 20]} /><meshStandardMaterial color="#10151f" />
      </mesh>
    ))}
    {/* mouth: line -> O */}
    <mesh position={[0, 1.08 + shock * 0.08, 0.41]} scale={[1, 0.25 + shock * 1.2, 1]}><circleGeometry args={[0.07, 20]} /><meshStandardMaterial color="#5a1f14" /></mesh>
  </group>
);

const Coins: React.FC<{ t: number; start: number }> = ({ t, start }) => {
  const coins = useMemo(() => Array.from({ length: 14 }, (_, i) => ({ x: (Math.sin(i * 12.9) * 2.6), z: Math.cos(i * 7.1) * 0.5 - 1.2, d: i * 2.2, r: i })), []);
  const mat = useMemo(() => new THREE.MeshStandardMaterial({ color: "#f2b632", roughness: 0.3, metalness: 0.6 }), []);
  return (
    <group>
      {coins.map((c) => {
        const lt = t - start - c.d;
        if (lt < 0) return null;
        const y = Math.max(-0.02, 4 - 0.012 * lt * lt);
        return <mesh key={c.r} position={[c.x, y, c.z + 0.6]} rotation={[Math.PI / 2 + lt * 0.2, lt * 0.1, 0]} material={mat} castShadow><cylinderGeometry args={[0.15, 0.15, 0.04, 28]} /></mesh>;
      })}
    </group>
  );
};

const Scene: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const k = interpolate(f, [0, 150], [0, 1], { extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const camPos = new THREE.Vector3(interpolate(k, [0, 1], [-3.2, 1.6]), interpolate(k, [0, 1], [3.4, 2.1]), interpolate(k, [0, 1], [7.5, 4.6]));
  const shock = spring({ frame: f - 75, fps, config: { damping: 9 } });
  const signPop = spring({ frame: f - 40, fps, config: { damping: 12 } });
  const signTex = useMemo(() => { const c = document.createElement('canvas'); c.width = 1024; c.height = 470; const g = c.getContext('2d')!; g.fillStyle = '#2fbf71'; g.fillRect(0, 0, 1024, 120); g.fillStyle = '#fff'; g.font = '900 64px Arial'; g.textAlign = 'center'; g.fillText('JACKPOT WINNER', 512, 85); g.fillStyle = '#1d1b26'; g.font = '900 150px Arial'; g.fillText('$100M', 512, 330); g.font = '700 46px Arial'; g.fillText('MEGA LOTTERY · AGE 18', 512, 430); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }, []);
  return (
    <>
      <color attach="background" args={["#e9823d"]} />
      <fog attach="fog" args={["#e9823d", 9, 20]} />
      <ambientLight intensity={0.55} />
      <hemisphereLight args={["#ffe2c4", "#7a3a1a", 0.6]} />
      <directionalLight position={[4, 8, 5]} intensity={1.6} castShadow shadow-mapSize={[1024, 1024]} shadow-radius={6} />
      <pointLight position={[-3, 2.5, 2]} intensity={6} distance={10} color="#ffc68a" />
      
      {/* table */}
      <RBox s={[8, 0.3, 4.5]} r={0.1} c="#b9784a" p={[0, -0.95, 0]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -1.11, 0]} receiveShadow><planeGeometry args={[40, 40]} /><meshStandardMaterial color="#d26f33" /></mesh>
      <Omar t={f} p={[1.05, -0.1, 0.4]} />
      <Mustafa t={f} p={[-1.1, -0.75, 0.3]} shock={shock} />
      {/* lottery ticket sign */}
      <group position={[0, 1.75 + (1 - signPop) * 2.5, -0.6]} scale={signPop * 0.8} rotation={[0, 0, Math.sin(f / 10) * 0.04]}>
        <RBox s={[2.6, 1.3, 0.08]} r={0.06} c="#fff6e0" />
        <mesh position={[0, 0, 0.05]}><planeGeometry args={[2.4, 1.1]} /><meshBasicMaterial map={signTex} transparent /></mesh>
      </group>
      <Coins t={f} start={70} />
    </>
  );
};

const CameraRig: React.FC<{ pos: THREE.Vector3 }> = ({ pos }) => {
  // @react-three/fiber camera control via ref-less approach
  return <perspectiveCamera position={pos} />;
};

export const Pilot3D: React.FC = () => {
  const f = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const pop = (s: number) => spring({ frame: f - s, fps, config: { damping: 14 } });
  const words = [
    { s: 0, w: "$100,000,000" },
    { s: 40, w: "AT 18" },
    { s: 75, w: "KEEP?" },
  ];
  const cur = [...words].reverse().find((x) => f >= x.s)!;
  return (
    <AbsoluteFill>
      <ThreeCanvas width={width} height={height} shadows camera={{ fov: 38, position: [-3.2, 3.4, 7.5] }} onCreated={({ camera }) => camera.lookAt(0, 0.3, 0)}>
        <CamFollow />
        <Scene />
      </ThreeCanvas>
      {/* layer 1: section label */}
      <div style={{ position: "absolute", top: 70, left: 60, fontFamily: "Arial", fontWeight: 800, letterSpacing: 4, fontSize: 30, color: "#fff", opacity: 0.85 }}>THE JACKPOT</div>
      {/* layer 2: headline with highlighted keyword */}
      <div style={{ position: "absolute", top: 200, width: "100%", textAlign: "center", fontFamily: "Arial", fontWeight: 900, fontSize: 84, color: "#fff", lineHeight: 1.15, textShadow: "0 6px 0 rgba(0,0,0,.25)", transform: `scale(${0.8 + 0.2 * pop(0)})` }}>
        You win <span style={{ background: "#1d1b26", color: "#ffd23f", padding: "0 18px", borderRadius: 14, fontStyle: "italic" }}>$100M</span><br />at 18. You keep…?
      </div>
      {/* layer 3: one big word */}
      <div style={{ position: "absolute", bottom: 300, width: "100%", textAlign: "center", fontFamily: "Arial", fontWeight: 900, fontSize: 120, color: "#ffd23f", WebkitTextStroke: "10px #1d1b26", paintOrder: "stroke fill", transform: `scale(${0.6 + 0.4 * pop(cur.s)})` }}>{cur.w}</div>
      <div style={{ position: "absolute", bottom: 250, width: "100%", textAlign: "center", fontFamily: "Arial", fontWeight: 700, fontSize: 28, color: "#fff", letterSpacing: 3 }}>• OMAR WHY?</div>
    </AbsoluteFill>
  );
};

// Moves the default camera along the dolly path each frame.
import { useThree } from "@react-three/fiber";
const CamFollow: React.FC = () => {
  const f = useCurrentFrame();
  const { camera } = useThree();
  const k = interpolate(f, [0, 150], [0, 1], { extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  camera.position.set(interpolate(k, [0, 1], [-2.5, 1.0]), interpolate(k, [0, 1], [3.6, 2.4]), interpolate(k, [0, 1], [13, 9.5]));
  camera.lookAt(0, 0.6, 0);
  return null;
};
