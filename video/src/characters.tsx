import React from "react";

// Герои «Omar Why?» — вектор, стикерный стиль, большие головы.
// Каждый герой рисуется в своём viewBox 0 0 600 1000 (голова сверху, тело снизу).
export type Mood = "happy" | "excited" | "shock" | "confused" | "smirk" | "explain" | "blank";

const OUT = "#1d1a2e";
const SKIN_M = "#c98d5f";
const SKIN_O = "#a8714a";

type Props = { mood: Mood; talk: number; blink: boolean; frame: number };

// talk: 0..1 — насколько открыт рот (из анимации речи)
const Eyes: React.FC<{ cx: number; cy: number; mood: Mood; blink: boolean; glasses?: boolean }> = ({ cx, cy, mood, blink, glasses }) => {
  const big = mood === "shock" || mood === "excited";
  const rx = big ? 30 : 24;
  const ry = blink ? 3 : big ? 36 : 28;
  const pupilR = mood === "blank" ? 5 : big ? 11 : 13;
  const look = mood === "smirk" ? 6 : mood === "confused" ? -4 : 3;
  return (
    <g>
      {[-1, 1].map((s) => (
        <g key={s}>
          <ellipse cx={cx + s * 52} cy={cy} rx={rx} ry={ry} fill="#fff" stroke={OUT} strokeWidth={7} />
          {!blink && <circle cx={cx + s * 52 + look} cy={cy + 4} r={pupilR} fill={OUT} />}
          {!blink && <circle cx={cx + s * 52 + look + 5} cy={cy - 3} r={4.5} fill="#fff" />}
        </g>
      ))}
      {glasses && (
        <g fill="#ffffff18" stroke={OUT} strokeWidth={8}>
          <circle cx={cx - 52} cy={cy} r={42} />
          <circle cx={cx + 52} cy={cy} r={42} />
          <line x1={cx - 10} y1={cy} x2={cx + 10} y2={cy} />
        </g>
      )}
    </g>
  );
};

const Brows: React.FC<{ cx: number; cy: number; mood: Mood; color: string }> = ({ cx, cy, mood, color }) => {
  const up = mood === "shock" || mood === "excited" ? 18 : mood === "blank" ? 0 : 8;
  const tiltL = mood === "confused" ? -14 : mood === "smirk" ? 4 : 0;
  const tiltR = mood === "confused" ? 10 : mood === "smirk" ? -16 : 0;
  return (
    <g fill="none" stroke={color} strokeWidth={12} strokeLinecap="round">
      <path d={`M${cx - 86},${cy - up + tiltL} q34,-14 64,${-tiltL}`} />
      <path d={`M${cx + 22},${cy - up} q34,-14 64,${tiltR}`} />
    </g>
  );
};

const Mouth: React.FC<{ cx: number; cy: number; mood: Mood; talk: number; lips?: string }> = ({ cx, cy, mood, talk }) => {
  const open = Math.max(talk, mood === "shock" ? 0.8 : mood === "excited" ? 0.5 : 0);
  if (open > 0.12) {
    const w = mood === "shock" ? 30 : 46;
    const h = 10 + open * 40;
    return (
      <g>
        <ellipse cx={cx} cy={cy + h / 3} rx={w} ry={h} fill="#5a1f2b" stroke={OUT} strokeWidth={7} />
        <ellipse cx={cx} cy={cy + h / 3 + h * 0.5} rx={w * 0.55} ry={h * 0.35} fill="#e8737f" />
      </g>
    );
  }
  if (mood === "smirk") return <path d={`M${cx - 36},${cy + 6} Q${cx + 10},${cy + 26} ${cx + 44},${cy - 8}`} fill="none" stroke={OUT} strokeWidth={9} strokeLinecap="round" />;
  if (mood === "blank") return <line x1={cx - 26} y1={cy + 10} x2={cx + 26} y2={cy + 10} stroke={OUT} strokeWidth={9} strokeLinecap="round" />;
  if (mood === "confused") return <path d={`M${cx - 30},${cy + 14} q15,-14 30,0 q15,14 30,0`} fill="none" stroke={OUT} strokeWidth={9} strokeLinecap="round" />;
  return <path d={`M${cx - 44},${cy} Q${cx},${cy + 44} ${cx + 44},${cy} Z`} fill="#5a1f2b" stroke={OUT} strokeWidth={7} strokeLinejoin="round" />;
};

export const Mustafa: React.FC<Props> = ({ mood, talk, blink, frame }) => {
  const wave = mood === "excited" || mood === "happy" ? Math.sin(frame / 4) * 14 : 0;
  const armUp = mood === "excited" || mood === "shock";
  return (
    <svg viewBox="0 0 600 1000" width="100%" height="100%" style={{ overflow: "visible" }}>
      {/* тело: тоб */}
      <path d="M170,980 Q150,660 220,600 L380,600 Q450,660 430,980 Z" fill="#fbfbf7" stroke={OUT} strokeWidth={10} strokeLinejoin="round" />
      <line x1="300" y1="605" x2="300" y2="720" stroke="#d9d6cc" strokeWidth={7} />
      {/* кроссовки */}
      {[-1, 1].map((s) => (
        <g key={s}>
          <path d={`M${300 + s * 60 - 62},985 q-6,-38 40,-38 l52,0 q22,0 22,28 l0,10 Z`} fill="#ff4f7b" stroke={OUT} strokeWidth={8} strokeLinejoin="round" />
          <rect x={300 + s * 60 - 68} y={978} width={124} height={18} rx={9} fill="#fff" stroke={OUT} strokeWidth={7} />
        </g>
      ))}
      {/* рука с телефоном */}
      <g transform={`rotate(${armUp ? -70 + wave : wave * 0.3} 395 640)`}>
        <path d="M395,640 Q470,700 450,780" fill="none" stroke={OUT} strokeWidth={56} strokeLinecap="round" />
        <path d="M395,640 Q470,700 450,780" fill="none" stroke="#fbfbf7" strokeWidth={40} strokeLinecap="round" />
        <rect x="418" y="730" width="70" height="118" rx="14" fill="#2b2f4a" stroke={OUT} strokeWidth={7} transform="rotate(-12 453 789)" />
        <rect x="428" y="744" width="50" height="84" rx="7" fill="#4fd1c5" transform="rotate(-12 453 789)" />
        <circle cx="448" cy="808" r="24" fill={SKIN_M} stroke={OUT} strokeWidth={7} />
      </g>
      {/* голова */}
      <ellipse cx="300" cy="330" rx="205" ry="215" fill={SKIN_M} stroke={OUT} strokeWidth={10} />
      {[-1, 1].map((s) => <ellipse key={s} cx={300 + s * 205} cy={350} rx={30} ry={42} fill={SKIN_M} stroke={OUT} strokeWidth={9} />)}
      {/* куфия */}
      <path d="M108,250 Q300,30 492,250 Q300,190 108,250 Z" fill="#fff" stroke={OUT} strokeWidth={10} strokeLinejoin="round" />
      <path d="M160,205 Q300,110 440,205" fill="none" stroke="#d9d6cc" strokeWidth={6} strokeDasharray="12 12" />
      <Brows cx={300} cy={290} mood={mood} color={OUT} />
      <Eyes cx={300} cy={350} mood={mood} blink={blink} />
      {[-1, 1].map((s) => <ellipse key={s} cx={300 + s * 125} cy={430} rx={26} ry={14} fill="#e8737f" opacity={0.55} />)}
      <Mouth cx={300} cy={455} mood={mood} talk={talk} />
      {mood === "confused" && <text x="470" y="150" fontSize="120" fontFamily="Poppins" fontWeight="700" fill={OUT}>?</text>}
    </svg>
  );
};

export const Omar: React.FC<Props> = ({ mood, talk, blink, frame }) => {
  const sip = mood === "smirk" ? Math.max(0, Math.sin(frame / 18)) * 30 : 0;
  const point = mood === "explain";
  return (
    <svg viewBox="0 0 600 1000" width="100%" height="100%" style={{ overflow: "visible" }}>
      {/* гутра сзади, падает на плечи */}
      <path d="M90,300 Q60,560 150,640 L450,640 Q540,560 510,300 Z" fill="#ffffff" stroke={OUT} strokeWidth={10} strokeLinejoin="round" />
      {/* тело */}
      <path d="M165,985 Q145,670 215,610 L385,610 Q455,670 435,985 Z" fill="#f2f0e6" stroke={OUT} strokeWidth={10} strokeLinejoin="round" />
      <path d="M270,612 L300,660 L330,612" fill="none" stroke={OUT} strokeWidth={7} />
      {[-1, 1].map((s) => <rect key={s} x={300 + s * 62 - 55} y={968} width={110} height={30} rx={14} fill="#8a5a3b" stroke={OUT} strokeWidth={8} />)}
      {/* рука: чай или указующий палец */}
      {point ? (
        <g transform={`rotate(${-40 + Math.sin(frame / 6) * 6} 205 650)`}>
          <path d="M205,650 Q120,700 120,600" fill="none" stroke={OUT} strokeWidth={56} strokeLinecap="round" />
          <path d="M205,650 Q120,700 120,600" fill="none" stroke="#f2f0e6" strokeWidth={40} strokeLinecap="round" />
          <circle cx="120" cy="585" r="26" fill={SKIN_O} stroke={OUT} strokeWidth={7} />
          <rect x="112" y="520" width="16" height="50" rx="8" fill={SKIN_O} stroke={OUT} strokeWidth={6} />
        </g>
      ) : (
        <g transform={`translate(0 ${-sip})`}>
          <path d="M205,650 Q120,720 160,790" fill="none" stroke={OUT} strokeWidth={56} strokeLinecap="round" />
          <path d="M205,650 Q120,720 160,790" fill="none" stroke="#f2f0e6" strokeWidth={40} strokeLinecap="round" />
          <path d="M118,745 l78,0 l-10,78 q-29,12 -58,0 Z" fill="#fff" stroke={OUT} strokeWidth={7} strokeLinejoin="round" />
          <path d="M124,760 l66,0 l-7,52 q-26,10 -52,0 Z" fill="#c8873f" />
          <circle cx="162" cy="810" r="24" fill={SKIN_O} stroke={OUT} strokeWidth={7} />
        </g>
      )}
      {/* лицо */}
      <ellipse cx="300" cy="350" rx="185" ry="205" fill={SKIN_O} stroke={OUT} strokeWidth={10} />
      {/* борода */}
      <path d="M118,380 Q125,575 300,570 Q475,575 482,380 Q430,480 300,478 Q170,480 118,380 Z" fill="#2a1d17" stroke={OUT} strokeWidth={8} strokeLinejoin="round" />
      {/* гутра сверху + агаль */}
      <path d="M95,290 Q300,20 505,290 Q300,170 95,290 Z" fill="#ffffff" stroke={OUT} strokeWidth={10} strokeLinejoin="round" />
      <path d="M118,215 Q300,95 482,215" fill="none" stroke="#151515" strokeWidth={30} strokeLinecap="round" />
      <path d="M135,232 Q300,125 465,232" fill="none" stroke="#3a3a3a" strokeWidth={6} />
      <Brows cx={300} cy={300} mood={mood} color="#2a1d17" />
      <Eyes cx={300} cy={355} mood={mood} blink={blink} glasses />
      <Mouth cx={300} cy={455} mood={mood} talk={talk} />
    </svg>
  );
};
