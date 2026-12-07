import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import data from "./data.json";
import { Mustafa, Omar, Mood } from "./characters";
import { Background, Bg } from "./backgrounds";

const FONT = `@font-face{font-family:'Poppins';src:url('${staticFile("fonts/Poppins-Bold.ttf")}') format('truetype');font-weight:700;}`;

type Line = { who: "mustafa" | "omar"; text: string; mood: Mood; shot: string; bg: Bg; big?: string; sfx?: string; i: number; start: number; dur: number; audio: string | null };
const lines = data.lines as Line[];

const lineAt = (f: number) => {
  let cur = lines[0];
  for (const l of lines) if (f >= l.start) cur = l;
  return cur;
};

// Виртуальная камера: зум/сдвиг/тряска по типу плана
const camera = (l: Line, local: number, fps: number) => {
  const p = Math.min(1, local / l.dur);
  const pop = spring({ frame: local, fps, config: { damping: 12, stiffness: 180 } });
  const onM = l.shot.endsWith("_m");
  const focusX = onM ? 0.3 : 0.7; // где находится герой
  let scale = 1, shake = 0;
  switch (l.shot.split("_")[0]) {
    case "punch": scale = interpolate(pop, [0, 1], [1.15, 1.75]); break;
    case "close": scale = 1.55 + p * 0.05; break;
    case "push": scale = interpolate(p, [0, 1], [1.25, 1.6], { easing: Easing.inOut(Easing.quad) }); break;
    case "final": scale = interpolate(pop, [0, 1], [1.3, 2.4]); shake = Math.sin(local * 2.6) * 26 * Math.max(0, 1 - local / 18); break;
    case "shake": scale = 1.6; shake = Math.sin(local * 2.3) * 22 * Math.max(0, 1 - local / 14); break;
    default: scale = 1.02 + p * 0.04; // two-shot с лёгким дыханием
  }
  const isTwo = l.shot === "two";
  const tx = isTwo ? 0 : (0.5 - focusX) * 1080 * scale;
  const ty = isTwo ? 0 : 260 * (scale - 1);
  return { scale, tx: tx + shake, ty: ty + shake * 0.6 };
};

const Captions: React.FC<{ l: Line; local: number }> = ({ l, local }) => {
  const words = l.text.toUpperCase().split(/\s+/);
  const p = Math.min(0.999, local / Math.max(1, l.dur - 6));
  const idx = Math.floor(p * words.length);
  const chunkStart = Math.floor(idx / 3) * 3;
  const chunk = words.slice(chunkStart, chunkStart + 3);
  return (
    <div style={{ position: "absolute", top: 560, width: "100%", textAlign: "center", padding: "0 50px" }}>
      {chunk.map((w, k) => {
        const active = chunkStart + k === idx;
        return (
          <span key={k} style={{
            display: "inline-block", margin: "0 12px", fontFamily: "Poppins", fontWeight: 700, fontSize: active ? 104 : 92,
            color: active ? "#ffd84d" : "#ffffff", WebkitTextStroke: "14px #1d1a2e", paintOrder: "stroke fill",
            transform: `translateY(${active ? -8 : 0}px) rotate(${active ? -3 : 0}deg)`,
            textShadow: "0 10px 0 rgba(0,0,0,.35)",
          }}>{w}</span>
        );
      })}
    </div>
  );
};

const BigText: React.FC<{ text: string; local: number; fps: number }> = ({ text, local, fps }) => {
  const s = spring({ frame: local - 4, fps, config: { damping: 9, stiffness: 160 } });
  return (
    <div style={{ position: "absolute", top: 260, width: "100%", textAlign: "center", transform: `scale(${s}) rotate(${(1 - s) * -12}deg)` }}>
      <span style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: Math.min(118, Math.floor(1500 / Math.max(8, text.length))), color: "#ffd84d", WebkitTextStroke: "16px #1d1a2e", whiteSpace: "nowrap", paintOrder: "stroke fill", textShadow: "0 14px 0 rgba(0,0,0,.4)" }}>{text}</span>
    </div>
  );
};

export const Episode: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const l = lineAt(frame);
  const local = frame - l.start;
  const prev = lines[l.i - 1];
  const cam = camera(l, local, fps);
  // whip-pan при смене фона
  const whip = prev && prev.bg !== l.bg ? interpolate(local, [0, 7], [1, 0], { extrapolateRight: "clamp" }) : 0;
  const blink = (frame + 13) % 97 < 4;
  const talk = (who: string) => (l.who === who && local < l.dur - 6 ? Math.abs(Math.sin(frame * 0.85)) * (0.5 + 0.5 * Math.abs(Math.sin(frame * 0.31))) : 0);
  const bob = (o: number) => Math.sin((frame + o) / 9) * 6;
  const moodOf = (who: string): Mood => (l.who === who ? l.mood : who === "omar" ? (l.mood === "shock" ? "smirk" : "smirk") : l.mood === "smirk" || l.mood === "explain" ? "confused" : "happy");

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <style>{FONT}</style>
      <AbsoluteFill style={{ transform: `translateX(${whip * -900}px)`, filter: `blur(${whip * 28}px)` }}>
        <AbsoluteFill style={{ transform: `scale(${1 + (cam.scale - 1) * 0.35}) translate(${cam.tx * 0.2}px, 0)` }}>
          <Background bg={l.bg} frame={frame} />
        </AbsoluteFill>
        <AbsoluteFill style={{ transform: `translate(${cam.tx}px, ${cam.ty}px) scale(${cam.scale})`, transformOrigin: "50% 62%" }}>
          <div style={{ position: "absolute", left: 30, top: 760 + bob(0), width: 520, height: 870 }}>
            <Mustafa mood={moodOf("mustafa")} talk={talk("mustafa")} blink={blink} frame={frame} />
          </div>
          <div style={{ position: "absolute", left: 530, top: 750 + bob(20), width: 520, height: 870 }}>
            <Omar mood={moodOf("omar")} talk={talk("omar")} blink={(frame + 47) % 113 < 4} frame={frame} />
          </div>
        </AbsoluteFill>
      </AbsoluteFill>
      {l.big && <BigText text={l.big} local={local} fps={fps} />}
      <Captions l={l} local={local} />
      {/* лого */}
      <div style={{ position: "absolute", top: 90, left: 60, fontFamily: "Poppins", fontWeight: 700, fontSize: 40, color: "#fff", WebkitTextStroke: "8px #1d1a2e", paintOrder: "stroke fill" }}>Omar Why?</div>
      {/* звук */}
      {lines.map((ln) => (
        <Sequence key={ln.i} from={ln.start} durationInFrames={ln.dur}>
          {ln.audio && <Audio src={staticFile(ln.audio)} />}
          {ln.sfx && <Audio src={staticFile(`sfx/${ln.sfx}.wav`)} volume={0.55} />}
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
