// Baixa os posters das referencias sem video hospedado (285 do total).
import fs from "node:fs";
import path from "node:path";
const HERE = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1"));
const POS = path.join(HERE, "media", "opus", "posters");
const videos = JSON.parse(fs.readFileSync("D:/Utilitarios/opus5-reference/videos.json", "utf8"));
fs.mkdirSync(POS, { recursive: true });
const need = videos.filter((v) => !fs.existsSync(path.join(POS, v.slug + ".jpg")) && v.poster_url);
console.log("posters a baixar: " + need.length);
let ok = 0, fail = 0;
const queue = [...need];
async function worker() {
  while (queue.length) {
    const v = queue.shift();
    if (!v) break;
    try {
      const r = await fetch(v.poster_url, { redirect: "follow" });
      if (!r.ok) throw new Error("http " + r.status);
      const buf = Buffer.from(await r.arrayBuffer());
      if (buf.length < 2000) throw new Error("tiny");
      fs.writeFileSync(path.join(POS, v.slug + ".webp"), buf);
      ok++;
    } catch (e) { fail++; console.log("FAIL " + v.slug + " " + e.message); }
    if ((ok + fail) % 40 === 0) console.log("progress " + (ok + fail) + "/" + need.length + " ok=" + ok + " fail=" + fail);
  }
}
await Promise.all(Array.from({ length: 6 }, worker));
console.log("DONE ok=" + ok + " fail=" + fail);