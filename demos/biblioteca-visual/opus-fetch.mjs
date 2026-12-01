// Baixa e transcodifica os 703 previews do Opus 5.5 (progressivo e retomavel).
import fs from "node:fs";
import path from "node:path";
import { spawn } from "node:child_process";

const HERE = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1"));
const SRC = path.join(HERE, ".src");
const MED = path.join(HERE, "media", "opus");
const POS = path.join(MED, "posters");
const FF = "D:/Utilitarios/ffmpeg7/bin/ffmpeg.exe";
const DATA = "D:/Utilitarios/opus5-reference/videos.json";
const CONC = 5;
const MAX = Number(process.env.OPUS_MAX || 0);

const videos = JSON.parse(fs.readFileSync(DATA, "utf8"));
const list = MAX ? videos.slice(0, MAX) : videos;
fs.mkdirSync(SRC, { recursive: true }); fs.mkdirSync(POS, { recursive: true });

const run = (args) => new Promise((res, rej) => {
  const p = spawn(FF, args, { stdio: "ignore" });
  p.on("exit", (c) => (c === 0 ? res() : rej(new Error("ffmpeg " + c))));
});

async function fetchTo(url, dest) {
  const r = await fetch(url, { redirect: "follow" });
  if (!r.ok) throw new Error("http " + r.status);
  const buf = Buffer.from(await r.arrayBuffer());
  if (buf.length < 40000) throw new Error("tiny " + buf.length);
  fs.writeFileSync(dest, buf);
  return buf.length;
}

let done = 0, fail = 0, bytes = 0;
async function one(v) {
  const out = path.join(MED, v.slug + ".mp4");
  const pos = path.join(POS, v.slug + ".jpg");
  if (fs.existsSync(out) && fs.existsSync(pos) && fs.statSync(out).size > 20000) { done++; return; }
  const src = path.join(SRC, v.slug + ".mp4");
  try {
    if (!fs.existsSync(src) || fs.statSync(src).size < 40000) {
      bytes += await fetchTo("https://media.skillry.dev/opus-5-5/" + v.slug + "/original.mp4", src);
    }
    await run(["-y", "-i", src, "-t", "6", "-vf", "scale=404:-2", "-r", "24", "-an",
      "-c:v", "libx264", "-preset", "veryfast", "-crf", "31", "-movflags", "+faststart", out]);
    await run(["-y", "-ss", "1", "-i", out, "-frames:v", "1", "-q:v", "5", pos]);
    fs.unlinkSync(src);
    done++;
  } catch (e) {
    fail++;
    if (fs.existsSync(src)) fs.unlinkSync(src);
    console.log("FAIL " + v.slug + " " + e.message);
  }
  const n = done + fail;
  if (n % 20 === 0) console.log("progress " + n + "/" + list.length + " ok=" + done + " fail=" + fail + " mb=" + Math.round(bytes / 1e6));
}

const queue = [...list];
async function worker() {
  while (queue.length) { const v = queue.shift(); if (v) await one(v); }
}
console.log("start " + list.length + " videos, conc=" + CONC);
await Promise.all(Array.from({ length: CONC }, worker));
console.log("DONE ok=" + done + " fail=" + fail + " downloadedMB=" + Math.round(bytes / 1e6));