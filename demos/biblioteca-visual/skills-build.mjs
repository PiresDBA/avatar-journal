/* Gera as amostras da aba Skills a partir das fontes que existem no disco. */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const HERE = path.dirname(new URL(import.meta.url).pathname.replace(/^\//, ""));
const FF = "D:/Utilitarios/ffmpeg7/bin/ffmpeg.exe";
const PROBE = "D:/Utilitarios/ffmpeg7/bin/ffprobe.exe";
const MED = path.join(HERE, "media", "skills");
fs.mkdirSync(MED, { recursive: true });

const file = path.join(HERE, "skills.json");
const skills = JSON.parse(fs.readFileSync(file, "utf8"));

function run(args) {
  execFileSync(FF, ["-y", "-loglevel", "error", ...args], { stdio: ["ignore", "pipe", "pipe"] });
}
function dims(p) {
  const out = execFileSync(PROBE, ["-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", p], { encoding: "utf8" });
  const [w, h] = out.trim().split(",").map(Number);
  return { w, h };
}

let made = 0;
for (const s of skills) {
  const src = s.sampleSrc;
  if (!src || !src.length) { s.sample = null; continue; }
  for (const p of src) if (!fs.existsSync(p)) throw new Error("fonte ausente: " + p);
  const out = path.join(MED, s.slug + ".jpg");
  if (src.length === 4) {
    run(["-i", src[0], "-i", src[1], "-i", src[2], "-i", src[3],
      "-filter_complex", "[0:v]scale=540:960[a];[1:v]scale=540:960[b];[2:v]scale=540:960[c];[3:v]scale=540:960[d];[a][b]hstack[t];[c][d]hstack[u];[t][u]vstack",
      "-frames:v", "1", "-q:v", "4", out]);
  } else {
    const w = s.slug === "animation-styles" ? 540 : 1080;
    const pre = src[0].toLowerCase().endsWith(".mp4") ? ["-ss", "1"] : [];
    run([...pre, "-i", src[0], "-vf", "scale=" + w + ":-2", "-frames:v", "1", "-q:v", "4", out]);
  }
  s.sample = "media/skills/" + s.slug + ".jpg";
  const d = dims(out);
  s.w = d.w; s.h = d.h;
  made++;
  console.log("  " + s.slug + ".jpg  " + d.w + "x" + d.h + "  " + Math.round(fs.statSync(out).size / 1024) + " KB");
}
for (const s of skills) if (!s.sample) delete s.w, s.h;
fs.writeFileSync(file, JSON.stringify(skills, null, 2) + "\n");
console.log("amostras: " + made + " de " + skills.length + " skills");
