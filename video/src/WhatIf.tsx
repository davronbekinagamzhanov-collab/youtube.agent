// Формат «What if…?»: лестница времени, HUD-счётчики, рассказчик + реакции Мустафы
import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import data from "./data.json";
import { Mustafa, Omar, Mood } from "./characters";
import { Forest, House, Elevator, Mall, Desert, Money } from "./scenes2";

const FONT = `@font-face{font-family:'Poppins';src:url('${staticFile("fonts/Poppins-Bold.ttf")}') format('truetype');font-weight:700;}`;
type L = {
  who: string; text: string; caption: string; bg: string; moon?: string; t?: string; shot: string; big?: string; sfx?: string;
  mood?: Mood; dark?: number; tide: number; tilt: number; tideAnim?: number[]; tiltAnim?: number[]; i: number; start: number; dur: number; audio: string | null;
};
export const lines = (data as any).lines as L[];
// фоновая музыка: Фонотека YouTube (без указания авторства), выбор по номеру эпизода или поле "music" в эпизоде
export const MUSIC = (data as any).music ? `music/${(data as any).music}.mp3` : `music/m${(parseInt(String((data as any).id).replace(/\D/g, "")) || 0) % 3 + 1}.mp3`;
const W = 1080, H = 1920;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const rnd = (s: number) => { const x = Math.sin(s * 127.1) * 43758.5453; return x - Math.floor(x); };
export const lineAt = (f: number) => { let c = lines[0]; for (const l of lines) if (f >= l.start) c = l; return c; };
const lastT = (i: number) => { for (let k = i; k >= 0; k--) if (lines[k].t) return { t: lines[k].t!, k }; return { t: "", k: 0 }; };

// ---------- фоны ----------
const Stars: React.FC<{ frame: number; n: number; bright: number }> = ({ frame, n, bright }) => (
  <g>{Array.from({ length: n }).map((_, k) => {
    const tw = 0.5 + 0.5 * Math.sin(frame / (6 + rnd(k) * 10) + k);
    return <circle key={k} cx={rnd(k + 1) * W} cy={rnd(k + 99) * 1200} r={1.5 + rnd(k + 7) * 3} fill="#fff" opacity={(0.3 + 0.7 * tw) * bright} />;
  })}</g>
);

const MoonDisc: React.FC<{ state?: string; local: number; dur: number }> = ({ state, local, dur }) => {
  let s = 1, flash = 0;
  if (state === "off") return null;
  if (state === "vanish") {
    const k = interpolate(local, [26, 36], [1, 0], { ...clamp, easing: Easing.in(Easing.back(2)) });
    s = k; flash = interpolate(local, [34, 38, 60], [0, 1, 0], clamp);
  }
  if (state === "return") s = spring({ frame: local - 8, fps: 30, config: { damping: 14 } });
  return (
    <g transform={`translate(780 430)`}>
      {flash > 0 && <circle r={60 + flash * 500} fill="none" stroke="#fff" strokeWidth={30 * flash} opacity={flash} />}
      <g transform={`scale(${s})`}>
        <circle r={260} fill="#fff6d8" opacity={0.08} />
        <circle r={180} fill="#fff6d8" opacity={0.12} />
        <circle r={125} fill="#f4ecd2" />
        <circle cx={-35} cy={-30} r={24} fill="#ddd3b6" /><circle cx={40} cy={20} r={32} fill="#ddd3b6" /><circle cx={-20} cy={55} r={15} fill="#ddd3b6" />
      </g>
    </g>
  );
};

const City: React.FC<{ frame: number; lit: number }> = ({ frame, lit }) => (
  <g>
    {Array.from({ length: 9 }).map((_, k) => {
      const w = 110 + rnd(k + 3) * 80, h = 260 + rnd(k + 11) * 420, x = k * 125 - 30;
      return (
        <g key={k}>
          <rect x={x} y={1500 - h} width={w} height={h} fill="#0d1124" />
          {Array.from({ length: Math.floor(h / 55) * 3 }).map((_, j) => {
            const on = rnd(k * 50 + j) > 0.55;
            return on ? <rect key={j} x={x + 14 + (j % 3) * (w / 3.2)} y={1500 - h + 20 + Math.floor(j / 3) * 55} width={18} height={26} fill="#ffcf6a" opacity={lit * (0.55 + 0.45 * Math.sin(frame / 40 + j))} /> : null;
          })}
        </g>
      );
    })}
    <rect x={0} y={1500} width={W} height={420} fill="#1a1f33" />
    <rect x={0} y={1500} width={W} height={14} fill="#2a3150" />
  </g>
);

const Night: React.FC<{ l: L; local: number; frame: number }> = ({ l, local, frame }) => {
  const moonOn = l.moon === "on" || l.moon === "return" || (l.moon === "vanish" && local < 34);
  const dark = l.dark ? 1 : moonOn ? 0 : 0.6;
  return (
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <defs><linearGradient id="nsky" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor={dark > 0.5 ? "#03040b" : "#0b1030"} /><stop offset="1" stopColor={dark > 0.5 ? "#0a0d1c" : "#2a3470"} />
      </linearGradient></defs>
      <rect width={W} height={H} fill="url(#nsky)" />
      <Stars frame={frame} n={110} bright={dark > 0.5 ? 1 : 0.55} />
      <MoonDisc state={l.moon} local={local} dur={l.dur} />
      <City frame={frame} lit={1} />
    </svg>
  );
};

const Beach: React.FC<{ l: L; local: number; frame: number }> = ({ l, local, frame }) => {
  const tide = val(l, "tide", local) || 100;
  const sea = 1260 - tide * 2.4; // уровень воды на берегу
  return (
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <defs>
        <linearGradient id="bsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#04050e" /><stop offset="1" stopColor="#1a2246" /></linearGradient>
        <linearGradient id="bsea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1f5f9a" /><stop offset="1" stopColor="#0a2342" /></linearGradient>
      </defs>
      <rect width={W} height={H} fill="url(#bsky)" />
      <Stars frame={frame} n={80} bright={1} />
      <rect x={0} y={760} width={W} height={H} fill="url(#bsea)" />
      <path d={`M0 ${sea} Q 270 ${sea - 18 + Math.sin(frame / 8) * 10} 540 ${sea} T 1080 ${sea} L1080 1920 L0 1920 Z`} fill="#d9b77a" />
      <path d={`M0 ${sea} Q 270 ${sea - 18 + Math.sin(frame / 8) * 10} 540 ${sea} T 1080 ${sea}`} stroke="#e8f6ff" strokeWidth={10} fill="none" opacity={0.85} />
      {/* мерная рейка прилива */}
      <g transform="translate(900 820)">
        <rect x={-14} y={0} width={28} height={600} fill="#f2f2f2" />
        {Array.from({ length: 11 }).map((_, k) => <rect key={k} x={-14} y={k * 55} width={k % 2 ? 28 : 40} height={8} fill="#e0413b" />)}
        <rect x={-60} y={(100 - tide) * 4.4} width={120} height={10} fill="#4fd2ff" />
      </g>
      <rect x={0} y={1560} width={W} height={400} fill="#c9a466" />
    </svg>
  );
};

const Reef: React.FC<{ frame: number }> = ({ frame }) => (
  <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
    <defs><linearGradient id="rsea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#0b3d66" /><stop offset="1" stopColor="#03121f" /></linearGradient></defs>
    <rect width={W} height={H} fill="url(#rsea)" />
    {[0, 1, 2, 3].map((k) => <polygon key={k} points={`${150 + k * 260},0 ${230 + k * 260},0 ${60 + k * 300},1500 ${-40 + k * 300},1500`} fill="#9fe3ff" opacity={0.05 + 0.03 * Math.sin(frame / 20 + k)} />)}
    {Array.from({ length: 14 }).map((_, k) => {
      const x = rnd(k + 5) * W, c = ["#ff7a8a", "#ffb347", "#c77dff", "#5ce1e6"][k % 4], h = 120 + rnd(k) * 220;
      return (
        <g key={k} transform={`translate(${x} 1620) rotate(${Math.sin(frame / 25 + k) * 4})`}>
          <rect x={-10} y={-h} width={20} height={h} rx={10} fill={c} />
          <circle cx={-30} cy={-h * 0.6} r={26} fill={c} /><circle cx={28} cy={-h * 0.8} r={22} fill={c} /><circle cy={-h} r={30} fill={c} />
        </g>
      );
    })}
    <rect x={0} y={1600} width={W} height={320} fill="#2b2a3a" />
    {Array.from({ length: 30 }).map((_, k) => <circle key={k} cx={rnd(k + 70) * W} cy={1600 - ((frame * (2 + rnd(k) * 3) + rnd(k + 3) * 1600) % 1600)} r={4 + rnd(k + 9) * 8} fill="none" stroke="#bfefff" strokeWidth={3} opacity={0.6} />)}
  </svg>
);

const Space: React.FC<{ l: L; local: number; frame: number }> = ({ l, local, frame }) => {
  let tilt = val(l, "tilt", local) || 23.4;
  if (tilt > 60) tilt += Math.sin(frame / 3) * 3;
  return (
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <rect width={W} height={H} fill="#02030a" />
      <Stars frame={frame} n={160} bright={1} />
      <circle cx={-80} cy={1300} r={420} fill="#ffb02e" opacity={0.12} /><circle cx={-80} cy={1300} r={260} fill="#ffd36e" opacity={0.25} /><circle cx={-80} cy={1300} r={170} fill="#fff1b8" />
      <g transform={`translate(600 1360)`}>
        <circle r={300} fill="#1e6fd9" />
        <g transform={`rotate(${tilt})`}>
          <clipPath id="ec"><circle r={300} /></clipPath>
          <g clipPath="url(#ec)">
            {[[-120, -60, 110, 70], [90, 40, 130, 90], [-60, 130, 90, 50], [130, -150, 70, 40]].map(([x, y, rx, ry], k) =>
              <ellipse key={k} cx={((x + frame * 1.2) % 700) - 250} cy={y} rx={rx} ry={ry} fill="#3fae5a" />)}
            <rect x={-300} y={-300} width={600} height={70} fill="#eef6ff" /><rect x={-300} y={235} width={600} height={70} fill="#eef6ff" />
          </g>
          <line x1={0} y1={-430} x2={0} y2={430} stroke="#ff4d4d" strokeWidth={12} strokeDasharray="30 18" />
        </g>
        <circle r={300} fill="none" stroke="#9fd0ff" strokeWidth={10} opacity={0.5} />
        <line x1={0} y1={-460} x2={0} y2={-330} stroke="#ffffff" strokeWidth={6} opacity={0.5} />
      </g>
    </svg>
  );
};

const Split: React.FC<{ local: number; frame: number }> = ({ local, frame }) => {
  const wipe = interpolate(local, [0, 14], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  return (
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <rect width={W} height={H} fill="#081226" />
      {Array.from({ length: 60 }).map((_, k) => <circle key={k} cx={540 + rnd(k) * 540} cy={(rnd(k + 4) * 1920 + frame * (3 + rnd(k) * 4)) % 1920} r={5 + rnd(k + 8) * 6} fill="#fff" opacity={0.8} />)}
      <rect x={540} y={1450} width={540} height={470} fill="#dff3ff" />
      <rect width={540 * wipe} height={H} fill="#ff8a1f" />
      <rect width={540 * wipe} y={1450} height={470} fill="#c2581b" />
      <g opacity={wipe}>
        <circle cx={270} cy={600} r={170 + Math.sin(frame / 6) * 10} fill="#ffe26a" />
        {Array.from({ length: 12 }).map((_, k) => <rect key={k} x={265} y={340} width={10} height={70} fill="#ffe26a" transform={`rotate(${k * 30 + frame} 270 600)`} />)}
      </g>
      <rect x={530} width={20} height={H} fill="#fff" opacity={0.9} />
    </svg>
  );
};

// ---------- HUD (универсальный: episode.hud) ----------
const HUD = ((data as any).hud || []) as { pre?: string; key: string; label: string; unit: string; max: number; good?: string; bad?: string; badAbove?: number; badBelow?: number }[];
const val = (l: L, key: string, local: number) => {
  const an = (l as any).anim?.[key];
  return an ? interpolate(local, [10, l.dur - 12], an, { ...clamp, easing: Easing.inOut(Easing.cubic) }) : ((l as any).vals?.[key] ?? 0);
};
export const Hud: React.FC<{ l: L; local: number; frame: number }> = ({ l, local }) => {
  if (!HUD.length) return null;
  return (
    <div style={{ position: "absolute", top: 150, left: 60, right: 60, display: "flex", justifyContent: "space-between", gap: 20 }}>
      {HUD.map((h) => {
        const v = val(l, h.key, local);
        const bad = (h.badAbove !== undefined && v > h.badAbove) || (h.badBelow !== undefined && v < h.badBelow);
        const col = bad ? (h.bad || "#ff4d4d") : (h.good || "#7dff9b");
        return (
          <div key={h.key} style={{ flex: 1, padding: "18px 26px", borderRadius: 26, background: "rgba(8,10,24,.78)", border: `4px solid ${col}` }}>
            <div style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: 30, color: "#aab3d6", letterSpacing: 2 }}>{h.label}</div>
            <div style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: 64, color: col, lineHeight: 1.1 }}>{h.pre || ""}{Math.abs(v) >= 100 || h.unit === "%" ? Math.round(v).toLocaleString("en-US") : v.toFixed(1)}{h.unit}</div>
            <div style={{ height: 14, borderRadius: 7, background: "#222842", marginTop: 8 }}><div style={{ height: 14, borderRadius: 7, width: `${Math.min(100, Math.max(3, (v / h.max) * 100))}%`, background: col }} /></div>
          </div>
        );
      })}
    </div>
  );
};

// ---------- пропсы-эмодзи (любая тема без нового кода) ----------
type P = { e?: string; txt?: string; x: number; y: number; s?: number; fx?: string; d?: number; c?: string };
const Props: React.FC<{ l: L; local: number; frame: number }> = ({ l, local, frame }) => (
  <>{(((l as any).props || []) as P[]).map((p, k) => {
    const d = p.d ?? k * 5;
    const sp = spring({ frame: local - d, fps: 30, config: { damping: 11, stiffness: 160 } });
    let tx = 0, ty = 0, rot = 0, sc = sp, op = 1;
    if (p.fx === "fall") { ty = interpolate(sp, [0, 1], [-900, 0]); sc = 1; }
    if (p.fx === "fly") { tx = interpolate(local - d, [0, l.dur], [-700, 900], clamp); sc = 1; rot = 8; }
    if (p.fx === "slide") { tx = interpolate(local - d, [0, l.dur], [0, 1200], { ...clamp, easing: Easing.in(Easing.quad) }); rot = (local - d) * 6; }
    if (p.fx === "float") { ty = Math.sin((frame + k * 20) / 12) * 40; rot = Math.sin(frame / 20 + k) * 15; }
    if (p.fx === "shake") { tx = Math.sin(frame * 2.3 + k) * 14; ty = Math.cos(frame * 1.9) * 10; }
    if (p.fx === "spin") rot = (local - d) * 12;
    if (p.fx === "grow") sc = interpolate(local - d, [0, l.dur], [0.3, 2.2], clamp);
    if (p.fx === "vanish") { op = interpolate(local, [d + 10, d + 18], [1, 0], clamp); sc = interpolate(local, [d + 10, d + 18], [1, 1.8], clamp); }
    return <div key={k} style={{ position: "absolute", left: p.x - 200, top: p.y - 200, width: 400, height: 400, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 220 * (p.s ?? 1), opacity: op, transform: `translate(${tx}px,${ty}px) scale(${sc}) rotate(${rot}deg)`, filter: "drop-shadow(0 18px 0 rgba(0,0,0,.35))" }}>{p.txt ? <span style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: 110 * (p.s ?? 1), color: p.c || "#fff", WebkitTextStroke: "14px #10121f", paintOrder: "stroke fill", whiteSpace: "nowrap", transform: "rotate(-8deg)", display: "inline-block" }}>{p.txt}</span> : p.e}</div>;
  })}</>
);

// ---------- универсальный фон-градиент ----------
const PAL: Record<string, [string, string]> = { day: ["#5ec8ff", "#c9f0ff"], street: ["#7fd3ff", "#ffe9b0"], lab: ["#0e1630", "#1f2b55"], fire: ["#2a0505", "#ff6a1f"], ice: ["#0b2a4a", "#bfeaff"], body: ["#120818", "#4a1230"], desert: ["#ffb347", "#ffe08a"], toxic: ["#06140a", "#2f8f3a"], dark: ["#02030a", "#141a33"] };
const Grad: React.FC<{ name: string; frame: number }> = ({ name, frame }) => {
  const [a, b] = PAL[name] || PAL.dark;
  return (
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <defs><linearGradient id={`g${name}`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={a} /><stop offset="1" stopColor={b} /></linearGradient></defs>
      <rect width={W} height={H} fill={`url(#g${name})`} />
      {Array.from({ length: 13 }).map((_, k) => <line key={k} x1={0} y1={k * 160 + (frame * 2) % 160} x2={W} y2={k * 160 + (frame * 2) % 160} stroke="#fff" opacity={0.06} strokeWidth={3} />)}
      {Array.from({ length: 8 }).map((_, k) => <line key={"v" + k} x1={k * 154} y1={0} x2={k * 154} y2={H} stroke="#fff" opacity={0.05} strokeWidth={3} />)}
      {name === "day" || name === "street" ? [0, 1, 2].map((k) => <ellipse key={k} cx={((k * 420 + frame * 1.5) % 1500) - 200} cy={300 + k * 180} rx={170} ry={60} fill="#fff" opacity={0.85} />) : null}
      <rect x={0} y={1500} width={W} height={420} fill="#000" opacity={0.28} />
    </svg>
  );
};

export const Badge: React.FC<{ frame: number }> = ({ frame }) => {
  const l = lineAt(frame);
  const { t, k } = lastT(l.i);
  if (!t) return null;
  const since = frame - lines[k].start;
  const s = spring({ frame: since, fps: 30, config: { damping: 10, stiffness: 220 } });
  return (
    <div style={{ position: "absolute", top: 400, width: "100%", textAlign: "center", transform: `scale(${interpolate(s, [0, 1], [2.2, 1])})`, opacity: s }}>
      <span style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: 58, color: "#fff", background: "#e0313b", padding: "10px 34px", borderRadius: 18, boxShadow: "0 10px 0 rgba(0,0,0,.4)" }}>⏱ {t}</span>
    </div>
  );
};

export const Big: React.FC<{ text: string; local: number }> = ({ text, local }) => {
  const s = spring({ frame: local - 6, fps: 30, config: { damping: 9, stiffness: 170 } });
  return (
    <div style={{ position: "absolute", top: 560, width: "100%", textAlign: "center", transform: `scale(${s}) rotate(${(1 - s) * -10}deg)` }}>
      <span style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: Math.min(124, Math.floor(1600 / Math.max(8, text.length))), color: "#ffd84d", WebkitTextStroke: "16px #10121f", paintOrder: "stroke fill", whiteSpace: "nowrap", textShadow: "0 14px 0 rgba(0,0,0,.45)" }}>{text}</span>
    </div>
  );
};

export const Captions: React.FC<{ l: L; local: number }> = ({ l, local }) => {
  const tw = (l as any).words as [string, number, number][] | null;
  let words: string[]; let idx: number; let chunkStartFrame: number;
  if (tw && tw.length) {
    // точная синхронизация по Whisper
    const t = local / 30;
    words = tw.map((w) => w[0].replace(/[",]/g, "").toUpperCase());
    idx = 0;
    for (let k = 0; k < tw.length; k++) if (t >= tw[k][1] - 0.05) idx = k;
    const c0 = Math.floor(idx / 3) * 3;
    chunkStartFrame = Math.round(tw[c0][1] * 30);
  } else {
    words = l.caption.toUpperCase().split(/\s+/).filter(Boolean);
    if (!words.length) return null;
    const p = Math.min(0.999, local / Math.max(1, l.dur - 8));
    idx = Math.floor(p * words.length);
    chunkStartFrame = Math.floor((Math.floor(idx / 3) * 3 / words.length) * (l.dur - 8));
  }
  const c0 = Math.floor(idx / 3) * 3;
  const pop = spring({ frame: local - chunkStartFrame, fps: 30, config: { damping: 12, stiffness: 260 } });
  return (
    <div style={{ position: "absolute", top: 880, width: "100%", textAlign: "center", padding: "0 40px", transform: `scale(${0.85 + 0.15 * pop})` }}>
      {words.slice(c0, c0 + 3).map((w, k) => {
        const a = c0 + k === idx;
        const num = /[0-9$%°]/.test(w);
        return <span key={k} style={{ display: "inline-block", margin: "0 12px", fontFamily: "Poppins", fontWeight: 700, fontSize: a ? 112 : 98, color: num ? "#ff4d4d" : a ? "#ffd84d" : "#fff", WebkitTextStroke: "16px #10121f", paintOrder: "stroke fill", textShadow: "0 10px 0 rgba(0,0,0,.45)", transform: `rotate(${a ? -3 : 0}deg)` }}>{w}</span>;
      })}
    </div>
  );
};

// ---------- камера и сцена ----------
const cam = (l: L, local: number) => {
  const p = Math.min(1, local / l.dur);
  const pop = spring({ frame: local, fps: 30, config: { damping: 13, stiffness: 190 } });
  let scale = 1, tx = 0, ty = 0, sh = 0;
  if (l.shot === "push") scale = interpolate(p, [0, 1], [1.0, 1.14], { easing: Easing.inOut(Easing.quad) });
  if (l.shot === "punch_m") { scale = interpolate(pop, [0, 1], [1.08, 1.5]); tx = 45; ty = -330; }
  if (l.shot === "shake") { scale = 1.12; sh = Math.sin(local * 2.4) * 20 * Math.max(0.25, 1 - local / 30); }
  if (l.shot === "two") scale = 1.02 + p * 0.03;
  return { scale, tx: tx * (scale - 1) / 0.55 + sh, ty: ty * (scale - 1) / 0.55 + sh * 0.5 };
};

export const WhatIf: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const l = lineAt(frame);
  const local = frame - l.start;
  const prev = lines[l.i - 1];
  const c = cam(l, local);
  const cut = prev && prev.bg !== l.bg;
  const flash = cut ? interpolate(local, [0, 8], [0.85, 0], clamp) : 0;
  const zb = cut ? interpolate(local, [0, 8], [1.25, 1], clamp) : 1;
  const ground = (l as any).hero ?? (l.bg === "night" || l.bg === "beach" || l.who === "mustafa");
  const talking = l.who === "mustafa" && local < l.dur - 8;
  const talk = talking ? Math.abs(Math.sin(frame * 0.85)) * (0.5 + 0.5 * Math.abs(Math.sin(frame * 0.31))) : 0;
  const mMood: Mood = l.mood || (l.moon === "on" || l.moon === "return" ? "happy" : "confused");
  const showOmar = l.i >= lines.length - 2;
  const omarIn = showOmar ? spring({ frame: frame - lines[lines.length - 2].start, fps: 30, config: { damping: 14 } }) : 0;
  const omarTalk = showOmar && l.who === "narrator" && local < l.dur - 8 ? Math.abs(Math.sin(frame * 0.8)) * 0.8 : 0;
  const bgEl = l.bg === "night" ? <Night l={l} local={local} frame={frame} /> : l.bg === "beach" ? <Beach l={l} local={local} frame={frame} />
    : l.bg === "reef" ? <Reef frame={frame} /> : l.bg === "space" ? <Space l={l} local={local} frame={frame} /> : l.bg === "split" ? <Split local={local} frame={frame} />
    : l.bg === "forest" ? <Forest frame={frame} fire={(l as any).fire} /> : l.bg === "house" ? <House frame={frame} local={local} />
    : l.bg === "elevator" ? <Elevator frame={frame} /> : l.bg === "mall" ? <Mall frame={frame} /> : l.bg === "desert" ? <Desert frame={frame} />
    : l.bg === "money" ? <Money frame={frame} /> : <Grad name={l.bg} frame={frame} />;

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <style>{FONT}</style>
      <AbsoluteFill style={{ transform: `translate(${c.tx}px, ${c.ty}px) scale(${c.scale * zb})`, transformOrigin: "50% 55%" }}>
        {bgEl}
        <Props l={l} local={local} frame={frame} />
        {ground && (
          <div style={{ position: "absolute", left: showOmar ? 40 : 230, top: 1150 + Math.sin(frame / 9) * 6, width: 560, height: 940, transition: "none" }}>
            <Mustafa mood={mMood} talk={talk} blink={(frame + 13) % 97 < 4} frame={frame} />
          </div>
        )}
        {ground && showOmar && (
          <div style={{ position: "absolute", left: interpolate(omarIn, [0, 1], [1200, 520]), top: 1140 + Math.sin((frame + 20) / 9) * 6, width: 560, height: 940 }}>
            <Omar mood="smirk" talk={omarTalk} blink={(frame + 47) % 113 < 4} frame={frame} />
          </div>
        )}
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%)" }} />
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      <Hud l={l} local={local} frame={frame} />
      <Badge frame={frame} />
      {l.big && <Big text={l.big} local={local} />}
      <Captions l={l} local={local} />
      {(l as any).choice && (() => {
        const ch = (l as any).choice as { a: string; b: string };
        const sa = spring({ frame: local - 4, fps: 30, config: { damping: 12 } });
        const sb = spring({ frame: local - 12, fps: 30, config: { damping: 12 } });
        const card = (k: string, t: string, col: string, sp: number) => (
          <div style={{ transform: `scale(${sp})`, background: col, borderRadius: 34, padding: "26px 34px", border: "6px solid #fff", boxShadow: "0 14px 0 rgba(0,0,0,.4)", width: 440 }}>
            <div style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: 84, color: "#fff", lineHeight: 1 }}>{k}</div>
            <div style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: 40, color: "#fff", lineHeight: 1.15, marginTop: 8 }}>{t}</div>
          </div>
        );
        return (
          <div style={{ position: "absolute", top: 1040, left: 0, right: 0, display: "flex", justifyContent: "center", gap: 36 }}>
            {card("A", ch.a, "#2f7cf6", sa)}{card("B", ch.b, "#e0313b", sb)}
          </div>
        );
      })()}
      {(l as any).cta && (
        <div style={{ position: "absolute", top: 1060, width: "100%", textAlign: "center", transform: `scale(${1 + 0.06 * Math.sin(frame / 4)})` }}>
          <span style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: 62, color: "#fff", background: "#e0313b", padding: "18px 40px", borderRadius: 60, border: "6px solid #fff" }}>{(l as any).cta}</span>
        </div>
      )}
      <div style={{ position: "absolute", top: 70, width: "100%", textAlign: "center", fontFamily: "Poppins", fontWeight: 700, fontSize: 34, color: "#fff", opacity: 0.85, letterSpacing: 3 }}>OMAR WHY?</div>
      {/* прогресс-бар: удерживает до конца */}
      <div style={{ position: "absolute", bottom: 0, left: 0, height: 12, width: `${(frame / durationInFrames) * 100}%`, background: "#ffd84d" }} />
      {/* звук: подложка тише под голосом */}
      <Audio src={staticFile(MUSIC)} volume={(f) => {
        const ln = lineAt(f); const lo = f - ln.start;
        return ln.audio && lo < ln.dur - 7 ? 0.09 : 0.2;
      }} />
      {lines.map((ln) => (
        <Sequence key={ln.i} from={ln.start} durationInFrames={ln.dur + 30}>
          {ln.audio && <Audio src={staticFile(ln.audio)} />}
          {ln.sfx && <Audio src={staticFile(`sfx/${ln.sfx}.wav`)} volume={ln.sfx === "riser" ? 0.35 : 0.5} />}
          {ln.t && <Audio src={staticFile("sfx/whoosh.wav")} volume={0.35} />}
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
