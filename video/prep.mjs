// Готовит src/data.json: сценарий + тайминги строк (из озвучки или по оценке)
import fs from "fs";
const ep = process.argv[2] || "ep001";
const FPS = 30;
const episode = JSON.parse(fs.readFileSync(`../episodes/${ep}.json`, "utf8"));
let timings = null;
const tPath = `public/audio/${ep}/timings.json`;
if (fs.existsSync(tPath)) timings = JSON.parse(fs.readFileSync(tPath, "utf8"));
let cursor = 6;
const lines = episode.lines.map((l, i) => {
  const words = l.text.split(/\s+/).length;
  const sec = timings ? timings[i] : Math.max(1.2, words / 2.7);
  const dur = Math.round(sec * FPS) + 6; // небольшая пауза между репликами
  const out = { ...l, i, start: cursor, dur, audio: timings ? `audio/${ep}/${i}.wav` : null };
  cursor += dur;
  return out;
});
const total = cursor + 24;
fs.writeFileSync("src/data.json", JSON.stringify({ id: ep, title: episode.title, total, lines }, null, 1));
console.log(`${ep}: ${lines.length} строк, ${(total / FPS).toFixed(1)} сек, голос: ${timings ? "да" : "нет (оценка)"}`);
