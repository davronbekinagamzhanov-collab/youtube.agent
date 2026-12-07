import React from "react";
import { AbsoluteFill } from "remotion";

// Фоны рисуются кодом. Три слоя для параллакса: far (небо), mid (здания), near (пол).
export type Bg = "street" | "dream" | "majlis" | "city" | "desert";

const Sky: React.FC<{ top: string; bottom: string }> = ({ top, bottom }) => (
  <AbsoluteFill style={{ background: `linear-gradient(${top}, ${bottom})` }} />
);

const Skyline: React.FC<{ color: string; lights?: boolean }> = ({ color, lights }) => (
  <svg viewBox="0 0 1080 900" width="100%" height="100%" preserveAspectRatio="xMidYMax slice" style={{ position: "absolute", bottom: 0 }}>
    <g fill={color}>
      <rect x="20" y="420" width="120" height="480" />
      <rect x="160" y="340" width="90" height="560" />
      <rect x="270" y="470" width="140" height="430" />
      {/* башня-шпиль в стиле Бурдж */}
      <path d="M520,900 L520,300 L540,160 L548,20 L556,160 L576,300 L576,900 Z" />
      <path d="M490,900 L500,420 L520,420 L520,900 Z" />
      <path d="M576,900 L576,420 L596,420 L606,900 Z" />
      <rect x="650" y="380" width="110" height="520" rx="50" />
      <rect x="780" y="450" width="130" height="450" />
      <rect x="930" y="360" width="100" height="540" />
    </g>
    {lights && (
      <g fill="#ffd27a" opacity={0.8}>
        {Array.from({ length: 70 }).map((_, i) => (
          <rect key={i} x={40 + ((i * 137) % 980)} y={440 + ((i * 89) % 400)} width="10" height="14" rx="2" />
        ))}
      </g>
    )}
  </svg>
);

export const Background: React.FC<{ bg: Bg; frame: number }> = ({ bg, frame }) => {
  const drift = (speed: number) => ({ transform: `translateX(${-(frame * speed) % 200}px)` });
  switch (bg) {
    case "street":
      return (
        <AbsoluteFill>
          <Sky top="#7fd3ff" bottom="#ffe3a8" />
          <AbsoluteFill style={{ ...drift(0.3), width: "120%" }}><Skyline color="#9bb4c9" /></AbsoluteFill>
          <AbsoluteFill style={{ top: "72%", background: "#3a3f4b" }} />
          <AbsoluteFill style={{ top: "79%", height: 14, background: "repeating-linear-gradient(90deg,#ffd84d 0 80px,transparent 80px 160px)", ...drift(2) }} />
        </AbsoluteFill>
      );
    case "dream":
      return (
        <AbsoluteFill>
          <Sky top="#ff7ac8" bottom="#ffd36b" />
          <svg viewBox="0 0 1080 1920" width="100%" height="100%" style={{ position: "absolute" }}>
            {Array.from({ length: 26 }).map((_, i) => {
              const x = (i * 197) % 1080;
              const y = ((i * 311 + frame * (6 + (i % 4) * 2)) % 2100) - 150;
              return (
                <g key={i} transform={`translate(${x} ${y}) rotate(${(frame * 3 + i * 40) % 360})`}>
                  <rect x="-60" y="-28" width="120" height="56" rx="8" fill="#5bd16a" stroke="#1d1a2e" strokeWidth="5" />
                  <circle r="16" fill="#3a9b49" />
                </g>
              );
            })}
          </svg>
        </AbsoluteFill>
      );
    case "majlis":
      return (
        <AbsoluteFill>
          <Sky top="#2b1d3a" bottom="#6b3a4f" />
          <svg viewBox="0 0 1080 1920" width="100%" height="100%" style={{ position: "absolute" }}>
            {/* арочные окна */}
            {[180, 540, 900].map((x) => (
              <g key={x}>
                <path d={`M${x - 120},900 L${x - 120},560 Q${x},380 ${x + 120},560 L${x + 120},900 Z`} fill="#ffb86b" opacity={0.35} />
                <path d={`M${x - 120},900 L${x - 120},560 Q${x},380 ${x + 120},560 L${x + 120},900`} fill="none" stroke="#e6b35a" strokeWidth="10" />
              </g>
            ))}
            {/* фонари */}
            {[300, 780].map((x, i) => (
              <g key={x} transform={`translate(${x} ${300 + Math.sin(frame / 20 + i) * 8})`}>
                <line x1="0" y1="-300" x2="0" y2="0" stroke="#e6b35a" strokeWidth="4" />
                <path d="M-40,0 L40,0 L28,90 L-28,90 Z" fill="#ffcf6b" stroke="#a0722e" strokeWidth="6" />
              </g>
            ))}
            {/* ковёр и подушки */}
            <rect x="0" y="1380" width="1080" height="540" fill="#8b2c3c" />
            <rect x="0" y="1380" width="1080" height="24" fill="#e6b35a" />
            <path d="M0,1440 L1080,1440" stroke="#e6b35a" strokeWidth="6" strokeDasharray="30 20" />
          </svg>
        </AbsoluteFill>
      );
    case "city":
      return (
        <AbsoluteFill>
          <Sky top="#0b1633" bottom="#4b2a6b" />
          <AbsoluteFill style={{ ...drift(0.25), width: "120%" }}><Skyline color="#18234a" lights /></AbsoluteFill>
          <AbsoluteFill style={{ top: "74%", background: "#121a33" }} />
        </AbsoluteFill>
      );
    case "desert":
    default:
      return (
        <AbsoluteFill>
          <Sky top="#ff9a5a" bottom="#ffd99a" />
          <div style={{ position: "absolute", left: "50%", top: "30%", width: 360, height: 360, marginLeft: -180, borderRadius: "50%", background: "#fff3c4", opacity: 0.9 }} />
          <svg viewBox="0 0 1080 1920" width="100%" height="100%" style={{ position: "absolute" }}>
            <path d="M0,1200 Q270,1080 540,1180 T1080,1140 L1080,1920 L0,1920 Z" fill="#e9a35b" />
            <path d="M0,1350 Q300,1250 600,1340 T1080,1300 L1080,1920 L0,1920 Z" fill="#d98b45" />
          </svg>
        </AbsoluteFill>
      );
  }
};
