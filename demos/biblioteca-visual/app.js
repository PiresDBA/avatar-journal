/* Biblioteca visual - UI. Usa DATA/CAT_PT/TECH_PT definidos no index.html. */
const $ = (sel) => document.querySelector(sel);
const grid = $("#grid");
const chipsBox = $("#chips");
const countEl = $("#count");
const qEl = $("#q");
const dlg = $("#dlg");

const state = { tab: "opus", q: "", cat: null, tech: null, family: null, kind: null, lcat: null, skillRole: null };

const SECTIONS = {
  opus: {
    items: () => DATA.opus,
    title: (o) => summary(o.prompt) || o.slug,
    sub: (o) => "@" + o.author + " - " + (CAT_PT[o.cat] || o.cat),
    badge: (o) => o.techs.map((t) => TECH_PT[t] || t).join(" / "),
  },
  lemo: {
    items: () => DATA.lemo,
    title: (l) => l.name,
    sub: (l) => l.catPt + " - #" + l.num,
    badge: (l) => l.dur + " s",
  },
  styles: {
    items: () => DATA.styles,
    title: (s) => s.name,
    sub: (s) => s.family,
    badge: (s) => "#" + s.nn,
  },
  stick: {
    items: () => DATA.stick,
    title: (s) => s.title,
    sub: (s) => (s.kind === "film" ? "filme" : s.kind === "look" ? "estilos" : s.kind === "scene" ? "cenário" : "personagem") + (s.dur ? " - " + s.dur + " s" : ""),
    badge: (s) => (s.kind === "film" ? "palito" : s.kind === "look" ? "4 looks" : "kit"),
  },
  skills: {
    items: () => DATA.skills,
    title: (s) => s.makes,
    sub: (s) => s.name + "  -  " + s.rolePt,
    badge: (s) => s.format,
  },
  local: {
    items: () => DATA.local,
    title: (l) => l.title,
    sub: (l) => l.date,
    badge: (l) => (l.kind === "blender" ? "Blender" : "short"),
  },
};

function summary(prompt) {
  if (!prompt) return "";
  let s = prompt.replace(/\s+/g, " ").trim();
  s = s.replace(/^(?:please\s+)?(?:i want you to|i'd like you to|i would like you to|can you|could you|would you|help me|write me|give me a)\s+/i, "");
  const first = s.split(/(?<=[.!?])\s/)[0] || s;
  return first.length > 84 ? first.slice(0, 82).trimEnd() + "..." : first;
}

function matches(o) {
  const q = state.q.trim().toLowerCase();
  if (state.tab === "opus") {
    if (state.cat && o.cat !== state.cat) return false;
    if (state.tech && !o.techs.includes(state.tech)) return false;
  }
  if (state.tab === "lemo" && state.lcat && o.cat !== state.lcat) return false;
  if (state.tab === "stick" && state.kind && o.kind !== state.kind) return false;
  if (state.tab === "styles" && state.family && o.family !== state.family) return false;
  if (state.tab === "local" && state.kind && o.kind !== state.kind) return false;
  if (state.tab === "skills" && state.skillRole && o.role !== state.skillRole) return false;
  if (!q) return true;
  const hay = [o.slug, o.author, o.cat, o.catPt, o.cn, o.name, o.family, o.look, o.prompt, o.title, o.date, o.folder, o.film, o.line, o.note, o.makes, o.detail, o.engine, o.rolePt, o.cost, o.needs, o.body, (o.uses || []).join(" "), (o.lines || []).join(" "), (o.techs || []).join(" ")]
    .filter(Boolean).join(" ").toLowerCase();
  return hay.includes(q);
}

function countBy(list, key) {
  const m = new Map();
  for (const it of list) {
    for (const v of [].concat(key(it))) m.set(v, (m.get(v) || 0) + 1);
  }
  return m;
}

function chip(label, count, on, onClick) {
  const b = document.createElement("button");
  b.className = "chip" + (on ? " on" : "");
  b.textContent = label;
  if (count != null) {
    const s = document.createElement("small");
    s.textContent = count;
    b.appendChild(s);
  }
  b.addEventListener("click", onClick);
  return b;
}

function renderChips() {
  chipsBox.textContent = "";
  const items = SECTIONS[state.tab].items();
  if (state.tab === "opus") {
    const cats = countBy(items, (o) => o.cat);
    chipsBox.appendChild(chip("Todas", items.length, !state.cat, () => { state.cat = null; render(); }));
    for (const [c, n] of [...cats].sort((a, b) => b[1] - a[1])) {
      chipsBox.appendChild(chip(CAT_PT[c] || c, n, state.cat === c, () => {
        state.cat = state.cat === c ? null : c; render();
      }));
    }
    const sep = document.createElement("span");
    sep.style.width = "10px";
    chipsBox.appendChild(sep);
    const techs = countBy(items, (o) => o.techs);
    for (const [t, n] of [...techs].sort((a, b) => b[1] - a[1])) {
      chipsBox.appendChild(chip(TECH_PT[t] || t, n, state.tech === t, () => {
        state.tech = state.tech === t ? null : t; render();
      }));
    }
  } else if (state.tab === "lemo") {
    const cats = countBy(items, (l) => l.catPt);
    chipsBox.appendChild(chip("Todas", items.length, !state.lcat, () => { state.lcat = null; render(); }));
    for (const [c, n] of [...cats].sort((a, b) => b[1] - a[1])) {
      chipsBox.appendChild(chip(c, n, state.lcat === c, () => {
        state.lcat = state.lcat === c ? null : c; render();
      }));
    }
  } else if (state.tab === "stick") {
    const ks = [["film", "Filmes prontos"], ["look", "Estilos do motor"], ["scene", "Cenas"], ["char", "Personagens"]];
    chipsBox.appendChild(chip("Todos", items.length, !state.kind, () => { state.kind = null; render(); }));
    for (const [k, label] of ks) {
      const n = items.filter((o) => o.kind === k).length;
      if (!n) continue;
      chipsBox.appendChild(chip(label, n, state.kind === k, () => {
        state.kind = state.kind === k ? null : k; render();
      }));
    }
  } else if (state.tab === "skills") {
    const roles = [["identidade", "Identidade visual"], ["canal", "Canal narrado"], ["montagem", "Montagem"], ["gerador", "Gera com IA"], ["fora", "Fora do escopo"]];
    chipsBox.appendChild(chip("Todas", items.length, !state.skillRole, () => { state.skillRole = null; render(); }));
    for (const [k, label] of roles) {
      const n = items.filter((o) => o.role === k).length;
      if (!n) continue;
      chipsBox.appendChild(chip(label, n, state.skillRole === k, () => {
        state.skillRole = state.skillRole === k ? null : k; render();
      }));
    }
  } else if (state.tab === "styles") {
    const fams = countBy(items, (s) => s.family);
    chipsBox.appendChild(chip("Todas", items.length, !state.family, () => { state.family = null; render(); }));
    for (const [f, n] of [...fams].sort((a, b) => b[1] - a[1])) {
      chipsBox.appendChild(chip(f, n, state.family === f, () => {
        state.family = state.family === f ? null : f; render();
      }));
    }
  } else {
    chipsBox.appendChild(chip("Todos", items.length, !state.kind, () => { state.kind = null; render(); }));
    chipsBox.appendChild(chip("Shorts finalizados", items.filter((o) => o.kind === "final").length, state.kind === "final", () => {
      state.kind = state.kind === "final" ? null : "final"; render();
    }));
    chipsBox.appendChild(chip("Cenas Blender", items.filter((o) => o.kind === "blender").length, state.kind === "blender", () => {
      state.kind = state.kind === "blender" ? null : "blender"; render();
    }));
  }
}

function missing() {
  const d = document.createElement("div");
  d.className = "miss";
  d.textContent = "sem preview local";
  return d;
}

function makeCard(it, sec) {
  const card = document.createElement("div");
  card.className = "card";
  card.tabIndex = 0;

  const frame = document.createElement("div");
  frame.className = "frame";
  if (it.w && it.h) {
    const r = it.h / it.w;
    frame.style.aspectRatio = it.w + " / " + (r > 2 ? it.w * 2 : r < 0.5 ? it.w * 0.5 : it.h);
  }

  if (it.poster) {
    const bgs = document.createElement("div");
    bgs.className = "bgs";
    bgs.style.backgroundImage = "url(" + encodeURI(it.poster) + ")";
    frame.appendChild(bgs);
  }

  const badge = document.createElement("span");
  badge.className = "num";
  badge.textContent = sec.badge(it);
  frame.appendChild(badge);

  if (it.video) {
    const v = document.createElement("video");
    v.src = encodeURI(it.video);
    v.muted = true; v.loop = true; v.playsInline = true; v.preload = "none";
    if (it.poster) v.poster = encodeURI(it.poster);
    v.addEventListener("error", () => { v.remove(); });
    frame.appendChild(v);
    const bar = document.createElement("div");
    bar.className = "barplay";
    const fill = document.createElement("i");
    bar.appendChild(fill);
    frame.appendChild(bar);
    card._video = v;
    v.addEventListener("timeupdate", () => {
      if (v.duration) fill.style.width = (100 * v.currentTime / v.duration).toFixed(1) + "%";
    });
  } else if (it.poster) {
    const img = document.createElement("img");
    img.src = encodeURI(it.poster);
    img.alt = "";
    img.loading = "lazy";
    frame.appendChild(img);
  } else {
    frame.appendChild(missing());
  }

  const meta = document.createElement("div");
  meta.className = "meta";
  const h3 = document.createElement("h3");
  h3.textContent = sec.title(it);
  const p = document.createElement("p");
  p.textContent = sec.sub(it) + " - " + sec.badge(it);
  meta.appendChild(h3);
  meta.appendChild(p);
  card.appendChild(frame);
  card.appendChild(meta);

  const open = () => openDialog(it, sec);
  card.addEventListener("click", open);
  card.addEventListener("keydown", (e) => { if (e.key === "Enter") open(); });
  return card;
}

function makeTool(it, sec) {
  const row = document.createElement("div");
  row.className = "tool";
  row.tabIndex = 0;

  const thumb = document.createElement("div");
  thumb.className = "thumb";
  if (it.poster) {
    const img = document.createElement("img");
    img.src = encodeURI(it.poster);
    img.alt = "";
    img.loading = "lazy";
    thumb.appendChild(img);
  } else {
    const span = document.createElement("span");
    span.textContent = it.engine;
    thumb.appendChild(span);
  }

  const txt = document.createElement("div");
  txt.className = "txt";
  const h3 = document.createElement("h3");
  h3.textContent = it.makes;
  const p = document.createElement("p");
  const name = document.createElement("b");
  name.textContent = it.name;
  p.appendChild(name);
  p.appendChild(document.createTextNode(" · " + it.detail));
  txt.appendChild(h3);
  txt.appendChild(p);

  const tags = document.createElement("div");
  tags.className = "tags";
  for (const [t, cls] of [[it.format, ""], [it.sound, ""], [it.cost, it.cost.indexOf("paga") >= 0 ? "cost" : ""], [it.rolePt, it.role === "identidade" ? "hot" : ""]]) {
    const i = document.createElement("i");
    i.textContent = t;
    if (cls) i.className = cls;
    tags.appendChild(i);
  }

  row.appendChild(thumb);
  row.appendChild(txt);
  row.appendChild(tags);

  const open = () => openDialog(it, sec);
  row.addEventListener("click", open);
  row.addEventListener("keydown", (e) => { if (e.key === "Enter") open(); });
  return row;
}

function render() {
  const sec = SECTIONS[state.tab];
  const all = sec.items();
  const shown = all.filter(matches);

  for (const b of document.querySelectorAll("#tabs button")) b.classList.toggle("on", b.dataset.tab === state.tab);
  document.body.dataset.tab = state.tab;
  grid.className = state.tab === "skills" ? "tools" : state.tab === "styles" ? "grid art" : (state.tab === "lemo" || state.tab === "stick") ? "grid wide" : "grid";
  renderChips();

  countEl.textContent = shown.length + " de " + all.length;
  grid.textContent = "";
  const frag = document.createDocumentFragment();
  for (const it of shown) frag.appendChild(state.tab === "skills" ? makeTool(it, sec) : makeCard(it, sec));
  if (!shown.length) {
    const empty = document.createElement("p");
    empty.style.color = "#8a929e";
    empty.textContent = "Nenhum resultado para esse filtro. Limpe a busca ou troque a categoria.";
    grid.appendChild(empty);
  } else {
    grid.appendChild(frag);
  }
  schedule();
}

let raf = 0;
function schedule() { if (!raf) raf = requestAnimationFrame(tick); }
function tick() {
  raf = 0;
  const h = window.innerHeight;
  for (const card of grid.querySelectorAll(".card")) {
    const v = card._video;
    if (!v) continue;
    const r = card.getBoundingClientRect();
    const near = r.bottom > -240 && r.top < h + 240;
    if (near) {
      if (v.paused) { const pr = v.play(); if (pr && pr.catch) pr.catch(() => {}); }
    } else if (!v.paused) {
      v.pause();
    }
  }
}
addEventListener("scroll", schedule, { passive: true });
addEventListener("resize", schedule);
document.addEventListener("visibilitychange", schedule);

function cardText(it) {
  const out = [];
  if (it.note) out.push(it.note);
  if (it.line) out.push("Logline (original): " + it.line);
  if (it.film) out.push("Filme de demonstração: " + it.film + (it.dur ? " (" + it.dur + " s)" : ""));
  if (it.uses && it.uses.length) out.push("Usos: " + it.uses.join(", "));
  if (it.cn) out.push("Nome em chinês: " + it.cn);
  if (it.lines && it.lines.length) out.push("Narração:\n" + it.lines.map((l, i) => (i + 1) + ". " + l).join("\n"));
  if (it.slug && it.cat && !it.note) out.push("Estilo #" + it.num + " da biblioteca Lemo-Opuscar.");
  return out.join("\n\n");
}

function openDialog(it, sec) {
  $("#d-title").textContent = sec.title(it);
  const sub = [];
  if (it.author) sub.push("@" + it.author);
  if (it.catPt) sub.push(it.catPt);
  else if (it.cat) sub.push(CAT_PT[it.cat] || it.cat);
  if (it.num) sub.push("#" + it.num + " da Lemo-Opuscar");
  if (it.kind === "film") sub.push("filme de boneco palito");
  if (it.kind === "look") sub.push("estilos que o motor desenha");
  if (it.kind === "scene") sub.push("cenário pintado + palito 2D");
  if (it.kind === "char") sub.push("personagem do kit");
  if (it.dur && it.kind !== "look") sub.push(it.dur + " s");
  if (it.kind === "film") sub.push("1920x1080 com som");
  if (it.family) sub.push(it.family);
  if (it.date) sub.push(it.date);
  if (it.techs && it.techs.length) sub.push(it.techs.map((t) => TECH_PT[t] || t).join(" / "));
  if (it.role && it.engine) { sub.push(it.name + " · " + it.engine); sub.push(it.rolePt); sub.push(it.format); sub.push(it.cost); }
  $("#d-sub").textContent = sub.join("  -  ");

  const v = $("#d-video");
  const poster = $("#d-poster");
  const src = it.full || it.video;
  if (src) {
    if (it.poster) v.poster = encodeURI(it.poster);
    v.src = encodeURI(src);
    v.style.display = "block";
    poster.style.display = "none";
    v.play().catch(() => {});
  } else {
    v.removeAttribute("src");
    v.style.display = "none";
    if (it.poster) {
      poster.src = encodeURI(it.poster);
      poster.style.display = "block";
    } else {
      poster.removeAttribute("src");
      poster.style.display = "none";
    }
  }

  $("#d-body").classList.toggle("nomedia", !src && !it.poster);
  const body = it.prompt || it.look || (it.body ? it.body + "\n\nPrecisa: " + it.needs + "\nOnde: " + it.path : "") || cardText(it) || "Sem descrição registrada para este item.";
  $("#d-prompt").textContent = body;

  const acts = $("#d-actions");
  acts.textContent = "";
  if (body) {
    const copy = document.createElement("button");
    copy.textContent = it.prompt ? "copiar prompt" : "copiar ficha";
    copy.addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(body); copy.textContent = "copiado"; }
      catch (e) { copy.textContent = "selecione e copie"; }
    });
    acts.appendChild(copy);
  }
  const links = [["post no X", it.post], ["abrir no Skillry", it.skillry], ["abrir SKILL.md", it.mdUrl], ["estilo no GitHub", it.cat && !it.prompt ? "https://github.com/lemomo-ai/lemo-opuscar/tree/main/styles/" + it.slug : ""]];
  for (const pair of links) {
    if (!pair[1]) continue;
    const a = document.createElement("a");
    a.href = pair[1]; a.target = "_blank"; a.rel = "noopener";
    a.textContent = pair[0];
    acts.appendChild(a);
  }
  if (it.nn) {
    const c = document.createElement("code");
    c.style.cssText = "align-self:center;color:#8a929e;font-size:11.5px";
    c.textContent = "npm run render -- " + it.nn + " --final";
    acts.appendChild(c);
  }

  dlg.showModal();
}

$("#d-close").addEventListener("click", () => dlg.close());
dlg.addEventListener("close", () => { const v = $("#d-video"); v.pause(); v.removeAttribute("src"); });
dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); });

for (const b of document.querySelectorAll("#tabs button")) {
  b.addEventListener("click", () => {
    state.tab = b.dataset.tab;
    state.cat = null; state.tech = null; state.family = null; state.kind = null; state.lcat = null; state.skillRole = null;
    render();
  });
}

let timer = 0;
qEl.addEventListener("input", () => {
  clearTimeout(timer);
  timer = setTimeout(() => { state.q = qEl.value; render(); }, 120);
});

const hash = decodeURIComponent(location.hash.replace(/^#/, ""));
const hashParams = new URLSearchParams(hash.indexOf("=") >= 0 ? hash : "");
const params = new URLSearchParams(location.search);
const wantTab = hashParams.get("tab") || params.get("tab") || (hash && hash.indexOf("=") < 0 ? hash : "");
if (wantTab && SECTIONS[wantTab]) state.tab = wantTab;

render();

const wantCard = hashParams.get("card") || params.get("card");
if (wantCard) {
  const explicit = hashParams.get("tab") || params.get("tab");
  const order = explicit ? [state.tab] : [];
  for (const k of Object.keys(SECTIONS)) if (order.indexOf(k) < 0) order.push(k);
  for (const k of order) {
    const sec = SECTIONS[k];
    if (!sec) continue;
    const it = sec.items().find((o) => o.slug === wantCard || o.id === wantCard);
    if (!it) continue;
    if (state.tab !== k) { state.tab = k; render(); }
    openDialog(it, sec);
    break;
  }
}