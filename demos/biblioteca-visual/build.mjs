// Gera a pagina da biblioteca visual completa (Opus 5.5 + estilos renderizados + shorts locais).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const OPUS_JSON = "D:/Utilitarios/opus5-reference/videos.json";
const CATALOG = "D:/Utilitarios/skills/animation-styles/src/catalog.ts";
const STYLES_MEDIA = "D:/Utilitarios/skills/animation-styles/media/videos";
const SIBLING = path.resolve(HERE, "../shorts-amostras/media");
const MED = path.join(HERE, "media");

// Largura/altura reais a partir do poster, para o mosaico respeitar o enquadramento de cada peca.
function jpegSize(buf) {
  let i = 2;
  while (i < buf.length - 9) {
    if (buf[i] !== 0xff) { i++; continue; }
    const mk = buf[i + 1];
    const len = buf.readUInt16BE(i + 2);
    if (mk >= 0xc0 && mk <= 0xcf && mk !== 0xc4 && mk !== 0xc8 && mk !== 0xcc) {
      return { w: buf.readUInt16BE(i + 7), h: buf.readUInt16BE(i + 5) };
    }
    i += 2 + len;
  }
  return null;
}

function webpSize(buf) {
  const tag = buf.toString("ascii", 12, 16);
  if (tag === "VP8X") return { w: 1 + buf.readUIntLE(24, 3), h: 1 + buf.readUIntLE(27, 3) };
  if (tag === "VP8L") {
    const b = buf.readUInt32LE(21);
    return { w: 1 + (b & 0x3fff), h: 1 + ((b >> 14) & 0x3fff) };
  }
  if (tag === "VP8 ") return { w: buf.readUInt16LE(26) & 0x3fff, h: buf.readUInt16LE(28) & 0x3fff };
  return null;
}

function imgSize(file) {
  try {
    const buf = fs.readFileSync(file);
    const size = buf.toString("ascii", 0, 4) === "RIFF" ? webpSize(buf) : jpegSize(buf);
    if (!size || !size.w || !size.h) return null;
    return size;
  } catch {
    return null;
  }
}

const CAT_PT = { motion: "Movimento", explainer: "Explicativo", "3d": "3D", interactive: "Interativo" };
const TECH_PT = { canvas: "Canvas", svg: "SVG", threejs: "Three.js", gsap: "GSAP", css: "CSS", shader: "Shader", particles: "Partículas", physics: "Física", pixel: "Pixel", playable: "Jogável", audio: "Áudio", "ai-image": "IA imagem", webgl: "WebGL" };

// ---------- Opus 5.5 ----------
const opusRaw = JSON.parse(fs.readFileSync(OPUS_JSON, "utf8"));
const opus = opusRaw.map((v) => {
  const vid = path.join(MED, "opus", v.slug + ".mp4");
  const posJ = path.join(MED, "opus", "posters", v.slug + ".jpg");
  const posW = path.join(MED, "opus", "posters", v.slug + ".webp");
  const pos = fs.existsSync(posJ) ? posJ : (fs.existsSync(posW) ? posW : null);
  const dim = pos ? imgSize(pos) : null;
  return {
    w: dim ? dim.w : 0,
    h: dim ? dim.h : 0,
    slug: v.slug,
    author: v.author,
    cat: v.category,
    techs: v.tech_tags || [],
    prompt: v.prompt || "",
    post: v.post_url || "",
    skillry: v.skillry_url || "",
    video: fs.existsSync(vid) ? "media/opus/" + v.slug + ".mp4" : null,
    poster: pos ? "media/opus/posters/" + v.slug + (pos.endsWith(".webp") ? ".webp" : ".jpg") : null,
  };
});

// ---------- Estilos renderizados (skill animation-styles) ----------
const catTxt = fs.readFileSync(CATALOG, "utf8");
const RE = /s\("(\d{2})",\s*"([^"]+)",\s*"([^"]+)",\s*"([^"]+)",\s*"((?:[^"\\]|\\.)*)"/g;
const styles = [];
let m;
while ((m = RE.exec(catTxt))) {
  const nn = m[1], slug = m[2], name = m[3], family = m[4], look = m[5].replace(/\\"/g, String.fromCharCode(34));
  const base = nn + "_" + slug.replace(/-/g, "_");
  const vid = path.join(STYLES_MEDIA, base + ".mp4");
  const pos = path.join(SIBLING, "posters", base + ".jpg");
  const dirS = path.join(MED, "styles");
  const dirSP = path.join(dirS, "posters");
  fs.mkdirSync(dirSP, { recursive: true });
  const vidLocal = path.join(dirS, base + ".mp4");
  const posLocal = path.join(dirSP, base + ".jpg");
  if (fs.existsSync(vid) && !fs.existsSync(vidLocal)) fs.copyFileSync(vid, vidLocal);
  if (fs.existsSync(pos) && !fs.existsSync(posLocal)) fs.copyFileSync(pos, posLocal);
  const sdim = fs.existsSync(pos) ? imgSize(pos) : null;
  styles.push({
    id: nn + "-" + slug, nn, name, family, look,
    w: sdim ? sdim.w : 1080, h: sdim ? sdim.h : 1350,
    video: fs.existsSync(vidLocal) ? "media/styles/" + base + ".mp4" : null,
    poster: fs.existsSync(posLocal) ? "media/styles/posters/" + base + ".jpg" : null,
  });
}

// ---------- Shorts locais ----------
let local = [];
const localJson = path.join(HERE, "local.json");
if (fs.existsSync(localJson)) {
  local = JSON.parse(fs.readFileSync(localJson, "utf8")).map((it) => {
    const dim = it.poster ? imgSize(path.join(HERE, it.poster)) : null;
    return { ...it, w: dim ? dim.w : 404, h: dim ? dim.h : 720 };
  });
}

// ---------- Lemo-Opuscar (100 estilos em codigo, biblioteca de terceiros) ----------
const LEMO_CAT = {
  "Edit & Documentary": "Edição e documentário",
  "Painting & Illustration": "Pintura e ilustração",
  "Sketch & Board": "Esboço e lousa",
  "Traditional Crafts": "Artesanato",
  "Print & Printmaking": "Gravura e impressão",
  "Graphic & Type": "Gráfico e tipografia",
  "Line Diagrams": "Diagramas de linha",
  Cartoons: "Cartum",
  Games: "Jogos",
  "Film & Tape": "Película e fita",
  "Screens & Interfaces": "Telas e interfaces",
  "Light & Lines": "Luz e linhas",
  "3D & Miniature": "3D e maquete",
  "Instruments & Evidence": "Instrumentos e evidência",
  "Data & Maps": "Dados e mapas",
};
const LEMO_DIR = path.join(MED, "lemo", "posters");
let lemo = [];
const lemoCatFile = path.join(HERE, "lemo-catalog.json");
if (fs.existsSync(lemoCatFile)) {
  lemo = JSON.parse(fs.readFileSync(lemoCatFile, "utf8")).map((c) => {
    const pos = path.join(LEMO_DIR, c.slug + ".webp");
    const has = fs.existsSync(pos) && fs.statSync(pos).size > 3000;
    const dim = has ? imgSize(pos) : null;
    return {
      slug: c.slug,
      num: c.num,
      id: "lemo-" + c.slug,
      name: c.en,
      cn: c.cn,
      cat: c.cat_en,
      catPt: LEMO_CAT[c.cat_en] || c.cat_en,
      film: c.film,
      line: c.line,
      uses: c.uses || [],
      dur: c.dur,
      w: dim ? dim.w : 16,
      h: dim ? dim.h : 9,
      poster: has ? "media/lemo/posters/" + c.slug + ".webp" : null,
    };
  });
}

// ---------- Boneco palito (skill stick-film, nossos filmes) ----------
let stick = [];
const stickJson = path.join(HERE, "stick.json");
if (fs.existsSync(stickJson)) {
  stick = JSON.parse(fs.readFileSync(stickJson, "utf8")).map((it) => {
    const dim = it.poster ? imgSize(path.join(HERE, it.poster)) : null;
    return { ...it, w: dim ? dim.w : it.w, h: dim ? dim.h : it.h };
  });
}

// ---------- Skills (inventário de D:\Utilitarios\skills) ----------
let skills = [];
const skillsJson = path.join(HERE, "skills.json");
if (fs.existsSync(skillsJson)) {
  skills = JSON.parse(fs.readFileSync(skillsJson, "utf8")).map((s) => ({
    ...s,
    poster: s.sample || null,
  }));
}

const stats = {
  opus: opus.length,
  opusVideo: opus.filter((o) => o.video).length,
  styles: styles.length,
  local: local.length,
  blender: local.filter((l) => l.kind === "blender").length,
  shorts: local.filter((l) => l.kind !== "blender").length,
  techs: [...new Set(opus.flatMap((o) => o.techs))].length,
  lemo: lemo.length,
  lemoPosters: lemo.filter((l) => l.poster).length,
  lemoCats: new Set(lemo.map((l) => l.cat)).size,
  stick: stick.length,
  stickFilms: stick.filter((s) => s.kind === "film").length,
  skills: skills.length,
  skillsSample: skills.filter((s) => s.sample).length,
  total: opus.length + styles.length + local.length + lemo.length + stick.length,
};

const html = `<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Biblioteca visual — ${stats.total} peças, ${stats.styles + stats.lemo} estilos e ${stats.skills} skills</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;background:#06070a;color:#f2f3f5;font-family:ui-sans-serif,system-ui,"Segoe UI",Inter,sans-serif}
body{overflow-x:hidden}
header{max-width:1560px;margin:0 auto;padding:34px 26px 10px}
h1{margin:0 0 10px;font-size:clamp(26px,3.4vw,44px);line-height:1.04;letter-spacing:-.02em}
h1 b{color:#6ee7d8}
.lede{max-width:900px;margin:0 0 8px;color:#a9b0bb;font-size:15px;line-height:1.55}
.note{max-width:900px;margin:10px 0 0;color:#7c8492;font-size:12.5px;line-height:1.6}
.note b{color:#c9d2dd;font-weight:600}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0 0}
.stat{border:1px solid #23262d;background:#0d0f14;border-radius:12px;padding:9px 13px;min-width:104px}
.stat b{display:block;font-size:20px;letter-spacing:-.01em}
.stat span{display:block;color:#8a929e;font-size:11px;text-transform:uppercase;letter-spacing:.08em;margin-top:2px}
.bar{position:sticky;top:0;z-index:20;background:rgba(6,7,10,.94);backdrop-filter:blur(10px);border-bottom:1px solid #1c1f25}
.bar-in{max-width:1560px;margin:0 auto;padding:12px 26px;display:flex;flex-direction:column;gap:10px}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.tabs{display:flex;gap:6px;background:#0d0f14;border:1px solid #23262d;padding:4px;border-radius:12px;width:max-content;max-width:100%}
.tabs button{border:0;background:transparent;color:#a9b0bb;font:inherit;font-size:13px;padding:8px 13px;border-radius:9px;cursor:pointer;white-space:nowrap}
.tabs button.on{background:#6ee7d8;color:#062521;font-weight:600}
input#q{flex:1;min-width:200px;background:#0d0f14;border:1px solid #23262d;color:#f2f3f5;border-radius:10px;padding:9px 12px;font:inherit;font-size:13px}
input#q::placeholder{color:#6b7280}
.chip{border:1px solid #23262d;background:#0d0f14;color:#a9b0bb;font:inherit;font-size:12px;padding:6px 11px;border-radius:999px;cursor:pointer;white-space:nowrap}
.chip.on{border-color:#6ee7d8;color:#6ee7d8;background:#0e1a19}
.chip small{opacity:.55;margin-left:5px}
.count{margin-left:auto;color:#8a929e;font-size:12px;white-space:nowrap}
main{max-width:1560px;margin:0 auto;padding:22px 26px 90px}
.grid{columns:232px;column-gap:16px}
.grid.art{columns:268px}
.grid.wide{columns:300px}
.card{cursor:pointer;min-width:0;break-inside:avoid;display:inline-block;width:100%;margin:0 0 20px;vertical-align:top}
.frame{position:relative;aspect-ratio:9/16;border-radius:13px;overflow:hidden;background:#0f1116;border:1px solid #1e2128;isolation:isolate}
.card:hover .frame{border-color:#3a4049}
.bgs{position:absolute;inset:-10%;background-position:center;background-size:cover;filter:blur(26px) saturate(1.05) brightness(.5)}
.frame video,.frame img{position:relative;width:100%;height:100%;object-fit:cover;display:block}
.frame .miss{position:absolute;inset:0;display:grid;place-items:center;color:#4a505a;font-size:11px;text-align:center;padding:10px;background:repeating-linear-gradient(45deg,#0f1116,#0f1116 8px,#12151b 8px,#12151b 16px)}
.num{position:absolute;top:8px;left:8px;background:rgba(6,7,10,.82);border:1px solid #2a2f38;color:#dfe4ea;font-size:10.5px;letter-spacing:.04em;padding:2px 7px;border-radius:999px}
.barplay{position:absolute;left:0;right:0;bottom:0;height:3px;background:rgba(255,255,255,.12)}
.barplay i{display:block;height:100%;width:0;background:#6ee7d8}
.meta{padding:9px 2px 0}
.meta h3{margin:0;font-size:13px;font-weight:600;line-height:1.35;color:#eef1f5;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.meta p{margin:4px 0 0;font-size:11px;color:#828b98;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tag{display:inline-block;border:1px solid #262b33;border-radius:5px;padding:0 5px;margin-left:5px;font-size:10px;color:#9aa3b0}
dialog{border:0;padding:0;background:transparent;max-width:none;max-height:none;width:100%;height:100%;margin:0}
dialog::backdrop{background:rgba(3,4,7,.86);backdrop-filter:blur(6px)}
.dlg{position:fixed;inset:0;display:grid;place-items:center;padding:20px}
.dlg-box{width:min(1080px,96vw);max-height:92vh;overflow:auto;background:#0b0d12;border:1px solid #262b33;border-radius:16px}
.dlg-head{display:flex;gap:12px;align-items:flex-start;padding:16px 18px 0}
.dlg-head h2{margin:0;font-size:17px;line-height:1.3}
.dlg-head p{margin:4px 0 0;font-size:12px;color:#8a929e}
.dlg-head button{margin-left:auto;background:#141821;border:1px solid #2a2f38;color:#c9d2dd;border-radius:8px;padding:6px 10px;cursor:pointer;font:inherit;font-size:12px}
.dlg-body{display:grid;grid-template-columns:minmax(240px,40%) 1fr;gap:18px;padding:14px 18px 18px}
.dlg-body video,.dlg-body #d-poster{width:100%;max-height:70vh;background:#000;border-radius:10px;object-fit:contain;display:block}
.prompt{background:#0a0c11;border:1px solid #1d2129;border-radius:10px;padding:12px;color:#c7cfda;font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:12px;line-height:1.55;white-space:pre-wrap;max-height:320px;overflow:auto}
.dlg-body.nomedia{grid-template-columns:1fr}
.dlg-body.nomedia>div:first-child{display:none}
.dlg-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.dlg-actions a,.dlg-actions button{border:1px solid #2a2f38;background:#12161d;color:#cfd7e2;border-radius:8px;padding:7px 11px;font:inherit;font-size:12px;text-decoration:none;cursor:pointer}
.dlg-actions a:hover,.dlg-actions button:hover{border-color:#6ee7d8;color:#6ee7d8}
footer{max-width:1560px;margin:0 auto;padding:0 26px 60px;color:#6f7783;font-size:12px;line-height:1.7}
footer code{background:#12151b;padding:1px 5px;border-radius:4px;color:#a9b0bb}
.tools{display:flex;flex-direction:column;gap:10px;max-width:1180px}
.tool{display:grid;grid-template-columns:118px minmax(0,1fr) 320px;gap:16px;align-items:center;background:#0d0f14;border:1px solid #23262d;border-radius:14px;padding:10px 14px 10px 10px;cursor:pointer}
.tool:hover,.tool:focus-visible{border-color:#3a4150;background:#101319;outline:none}
.tool .thumb{width:118px;height:76px;border-radius:9px;overflow:hidden;background:#12151b;border:1px solid #1d2129;display:flex;align-items:center;justify-content:center}
.tool .thumb img{width:100%;height:100%;object-fit:cover;display:block}
.tool .thumb span{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:10px;color:#7c8492;text-align:center;line-height:1.35;padding:0 6px}
.tool .txt h3{margin:0 0 5px;font-size:14.5px;font-weight:600;letter-spacing:-.01em}
.tool .txt p{margin:0;color:#8f97a4;font-size:12.5px;line-height:1.5}
.tool .txt p b{color:#c9d2dd;font-weight:600}
.tool .tags{display:flex;flex-wrap:wrap;gap:6px;justify-content:flex-end}
.tool .tags i{font-style:normal;font-size:11px;color:#93a0ae;border:1px solid #242932;background:#0a0d12;border-radius:999px;padding:4px 8px;white-space:nowrap}
.tool .tags i.hot{color:#6ee7d8;border-color:#1f4a45}
.tool .tags i.cost{color:#e8c46e;border-color:#463a1f}
@media(max-width:760px){
  header,main,footer{padding-left:16px;padding-right:16px}
  .grid{columns:2;column-gap:10px}
  .grid.art{columns:2}
  .grid.wide{columns:2}
  .card{margin-bottom:14px}
  .dlg-body{grid-template-columns:1fr}
  .stat{min-width:88px}
  .tabs{flex-wrap:wrap;width:auto}
  .tool{grid-template-columns:60px minmax(0,1fr);padding:10px}
  .tool .thumb{width:60px;height:60px}
  .tool .tags{grid-column:1 / -1;justify-content:flex-start}
}
</style></head><body>
<header>
<h1>Biblioteca visual: <b>${stats.total} peças</b>, ${stats.styles + stats.lemo} estilos e ${stats.skills} skills</h1>
<p class="lede">Tudo que existe hoje para escolher o visual da série: os <b>${stats.opus} prompts do Opus 5.5</b>, os <b>${stats.lemo} estilos da Lemo-Opuscar</b>, os <b>${stats.styles} estilos do Remotion</b>, os <b>${stats.stickFilms} filmes de boneco palito</b> e os <b>${stats.local} renders locais</b> (${stats.shorts} shorts + ${stats.blender} cenas Blender) e as <b>${stats.skills} skills</b> de produção que já estão na máquina.</p>
<p class="note">Cinco prateleiras de origens diferentes, e a página diz qual é qual — a última é inventário de ferramentas, não de vídeos: só 3 das <b>${stats.skills} skills</b> têm amostra visual (cartoon 3D, giz de cera e um estilo Remotion); as outras 19 são ficha técnica com formato, som, custo e o que falta para rodar. As <b>${stats.opus} referências Opus</b> são de terceiros (posts no X) e vieram com o prompt que as gerou. Os <b>${stats.lemo} estilos da Lemo-Opuscar</b> também são de terceiros: uma biblioteca aberta de filmes feitos em código, com 15 famílias e pôster de cada estilo (98 dos 99 — um não tem imagem no repositório) — não renderizamos nenhum deles aqui, mas cada ficha mostra o que o estilo pede e o link do original. Os <b>${stats.styles} estilos do Remotion</b> e os <b>${stats.stickFilms} filmes de boneco palito</b> (narração em PT-BR, som e trilha) são nossos, renderizados por nós. Os <b>${stats.local} renders locais</b> também: ${stats.shorts} shorts finalizados e ${stats.blender} cenas 3D feitas no Blender.</p>
<div class="stats">
  <div class="stat"><b>${stats.total}</b><span>peças na estante</span></div>
  <div class="stat"><b>${stats.opus}</b><span>referências Opus</span></div>
  <div class="stat"><b>${stats.lemo}</b><span>estilos Lemo</span></div>
  <div class="stat"><b>${stats.styles}</b><span>estilos Remotion</span></div>
  <div class="stat"><b>${stats.stickFilms}</b><span>filmes palito</span></div>
  <div class="stat"><b>${stats.local}</b><span>renders locais</span></div>
  <div class="stat"><b>${stats.skills}</b><span>skills mapeadas</span></div>
</div>
</header>
<div class="bar"><div class="bar-in">
  <div class="row">
    <div class="tabs" id="tabs">
      <button data-tab="opus" class="on">Opus 5.5 · ${stats.opus}</button>
      <button data-tab="lemo">Lemo-Opuscar · ${stats.lemo}</button>
      <button data-tab="styles">Remotion · ${stats.styles}</button>
      <button data-tab="stick">Boneco palito · ${stats.stickFilms}</button>
      <button data-tab="skills">Skills · ${stats.skills}</button>
      <button data-tab="local">Renders locais · ${stats.local}</button>
    </div>
    <input id="q" placeholder="buscar por cena, autor, tecnologia, prompt...">
    <span class="count" id="count"></span>
  </div>
  <div class="row" id="chips"></div>
</div></div>
<main><div class="grid" id="grid"></div></main>
<dialog id="dlg"><div class="dlg">
  <div class="dlg-box">
    <div class="dlg-head"><div><h2 id="d-title"></h2><p id="d-sub"></p></div><button id="d-close">fechar</button></div>
    <div class="dlg-body" id="d-body">
      <div><video id="d-video" controls playsinline preload="metadata"></video><img id="d-poster" alt=""></div>
      <div>
        <div class="prompt" id="d-prompt"></div>
        <div class="dlg-actions" id="d-actions"></div>
      </div>
    </div>
  </div>
</div></dialog>
<footer>
<p>Clique em qualquer cartão para ver o vídeo grande, o prompt inteiro e o link da fonte. Os filtros de categoria e técnica valem como busca: dá para combinar, por exemplo, <b>Movimento</b> + <b>Shader</b> + "produto".</p>
<p>Atalhos: <code>index.html#opus</code>, <code>index.html#lemo</code>, <code>index.html#styles</code>, <code>index.html#stick</code>, <code>index.html#skills</code>, <code>index.html#local</code> abrem direto cada aba, e <code>index.html#card=slug</code> abre um cartão (bom para mandar uma referência específica para alguém).</p>
<p>Gerado por <code>node build.mjs</code> a partir de <code>opus5-reference/videos.json</code>, <code>lemo-catalog.json</code> (clone da Lemo-Opuscar), <code>skills/animation-styles/src/catalog.ts</code>, <code>stick.json</code>, <code>skills.json</code> e <code>local.json</code>. Amostras da aba Skills: <code>skills-build.mjs</code>. Previews: <code>opus-fetch.mjs</code>, <code>opus-posters.mjs</code>, <code>local-fetch.mjs</code> (6 s, 404 px, sem áudio) e <code>stick-build.mjs</code> (6 s, 480 px, sem áudio; o filme inteiro fica em <code>media/stick/full/</code>, com som).</p>
<p>Abra por duplo clique neste <code>index.html</code>. Se o navegador reclamar do <code>file://</code>, sirva a pasta: <code>npx serve .</code></p>
</footer>
<script>
const DATA = ${JSON.stringify({ opus, lemo, styles, stick, skills, local })};
const CAT_PT = ${JSON.stringify(CAT_PT)};
const TECH_PT = ${JSON.stringify(TECH_PT)};
</script>
<script src="app.js"></script>
</body></html>`;

fs.writeFileSync(path.join(HERE, "index.html"), html, "utf8");
console.log("index.html: skills=" + stats.skills + " (amostra " + stats.skillsSample + ") | total=" + stats.total + " | opus=" + stats.opus + " (video " + stats.opusVideo + ") | lemo=" + stats.lemo + " (poster " + stats.lemoPosters + ") | styles=" + stats.styles + " | stick=" + stats.stick + " (filmes " + stats.stickFilms + ") | local=" + stats.local + " | " + Math.round(html.length / 1024) + " KB");