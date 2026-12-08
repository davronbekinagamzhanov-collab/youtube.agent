import React from "react";
import { AbsoluteFill, staticFile } from "remotion";
import { Mustafa, Omar } from "./characters";
const FONT = `@font-face{font-family:'Poppins';src:url('${staticFile("fonts/Poppins-Bold.ttf")}') format('truetype');}`;
const Stars = () => <>{Array.from({ length: 70 }).map((_, k) => { const r = (s: number) => { const x = Math.sin(s * 127.1) * 43758.5; return x - Math.floor(x); }; return <div key={k} style={{ position: "absolute", left: `${r(k) * 100}%`, top: `${r(k + 50) * 100}%`, width: 6, height: 6, borderRadius: 3, background: "#fff", opacity: 0.3 + r(k + 9) * 0.6 }} />; })}</>;
export const Avatar: React.FC = () => (
  <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, #ffd84d 0%, #ff9f1c 55%, #e0313b 100%)" }}>
    <style>{FONT}</style>
    <div style={{ position: "absolute", left: 150, top: 70, width: 500, height: 833 }}><Omar mood="smirk" talk={0} blink={false} frame={0} /></div>
    <div style={{ position: "absolute", top: 600, width: "100%", textAlign: "center", fontFamily: "Poppins", fontSize: 150, color: "#fff", WebkitTextStroke: "22px #10121f", paintOrder: "stroke fill" }}>WHY?</div>
  </AbsoluteFill>
);
export const Banner: React.FC = () => (
  <AbsoluteFill style={{ background: "linear-gradient(180deg,#0b1030,#2a3470)" }}>
    <style>{FONT}</style>
    <Stars />
    <div style={{ position: "absolute", left: 1700, top: 180, width: 220, height: 220, borderRadius: 110, background: "#f4ecd2", boxShadow: "0 0 120px #fff6d8" }} />
    <div style={{ position: "absolute", left: 430, top: 350, width: 260, height: 433 }}><Mustafa mood="shock" talk={0.6} blink={false} frame={0} /></div>
    <div style={{ position: "absolute", left: 1370, top: 350, width: 260, height: 433 }}><Omar mood="smirk" talk={0} blink={false} frame={0} /></div>
    <div style={{ position: "absolute", top: 470, width: "100%", textAlign: "center", fontFamily: "Poppins", fontSize: 104, color: "#ffd84d", WebkitTextStroke: "16px #10121f", paintOrder: "stroke fill" }}>WHAT IF…?</div>
    <div style={{ position: "absolute", top: 610, width: "100%", textAlign: "center", fontFamily: "Poppins", fontSize: 38, color: "#fff" }}>Real science • New Short every day</div>
  </AbsoluteFill>
);
