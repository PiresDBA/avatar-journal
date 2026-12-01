import fs from "node:fs";
import path from "node:path";

// Folha de amostras dos estilos: gera index.html a partir do catalogo real da skill.
// Uso: node build.mjs   (rodar de novo quando entrar estilo novo)
const HERE = import.meta.dirname;
const SKILL = path.resolve(HERE, "../../../skills/animation-styles");
const MEDIA = path.join(HERE, "media");
const POSTERS = path.join(MEDIA, "posters");

const cat = fs.readFileSync(path.join(SKILL, "src/catalog.ts"), "utf8");
const re = /s\("(\d{2})",\s*"([^"]+)",\s*"([^"]+)",\s*"([^"]+)",\s*"((?:[^"\\]|\\.)*)",/g;
const styles = [];
let m;
while ((m = re.exec(cat))) {
  const nn = m[1], slug = m[2], file = m[1] + "_" + m[2].replace(/-/g, "_");
  styles.push({
    nn, slug, id: nn + "-" + slug, name: m[3], family: m[4], look: m[5].replace(/\\"/g, String.fromCharCode(34)),
    video: fs.existsSync(path.join(MEDIA, file + ".mp4")) ? "media/" + file + ".mp4" : null,
    poster: fs.existsSync(path.join(POSTERS, file + ".jpg")) ? "media/posters/" + file + ".jpg" : null,
  });
}
const fams = [...new Set(styles.map((s) => s.family))];
const withVideo = styles.filter((s) => s.video).length;

const SHORTLIST = [
  ["17-flat-vector", "Lê como desenho animado de app: fundo limpo, personagem chapado, texto entra sem brigar."],
  ["23-cut-out", "Papel recortado com sombra: o mais próximo de história em quadrinhos animada e o mais barato de produzir."],
  ["62-claymation", "Massa com impressão digital em passo de stop-motion: dá calor e humor de bichinho falante."],
  ["33-ukiyo-e", "Gravura japonesa: envelhece bem, aceita narração séria e vira identidade forte de canal."],
  ["21-cel-anime-80s", "Anime dos anos 80: céu de fim de tarde e cidade ao fundo, bom para história episódica."],
  ["52-math-diagram", "Giz em fundo azul-marinho: a melhor opção quando a história precisa explicar modelo, número ou processo."],
];

const NL = String.fromCharCode(10);

const CSS = [
  ":root{color-scheme:dark}",
  "*{box-sizing:border-box}",
  "body{margin:0;background:#0b0b0d;color:#ececf1;font:15px/1.5 ui-sans-serif,system-ui,-apple-system,Segoe UI,Roboto,sans-serif}",
  "header{max-width:1500px;margin:0 auto;padding:34px 26px 8px}",
  "h1{margin:0 0 10px;font-size:clamp(24px,3vw,34px);letter-spacing:-.02em}",
  "h1 b{color:#ffd166;font-weight:600}",
  "header p{margin:0 0 8px;color:#a7a7b2;max-width:74ch;font-size:14px}",
  "header p.small{font-size:12.5px;color:#7d7d89}",
  ".controls{position:sticky;top:0;z-index:20;background:rgba(11,11,13,.94);backdrop-filter:blur(8px);border-bottom:1px solid #1c1c22;margin-top:16px}",
  ".controls>div{max-width:1500px;margin:0 auto;padding:12px 26px;display:flex;gap:10px;flex-wrap:wrap;align-items:center}",
  ".seg{display:flex;border:1px solid #2a2a33;border-radius:999px;overflow:hidden}",
  ".seg button{background:none;border:0;color:#a7a7b2;padding:7px 14px;font:inherit;font-size:13px;cursor:pointer}",
  ".seg button.on{background:#ffd166;color:#141414;font-weight:600}",
  "#q{background:#141419;border:1px solid #2a2a33;color:#ececf1;border-radius:999px;padding:7px 14px;font:inherit;font-size:13px;min-width:210px}",
  ".chip{background:#141419;border:1px solid #2a2a33;color:#a7a7b2;border-radius:999px;padding:6px 12px;font:inherit;font-size:12px;cursor:pointer}",
  ".chip.on{background:#23232b;color:#ececf1;border-color:#3a3a46}",
  ".count{margin-left:auto;font-size:12px;color:#7d7d89;font-variant-numeric:tabular-nums}",
  "main{max-width:1500px;margin:0 auto;padding:26px}",
  ".shortlist{border:1px solid #23232b;border-radius:16px;padding:16px 18px 6px;margin-bottom:26px;background:#0f0f13}",
  ".shortlist h2{margin:0 0 4px;font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:#ffd166}",
  ".shortlist p{margin:0 0 12px;font-size:13px;color:#8b8b96}",
  ".shortlist ul{list-style:none;margin:0;padding:0;display:grid;gap:10px 22px;grid-template-columns:repeat(auto-fill,minmax(330px,1fr))}",
  ".shortlist li{display:flex;gap:10px;align-items:baseline;font-size:12.5px;color:#b9b9c4;padding-bottom:10px;line-height:1.45}",
  ".shortlist button{background:none;border:0;color:#ececf1;font:inherit;font-size:12.5px;font-weight:600;cursor:pointer;text-decoration:underline;text-decoration-color:#3a3a46;text-underline-offset:3px;padding:0;white-space:nowrap}",
  ".grid{display:grid;gap:22px 16px;grid-template-columns:repeat(auto-fill,minmax(238px,1fr))}",
  "body[data-mode=art] .grid{grid-template-columns:repeat(auto-fill,minmax(205px,1fr))}",
  ".card{display:flex;flex-direction:column;gap:9px}",
  ".frame{position:relative;border-radius:14px;overflow:hidden;background:#000;border:1px solid #23232b;aspect-ratio:9/16;cursor:pointer;transition:transform .18s ease,border-color .18s ease}",
  ".card:hover .frame{transform:translateY(-3px);border-color:#45454f}",
  "body[data-mode=art] .frame{aspect-ratio:4/5}",
  ".bgs{position:absolute;inset:-8%;background-position:center;background-size:cover;filter:blur(18px) saturate(.95) brightness(.5);display:none}",
  "body[data-mode=fit] .bgs{display:block}",
  ".frame video{position:relative;width:100%;height:100%;object-fit:cover;display:block}",
  "body[data-mode=fit] .frame video{object-fit:contain}",
  "body[data-mode=fit] .frame{aspect-ratio:9/16}",
  ".novideo{width:100%;height:100%;background:repeating-linear-gradient(45deg,#141419,#141419 8px,#17171d 8px,#17171d 16px)}",
  ".num{position:absolute;top:9px;left:9px;background:rgba(8,8,10,.72);border:1px solid rgba(255,255,255,.14);border-radius:8px;padding:2px 7px;font:600 12px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.04em}",
  ".bar{position:absolute;left:0;right:0;bottom:0;height:3px;background:rgba(255,255,255,.14)}",
  ".bar i{display:block;height:100%;width:0;background:#ffd166}",
  ".meta h3{margin:0;font-size:14.5px;font-weight:600;letter-spacing:-.01em}",
  ".meta p{margin:1px 0 0;font-size:11.5px;color:#7d7d89}",
  "dialog{border:1px solid #2a2a33;border-radius:18px;background:#0f0f13;color:#ececf1;padding:0;max-width:min(94vw,900px);max-height:92vh;overflow:auto}",
  "dialog::backdrop{background:rgba(0,0,0,.78)}",
  ".dlg-in{display:grid;grid-template-columns:minmax(200px,36%) 1fr}",
  ".dlg-in video{width:100%;height:100%;max-height:88vh;object-fit:contain;background:#000;display:block}",
  ".dlg-body{padding:22px 24px}",
  ".dlg-body h2{margin:0 0 2px;font-size:21px}",
  ".dlg-body .fam{margin:0 0 14px;color:#ffd166;font-size:11.5px;letter-spacing:.1em;text-transform:uppercase}",
  ".dlg-body .look{color:#b9b9c4;font-size:14px;margin:0 0 4px;max-width:46ch}",
  ".dlg-body code{display:block;background:#15151b;border:1px solid #262630;border-radius:10px;padding:10px 12px;font:12px/1.6 ui-monospace,Menlo,monospace;color:#d6d6e0;overflow-x:auto;margin:16px 0}",
  ".dlg-body .close{background:#ffd166;color:#141414;border:0;border-radius:999px;padding:10px 18px;font:600 13px/1 inherit;cursor:pointer}",
  "footer{max-width:1500px;margin:0 auto;padding:8px 26px 44px;color:#6f6f7a;font-size:12px;line-height:1.7}",
  "footer code{background:#15151b;border:1px solid #262630;border-radius:6px;padding:1px 5px}",
  "@media(max-width:640px){header{padding:22px 16px 6px}main{padding:18px 14px}.controls>div{padding:10px 14px}.grid{grid-template-columns:repeat(2,1fr);gap:16px 10px}.dlg-in{grid-template-columns:1fr}.count{width:100%;margin-left:0}}",
].join(NL);

const JS = `
const DATA = ${JSON.stringify(styles)};
const SHORT = ${JSON.stringify(SHORTLIST)};
const grid = document.getElementById("grid");
const countEl = document.getElementById("count");
const dlg = document.getElementById("dlg");
const dlgVideo = dlg.querySelector("video");
let fam = "*", q = "";

function openStyle(s) {
  dlgVideo.src = s.video || "";
  if (s.poster) dlgVideo.poster = s.poster;
  dlg.querySelector("h2").textContent = s.nn + "  " + s.name;
  dlg.querySelector(".fam").textContent = s.family;
  dlg.querySelector(".look").textContent = s.look;
  dlg.querySelector("code").textContent = "npm run render -- " + s.nn + " --final";
  dlg.showModal();
  const p = dlgVideo.play(); if (p) p.catch(() => {});
}

function card(s) {
  const el = document.createElement("article");
  el.className = "card";
  el.dataset.family = s.family;
  el.dataset.id = s.id;
  const frame = document.createElement("div");
  frame.className = "frame";
  if (s.poster) {
    const bg = document.createElement("div");
    bg.className = "bgs";
    bg.style.backgroundImage = "url(" + s.poster + ")";
    frame.appendChild(bg);
  }
  if (s.video) {
    const v = document.createElement("video");
    v.muted = true; v.loop = true; v.playsInline = true; v.preload = "none";
    if (s.poster) v.poster = s.poster;
    v.src = s.video;
    v.addEventListener("timeupdate", () => {
      const i = frame.querySelector(".bar i");
      if (i && v.duration) i.style.width = (100 * v.currentTime / v.duration).toFixed(1) + "%";
    });
    frame.appendChild(v);
  } else {
    const ph = document.createElement("div");
    ph.className = "novideo";
    frame.appendChild(ph);
  }
  const num = document.createElement("span");
  num.className = "num";
  num.textContent = s.nn;
  const bar = document.createElement("div");
  bar.className = "bar";
  bar.appendChild(document.createElement("i"));
  frame.append(num, bar);
  frame.addEventListener("click", () => openStyle(s));
  const meta = document.createElement("div");
  meta.className = "meta";
  const h3 = document.createElement("h3");
  h3.textContent = s.name;
  const p = document.createElement("p");
  p.textContent = s.family;
  meta.append(h3, p);
  el.append(frame, meta);
  return el;
}

// Toca só o que está perto da tela (39 vídeos no total seriam pesados).
function tick() {
  const h = window.innerHeight;
  grid.querySelectorAll(".card").forEach((c) => {
    const v = c.querySelector("video");
    if (!v) return;
    const r = c.getBoundingClientRect();
    const near = r.bottom > -240 && r.top < h + 240;
    if (near) {
      if (v.paused) { const p = v.play(); if (p) p.catch(() => {}); }
    } else if (!v.paused) {
      v.pause();
    }
  });
}
let raf = 0;
function schedule() {
  if (raf) return;
  raf = requestAnimationFrame(() => { raf = 0; tick(); });
}
window.addEventListener("scroll", schedule, { passive: true });
window.addEventListener("resize", schedule);
document.addEventListener("visibilitychange", schedule);

function render() {
  grid.textContent = "";
  const list = DATA.filter((s) => (fam === "*" || s.family === fam) && (!q || (s.name + " " + s.nn + " " + s.look).toLowerCase().includes(q)));
  const frag = document.createDocumentFragment();
  list.forEach((s) => frag.appendChild(card(s)));
  grid.appendChild(frag);
  countEl.textContent = list.length + " de " + DATA.length + " estilos";
  schedule();
}

document.querySelectorAll(".seg button").forEach((b) => b.addEventListener("click", () => {
  document.querySelectorAll(".seg button").forEach((x) => x.classList.remove("on"));
  b.classList.add("on");
  document.body.dataset.mode = b.dataset.mode;
}));
document.querySelectorAll(".chip").forEach((c) => c.addEventListener("click", () => {
  document.querySelectorAll(".chip").forEach((x) => x.classList.remove("on"));
  c.classList.add("on");
  fam = c.dataset.family;
  render();
}));
document.getElementById("q").addEventListener("input", (e) => { q = e.target.value.toLowerCase().trim(); render(); });
document.getElementById("close").addEventListener("click", () => { dlgVideo.pause(); dlg.close(); });
dlg.addEventListener("close", () => { dlgVideo.pause(); });
document.getElementById("shortlist").addEventListener("click", (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  const s = DATA.find((x) => x.id === b.dataset.go);
  if (s) openStyle(s);
});

SHORT.forEach((pair) => {
  const s = DATA.find((x) => x.id === pair[0]);
  if (!s) return;
  const li = document.createElement("li");
  const b = document.createElement("button");
  b.dataset.go = s.id;
  b.textContent = s.nn + " " + s.name;
  const span = document.createElement("span");
  span.textContent = pair[1];
  li.append(b, span);
  document.getElementById("shortlist").appendChild(li);
});

const initialMode = new URLSearchParams(location.search).get("mode");
if (initialMode) {
  const b = document.querySelector(".seg button[data-mode=" + JSON.stringify(initialMode) + "]");
  if (b) b.click();
}

render();
`;

const chips = [`<button class="chip on" data-family="*">Todas</button>`]
  .concat(fams.map((f) => `<button class="chip" data-family="${f}">${f}</button>`))
  .join("");

const html = `<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Amostras de estilo — ${styles.length} opções em 9:16</title>
<style>${CSS}</style></head>
<body data-mode="shorts">
<header>
  <h1>Amostras de estilo: <b>${styles.length} opções</b> para a história animada</h1>
  <p>Cada cartão é a mesma cena de 5 s (chaleira servindo chai) desenhada por um estilo diferente. Toca sozinho, em loop, no formato vertical do Shorts. Clique para ver grande.</p>
  <p class="small">Skill <b>animation-styles</b> · ${withVideo} de ${styles.length} com vídeo renderizado · a arte nasce em 1080×1350 (4:5) e aqui aparece em três vistas: <b>9:16 corte</b> (preenche a tela como um Short), <b>9:16 inteiro</b> (arte completa sobre fundo desfocado) e <b>4:5 arte</b>. O enquadramento final será recomposto estilo por estilo.</p>
  <div class="controls"><div>
    <div class="seg"><button class="on" data-mode="shorts">9:16 corte</button><button data-mode="fit">9:16 inteiro</button><button data-mode="art">4:5 arte</button></div>
    <input id="q" type="search" placeholder="buscar estilo…" aria-label="buscar estilo">
    ${chips}
    <span class="count" id="count"></span>
  </div></div>
</header>
<main>
  <section class="shortlist">
    <h2>Seis candidatos para a história animada</h2>
    <p>Escolhidos por aguentar narração longa, texto na tela e sonoplastia sem cansar — clique para ver o loop.</p>
    <ul id="shortlist"></ul>
  </section>
  <div class="grid" id="grid"></div>
</main>
<dialog id="dlg"><div class="dlg-in">
  <video muted loop playsinline></video>
  <div class="dlg-body">
    <h2></h2>
    <p class="fam"></p>
    <p class="look"></p>
    <code></code>
    <button class="close" id="close">fechar</button>
  </div>
</div></dialog>
<footer>Gerado por <code>demos/shorts-amostras/build.mjs</code> a partir de <code>skills/animation-styles/src/catalog.ts</code>. Para atualizar, rode <code>node build.mjs</code> nesta pasta. Os vídeos são prévias de 720×900 (5 s, 30 fps, sem áudio); o final sai em 2160×2700 com <code>npm run render -- 33 --final</code>.</footer>
<script>${JS}</script>
</body></html>`;

fs.writeFileSync(path.join(HERE, "index.html"), html);
console.log("index.html: " + styles.length + " estilos (" + withVideo + " com vídeo), " + fams.length + " famílias, " + Math.round(html.length / 1024) + " KB");