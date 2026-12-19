import React, { useMemo } from "react";
import { AbsoluteFill, Audio, Easing, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { useFBX, Actor } from "./CharTest";
import data from "../data.json";
import { Hud, Badge, Big, Captions, MUSIC, lineAt, lines as LINES } from "../WhatIf";

// 3D-движок v1 (19.12.2026): тот же сценарий JSON, что и у WhatIf, но сцены в 3D.
// Поля строки: loc (studio|street|forest|space|city|room) — иначе берётся из bg; shot; mood; who; big; t; vals; choice; cta.
type L = any;
const lines = LINES as L[];
const BG2LOC: Record<string, string> = { night: "space", space: "space", beach: "street", reef: "street", day: "street", street: "street", lab: "studio", fire: "city", ice: "forest", body: "studio", desert: "street", toxic: "city", dark: "city", forest: "forest", house: "room", elevator: "room", mall: "room", money: "studio", split: "studio" };
const locOf = (l: L) => l.loc || BG2LOC[l.bg] || "studio";
const ANIM: Record<string, string> = { shock: "Jump", happy: "Clapping", excited: "Clapping", confused: "Idle", blank: "Idle", explain: "Idle", smirk: "Idle", sad: "Sitting", run: "Run", walk: "Walk", fall: "Death" };

const clay = (c: string, r = 0.6) => new THREE.MeshStandardMaterial({ color: c, roughness: r });
const RBox: React.FC<{ s: [number, number, number]; c: string; p?: [number, number, number]; r?: number }> = ({ s, c, p = [0, 0, 0], r = 0.08 }) => {
  const g = useMemo(() => new RoundedBoxGeometry(s[0], s[1], s[2], 4, r), [s.join(), r]);
  const m = useMemo(() => clay(c), [c]);
  return <mesh geometry={g} material={m} position={p} castShadow receiveShadow />;
};
const rnd = (s: number) => { const x = Math.sin(s * 127.1) * 43758.5453; return x - Math.floor(x); };

// ---------- локации ----------
const Studio: React.FC = () => (<>
  <color attach="background" args={["#e9823d"]} /><fog attach="fog" args={["#e9823d", 12, 26]} />
  <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[60, 60]} /><meshStandardMaterial color="#d26f33" /></mesh>
  <RBox s={[10, 4, 0.3]} c="#f0a060" p={[0, 2, -3.5]} />
</>);
const Street: React.FC = () => (<>
  <color attach="background" args={["#8fd3ff"]} /><fog attach="fog" args={["#bfe6ff", 14, 34]} />
  <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[60, 60]} /><meshStandardMaterial color="#7cc46a" /></mesh>
  <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, 1.5]} receiveShadow><planeGeometry args={[60, 3.2]} /><meshStandardMaterial color="#4a4f5c" /></mesh>
  {Array.from({ length: 9 }).map((_, k) => { const h = 2.5 + rnd(k) * 4; const x = -12 + k * 3; return <RBox key={k} s={[2.4, h, 2.4]} c={["#f4d6a0", "#e8a87c", "#c8d6e5", "#f6b5a4"][k % 4]} p={[x, h / 2, -4.5 - rnd(k + 3) * 2]} />; })}
</>);
const Forest: React.FC = () => (<>
  <color attach="background" args={["#1c2b4a"]} /><fog attach="fog" args={["#1c2b4a", 8, 24]} />
  <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[60, 60]} /><meshStandardMaterial color="#e8eef7" /></mesh>
  {Array.from({ length: 26 }).map((_, k) => { const x = (rnd(k) - 0.5) * 24, z = -2 - rnd(k + 9) * 12; if (Math.abs(x) < 2.2 && z > -4) return null; const s = 0.8 + rnd(k + 4) * 0.9; return (
    <group key={k} position={[x, 0, z]} scale={s}>
      <mesh position={[0, 0.5, 0]} castShadow><cylinderGeometry args={[0.15, 0.2, 1]} /><meshStandardMaterial color="#5a3a24" /></mesh>
      <mesh position={[0, 1.8, 0]} castShadow><coneGeometry args={[1, 2.4, 7]} /><meshStandardMaterial color="#2f5d46" /></mesh>
      <mesh position={[0, 2.7, 0]}><coneGeometry args={[0.6, 1, 7]} /><meshStandardMaterial color="#f4f8ff" /></mesh>
    </group>); })}
</>);
const Space: React.FC = () => (<>
  <color attach="background" args={["#05060f"]} />
  {Array.from({ length: 220 }).map((_, k) => <mesh key={k} position={[(rnd(k) - 0.5) * 60, (rnd(k + 1)) * 30 - 4, -20 - rnd(k + 2) * 10]}><sphereGeometry args={[0.04 + rnd(k + 3) * 0.06, 6, 6]} /><meshBasicMaterial color="#ffffff" /></mesh>)}
  <mesh position={[0, -1.0, 0]} receiveShadow><cylinderGeometry args={[6, 6, 0.4, 48]} /><meshStandardMaterial color="#9aa3b5" roughness={0.95} /></mesh>
  <mesh position={[5, 6, -14]}><sphereGeometry args={[3.2, 48, 48]} /><meshStandardMaterial color="#3a7bd5" emissive="#0b2a66" emissiveIntensity={0.4} /></mesh>
</>);
const City: React.FC = () => (<>
  <color attach="background" args={["#14102a"]} /><fog attach="fog" args={["#2a1a3a", 10, 30]} />
  <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[60, 60]} /><meshStandardMaterial color="#2b2f3a" /></mesh>
  {Array.from({ length: 12 }).map((_, k) => { const h = 4 + rnd(k) * 9; const x = -15 + k * 2.8; return (
    <group key={k} position={[x, h / 2, -6 - rnd(k + 2) * 3]}>
      <RBox s={[2.2, h, 2.2]} c="#2d3350" />
      {Array.from({ length: Math.floor(h) }).map((_, j) => <mesh key={j} position={[0, -h / 2 + 0.8 + j, 1.11]}><planeGeometry args={[1.4, 0.35]} /><meshBasicMaterial color={rnd(k * 13 + j) > 0.45 ? "#ffd27a" : "#232842"} /></mesh>)}
    </group>); })}
</>);
const Room: React.FC = () => (<>
  <color attach="background" args={["#2a2230"]} />
  <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[14, 14]} /><meshStandardMaterial color="#8a6a52" /></mesh>
  <mesh position={[0, 3, -3]} receiveShadow><planeGeometry args={[14, 6]} /><meshStandardMaterial color="#c9b8a6" /></mesh>
  <mesh position={[-4, 3, 0]} rotation={[0, Math.PI / 2, 0]} receiveShadow><planeGeometry args={[14, 6]} /><meshStandardMaterial color="#b9a796" /></mesh>
  <RBox s={[1.6, 2.6, 0.12]} c="#6b4a33" p={[2.2, 1.3, -2.93]} />
</>);
const LOCS: Record<string, React.FC> = { studio: Studio, street: Street, forest: Forest, space: Space, city: City, room: Room };
const LIGHT: Record<string, { amb: number; sun: number; col: string }> = {
  studio: { amb: 0.6, sun: 1.7, col: "#fff1dc" }, street: { amb: 0.7, sun: 2.0, col: "#fff6e0" }, forest: { amb: 0.35, sun: 0.9, col: "#9fb8ff" },
  space: { amb: 0.25, sun: 2.2, col: "#ffffff" }, city: { amb: 0.35, sun: 0.8, col: "#b9a2ff" }, room: { amb: 0.45, sun: 1.2, col: "#ffd9a8" },
};

// ---------- табличка Омара (факт/цифра) ----------
const Sign: React.FC<{ text: string; local: number }> = ({ text, local }) => {
  const tex = useMemo(() => { const c = document.createElement("canvas"); c.width = 1024; c.height = 512; const g = c.getContext("2d")!; g.fillStyle = "#fff8e6"; g.fillRect(0, 0, 1024, 512); g.fillStyle = "#e0313b"; g.fillRect(0, 0, 1024, 70); g.fillStyle = "#1d1b26"; g.textAlign = "center"; g.textBaseline = "middle"; const fs = Math.min(200, Math.floor(1900 / Math.max(4, text.length))); g.font = `900 ${fs}px Arial`; g.fillText(text, 512, 290); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }, [text]);
  const s = spring({ frame: local - 6, fps: 30, config: { damping: 11 } });
  return (
    <group position={[0.55, 2.3 + (1 - s) * 0.6, 0.3]} rotation={[0, -0.15, Math.sin(local / 9) * 0.03]} scale={s}>
      <mesh position={[0, -0.6, -0.02]} castShadow><cylinderGeometry args={[0.025, 0.025, 0.8]} /><meshStandardMaterial color="#6b4a33" /></mesh>
      <mesh castShadow><boxGeometry args={[1.5, 0.75, 0.05]} /><meshStandardMaterial color="#fff8e6" /></mesh>
      <mesh position={[0, 0, 0.03]}><planeGeometry args={[1.46, 0.72]} /><meshBasicMaterial map={tex} toneMapped={false} /></mesh>
    </group>
  );
};

// ---------- камера ----------
const Cam: React.FC<{ l: L; local: number; focus: number }> = ({ l, local, focus }) => {
  const { camera } = useThree();
  const p = Math.min(1, local / Math.max(1, l.dur));
  const e = Easing.inOut(Easing.cubic)(p);
  const pop = spring({ frame: local, fps: 30, config: { damping: 14, stiffness: 160 } });
  let pos = [0, 1.8, 11], look = [0, 1.25, 0];
  const fx = focus; // -1 Мустафа, +1 Омар, 0 оба
  if (l.shot === "punch_m" || l.shot === "close") { pos = [fx * 0.7 + 0.2, 1.7, interpolate(pop, [0, 1], [7.5, 4.6])]; look = [fx * 0.8, 1.35, 0]; }
  else if (l.shot === "shake") { const sh = Math.sin(local * 2.3) * 0.12 * Math.max(0.2, 1 - local / 30); pos = [fx * 0.35 + sh, 1.9 + sh, 7.5]; look = [fx * 0.35, 1.45, 0]; }
  else if (l.shot === "orbit") { const a = -0.6 + e * 1.2; pos = [Math.sin(a) * 10, 2.4, Math.cos(a) * 10]; look = [0, 1.25, 0]; }
  else if (l.shot === "two") { pos = [0, 2.0, 9.5 - e * 1]; look = [0, 1.45, 0]; }
  else { /* push */ pos = [fx * 0.3 - 0.25 + e * 0.25, 1.9 - e * 0.1, 9.0 - e * 2.0]; look = [fx * 0.3, 1.45, 0]; }
  camera.position.set(pos[0], pos[1], pos[2]); camera.lookAt(look[0], look[1], look[2]);
  return null;
};

const Scene: React.FC<{ l: L; local: number; frame: number; m: THREE.Group; o: THREE.Group; dog: THREE.Group | null }> = ({ l, local, frame, m, o, dog }) => {
  const loc = locOf(l); const Loc = LOCS[loc] || Studio; const lt = LIGHT[loc] || LIGHT.studio;
  const mustafaTalks = l.who === "mustafa"; const omarTalks = !mustafaTalks;
  const focus = mustafaTalks ? -1 : l.big ? 1 : 0;
  const mClip = ANIM[l.mood || (mustafaTalks ? "excited" : "blank")] || "Idle";
  return (<>
    <Cam l={l} local={local} focus={focus} />
    <Loc />
    <ambientLight intensity={lt.amb} />
    <hemisphereLight args={[lt.col, "#3a2a20", 0.55]} />
    <directionalLight position={[4, 9, 6]} intensity={lt.sun} color={lt.col} castShadow shadow-mapSize={[1024, 1024]} shadow-bias={-0.0004} />
    <pointLight position={[-3, 3, 3]} intensity={5} distance={12} color="#ffc68a" />
    <Actor obj={m} clip={mClip} pos={[-0.8, 0, 0.3]} rotY={0.35} t0={l.start} />
    <Actor obj={o} clip={omarTalks ? "Idle" : "Standing"} pos={[0.8, 0, 0.2]} rotY={-0.4} t0={l.start + 7} />
    {dog && l.dog && <Actor obj={dog} clip="Idle" pos={[-0.2, 0, 1.4]} rotY={0.3} scale={0.0012} t0={l.start} />}
    {l.big && omarTalks && l.i > 0 && <Sign text={String(l.big)} local={local} />}
  </>);
};

export const Episode3D: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, durationInFrames } = useVideoConfig();
  const m = useFBX("models/Smooth_Male_Casual.fbx", { Shirt: "#d2462f", Pants: "#2b3a55", Skin: "#b9805a" });
  const o = useFBX("models/Smooth_Male_Suit.fbx", { Skin: "#9a6a45" });
  const dog = useFBX("models/Dog.fbx", { Dog: "#c9935a" });
  if (!m || !o) return null;
  const l = lineAt(frame) as L; const local = frame - l.start;
  const prev = lines[Math.max(0, l.i - 1)];
  const cut = l.i > 0 && locOf(prev) !== locOf(l) ? Math.max(0, 1 - local / 5) : 0; // белая вспышка на смене локации
  const label = (() => { for (let k = l.i; k >= 0; k--) if (lines[k].t) return lines[k].t; return ""; })();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={width} height={height} shadows camera={{ fov: 36, near: 0.1, far: 120 }} gl={{ toneMapping: THREE.ACESFilmicToneMapping }}>
        <Scene l={l} local={local} frame={frame} m={m} o={o} dog={dog} />
      </ThreeCanvas>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.45) 100%)" }} />
      <AbsoluteFill style={{ background: "#fff", opacity: cut * 0.8 }} />
            <Hud l={l} local={local} frame={frame} />
      <Badge frame={frame} />
      {l.big && l.i === 0 && <Big text={l.big} local={local} />}
      <div style={{ position: "absolute", inset: 0, transform: "translateY(470px)" }}><Captions l={l} local={local} /></div>
      {l.choice && (() => {
        const sa = spring({ frame: local - 4, fps: 30, config: { damping: 12 } }); const sb = spring({ frame: local - 12, fps: 30, config: { damping: 12 } });
        const card = (k: string, t: string, col: string, sp: number) => (
          <div style={{ transform: `scale(${sp})`, background: col, borderRadius: 34, padding: "26px 34px", border: "6px solid #fff", boxShadow: "0 14px 0 rgba(0,0,0,.4)", width: 440 }}>
            <div style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: 84, color: "#fff", lineHeight: 1 }}>{k}</div>
            <div style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: 40, color: "#fff", lineHeight: 1.15, marginTop: 8 }}>{t}</div>
          </div>);
        return <div style={{ position: "absolute", top: 1180, left: 0, right: 0, display: "flex", justifyContent: "center", gap: 36 }}>{card("A", l.choice.a, "#2f7cf6", sa)}{card("B", l.choice.b, "#e0313b", sb)}</div>;
      })()}
      {l.cta && <div style={{ position: "absolute", top: 1450, width: "100%", textAlign: "center", transform: `scale(${1 + 0.06 * Math.sin(frame / 4)})` }}><span style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: 58, color: "#fff", background: "#e0313b", padding: "18px 40px", borderRadius: 60, border: "6px solid #fff" }}>{l.cta}</span></div>}
      <div style={{ position: "absolute", top: 70, width: "100%", textAlign: "center", fontFamily: "Poppins", fontWeight: 700, fontSize: 34, color: "#fff", opacity: 0.85, letterSpacing: 3 }}>OMAR WHY?</div>
      <div style={{ position: "absolute", bottom: 0, left: 0, height: 12, width: `${(frame / durationInFrames) * 100}%`, background: "#ffd84d" }} />
      <Audio src={staticFile(MUSIC)} volume={(f) => { const ln = lineAt(f) as L; const lo = f - ln.start; return ln.audio && lo < ln.dur - 7 ? 0.09 : 0.2; }} />
      {lines.map((ln) => (
        <Sequence key={ln.i} from={ln.start} durationInFrames={ln.dur + 30}>
          {ln.audio && <Audio src={staticFile(ln.audio)} />}
          {ln.sfx && <Audio src={staticFile(`sfx/${ln.sfx}.wav`)} volume={ln.sfx === "riser" ? 0.35 : 0.5} />}
          {ln.i > 0 && locOf(lines[ln.i - 1]) !== locOf(ln) && <Audio src={staticFile("sfx/whoosh.wav")} volume={0.4} />}
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
