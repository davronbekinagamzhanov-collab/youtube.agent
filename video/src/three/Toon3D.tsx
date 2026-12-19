// Toon3D (движок v2, 19.12.2026): стиль «круглые белые головы с нарисованными лицами».
// Герои собраны из примитивов, лица рисуются на текстуре каждый кадр: 10 эмоций, моргание, губы по таймингам слов.
import React, { useMemo } from "react";
import { AbsoluteFill, Audio, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import data from "../data.json";
import { Captions, MUSIC, lineAt, lines as LINES } from "../WhatIf";

type L = any;
const lines = LINES as L[];
const FPS = 30;
const FONT = `@font-face{font-family:'Poppins';src:url('${staticFile("fonts/Poppins-Bold.ttf")}') format('truetype');font-weight:700;}`;
const rnd = (s: number) => { const x = Math.sin(s * 127.1) * 43758.5453; return x - Math.floor(x); };
const cl = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const mat = (c: string, r = 0.75) => new THREE.MeshStandardMaterial({ color: c, roughness: r });

// ---------- состояние сюжета по строке ----------
const fxAt = (i: number) => lines[i]?.fx || "";
const frozenAt = (i: number) => { // мир заморожен со строки с fx=freeze до release
  let on = false; for (let k = 0; k <= i; k++) { const f = fxAt(k); if (f === "freeze") on = true; if (f === "release") on = false; } return on;
};

// ---------- лицо ----------
type Emo = "neutral" | "happy" | "excited" | "smirk" | "confused" | "shock" | "sad" | "strain" | "angry" | "explain" | "frozen";
type FaceKind = { moustache?: boolean; glasses?: boolean; blush?: boolean; brow?: number };
function drawFace(g: CanvasRenderingContext2D, emo: Emo, open: number, blink: number, k: FaceKind, look: number) {
  const W = 512; g.clearRect(0, 0, W, W);
  g.lineCap = "round"; g.lineJoin = "round"; g.strokeStyle = "#16141c"; g.fillStyle = "#16141c";
  const ex = [180, 332], ey = 230;
  const wide = emo === "shock" || emo === "frozen";
  const bw = k.brow ?? 16;
  // брови
  const brow: Record<string, [number, number]> = { neutral: [0, 0], happy: [-6, 6], excited: [-14, 10], smirk: [10, -10], confused: [-18, 14], shock: [-26, 0], sad: [18, -14], strain: [26, 18], angry: [26, 0], explain: [-8, 4], frozen: [-26, 0] };
  const [tilt, asym] = brow[emo] || [0, 0];
  g.lineWidth = bw;
  ex.forEach((x, s) => {
    const dir = s === 0 ? 1 : -1; const y = ey - 78 + (s === 0 ? asym : -asym) * 0.5 - (wide ? 14 : 0);
    g.beginPath(); g.moveTo(x - 42, y + tilt * dir * 0.9); g.lineTo(x + 42, y - tilt * dir * 0.9); g.stroke();
  });
  // глаза
  ex.forEach((x, s) => {
    const lx = look * 10;
    if (wide) {
      g.fillStyle = "#ffffff"; g.lineWidth = 9; g.beginPath(); g.ellipse(x, ey, 46, 54, 0, 0, Math.PI * 2); g.fill(); g.stroke();
      g.fillStyle = "#16141c"; g.beginPath(); g.arc(x + lx, ey + 4, 14, 0, Math.PI * 2); g.fill();
    } else if (emo === "happy" || emo === "excited") {
      g.lineWidth = 14; g.beginPath(); g.arc(x, ey + 18, 30, Math.PI * 1.1, Math.PI * 1.9); g.stroke();
    } else if (emo === "strain") {
      g.lineWidth = 13; g.beginPath(); g.moveTo(x - 32, ey - 16 * (s ? -1 : 1)); g.lineTo(x + 30, ey); g.lineTo(x - 32, ey + 16 * (s ? -1 : 1)); g.stroke();
    } else {
      const h = Math.max(4, 40 * (1 - blink)) * (emo === "smirk" ? 0.7 : emo === "sad" ? 0.85 : 1);
      g.fillStyle = "#16141c"; g.beginPath(); g.ellipse(x + lx, ey + (emo === "sad" ? 8 : 0), 24, h, 0, 0, Math.PI * 2); g.fill();
      if (h > 12) { g.fillStyle = "#ffffff"; g.beginPath(); g.arc(x + lx - 8, ey - h * 0.4, 7, 0, Math.PI * 2); g.fill(); }
    }
  });
  if (k.glasses) { g.lineWidth = 8; g.strokeStyle = "#2a2530"; ex.forEach((x) => { g.beginPath(); g.arc(x, ey, 62, 0, Math.PI * 2); g.stroke(); }); g.beginPath(); g.moveTo(ex[0] + 62, ey); g.lineTo(ex[1] - 62, ey); g.stroke(); g.strokeStyle = "#16141c"; }
  if (k.blush) { g.fillStyle = "rgba(255,110,110,.35)"; [130, 382].forEach((x) => { g.beginPath(); g.ellipse(x, 320, 34, 18, 0, 0, Math.PI * 2); g.fill(); }); }
  // рот
  const mx = 256, my = 372; g.fillStyle = "#16141c"; g.lineWidth = 13;
  const o = cl(open);
  if (o > 0.06) {
    const w = emo === "shock" || emo === "frozen" ? 40 : 62, h = 14 + o * (emo === "shock" ? 70 : 54);
    g.fillStyle = "#3a1220"; g.beginPath();
    if (emo === "happy" || emo === "excited" || emo === "smirk") { g.moveTo(mx - w, my - 8); g.quadraticCurveTo(mx, my - 14, mx + w, my - 8); g.quadraticCurveTo(mx, my + h * 1.4, mx - w, my - 8); }
    else g.ellipse(mx, my, w * (0.6 + o * 0.4), h * 0.7, 0, 0, Math.PI * 2);
    g.fill(); g.stroke();
    g.fillStyle = "#ff6b7d"; g.beginPath(); g.ellipse(mx, my + h * 0.35, w * 0.4, h * 0.22, 0, 0, Math.PI * 2); g.fill();
  } else if (emo === "shock" || emo === "frozen") { g.fillStyle = "#3a1220"; g.beginPath(); g.ellipse(mx, my + 6, 26, 34, 0, 0, Math.PI * 2); g.fill(); g.stroke(); }
  else if (emo === "happy" || emo === "excited") { g.beginPath(); g.arc(mx, my - 40, 70, Math.PI * 0.2, Math.PI * 0.8); g.stroke(); }
  else if (emo === "smirk") { g.beginPath(); g.moveTo(mx - 50, my + 6); g.quadraticCurveTo(mx + 10, my + 14, mx + 58, my - 18); g.stroke(); }
  else if (emo === "sad") { g.beginPath(); g.arc(mx, my + 52, 56, Math.PI * 1.2, Math.PI * 1.8); g.stroke(); }
  else if (emo === "strain") { g.beginPath(); g.moveTo(mx - 60, my); for (let x = -60; x <= 60; x += 20) g.lineTo(mx + x, my + ((x / 20) % 2 ? 10 : -10)); g.stroke(); }
  else if (emo === "confused") { g.beginPath(); g.moveTo(mx - 50, my + 8); g.quadraticCurveTo(mx, my - 12, mx + 50, my + 10); g.stroke(); }
  else if (emo === "angry") { g.beginPath(); g.moveTo(mx - 50, my + 10); g.lineTo(mx + 50, my + 10); g.stroke(); }
  else { g.beginPath(); g.moveTo(mx - 40, my); g.quadraticCurveTo(mx, my + 14, mx + 40, my); g.stroke(); }
  if (k.moustache) { g.fillStyle = "#3a2a22"; g.beginPath(); g.moveTo(mx, my - 30); g.bezierCurveTo(mx - 40, my - 58, mx - 100, my - 30, mx - 96, my - 4); g.bezierCurveTo(mx - 60, my - 26, mx - 30, my - 14, mx, my - 22); g.bezierCurveTo(mx + 30, my - 14, mx + 60, my - 26, mx + 96, my - 4); g.bezierCurveTo(mx + 100, my - 30, mx + 40, my - 58, mx, my - 30); g.fill(); }
  if (emo === "strain" || emo === "shock") { g.fillStyle = "#7fd0ff"; g.beginPath(); g.moveTo(420, 120); g.quadraticCurveTo(445, 165, 420, 180); g.quadraticCurveTo(395, 165, 420, 120); g.fill(); }
}

const Face: React.FC<{ emo: Emo; open: number; blink: number; kind: FaceKind; look: number; r: number }> = ({ emo, open, blink, kind, look, r }) => {
  const { tex, ctx } = useMemo(() => {
    const c = document.createElement("canvas"); c.width = 512; c.height = 512;
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
    return { tex: t, ctx: c.getContext("2d")! };
  }, []);
  drawFace(ctx, emo, open, blink, kind, look); tex.needsUpdate = true;
  const geo = useMemo(() => new THREE.SphereGeometry(r * 1.012, 48, 32, Math.PI / 2 - 0.95, 1.9, 0.62, 1.55), [r]);
  return <mesh geometry={geo}><meshStandardMaterial map={tex} transparent roughness={0.6} depthWrite={false} /></mesh>;
};

// ---------- позы ----------
type Pose = { aL: [number, number]; aR: [number, number]; lL: number; lR: number; y: number; lean: number; head: number; turn: number };
function poseOf(name: string, t: number, talk: boolean, seed: number): Pose {
  const br = Math.sin(t * 2.2 + seed) * 0.03;
  const g = talk ? Math.sin(t * 5 + seed) : 0;
  let p: Pose = { aL: [0.05 + g * 0.15, 0.18], aR: [0.05 - g * 0.2, -0.18], lL: 0, lR: 0, y: br * 0.5, lean: 0, head: br, turn: 0 };
  if (name === "snap") p = { ...p, aR: [-2.5, -0.35], aL: [0.1, 0.2], head: -0.1 };
  if (name === "reach") p = { ...p, aR: [-1.45, -0.1], aL: [-1.2, 0.1], lean: 0.32, lL: 0.4, lR: -0.3, head: -0.1 };
  if (name === "reachF") p = { ...p, aR: [-1.5, -0.05], aL: [-0.4, 0.25], lean: 0.38, head: -0.15 };
  if (name === "strain") { const sh = Math.sin(t * 40) * 0.03; p = { ...p, aR: [-1.35 + sh, -0.25], aL: [-1.35 - sh, 0.25], lean: 0.42, lL: 0.55, lR: -0.45, head: 0.05 + sh }; }
  if (name === "jump") { const j = Math.abs(Math.sin(t * 6)); p = { ...p, aR: [-2.8, -0.5], aL: [-2.8, 0.5], y: j * 0.35, lL: -0.3 * j, lR: 0.3 * j }; }
  if (name === "shock") p = { ...p, aR: [-2.2, -0.7], aL: [-2.2, 0.7], head: -0.08 };
  if (name === "sad") p = { ...p, aR: [0.1, -0.05], aL: [0.1, 0.05], head: 0.35, lean: 0.08 };
  if (name === "point") p = { ...p, aR: [-1.55, 0.6], head: 0 };
  if (name === "explain") p = { ...p, aR: [-0.9 + g * 0.25, -0.5], aL: [-0.5 - g * 0.15, 0.4] };
  if (name === "eat") p = { ...p, aR: [-2.0, -0.2], aL: [0.2, 0.2], head: -0.05 };
  return p;
}

type Look = { shirt: string; pants: string; hair?: string; hairStyle?: "tuft" | "flat" | "bun" | "cap"; capColor?: string; face: FaceKind; h?: number };
const Toon: React.FC<{ look: Look; emo: Emo; pose: Pose; open: number; blink: number; pos: [number, number, number]; rot: number; eyes?: number }> = ({ look, emo, pose, open, blink, pos, rot, eyes = 0 }) => {
  const s = look.h ?? 1;
  const M = useMemo(() => ({ shirt: mat(look.shirt), pants: mat(look.pants), white: mat("#f7f4ee", 0.55), hair: mat(look.hair || "#1d1a1f", 0.9), shoe: mat("#26232b"), cap: mat(look.capColor || "#e0313b") }), [look]);
  const torso = useMemo(() => new RoundedBoxGeometry(0.66, 0.78, 0.44, 5, 0.2), []);
  const limb = useMemo(() => new THREE.CapsuleGeometry(0.095, 0.42, 6, 12), []);
  const leg = useMemo(() => new THREE.CapsuleGeometry(0.11, 0.44, 6, 12), []);
  const R = 0.46;
  return (
    <group position={[pos[0], pos[1] + pose.y, pos[2]]} rotation={[0, rot, 0]} scale={s}>
      <group rotation={[pose.lean, 0, 0]} position={[0, 0.72, 0]}>
        <mesh geometry={torso} material={M.shirt} position={[0, 0.42, 0]} castShadow />
        {/* руки: шарнир в плече */}
        {([[-0.43, pose.aL], [0.43, pose.aR]] as [number, [number, number]][]).map(([x, a], k) => (
          <group key={k} position={[x, 0.72, 0]} rotation={[a[0], 0, a[1]]}>
            <mesh geometry={limb} material={M.shirt} position={[0, -0.27, 0]} castShadow />
            <mesh material={M.white} position={[0, -0.58, 0]} castShadow><sphereGeometry args={[0.105, 16, 12]} /></mesh>
          </group>
        ))}
        {/* голова */}
        <group position={[0, 1.33, 0]} rotation={[pose.head, pose.turn, 0]}>
          <mesh material={M.white} castShadow><sphereGeometry args={[R, 48, 36]} /></mesh>
          <Face emo={emo} open={open} blink={blink} kind={look.face} look={eyes} r={R} />
          {look.hairStyle === "tuft" && <>
            <mesh material={M.hair} position={[0, 0.16, -0.03]} scale={[1.02, 0.72, 1.02]}><sphereGeometry args={[R, 32, 16, 0, Math.PI * 2, 0, 1.15]} /></mesh>
            <mesh material={M.hair} position={[0.08, R + 0.04, 0.12]} rotation={[0.5, 0, -0.4]}><coneGeometry args={[0.1, 0.24, 10]} /></mesh>
          </>}
          {look.hairStyle === "flat" && <mesh material={M.hair} position={[0, 0.12, -0.02]} scale={[1.03, 0.8, 1.03]}><sphereGeometry args={[R, 32, 16, 0, Math.PI * 2, 0, 1.0]} /></mesh>}
          {look.hairStyle === "bun" && <><mesh material={M.hair} position={[0, 0.12, -0.04]} scale={[1.03, 0.85, 1.03]}><sphereGeometry args={[R, 32, 16, 0, Math.PI * 2, 0, 1.1]} /></mesh><mesh material={M.hair} position={[0, R + 0.1, -0.12]}><sphereGeometry args={[0.16, 16, 12]} /></mesh></>}
          {look.hairStyle === "cap" && <><mesh material={M.cap} position={[0, 0.14, 0]} scale={[1.04, 0.75, 1.04]}><sphereGeometry args={[R, 32, 16, 0, Math.PI * 2, 0, 1.05]} /></mesh><mesh material={M.cap} position={[0, 0.3, 0.36]} rotation={[0.25, 0, 0]}><cylinderGeometry args={[0.3, 0.3, 0.04, 24, 1, false, -Math.PI / 2, Math.PI]} /></mesh></>}
        </group>
      </group>
      {/* ноги */}
      {([[-0.17, pose.lL], [0.17, pose.lR]] as [number, number][]).map(([x, a], k) => (
        <group key={k} position={[x, 0.78, 0]} rotation={[a, 0, 0]}>
          <mesh geometry={leg} material={M.pants} position={[0, -0.36, 0]} castShadow />
          <mesh material={M.shoe} position={[0, -0.74, 0.07]} castShadow><boxGeometry args={[0.2, 0.1, 0.32]} /></mesh>
        </group>
      ))}
    </group>
  );
};

// ---------- текстуры комнаты (рисуются один раз) ----------
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rep: [number, number] = [1, 1]) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); t.anisotropy = 8; return t;
};
const Room: React.FC<{ dark: number; freeze: number }> = ({ dark, freeze }) => {
  const T = useMemo(() => ({
    floor: canvasTex(1024, 1024, (g) => {
      for (let i = 0; i < 8; i++) { const base = 150 + rnd(i) * 30; g.fillStyle = `rgb(${base},${base * 0.66},${base * 0.42})`; g.fillRect(0, i * 128, 1024, 128); g.fillStyle = "rgba(60,30,10,.5)"; g.fillRect(0, i * 128, 1024, 5); const off = rnd(i + 5) * 1024; g.fillRect(off, i * 128, 5, 128);
        for (let k = 0; k < 40; k++) { g.strokeStyle = `rgba(90,50,20,${0.05 + rnd(i * 50 + k) * 0.12})`; g.lineWidth = 2; g.beginPath(); const y = i * 128 + rnd(i * 77 + k) * 128; g.moveTo(0, y); g.bezierCurveTo(300, y + 6, 700, y - 6, 1024, y + 3); g.stroke(); } }
    }, [3, 3]),
    wall: canvasTex(512, 512, (g) => {
      g.fillStyle = "#e9c39b"; g.fillRect(0, 0, 512, 512);
      for (let x = 0; x < 512; x += 64) { g.fillStyle = "rgba(190,120,80,.22)"; g.fillRect(x, 0, 26, 512); }
      for (let k = 0; k < 900; k++) { g.fillStyle = `rgba(120,70,40,${rnd(k) * 0.06})`; g.fillRect(rnd(k + 1) * 512, rnd(k + 2) * 512, 3, 3); }
    }, [4, 2]),
    rug: canvasTex(512, 512, (g) => {
      g.fillStyle = "#b8434b"; g.fillRect(0, 0, 512, 512); g.strokeStyle = "#f3d9a4"; g.lineWidth = 18; g.strokeRect(30, 30, 452, 452); g.lineWidth = 8; g.strokeRect(70, 70, 372, 372);
      for (let k = 0; k < 8; k++) { g.fillStyle = "#f3d9a4"; g.beginPath(); g.arc(256, 256, 150 - k * 18, 0, Math.PI * 2); g.globalAlpha = 0.08; g.fill(); } g.globalAlpha = 1;
    }),
    pizza: canvasTex(512, 512, (g) => {
      g.fillStyle = "#e7a94f"; g.beginPath(); g.arc(256, 256, 250, 0, Math.PI * 2); g.fill();
      g.fillStyle = "#d4442c"; g.beginPath(); g.arc(256, 256, 215, 0, Math.PI * 2); g.fill();
      g.fillStyle = "#f6d97a"; for (let k = 0; k < 60; k++) { g.beginPath(); g.arc(256 + (rnd(k) - 0.5) * 360, 256 + (rnd(k + 9) - 0.5) * 360, 18 + rnd(k + 3) * 18, 0, Math.PI * 2); g.fill(); }
      g.fillStyle = "#a3271f"; for (let k = 0; k < 14; k++) { const a = rnd(k + 40) * 6.28, r = rnd(k + 41) * 170; g.beginPath(); g.arc(256 + Math.cos(a) * r, 256 + Math.sin(a) * r, 22, 0, Math.PI * 2); g.fill(); }
    }),
  }), []);
  const box = useMemo(() => ({ frame: mat("#5a3a24", 0.6), wood: mat("#8a5a36", 0.55), lamp: new THREE.MeshStandardMaterial({ color: "#ffe3a3", emissive: "#ffcf73", emissiveIntensity: 2 * (1 - dark) }) }), [dark]);
  return (<>
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[18, 18]} /><meshStandardMaterial map={T.floor} roughness={0.7} /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.005, 0]} receiveShadow><circleGeometry args={[2.6, 48]} /><meshStandardMaterial map={T.rug} roughness={0.95} /></mesh>
    <mesh position={[0, 3.2, -4]} receiveShadow><planeGeometry args={[18, 6.4]} /><meshStandardMaterial map={T.wall} roughness={0.9} /></mesh>
    <mesh position={[-6, 3.2, 1]} rotation={[0, Math.PI / 2, 0]} receiveShadow><planeGeometry args={[14, 6.4]} /><meshStandardMaterial map={T.wall} roughness={0.9} /></mesh>
    <mesh position={[6, 3.2, 1]} rotation={[0, -Math.PI / 2, 0]} receiveShadow><planeGeometry args={[14, 6.4]} /><meshStandardMaterial map={T.wall} roughness={0.9} /></mesh>
    {/* окно с ночным небом */}
    <group position={[-2.4, 3.1, -3.97]}>
      <mesh><planeGeometry args={[2.2, 1.7]} /><meshBasicMaterial color={freeze > 0.5 ? "#6d8fd6" : "#26386e"} /></mesh>
      {[[-0.6, 0.3], [0.4, -0.2], [0.7, 0.5], [-0.2, -0.5]].map(([x, y], k) => <mesh key={k} position={[x, y, 0.01]}><circleGeometry args={[0.03, 8]} /><meshBasicMaterial color="#fff" /></mesh>)}
      <mesh position={[0.6, 0.45, 0.01]}><circleGeometry args={[0.2, 24]} /><meshBasicMaterial color="#fff6d8" /></mesh>
      {[[0, 0.9, 2.4, 0.12], [0, -0.9, 2.4, 0.12], [-1.15, 0, 0.12, 1.9], [1.15, 0, 0.12, 1.9], [0, 0, 0.08, 1.7], [0, 0, 2.2, 0.08]].map(([x, y, w, h], k) => <mesh key={k} material={box.frame} position={[x, y, 0.03]}><boxGeometry args={[w, h, 0.08]} /></mesh>)}
    </group>
    {/* картины */}
    {[[1.6, 3.4, 1.1, 0.8, "#4f9bd9"], [3.2, 3.0, 0.7, 0.9, "#f2b53b"]].map(([x, y, w, h, c], k) => <group key={k} position={[x as number, y as number, -3.96]}><mesh material={box.frame}><boxGeometry args={[(w as number) + 0.12, (h as number) + 0.12, 0.05]} /></mesh><mesh position={[0, 0, 0.03]}><planeGeometry args={[w as number, h as number]} /><meshStandardMaterial color={c as string} /></mesh></group>)}
    {/* торшер */}
    <group position={[4.2, 0, -2.6]}>
      <mesh material={box.frame} position={[0, 1.2, 0]}><cylinderGeometry args={[0.04, 0.04, 2.4]} /></mesh>
      <mesh material={box.lamp} position={[0, 2.45, 0]}><cylinderGeometry args={[0.3, 0.45, 0.5, 24, 1, true]} /></mesh>
    </group>
    {/* диван */}
    <group position={[-3.6, 0, -2.6]}>
      <mesh position={[0, 0.35, 0]} castShadow receiveShadow geometry={useMemo(() => new RoundedBoxGeometry(2.6, 0.7, 1.0, 4, 0.15), [])}><meshStandardMaterial color="#3f6b8c" roughness={0.95} /></mesh>
      <mesh position={[0, 0.85, -0.38]} castShadow geometry={useMemo(() => new RoundedBoxGeometry(2.6, 0.8, 0.3, 4, 0.12), [])}><meshStandardMaterial color="#3f6b8c" roughness={0.95} /></mesh>
    </group>
    {/* стол + пицца */}
    <group position={[0, 0, -0.2]}>
      <mesh material={box.wood} position={[0, 0.78, 0]} castShadow receiveShadow><cylinderGeometry args={[1.25, 1.25, 0.08, 48]} /></mesh>
      <mesh material={box.frame} position={[0, 0.4, 0]} castShadow><cylinderGeometry args={[0.12, 0.28, 0.76, 16]} /></mesh>
      <mesh position={[0, 0.83, 0]} castShadow><cylinderGeometry args={[0.62, 0.62, 0.02, 48]} /><meshStandardMaterial color="#f1ece2" /></mesh>
    </group>
    <PizzaBox tex={T.pizza} />
  </>);
};

// последний кусок пиццы отдельно — его берёт друг в финале
let SLICE_STATE = { x: 0.15, y: 0.87, z: 0.05, ry: 0 };
const PizzaBox: React.FC<{ tex: THREE.Texture }> = ({ tex }) => {
  const slice = useMemo(() => new THREE.CylinderGeometry(0.5, 0.5, 0.05, 24, 1, false, 0, Math.PI / 3), []);
  const crust = useMemo(() => new THREE.CylinderGeometry(0.5, 0.5, 0.05, 24, 1, false, 0, Math.PI / 3), []);
  return (<group position={[0, 0, -0.2]}>
    {/* пустая коробка/следы: крошки */}
    {Array.from({ length: 12 }).map((_, k) => <mesh key={k} position={[(rnd(k) - 0.5) * 0.8, 0.85, (rnd(k + 3) - 0.5) * 0.8]}><sphereGeometry args={[0.02, 6, 6]} /><meshStandardMaterial color="#d9a050" /></mesh>)}
    <group position={[SLICE_STATE.x, SLICE_STATE.y, SLICE_STATE.z]} rotation={[0, SLICE_STATE.ry, 0]}>
      <mesh geometry={slice} castShadow><meshStandardMaterial map={tex} roughness={0.6} /></mesh>
      <mesh geometry={crust} scale={[1.03, 1.5, 1.03]} position={[0, -0.01, 0]}><meshStandardMaterial color="#c9893d" /></mesh>
    </group>
  </group>);
};

// ---------- герои ----------
const MUSTAFA: Look = { shirt: "#d2462f", pants: "#2b3a55", hair: "#1b1820", hairStyle: "tuft", face: { blush: true } };
const OMAR: Look = { shirt: "#1f8a8a", pants: "#3a3340", hair: "#4a4048", hairStyle: "flat", face: { moustache: true, glasses: true, brow: 18 }, h: 1.08 };
const FRIENDS: (Look & { p: [number, number, number]; r: number })[] = [
  { shirt: "#f2b53b", pants: "#45506b", hairStyle: "cap", capColor: "#2f7cf6", face: {}, p: [-1.55, 0, -1.55], r: 0.75 },
  { shirt: "#7b5cd6", pants: "#2e2e38", hair: "#7a4a2a", hairStyle: "bun", face: { blush: true }, p: [-0.5, 0, -2.0], r: 0.25 },
  { shirt: "#4cae5b", pants: "#3b3b46", hair: "#e0a44a", hairStyle: "flat", face: {}, p: [0.65, 0, -1.95], r: -0.3 },
  { shirt: "#ef7da8", pants: "#40384a", hair: "#2a1d1d", hairStyle: "bun", face: {}, p: [1.6, 0, -1.4], r: -0.85 },
  { shirt: "#5f6b7a", pants: "#2b2b33", hairStyle: "cap", capColor: "#e0313b", face: {}, p: [1.75, 0, 0.35], r: -1.5 },
];
const M_POS: [number, number, number] = [-1.15, 0, 1.15];
const O_POS: [number, number, number] = [1.85, 0, 1.75];

// ---------- камера ----------
const Cam: React.FC<{ l: L; local: number }> = ({ l, local }) => {
  const { camera } = useThree();
  const p = cl(local / Math.max(1, l.dur)); const e = Easing.inOut(Easing.cubic)(p);
  const mh = [M_POS[0], 2.08, M_POS[2]], oh = [O_POS[0], 2.24, O_POS[2]];
  let pos: number[] = [0, 3, 9], look: number[] = [0, 1.6, -0.5], roll = 0, fov = 34;
  switch (l.shot) {
    case "wide": pos = [0.5 - e * 1.0, 3.4, 8.2 - e * 1.0]; look = [0.2, 1.45, -0.1]; fov = 54; break;
    case "orbit": { const a = -0.7 + e * 1.2; pos = [Math.sin(a) * 7, 3.8 - e * 0.6, Math.cos(a) * 7]; look = [0, 1.3, -0.3]; fov = 50; break; }
    case "m": pos = [mh[0] + 1.1 - e * 0.15, mh[1] + 0.15, mh[2] + 2.5 - e * 0.35]; look = [mh[0] + 0.1, mh[1] - 0.25, mh[2]]; fov = 36; break;
    case "o": pos = [oh[0] - 1.6 + e * 0.15, oh[1] + 0.3, oh[2] + 3.3 - e * 0.3]; look = [oh[0] - 0.45, oh[1] + 0.15, oh[2]]; fov = 44; break;
    case "ots": pos = [M_POS[0] - 1.0, 3.6, M_POS[2] + 2.9 - e * 0.5]; look = [0.0, 1.1, -0.4]; fov = 46; break;
    case "dutch": { const sh = Math.sin(local * 1.7) * 0.03; pos = [mh[0] + 1.3 + sh, mh[1] + 0.1, mh[2] + 2.9 - e * 0.3]; look = [mh[0] + 0.2, mh[1] - 0.35, mh[2]]; roll = 0.18; fov = 44; break; }
    case "push": pos = [0.2, 2.6, 6.4 - e * 2.0]; look = [M_POS[0] * 0.4, 1.6, 0.4]; fov = 44; break;
    case "top": pos = [0.01, 9.0 - e * 1.5, 1.2]; look = [0, 0, -0.1]; fov = 40; break;
    case "table": pos = [-0.2, 2.5, 3.0 - e * 0.6]; look = [0.3, 1.2, -0.8]; fov = 48; break;
  }
  const cam = camera as THREE.PerspectiveCamera;
  cam.fov = fov; cam.updateProjectionMatrix();
  cam.position.set(pos[0], pos[1], pos[2]); cam.lookAt(look[0], look[1], look[2]); cam.rotateZ(roll);
  return null;
};

// ---------- губы ----------
const mouthAt = (l: L, local: number, mine: boolean) => {
  if (!mine || !l.audio) return 0;
  const t = local / FPS; const tw = l.words as [string, number, number][] | null;
  if (tw && tw.length) { for (const w of tw) if (t >= w[1] - 0.03 && t <= w[2]) { const ph = (t - w[1]) * 15; return 0.35 + 0.65 * Math.abs(Math.sin(ph)); } return 0; }
  return local < l.dur - 8 ? 0.3 + 0.7 * Math.abs(Math.sin(local * 0.55)) * (0.6 + 0.4 * Math.sin(local * 0.13)) : 0;
};
const blinkAt = (frame: number, seed: number) => { const c = (frame + seed * 37) % 110; return c < 4 ? 1 - Math.abs(c - 2) / 2 : 0; };

// ---------- частицы ----------
const Particles: React.FC<{ n: number; frame: number; frozen: boolean; color: string; around?: [number, number, number]; size: number; spread: number }> = ({ n, frame, frozen, color, around = [0, 1.6, 0], size, spread }) => {
  const geo = useMemo(() => new THREE.SphereGeometry(size, 8, 6), [size]);
  const m = useMemo(() => new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.6, roughness: 0.4 }), [color]);
  const t = frozen ? 0 : frame / FPS;
  return <group position={around}>{Array.from({ length: n }).map((_, k) => <mesh key={k} geometry={geo} material={m} position={[(rnd(k) - 0.5) * spread + Math.sin(t + k) * 0.1, (rnd(k + 1) - 0.5) * spread * 0.8 + Math.cos(t * 0.7 + k) * 0.1, (rnd(k + 2) - 0.5) * spread * 0.7]} />)}</group>;
};

// ---------- 3D-табличка Омара ----------
const Sign: React.FC<{ text: string; local: number }> = ({ text, local }) => {
  const tex = useMemo(() => canvasTex(1024, 420, (g) => {
    g.fillStyle = "#fff8e6"; g.fillRect(0, 0, 1024, 420); g.fillStyle = "#e0313b"; g.fillRect(0, 0, 1024, 56);
    g.fillStyle = "#1d1b26"; g.textAlign = "center"; g.textBaseline = "middle"; const fs = Math.min(170, Math.floor(1800 / Math.max(5, text.length))); g.font = `900 ${fs}px Poppins, Arial`; g.fillText(text, 512, 245);
  }), [text]);
  const s = spring({ frame: local - 4, fps: FPS, config: { damping: 11 } });
  return (
    <group position={[O_POS[0] - 0.6, 3.0 + (1 - s) * 0.5, O_POS[2] + 0.05]} rotation={[0, -0.25, Math.sin(local / 9) * 0.03]} scale={s}>
      <mesh material={mat("#6b4a33")} position={[0.55, -0.62, -0.03]}><cylinderGeometry args={[0.025, 0.025, 0.85]} /></mesh>
      <mesh><boxGeometry args={[1.5, 0.64, 0.04]} /><meshStandardMaterial color="#fff8e6" /></mesh>
      <mesh position={[0, 0, 0.025]}><planeGeometry args={[1.46, 0.6]} /><meshBasicMaterial map={tex} toneMapped={false} /></mesh>
    </group>
  );
};

const World: React.FC<{ l: L; local: number; frame: number }> = ({ l, local, frame }) => {
  const frozen = frozenAt(l.i);
  const fx = l.fx || "";
  const dark = fx === "dark" ? cl(local / 10) * 0.9 : 0;
  const omarTalks = l.who !== "mustafa"; const mTalks = l.who === "mustafa";
  const t = frame / FPS;
  // друзья: тянутся к пицце; при заморозке — застывают; в финале один берёт кусок
  const friendT = frozen ? (lines.find((x: L) => x.fx === "freeze")?.start ?? 0) / FPS : t;
  const eat = fx === "eat";
  const sliceTaken = eat ? cl(local / 14) : 0;
  SLICE_STATE = { x: interpolate(sliceTaken, [0, 1], [0.15, 0.55]), y: interpolate(sliceTaken, [0, 1], [0.87, 1.95]), z: interpolate(sliceTaken, [0, 1], [0.05, -1.35]), ry: 0 };
  const amb = 0.55 * (1 - dark) + 0.04;
  const sun = 1.6 * (1 - dark);
  const tint = frozen && fx !== "dark" ? "#a9c4ff" : "#fff1dc";
  const mPose = poseOf(l.pose || (mTalks ? "talk" : "idle"), frozen ? t : t, mTalks, 1);
  const oPose = poseOf(l.omood === "explain" ? "explain" : l.big ? "point" : "idle", t, omarTalks, 2);
  return (<>
    <Cam l={l} local={local} />
    <color attach="background" args={[dark > 0.5 ? "#050507" : "#1a1420"]} />
    <fog attach="fog" args={[dark > 0.5 ? "#050507" : "#2a1f2a", 9, 22]} />
    <ambientLight intensity={amb} color={tint} />
    <hemisphereLight args={[tint, "#4a3020", 0.5 * (1 - dark)]} />
    <directionalLight position={[3, 8, 6]} intensity={sun} color={tint} castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0004} shadow-camera-left={-7} shadow-camera-right={7} shadow-camera-top={7} shadow-camera-bottom={-7} />
    <pointLight position={[4.2, 2.4, -2.3]} intensity={(frozen ? 3 : 7) * (1 - dark)} distance={9} color="#ffbe6b" />
    <spotLight position={[0, 5.5, 1.5]} angle={0.5} penumbra={0.8} intensity={dark > 0.5 ? 6 : 18} distance={12} color={dark > 0.5 ? "#6a7bff" : "#ffe2b0"} target-position={[0, 0.8, -0.2]} />
    <Room dark={dark} freeze={frozen ? 1 : 0} />
    {FRIENDS.map((f, k) => {
      const reaching = k === 2 ? (eat ? "eat" : "reachF") : k % 2 ? "reachF" : "reach";
      const emo: Emo = eat && k === 2 ? "happy" : frozen ? "frozen" : k % 2 ? "excited" : "smirk";
      return <Toon key={k} look={f} emo={emo} pose={poseOf(reaching, friendT, false, k * 3)} open={eat && k === 2 ? Math.abs(Math.sin(local * 0.4)) * 0.7 : 0} blink={frozen ? 0 : blinkAt(frame, k + 3)} pos={f.p} rot={f.r} />;
    })}
    <Toon look={MUSTAFA} emo={(l.mood || "neutral") as Emo} pose={mPose} open={mouthAt(l, local, mTalks)} blink={blinkAt(frame, 1)} pos={[M_POS[0] + (fx === "eat" ? 0.02 : 0), 0, M_POS[2]]} rot={0.55} eyes={0.3} />
    <Toon look={OMAR} emo={(l.omood || (omarTalks ? "explain" : "neutral")) as Emo} pose={oPose} open={mouthAt(l, local, omarTalks)} blink={blinkAt(frame, 7)} pos={O_POS} rot={-0.75} eyes={-0.4} />
    {l.big && l.i > 0 && <Sign text={String(l.big)} local={local} />}
    {frozen && fx !== "dark" && <Particles n={70} frame={frame} frozen color="#dfe9ff" size={0.018} spread={7} around={[0, 2.2, -0.5]} />}
    {fx === "air" && <Particles n={160} frame={frame} frozen color="#7fd0ff" size={0.035} spread={2.2} around={[M_POS[0] + 0.5, 1.9, M_POS[2] - 0.3]} />}
  </>);
};

export const Toon3D: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, durationInFrames } = useVideoConfig();
  const l = lineAt(frame) as L; const local = frame - l.start;
  const frozen = frozenAt(l.i); const fx = l.fx || "";
  const firstFreeze = lines.find((x: L) => x.fx === "freeze");
  const freezeFlash = fx === "freeze" ? Math.max(0, 1 - local / 8) : 0;
  const releaseFlash = fx === "release" ? Math.max(0, 1 - local / 8) : 0;
  const relStart = lines.find((x: L) => x.fx === "release")?.start ?? durationInFrames;
  const secs = frozen && firstFreeze ? Math.max(1, 5 - Math.floor((5 * (frame - firstFreeze.start)) / Math.max(1, relStart - firstFreeze.start))) : 5;
  const countN = fx === "count" ? 3 - Math.min(2, Math.floor(local / Math.max(1, (l.dur - 6) / 3))) : 0;
  const countPop = fx === "count" ? spring({ frame: local % Math.max(1, Math.floor((l.dur - 6) / 3)), fps: FPS, config: { damping: 9 } }) : 0;
  const big0 = l.i === 0 && l.big ? spring({ frame: local - 3, fps: FPS, config: { damping: 10 } }) : 0;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <style>{FONT}</style>
      <ThreeCanvas width={width} height={height} shadows camera={{ fov: 34, near: 0.1, far: 60 }} gl={{ toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05, antialias: true }}>
        <World l={l} local={local} frame={frame} />
      </ThreeCanvas>
      {/* цвет заморозки */}
      {frozen && fx !== "dark" && <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(90,140,255,.18), rgba(40,60,160,.12))", mixBlendMode: "multiply" }} />}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 42%, rgba(0,0,0,0) 50%, rgba(0,0,0,.55) 100%)" }} />
      <AbsoluteFill style={{ background: "#dfe9ff", opacity: freezeFlash * 0.85 }} />
      <AbsoluteFill style={{ background: "#fff6e0", opacity: releaseFlash * 0.85 }} />
      {/* таймер остановки */}
      {frozen && <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center" }}>
        <span style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: 56, color: "#fff", background: "rgba(40,70,190,.85)", padding: "10px 34px", borderRadius: 18, border: "5px solid #dfe9ff", letterSpacing: 2 }}>⏸ TIME STOPPED · 0:0{secs}</span>
      </div>}
      {l.i === 0 && l.big && <div style={{ position: "absolute", top: 260, width: "100%", textAlign: "center", transform: `scale(${big0}) rotate(-4deg)` }}>
        <span style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: 128, color: "#ffd84d", WebkitTextStroke: "18px #10121f", paintOrder: "stroke fill", textShadow: "0 14px 0 rgba(0,0,0,.45)" }}>{l.big}</span>
      </div>}
      {fx === "count" && <div style={{ position: "absolute", top: 520, width: "100%", textAlign: "center", transform: `scale(${0.6 + 0.6 * countPop})` }}>
        <span style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: 380, color: "#fff", WebkitTextStroke: "24px #2846be", paintOrder: "stroke fill", textShadow: "0 20px 0 rgba(0,0,0,.4)" }}>{countN}</span>
      </div>}
      <div style={{ position: "absolute", inset: 0, transform: "translateY(520px)" }}><Captions l={l} local={local} /></div>
      {l.cta && <div style={{ position: "absolute", top: 1240, width: "100%", textAlign: "center", transform: `scale(${1 + 0.06 * Math.sin(frame / 4)})` }}><span style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: 60, color: "#fff", background: "#e0313b", padding: "18px 40px", borderRadius: 60, border: "6px solid #fff" }}>{l.cta}</span></div>}
      <div style={{ position: "absolute", top: 70, width: "100%", textAlign: "center", fontFamily: "Poppins", fontWeight: 700, fontSize: 34, color: "#fff", opacity: 0.85, letterSpacing: 3 }}>OMAR WHY?</div>
      <div style={{ position: "absolute", bottom: 0, left: 0, height: 12, width: `${(frame / durationInFrames) * 100}%`, background: "#ffd84d" }} />
      <Audio src={staticFile(MUSIC)} volume={(f) => { const ln = lineAt(f) as L; if (frozenAt(ln.i)) return 0.04; const lo = f - ln.start; return ln.audio && lo < ln.dur - 7 ? 0.09 : 0.18; }} />
      {lines.map((ln) => (
        <Sequence key={ln.i} from={ln.start} durationInFrames={ln.dur + 30}>
          {ln.audio && <Audio src={staticFile(ln.audio)} />}
          {ln.sfx && <Audio src={staticFile(`sfx/${ln.sfx}.wav`)} volume={ln.sfx === "riser" ? 0.35 : 0.5} />}
          {ln.fx === "freeze" && <Audio src={staticFile("sfx/wind.wav")} volume={0.25} />}
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
