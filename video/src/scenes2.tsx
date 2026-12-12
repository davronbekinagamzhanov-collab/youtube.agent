// Библиотека сцен для формата «Imagine YOU…»: рисуются кодом один раз, используются каждую неделю
import React from "react";
const W = 1080, H = 1920;
const r = (s: number) => { const x = Math.sin(s * 127.1) * 43758.5453; return x - Math.floor(x); };

// Лес зимой ночью: снег, ели, костёр по желанию (l.fire)
export const Forest: React.FC<{ frame: number; fire?: boolean }> = ({ frame, fire }) => (
  <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
    <defs><linearGradient id="fsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#050a1c" /><stop offset="1" stopColor="#23345e" /></linearGradient></defs>
    <rect width={W} height={H} fill="url(#fsky)" />
    {[0, 1, 2].map((row) => Array.from({ length: 7 }).map((_, k) => {
      const x = k * 170 - 60 + row * 60 + r(k + row * 9) * 40, base = 1150 + row * 160, h = 380 + r(k * 3 + row) * 220, c = ["#0d1f2a", "#122a38", "#183646"][row];
      return <g key={`${row}-${k}`}><polygon points={`${x},${base - h} ${x - 110},${base} ${x + 110},${base}`} fill={c} /><polygon points={`${x},${base - h} ${x - 60},${base - h * 0.55} ${x + 60},${base - h * 0.55}`} fill="#e8f2ff" opacity={0.55} /></g>;
    }))}
    <rect y={1480} width={W} height={440} fill="#dfe9f5" />
    {fire && <g transform="translate(860 1560)"><circle r={260} fill="#ff8a1f" opacity={0.12 + 0.04 * Math.sin(frame / 3)} /><polygon points={`-60,0 0,${-150 - 20 * Math.sin(frame / 2)} 60,0`} fill="#ff6a1f" /><polygon points={`-30,0 0,${-90 - 15 * Math.cos(frame / 2)} 30,0`} fill="#ffd84d" /></g>}
    {Array.from({ length: 90 }).map((_, k) => <circle key={k} cx={(r(k) * W + Math.sin(frame / 20 + k) * 30) % W} cy={(r(k + 40) * H + frame * (3 + r(k) * 4)) % H} r={3 + r(k + 7) * 5} fill="#fff" opacity={0.85} />)}
  </svg>
);

// Дом в разрезе ночью: окна загораются по очереди (стиль glipz)
export const House: React.FC<{ frame: number; local: number; lit?: number }> = ({ frame, local, lit }) => {
  const on = Math.min(6, Math.floor(local / 12) + (lit ?? 0));
  return (
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <rect width={W} height={H} fill="#0a0f24" />
      {Array.from({ length: 60 }).map((_, k) => <circle key={k} cx={r(k) * W} cy={r(k + 9) * 500} r={2 + r(k) * 2} fill="#fff" opacity={0.4 + 0.4 * Math.sin(frame / 15 + k)} />)}
      <polygon points="140,620 540,330 940,620" fill="#3a2c4a" />
      <rect x={160} y={620} width={760} height={980} fill="#2a2140" />
      {[0, 1, 2].map((fl) => [0, 1].map((rm) => {
        const n = fl * 2 + rm, x = 190 + rm * 360, y = 650 + fl * 320, lt = n < on;
        return <g key={n}><rect x={x} y={y} width={340} height={290} fill={lt ? "#ffcf6a" : "#151a33"} opacity={lt ? 0.9 : 1} />{lt && <rect x={x} y={y + 230} width={340} height={60} fill="#e2a94a" />}</g>;
      }))}
      <rect y={1600} width={W} height={320} fill="#11162a" />
    </svg>
  );
};

// Лифт изнутри: стальные стены, табло этажей
export const Elevator: React.FC<{ frame: number }> = ({ frame }) => (
  <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
    <rect width={W} height={H} fill="#5d6675" />
    {Array.from({ length: 6 }).map((_, k) => <rect key={k} x={k * 180} width={170} height={H} fill={k % 2 ? "#6b7585" : "#566070"} />)}
    <rect x={340} y={420} width={400} height={150} rx={18} fill="#111" />
    <text x={540} y={530} textAnchor="middle" fontFamily="Poppins" fontSize={100} fill={frame % 30 < 15 ? "#ff3b3b" : "#7a1010"}>!! 13</text>
    <rect x={0} y={1600} width={W} height={320} fill="#3d434d" />
    <rect x={0} y={0} width={W} height={H} fill="#000" opacity={0.15 + 0.1 * (Math.sin(frame / 4) > 0.8 ? 1 : 0)} />
  </svg>
);

// Торговый центр ночью: витрины, пустой коридор
export const Mall: React.FC<{ frame: number }> = ({ frame }) => (
  <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
    <rect width={W} height={H} fill="#0c1020" />
    <polygon points="0,1700 1080,1700 700,1000 380,1000" fill="#1b2238" />
    {[0, 1, 2, 3].map((k) => <g key={k}><rect x={20 + k * 40} y={500 + k * 120} width={300 - k * 60} height={700 - k * 160} fill={["#3b2a6b", "#1f4f6b", "#6b2a4a", "#2a6b4f"][k]} opacity={0.8} /><rect x={760 + k * 40 - k * 20} y={500 + k * 120} width={300 - k * 60} height={700 - k * 160} fill={["#6b5a2a", "#2a3f6b", "#4a6b2a", "#6b2a2a"][k]} opacity={0.8} /></g>)}
    <rect x={430} y={430} width={220} height={60} fill="#3cff7a" opacity={0.6 + 0.4 * Math.sin(frame / 10)} />
    <text x={540} y={475} textAnchor="middle" fontFamily="Poppins" fontSize={40} fill="#062">EXIT</text>
  </svg>
);

// Пустыня днём: дюны, жар
export const Desert: React.FC<{ frame: number }> = ({ frame }) => (
  <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
    <defs><linearGradient id="dsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ff9a3c" /><stop offset="1" stopColor="#ffe3a1" /></linearGradient></defs>
    <rect width={W} height={H} fill="url(#dsky)" />
    <circle cx={800} cy={420} r={150 + 6 * Math.sin(frame / 8)} fill="#fff4c2" />
    <path d={`M0 1150 Q 270 ${1060 + 10 * Math.sin(frame / 30)} 540 1150 T 1080 1150 L1080 1920 L0 1920 Z`} fill="#e9b062" />
    <path d="M0 1400 Q 300 1300 600 1400 T 1080 1380 L1080 1920 L0 1920 Z" fill="#d89a4e" />
  </svg>
);

// Деньги: хранилище, падающие купюры
export const Money: React.FC<{ frame: number }> = ({ frame }) => (
  <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
    <rect width={W} height={H} fill="#0e2a1a" />
    <circle cx={540} cy={700} r={420} fill="#1f6b3a" opacity={0.35} />
    {Array.from({ length: 40 }).map((_, k) => {
      const x = r(k) * W, y = (r(k + 20) * H + frame * (5 + r(k) * 6)) % (H + 100) - 100;
      return <g key={k} transform={`translate(${x} ${y}) rotate(${(frame * (2 + r(k) * 3) + k * 40) % 360})`}><rect x={-60} y={-28} width={120} height={56} rx={6} fill="#5fbf6f" /><circle r={16} fill="#2e7d3c" /></g>;
    })}
    <rect y={1550} width={W} height={370} fill="#123d24" />
  </svg>
);
