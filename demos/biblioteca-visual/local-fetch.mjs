// Previews 6 s dos renders locais: shorts finalizados + cenas Blender (local.json).
import fs from "node:fs";
import path from "node:path";
import { spawn } from "node:child_process";
const HERE = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1"));
const ROOT = "D:/Utilitarios/avatar-journal/output";
const MED = path.join(HERE, "media", "local");
const FF = "D:/Utilitarios/ffmpeg7/bin/ffmpeg.exe";
fs.mkdirSync(path.join(MED, "posters"), { recursive: true });
const run = (a) => new Promise((res, rej) => { const p = spawn(FF, a, { stdio: "ignore" }); p.on("exit", (c) => c === 0 ? res() : rej(new Error("ffmpeg " + c))); });

function walk(dir, acc = []) {
  let entries = [];
  try { entries = fs.readdirSync(dir, { withFileTypes: true }); } catch { return acc; }
  for (const e of entries) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, acc);
    else if (e.name.endsWith(".mp4")) {
      const isFinal = e.name.startsWith("final") && !e.name.includes("ig_reel");
      const isBlender = e.name.startsWith("b3d_");
      if (isFinal || isBlender) acc.push({ file: p, kind: isFinal ? "final" : "blender", name: e.name });
    }
  }
  return acc;
}

function pretty(text) {
  let s = text.replace(/\.mp4$/, "").replace(/^final_short_?/, "").replace(/^b3d_/, "").replace(/[_-]+/g, " ").trim();
  return s.charAt(0).toUpperCase() + s.slice(1);
}

const files = walk(ROOT);
const out = [];
for (const item of files) {
  const parts = item.file.split(path.sep);
  const date = parts[parts.length - 3] || "";
  const folder = parts[parts.length - 2] || "";
  const id = (item.kind + "-" + date + "-" + folder + "-" + item.name).replace(/[^a-z0-9-]/gi, "-").toLowerCase();
  const vid = path.join(MED, id + ".mp4");
  const pos = path.join(MED, "posters", id + ".jpg");
  try {
    if (!fs.existsSync(vid)) {
      await run(["-y", "-i", item.file, "-t", "6", "-vf", "scale=404:-2", "-r", "24", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-movflags", "+faststart", vid]);
      await run(["-y", "-ss", "1", "-i", vid, "-frames:v", "1", "-q:v", "5", pos]);
    }
    out.push({
      id, kind: item.kind,
      title: pretty(item.kind === "final" ? folder : item.name),
      date, folder,
      file: path.relative(ROOT, item.file),
      video: "media/local/" + id + ".mp4",
      poster: fs.existsSync(pos) ? "media/local/posters/" + id + ".jpg" : null,
    });
  } catch (e) { console.log("FAIL " + item.file + " " + e.message); }
}
out.sort((a, b) => (b.date + b.kind + a.title).localeCompare(a.date + a.kind + b.title));
fs.writeFileSync(path.join(HERE, "local.json"), JSON.stringify(out, null, 2));
console.log("local.json: " + out.length + " itens (" + out.filter((o) => o.kind === "final").length + " shorts, " + out.filter((o) => o.kind === "blender").length + " cenas blender)");