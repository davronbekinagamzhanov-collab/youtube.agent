// Готовит src/data.json: сценарий + тайминги строк (из озвучки или по оценке)
import fs from "fs";
const ep = process.argv[2] || "ep001";
const FPS = 30;
const episode = JSON.parse(fs.readFileSync(`../episodes/${ep}.json`, "utf8"));
let timings = null;
const tPath = `public/audio/${ep}/timings.json`;
if (fs.existsSync(tPath)) timings = JSON.parse(fs.readFileSync(tPath, "utf8"));
let wordsAll = null;
const wPath = `public/audio/${ep}/words.json`;
if (fs.existsSync(wPath)) wordsAll = JSON.parse(fs.readFileSync(wPath, "utf8"));
let cursor = 6;
const GAP = episode.gap ?? 3;
const lines = episode.lines.map((l, i) => {
  const words = l.text.split(/\s+/).length;
  const sec = l.text === "..." ? 0 : timings ? timings[i] : Math.max(1.0, words / 2.9);
  const dur = Math.round(sec * FPS) + (l.text === "..." ? 40 : GAP); // небольшая пауза между репликами
  const out = { ...l, words: wordsAll ? wordsAll[i] || [] : null, caption: l.text.replace(/\[[a-z ]+\]\s*/gi, ""), i, start: cursor, dur, audio: timings && l.text !== "..." ? `audio/${ep}/${i}.wav` : null };
  cursor += dur;
  return out;
});
const total = cursor + 24;
fs.writeFileSync("src/data.json", JSON.stringify({ id: ep, title: episode.title, format: episode.format || "skit", hud: episode.hud || [], music: episode.music || null, total, lines }, null, 1));
console.log(`${ep}: ${lines.length} строк, ${(total / FPS).toFixed(1)} сек, голос: ${timings ? "да" : "нет (оценка)"}`);
