"""Monta o projeto HyperFrames V2 do episodio `short_top5_semana`.

Mudancas em relacao a V1 (feedback do usuario):
  - ABERTURA explica "peso aberto" (comparativo animado API x arquivo local);
  - cada item ganha um MECANISMO animado e literal em canvas (camadas, MoE, quantizacao,
    Pixel as Code, anatomia do GGUF) — a pagina oficial vira apenas a tira de evidencia;
  - o "contador" solto virou FICHA TECNICA rotulada + grafico comparativo dos downloads
    (numero sempre com label e comparacao);
  - HUD renomeado ("NUCLEO 00:00", rotulos por item) para nada parecer contador sem sentido.

Regras do contrato:
  - `tl.fromTo()` em tudo que mexe em transform; nada de fade a partir de zero;
  - canvas deterministico dirigido pelo onUpdate de um tween dummy (sem requestAnimationFrame,
    sem Math.random sem semente);
  - avatar so na abertura e no fechamento; `#captions` 1332px (avatar) / 1512px (tela cheia).
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.short_top5.episode import BLOCKS, ITEMS, WEEK_LABEL  # noqa: E402

BASE_DIR = REPO_ROOT / "output" / "2026-11-29" / "short_top5_semana"
HF_DIR = BASE_DIR / "hyperframes"
ASSETS_DIR = HF_DIR / "assets"
COMPS_DIR = HF_DIR / "compositions"
MEDIA_DIR = BASE_DIR / "source_media"
AUDIO_MANIFEST = BASE_DIR / "audio" / "audio_manifest.json"

AV_BAR_TOP = 1488
AV_BAR_H = 432
CANVAS_W = 976
CANVAS_H = 470
FONTS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@600;700;800'
    '&family=JetBrains+Mono:wght@700;800&family=Oswald:wght@500;600;700&display=swap" rel="stylesheet">'
)

DOWNLOAD_ROWS = [
    ("ming", "Ming-Image-0.2", 923),
    ("ernie", "ERNIE-5.5-Flash", 4711),
    ("wemm", "WeMM-Ecom GGUF", 17317),
    ("nemotron", "Nemotron-Labs-Image", 2331),
]
DL_MAX = max(v for _, _, v in DOWNLOAD_ROWS)

# Cadencia de corte: os 4 Shorts do canal cortam a cada 2,5–4,3 s (refs ref_1..ref_4).
# Cada FRASE da narracao vira um beat; frases longas (> 5,2 s) sao quebradas em dois beats.
BEAT_MAX_S = 5.2


def _label_of(text: str, skip: int = 0, take: int = 3) -> str:
    words = [w for w in text.replace("—", " ").split() if w]
    part = words[skip:skip + take]
    lab = " ".join(part).upper()
    return lab[:26]


def _beats(seg: dict, labels: list[str] | None = None, scenes: list[str] | None = None) -> list[dict]:
    """Grade de beats do segmento: uma entrada por frase (quebrada se longa).

    `labels` traz o rotulo curto de cada frase e `scenes` o cenario do canvas:
    quando a frase e dividida em dois beats, os dois podem ter rotulo/cenario proprios
    ("A|B"). O beat carrega a faixa de progresso do cenario dentro da FRASE (u0..u1),
    para a animacao do canvas continuar monotonica dentro da frase.
    """
    out: list[dict] = []
    base = float(seg["start"])
    k = 0
    labels = labels or []
    scenes = scenes or []
    for i, s in enumerate(seg.get("sentences", [])):
        d = float(s["dur"])
        t0 = float(s["start"]) - base
        raw = labels[i] if i < len(labels) else _label_of(s["text"])
        lab_parts = raw.split("|")
        sc_parts = (scenes[i] if i < len(scenes) else "").split("|")
        if d > BEAT_MAX_S:
            mid = round(t0 + d / 2, 2)
            lab1 = lab_parts[0] if lab_parts else _label_of(s["text"], 0, 3)
            lab2 = lab_parts[1] if len(lab_parts) > 1 else _label_of(s["text"], 3, 3)
            sc1 = sc_parts[0] if sc_parts else ""
            sc2 = sc_parts[1] if len(sc_parts) > 1 else sc1
            out.append({"s": round(t0, 2), "e": mid, "k": k, "label": lab1, "scene": sc1, "u0": 0.0, "u1": 0.5})
            # se o cenario muda na metade, o progresso recomeca (0..1) no cenario novo
            u0_2 = 0.0 if sc2 != sc1 else 0.5
            out.append({"s": mid, "e": round(t0 + d, 2), "k": k + 1, "label": lab2, "scene": sc2, "u0": u0_2, "u1": 1.0})
            k += 2
        else:
            out.append({
                "s": round(t0, 2), "e": round(t0 + d, 2), "k": k, "label": lab_parts[0],
                "scene": sc_parts[0] if sc_parts else "", "u0": 0.0, "u1": 1.0,
            })
            k += 1
    return out


def _steps_html(beats: list[dict]) -> str:
    cells = []
    for i, b in enumerate(beats):
        cells.append(f'<div class="step" title="{b["label"]}"><i></i></div>')
    return "".join(cells)


def _copy_if_exists(src: Path, dst: Path) -> None:
    if src.is_file():
        shutil.copy2(src, dst)


def _shared_css() -> str:
    return """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1080px; height: 1920px; overflow: hidden;
    background: transparent; color: #F8FAFC;
    font-family: 'Inter', 'Segoe UI', sans-serif;
  }
  #stage {
    width: 1080px; height: 1920px;
    padding: 152px 52px 436px 52px;
    display: flex; flex-direction: column; justify-content: space-between;
    position: relative; overflow: hidden;
  }
  .kick {
    font-family: 'JetBrains Mono', monospace; font-weight: 800;
    font-size: 17px; letter-spacing: 0.16em; text-transform: uppercase;
  }
  .mono { font-family: 'JetBrains Mono', monospace; }
  .cond { font-family: 'Oswald', sans-serif; font-weight: 700; }
  .plate {
    background: #10141D;
    border: 1.5px solid rgba(148,163,184,0.28);
    border-radius: 14px;
  }
  .seal {
    width: 96px; height: 96px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    background: #0B0E14; border: 2px solid rgba(245,158,11,0.55);
    overflow: hidden; flex: 0 0 auto;
  }
  .seal img { width: 80%; height: 80%; object-fit: contain; }
  .mech-wrap { position: relative; }
  .mech-canvas { position: relative; width: 976px; height: 470px; }
  .hero3d { position: absolute; inset: 0; width: 976px; height: 470px; object-fit: cover;
             z-index: 0; opacity: 0.55; pointer-events: none; will-change: transform; }
  .hero3d-scrim { position: absolute; inset: 0; z-index: 1;
             background: radial-gradient(120% 95% at 32% 42%, rgba(11,14,20,0.34) 0%, rgba(11,14,20,0.90) 76%);
             pointer-events: none; }
  .mech-wrap .mech-top { position: relative; z-index: 2; }
  #mech { position: relative; z-index: 2; }
  .mech-top {
    display: flex; align-items: center; justify-content: space-between; gap: 16px;
    border-left: 5px solid var(--accent);
    padding: 8px 0 8px 14px; margin-bottom: 10px;
  }
  .mech-top .lbl {
    font-family: 'JetBrains Mono', monospace; font-size: 15px; font-weight: 800;
    letter-spacing: 0.18em; color: var(--accent);
  }
  .mech-top .ttl { font-size: 30px; font-weight: 800; color: #F8FAFC; text-align: right; max-width: 660px; line-height: 1.1; }
  #mech { display: block; width: 976px; height: 470px; }
  .specrow { display: flex; gap: 12px; }
  .spec {
    flex: 1 1 0; background: #121722; border: 1.5px solid rgba(148,163,184,0.26);
    border-radius: 12px; padding: 12px 16px;
  }
  .spec .k { font-family: 'JetBrains Mono', monospace; font-size: 14px; font-weight: 800; letter-spacing: 0.12em; color: #94A3B8; }
  .spec .v { font-family: 'Oswald', sans-serif; font-weight: 700; font-size: 34px; line-height: 1.05; color: #F8FAFC; margin-top: 4px; }
  .down { }
  .down-head { display: flex; align-items: baseline; justify-content: space-between; gap: 16px; }
  .down-head .lbl { font-family: 'JetBrains Mono', monospace; font-size: 16px; font-weight: 800; letter-spacing: 0.1em; color: #CBD5E1; }
  .down-head .val { font-family: 'Oswald', sans-serif; font-weight: 700; font-size: 52px; line-height: 0.9; color: #F8FAFC; }
  .rows { margin-top: 12px; display: flex; flex-direction: column; gap: 8px; }
  .rows .nm, .rows .vv { white-space: nowrap; }
  .row { display: flex; align-items: center; gap: 12px; }
  .row .nm { width: 300px; font-family: 'JetBrains Mono', monospace; font-size: 17px; font-weight: 700; color: #CBD5E1; }
  .row.on .nm { color: #F8FAFC; }
  .row .track { flex: 1 1 auto; height: 20px; background: #161B26; border: 1.5px solid rgba(148,163,184,0.24); border-radius: 10px; overflow: hidden; }
  .row .track i { display: block; height: 100%; width: 0%; background: #334155; }
  .row.on .track i { background: var(--accent); }
  .row .vv { width: 110px; text-align: right; font-family: 'JetBrains Mono', monospace; font-size: 17px; font-weight: 800; color: #CBD5E1; }
  .row.on .vv { color: var(--accent); }
  .note { margin-top: 12px; font-size: 19px; font-weight: 600; color: #CBD5E1; }
  .alertband {
    margin-top: 14px; background: rgba(245,158,11,0.14);
    border: 1.5px solid rgba(245,158,11,0.55); border-radius: 12px;
    padding: 12px 16px; font-size: 19px; font-weight: 700; color: #FCD34D;
  }
  .evidence { display: flex; align-items: center; gap: 14px; }
  .steps { display: flex; gap: 6px; margin-top: 12px; }
  .step { flex: 1 1 0; display: flex; align-items: center; min-width: 0; }
  .step i { width: 100%; height: 8px; border-radius: 5px; flex: 1 1 auto;
            background: #232B3A; border: 1.5px solid rgba(148,163,184,0.35); }
  .step.on i { background: var(--accent); border-color: var(--accent); }
  .step.done i { background: rgba(148,163,184,0.55); border-color: rgba(148,163,184,0.55); }
  .evidence .tag {
    font-family: 'JetBrains Mono', monospace; font-size: 14px; font-weight: 800; letter-spacing: 0.1em;
    color: #0B0E14; background: #F59E0B; padding: 6px 10px; border-radius: 8px; flex: 0 0 auto;
  }
  .evidence .shot {
    flex: 1 1 auto; height: 71px; border: 1.5px solid rgba(148,163,184,0.3); border-radius: 10px; overflow: hidden;
  }
  .evidence .shot img { width: 100%; height: 100%; object-fit: cover; object-position: left top; display: block; }
  .ticker {
    height: 58px; display: flex; align-items: center; justify-content: space-between; gap: 16px;
    border-top: 1.5px solid rgba(148,163,184,0.30);
    border-bottom: 1.5px solid rgba(148,163,184,0.30);
    background: #0E121A; padding: 0 16px;
  }
  .ticker-track { display: flex; gap: 22px; white-space: nowrap; overflow: hidden; }
  .ticker-track span { font-family: 'JetBrains Mono', monospace; font-size: 21px; font-weight: 700; color: #E2E8F0; }
  .ticker-track span b { color: #F59E0B; }
  .ticker-badge {
    font-family: 'JetBrains Mono', monospace; font-size: 17px; font-weight: 800;
    color: #0B0E14; background: #F59E0B; padding: 5px 10px; border-radius: 8px; flex: 0 0 auto;
  }
"""


def _rows_html(active_key: str) -> str:
    out = []
    for key, name, val in DOWNLOAD_ROWS:
        pct = 100.0 * val / DL_MAX
        on = " on" if key == active_key else ""
        out.append(
            f'<div class="row{on}"><span class="nm">{name}</span>'
            f'<span class="track"><i data-w="{pct:.1f}"></i></span>'
            f'<span class="vv">{val:,}'.replace(",", ".") + "</span></div>"
        )
    return "".join(out)


def _item_comp(item: dict, dur: float, order: int, beats: list[dict]) -> str:
    accent = item["accent"]
    alert = item.get("alert", False)
    plain_len = len(item["name"].replace(" ", ""))
    name_size = 56 if plain_len <= 24 else (48 if plain_len <= 28 else 42)
    specs = "".join(
        f'<div class="spec"><div class="k">{k}</div><div class="v">{v}</div></div>'
        for k, v in item["specs"]
    )
    if alert:
        down_block = f"""
  <div class="down">
    <div class="down-head">
      <span class="lbl">VARREDURA DE REPOSITORIOS PUBLICOS</span>
      <span class="val" id="cnt">0</span>
    </div>
    <div class="rows" data-layout-ignore="true">
      <div class="row on"><span class="nm">MODELOS MALICIOSOS</span><span class="track"><i data-w="100"></i></span><span class="vv" id="cnt2">0</span></div>
      <div class="row"><span class="nm">DOWNLOADS DOS 5 ARQUIVOS</span><span class="track"><i data-w="27"></i></span><span class="vv">2.428</span></div>
      <div class="row"><span class="nm">REPOSITORIOS VARRIDOS</span><span class="track"><i data-w="100"></i></span><span class="vv">3,27 M</span></div>
    </div>
    <div class="alertband">NAO BAIXE GGUF DE FONTE DESCONHECIDA — E O TEMPLATE DE CHAT PODE VIR ARMADO</div>
  </div>"""
    else:
        down_block = f"""
  <div class="down">
    <div class="down-head">
      <span class="lbl">DOWNLOADS NOS ULTIMOS 30 DIAS</span>
      <span class="val" id="cnt">0</span>
    </div>
    <div class="rows" data-layout-ignore="true">{_rows_html(item['key'])}</div>
    <div class="note">{item['note']}</div>
  </div>"""
    body = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8">{FONTS}<style>{_shared_css()}
  .lead {{ display: flex; align-items: flex-start; justify-content: space-between; gap: 18px; }}
  .lead-left {{ display: flex; gap: 18px; align-items: flex-start; min-width: 0; flex: 1 1 auto; }}
  .rank {{
    font-family: 'Oswald', sans-serif; font-weight: 700; font-size: 96px; line-height: 0.82;
    color: {accent}; text-shadow: 0 0 26px {accent}55;
  }}
  .rank small {{ display: block; font-family: 'JetBrains Mono', monospace; font-size: 18px; letter-spacing: 0.14em; color: #CBD5E1; margin-top: 8px; }}
  .org {{ font-family: 'JetBrains Mono', monospace; font-size: 16px; font-weight: 800; letter-spacing: 0.14em;
          color: {accent}; text-transform: uppercase; margin-bottom: 6px; }}
  .name {{ font-family: 'Oswald', sans-serif; font-weight: 700; font-size: {name_size}px; line-height: 1.04;
           color: #F8FAFC; text-transform: uppercase; overflow-wrap: anywhere; }}
  .lede {{ margin-top: 10px; font-size: 21px; font-weight: 700; color: #CBD5E1; }}
</style></head><body>
<div id="stage" data-composition-id="item_{order}" data-start="0" data-duration="{dur:.3f}" data-width="1080" data-height="1920" style="--accent: {accent};">
  <div class="lead">
    <div class="lead-left">
      <div class="rank">{item['pos']}<small>DE 05</small></div>
      <div>
        <div class="org">{item['org']}</div>
        <div class="name" id="name">{item['name']}</div>
        <div class="lede">{item['lede']}</div>
      </div>
    </div>
    <div class="seal"><img src="../assets/{item['logo']}" alt="logo oficial {item['org']}"/></div>
  </div>

  <div class="mech-wrap">
    <div class="mech-top">
      <span class="lbl" data-layout-ignore="true">COMO FUNCIONA</span>
      <span class="ttl" id="beat-label">{beats[0]['label'] if beats else ''}</span>
    </div>
    <div class="mech-canvas">
      <img class="hero3d" id="hero3d" src="../assets/weights_hero_still.png" alt="matriz 3D de pesos" />
      <div class="hero3d-scrim"></div>
      <canvas id="mech" width="{CANVAS_W}" height="{CANVAS_H}"></canvas>
    </div>
  </div>

  <div class="specrow">{specs}</div>
  <div class="steps" id="steps" data-layout-ignore="true">{_steps_html(beats)}</div>
{down_block}

  <div class="evidence" data-layout-ignore="true">
    <span class="tag">FONTE OFICIAL</span>
    <span class="shot"><img src="../assets/{item['hdr']}" alt="captura oficial de {item['url']}"/></span>
  </div>

  <div class="ticker" data-layout-ignore="true">
    <div class="ticker-track" id="track"><span><b>●</b> {item['url']}</span></div>
    <div class="ticker-badge">OFICIAL</div>
  </div>
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script src="../assets/mech.js"></script>
<script>
  const DUR = {dur:.3f};
  const CFG = {{ accent: '{accent}', beats: {json.dumps(beats, ensure_ascii=False)} }};
  const TARGET = {item['stat']['value']};
  const IS_ALERT = {'true' if alert else 'false'};
  const tl = gsap.timeline({{ paused: true }});
  const cv = document.getElementById('mech');
  const ctx = cv.getContext('2d');
  const cntEl = document.getElementById('cnt');
  const cnt2El = document.getElementById('cnt2');
  const trackEl = document.getElementById('track');
  const bars = Array.from(document.querySelectorAll('.row .track i'));
  const drv = {{ p: 0 }};

  function paint(t) {{
    MECH.paint('{item['mech']}', ctx, {CANVAS_W}, {CANVAS_H}, t, CFG);
    const st = document.querySelectorAll('#steps .step');
    let bi = 0;
    for (let i = 0; i < CFG.beats.length; i++) {{ if (t >= CFG.beats[i].s) bi = i; }}
    for (let i = 0; i < st.length; i++) {{
      st[i].classList.toggle('on', i === bi);
      st[i].classList.toggle('done', i < bi);
    }}
    const bl = document.getElementById('beat-label');
    if (bl && CFG.beats[bi]) bl.textContent = CFG.beats[bi].label;
    const p = Math.max(0, Math.min(1, t / DUR));
    const eased = 1 - Math.pow(1 - p, 3);
    if (cntEl) cntEl.textContent = Math.round(TARGET * eased).toLocaleString('pt-BR');
    if (cnt2El) cnt2El.textContent = '0' + Math.round(5 * eased);
    const mp = t / DUR;
    for (const b of bars) {{
      const w = parseFloat(b.getAttribute('data-w'));
      const k = Math.max(0, Math.min(1, (mp - 0.10) / 0.55));
      b.style.width = (w * (1 - Math.pow(1 - k, 3)) * 100).toFixed(1) + '%';
    }}
    trackEl.style.transform = 'translateX(' + (Math.sin(mp * Math.PI * 2) * 5).toFixed(2) + 'px)';
  }}
  paint(0);
  tl.fromTo('#name', {{ y: 20 }}, {{ y: 0, duration: 0.55, ease: 'expo.out' }}, 0);
  tl.fromTo('.mech-top', {{ x: -18 }}, {{ x: 0, duration: 0.5, ease: 'expo.out' }}, 0.05);
  tl.fromTo('.specrow', {{ y: 22 }}, {{ y: 0, duration: 0.5, ease: 'expo.out' }}, 0.12);
  tl.fromTo('.down', {{ y: 26 }}, {{ y: 0, duration: 0.55, ease: 'expo.out' }}, 0.18);
  tl.fromTo('.evidence', {{ y: 18 }}, {{ y: 0, duration: 0.5, ease: 'expo.out' }}, 0.24);
  tl.fromTo('#hero3d', {{ scale: 1.02, x: -10 }}, {{ scale: 1.10, x: 10, duration: DUR, ease: 'none' }}, 0);
  tl.to(drv, {{ p: 1, duration: DUR, ease: 'none', onUpdate: () => paint(drv.p * DUR) }}, 0);
  window.__timelines = window.__timelines || {{}}; window.__timelines['item_{order}'] = tl;
</script></body></html>"""
    return body


def _definicao_comp(dur: float, beats: list[dict]) -> str:
    teasers = []
    for it in ITEMS:
        rank = it["pos"]
        teasers.append(
            f'<div class="tc"><div class="seal"><img src="../assets/{it["logo"]}" alt="logo {it["org"]}"/></div>'
            f'<div class="tn">{it["name"]}</div><div class="tr">{rank} DE 05</div></div>'
        )
    body = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8">{FONTS}<style>{_shared_css()}
  .kicker {{ font-family: 'JetBrains Mono', monospace; font-size: 20px; font-weight: 800; letter-spacing: 0.16em; color: #F59E0B; }}
  .headline {{ font-family: 'Oswald', sans-serif; font-weight: 700; font-size: 92px; line-height: 1.0;
                text-transform: uppercase; margin-top: 10px; }}
  .headline .w {{ display: inline-block; }}
  .headline .hit {{ color: #FBBF24; text-shadow: 0 0 30px rgba(251,191,36,0.45); }}
  .sub {{ margin-top: 14px; font-size: 25px; font-weight: 700; color: #CBD5E1; max-width: 900px; line-height: 1.32; }}
  .teasers {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; }}
  .tc {{ background: #10141D; border: 1.5px solid rgba(148,163,184,0.26); border-radius: 14px; padding: 14px 10px; text-align: center; }}
  .tc .seal {{ width: 74px; height: 74px; margin: 0 auto 10px; }}
  .tc .tn {{ font-family: 'JetBrains Mono', monospace; font-size: 14px; font-weight: 800; color: #E2E8F0;
             line-height: 1.25; min-height: 44px; overflow-wrap: anywhere; }}
  .tc .tr {{ font-family: 'JetBrains Mono', monospace; font-size: 13px; font-weight: 800; letter-spacing: 0.1em; color: #F59E0B; margin-top: 8px; }}
</style></head><body>
<div id="stage" data-composition-id="ov_01" data-start="0" data-duration="{dur:.3f}" data-width="1080" data-height="1920" style="padding-bottom: 600px;">
  <div>
    <div class="kicker" data-layout-ignore="true">TOP 5 DA SEMANA · {WEEK_LABEL}</div>
    <div class="headline" id="hl">
      <span class="w">O</span> <span class="w">QUE</span> <span class="w">É</span> <span class="w hit">PESO</span> <span class="w hit">ABERTO</span>
    </div>
    <div class="sub" id="sub">Antes da lista, o básico: peso aberto e o modelo de IA com os pesos do treinamento expostos para download. Voce baixa o arquivo e roda na sua maquina.</div>
  </div>

  <div class="mech-wrap">
    <div class="mech-top" style="--accent:#38BDF8;">
      <span class="lbl">FECHADO x ABERTO</span>
      <span class="ttl">PAGAR POR TOKEN OU BAIXAR O ARQUIVO</span>
    </div>
    <div class="mech-canvas">
      <video class="hero3d" id="hero3d" src="../assets/weights_hero.mp4" data-start="0" data-duration="{dur:.3f}" autoplay muted loop playsinline preload="auto"></video>
      <div class="hero3d-scrim"></div>
      <canvas id="mech" width="{CANVAS_W}" height="{CANVAS_H}"></canvas>
    </div>
  </div>

  <div>
    <div class="kicker" style="color:#38BDF8;margin-bottom:12px;">OS CINCO DA SEMANA</div>
    <div class="teasers">{''.join(teasers)}</div>
    <div class="steps" id="steps" style="--accent:#38BDF8;margin-top:16px;">{_steps_html(beats)}</div>
  </div>
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script src="../assets/mech.js"></script>
<script>
  const DUR = {dur:.3f};
  const BEATS = {json.dumps(beats, ensure_ascii=False)};
  const tl = gsap.timeline({{ paused: true }});
  const cv = document.getElementById('mech');
  const ctx = cv.getContext('2d');
  const drv = {{ p: 0 }};
  function paint(t) {{
    MECH.paint('definicao', ctx, {CANVAS_W}, {CANVAS_H}, t, {{ beats: BEATS }});
    const st = document.querySelectorAll('#steps .step');
    let bi = 0;
    for (let i = 0; i < BEATS.length; i++) {{ if (t >= BEATS[i].s) bi = i; }}
    for (let i = 0; i < st.length; i++) {{
      st[i].classList.toggle('on', i === bi);
      st[i].classList.toggle('done', i < bi);
    }}
  }}
  paint(0);
  const words = document.querySelectorAll('#hl .w');
  words.forEach((w, i) => {{ tl.fromTo(w, {{ y: 26 }}, {{ y: 0, duration: 0.5, ease: 'expo.out' }}, 0.05 * i); }});
  tl.fromTo('#sub', {{ y: 20 }}, {{ y: 0, duration: 0.55, ease: 'expo.out' }}, 0.3);
  tl.fromTo('.teasers .tc', {{ y: 24 }}, {{ y: 0, duration: 0.5, ease: 'expo.out', stagger: 0.07 }}, 0.5);
  tl.to(drv, {{ p: 1, duration: DUR, ease: 'none', onUpdate: () => paint(drv.p * DUR) }}, 0);
  window.__timelines = window.__timelines || {{}}; window.__timelines['ov_01'] = tl;
</script></body></html>"""
    return body


def _fechamento_comp(dur: float) -> str:
    rows = "".join(
        f'<div class="lk"><span class="idx">{i+1:02d}</span><span class="tx">{u}</span></div>'
        for i, u in enumerate(LINKS)
    )
    body = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8">{FONTS}<style>{_shared_css()}
  .cta {{ background: linear-gradient(120deg, #1A1408, #121722); border: 2px solid #F59E0B; border-radius: 18px; padding: 22px 26px; }}
  .cta .k {{ font-family: 'JetBrains Mono', monospace; font-size: 17px; font-weight: 800; letter-spacing: 0.16em; color: #FBBF24; }}
  .cta .q {{ font-family: 'Oswald', sans-serif; font-size: 52px; font-weight: 700; line-height: 1.06; color: #F8FAFC; margin-top: 8px; text-transform: uppercase; }}
  /* --- registry HyperFrames: tilt-card (primitiva 3D com parallax) --- */
  .hf-transition-tilt-card {{ position: relative; width: 100%; height: 232px; overflow: hidden;
      border: 2px solid rgba(245,158,11,0.55); border-radius: 26px; transform-style: preserve-3d;
      background: linear-gradient(135deg, #1A1408, #121722 58%, #241505);
      box-shadow: 0 34px 90px rgba(0,0,0,0.55); }}
  .hf-transition-tilt-glow {{ position: absolute; inset: -34%;
      background: radial-gradient(circle at 24% 18%, rgba(245,158,11,0.30), transparent 42%); }}
  .hf-transition-tilt-content {{ position: relative; display: grid; align-content: end; gap: 10px;
      height: 100%; padding: 30px 34px; transform: translateZ(34px); }}
  .hf-transition-tilt-content span {{ color: #FBBF24; font-family: 'JetBrains Mono', monospace; font-size: 17px;
      font-weight: 800; letter-spacing: 0.16em; text-transform: uppercase; }}
  .hf-transition-tilt-content strong {{ max-width: 820px; font-family: 'Oswald', sans-serif; font-size: 50px;
      font-weight: 700; line-height: 1.02; color: #F8FAFC; text-transform: uppercase; }}
  .links {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 10px; }}
  .lk {{ display: flex; align-items: center; gap: 10px; background: #10141D; border: 1.5px solid rgba(148,163,184,0.26);
         border-radius: 10px; padding: 9px 12px; }}
  .lk .idx {{ font-family: 'JetBrains Mono', monospace; font-size: 17px; font-weight: 800; color: #F59E0B; }}
  .lk .tx {{ font-family: 'JetBrains Mono', monospace; font-size: 15px; color: #E2E8F0; overflow: hidden;
             text-overflow: ellipsis; white-space: nowrap; min-width: 0; flex: 1 1 auto; }}
  .cta {{ position: relative; }}
  .stamp {{ position: absolute; right: 16px; top: -24px; z-index: 3; transform: rotate(-6deg); border: 3px solid #F59E0B;
            color: #FCD34D; background: rgba(18,23,34,0.92);
            font-family: 'Oswald', sans-serif; font-size: 26px; font-weight: 700; letter-spacing: 0.06em;
            padding: 7px 14px; border-radius: 10px; }}
</style></head><body>
<div id="stage" data-composition-id="ov_07" data-start="0" data-duration="{dur:.3f}" data-width="1080" data-height="1920" style="padding-bottom: 600px;">
  <div>
    <div class="kick" style="color:#F59E0B;" data-layout-ignore="true">FECHAMENTO · LINKS OFICIAIS NA DESCRICAO</div>
    <div class="cond" style="font-size:62px;line-height:1.02;color:#F8FAFC;margin-top:8px;text-transform:uppercase;">A semana em 5 movimentos</div>
  </div>
  <div class="cta">
    <div class="stamp">REVISTA · {WEEK_LABEL}</div>
    <div class="hf-transition-tilt-card" id="ctacard">
      <div class="hf-transition-tilt-glow" data-layout-ignore="true"></div>
      <div class="hf-transition-tilt-content">
        <span>COMENTE</span>
        <strong>Qual desses pesos abertos voce vai testar primeiro no seu computador?</strong>
      </div>
    </div>
  </div>
  <div class="links">{rows}</div>
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script>
  const DUR = {dur:.3f};
  const tl = gsap.timeline({{ paused: true }});
  tl.fromTo('.cta', {{ y: 26 }}, {{ y: 0, duration: 0.6, ease: 'expo.out' }}, 0);
  tl.fromTo('#ctacard', {{ rotateX: 8, rotateY: -12, scale: 0.94 }}, {{ rotateX: 0, rotateY: 0, scale: 1, duration: 0.8, ease: 'expo.out' }}, 0.15);
  tl.to('#ctacard', {{ rotateY: 7, rotateX: -4, duration: 1.7, ease: 'sine.inOut', yoyo: true, repeat: 1 }}, 1.05);
  tl.fromTo('.lk', {{ y: 14 }}, {{ y: 0, duration: 0.45, ease: 'expo.out', stagger: 0.06 }}, 0.25);
  tl.fromTo('.stamp', {{ scale: 1.4, rotation: -14 }}, {{ scale: 1, rotation: -6, duration: 0.5, ease: 'back.out(1.5)' }}, 0.4);
  window.__timelines = window.__timelines || {{}}; window.__timelines['ov_07'] = tl;
</script></body></html>"""
    return body


LINKS = [
    "inclusionAI/Ming-Image-0.2-Design",
    "baidu/ERNIE-5.5-Flash-Preview",
    "tencent/WeMM-Ecom-35B-A3B-GGUF",
    "nvidia/Nemotron-Labs-Image-30B-A3B",
    "malspark.com/blog/malicious-gguf",
    "github.com/Root0ne/gguf-radar",
]


def _root_html(manifest: dict, av1_end: float, av2_start: float) -> str:
    total = float(manifest["total_duration"])
    segs = manifest["segments"]
    caps = [{"s": s["start"], "e": s["end"], "t": s.get("caption") or s["text"]} for s in segs]
    labels = [
        "DEFINICAO", "TOP 1 · MING", "TOP 2 · ERNIE", "TOP 3 · WEMM",
        "TOP 4 · NEMOTRON", "ALERTA · GGUF", "CTA",
    ]
    hud = []
    for i, s in enumerate(segs):
        e = segs[i + 1]["start"] if i + 1 < len(segs) else total
        hud.append({"s": s["start"], "e": e, "lbl": labels[i] if i < len(labels) else "CTA"})
    core_start = segs[1]["start"]
    core_end = segs[6]["end"]
    comps = []
    for i, s in enumerate(segs):
        start = s["start"]
        end = segs[i + 1]["start"] if i + 1 < len(segs) else total
        comps.append({"id": f"ov_{i+1:02d}", "start": start, "dur": end - start})
    body = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8">{FONTS}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0B0E14; color: #F8FAFC; font-family: 'Inter', sans-serif; }}
  #bg {{ position:absolute; inset:0; z-index:1;
        background:
          radial-gradient(1100px 620px at 18% 12%, rgba(56,189,248,0.10), transparent 62%),
          radial-gradient(900px 560px at 88% 84%, rgba(245,158,11,0.10), transparent 60%),
          radial-gradient(circle, rgba(245,158,11,0.10) 1.4px, transparent 1.5px) 0 0 / 7px 7px; }}
  #hud {{ position:absolute; top:44px; left:52px; right:52px; height:74px; z-index:40;
          display:flex; align-items:center; justify-content:space-between; }}
  #hud-brand {{ background:#F59E0B; color:#0B0E14; font-family:'JetBrains Mono',monospace; font-size:26px;
                font-weight:800; padding:9px 16px; border-radius:10px; letter-spacing:.04em; }}
  #hud-right {{ display:flex; align-items:center; gap:12px; }}
  #hud-counter {{ background:#10141D; border:2px solid rgba(245,158,11,0.55); color:#F8FAFC;
                  font-family:'JetBrains Mono',monospace; font-size:26px; font-weight:800; padding:8px 14px; border-radius:10px; }}
  #hud-clock {{ background:#0B0E14; border:2px solid rgba(148,163,184,0.42); color:#F59E0B;
                font-family:'JetBrains Mono',monospace; font-size:26px; font-weight:800; padding:8px 12px; border-radius:10px; }}
  #corebar {{ position:absolute; top:126px; left:52px; right:52px; height:10px; z-index:40; display:flex; gap:6px; }}
  #corebar i {{ flex:1; background:#161B26; border:1.5px solid rgba(148,163,184,0.26); border-radius:6px; overflow:hidden; }}
  #corebar i b {{ display:block; height:100%; width:0%; background:#F59E0B; }}
  .ov {{ position:absolute; inset:0; width:1080px; height:1920px; z-index:15; }}
  .av-bar {{ position:absolute; left:0; top:{AV_BAR_TOP}px; width:1080px; height:{AV_BAR_H}px; object-fit:cover; }}
  #av-seg-01, #av-seg-02 {{ z-index:27; }}
  #av-hold-01, #av-hold {{ z-index:28; }}
  #av-divider {{ position:absolute; left:0; top:1485px; width:1080px; height:4px; z-index:30;
                 background:linear-gradient(90deg,#38BDF8,#F59E0B,#A855F7); opacity:0; }}
  #captions {{ position:absolute; left:52px; right:52px; top:1512px; z-index:35; display:flex; justify-content:center; }}
  #cap-box {{ background:rgba(11,14,20,0.94); border:2px solid rgba(245,158,11,0.6); border-radius:14px;
              padding:11px 20px; max-width:976px; text-align:center; }}
  #cap-text {{ font-size:28px; font-weight:800; line-height:1.24; color:#F8FAFC; }}
  #storyrail {{ position:absolute; left:52px; right:52px; top:1652px; z-index:15; }}
  #storyrail .rl {{ font-family:'JetBrains Mono',monospace; font-size:15px; font-weight:800;
                    letter-spacing:.14em; color:#475569; margin-bottom:8px; }}
  #storyrail .ritems {{ display:flex; gap:8px; }}
  #storyrail .ritem {{ flex:1 1 0; display:flex; align-items:center; gap:7px; padding:9px 10px;
                       border-radius:9px; border:1.5px solid rgba(148,163,184,0.22); background:#0D1117; }}
  #storyrail .ritem i {{ width:9px; height:9px; border-radius:50%; background:#334155; flex:0 0 auto; }}
  #storyrail .ritem span {{ font-family:'JetBrains Mono',monospace; font-size:13px; font-weight:800;
                            color:#64748B; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
  #storyrail .ritem.on {{ border-color:rgba(245,158,11,0.6); background:#121722; }}
  #storyrail .ritem.on i {{ background:#F59E0B; }}
  #storyrail .ritem.on span {{ color:#F8FAFC; }}
</style></head><body>
<div id="root" data-composition-id="root" data-start="0" data-duration="{total:.3f}" data-width="1080" data-height="1920" style="position:relative;width:1080px;height:1920px;">
  <div id="bg"></div>
  <div id="hud" data-layout-ignore="true">
    <div id="hud-brand">TOP 5 DA SEMANA</div>
    <div id="hud-right">
      <div id="hud-clock">NUCLEO 00:00</div>
      <div id="hud-counter">DEFINICAO</div>
    </div>
  </div>
  <div id="corebar" data-layout-ignore="true"></div>

{"".join(f'<div id="{c["id"]}" class="ov clip" data-composition-src="compositions/{c["id"]}.html" data-composition-id="{c["id"]}" data-start="{c["start"]:.3f}" data-duration="{c["dur"]:.3f}"></div>' for c in comps)}

<video id="av-seg-01" class="av-bar" src="assets/avatar_seg_01_centered.mp4" data-start="0" data-duration="{av1_end:.3f}" data-media-start="0" muted playsinline></video>
<video id="av-hold-01" class="av-bar" src="assets/avatar_hold_bar_centered.mp4" data-start="{max(0.0, av1_end - 0.08):.3f}" data-duration="0.240" data-media-start="0" muted playsinline></video>
<video id="av-seg-02" class="av-bar" src="assets/avatar_seg_02_calm_centered.mp4" data-start="{av2_start:.3f}" data-duration="{total - av2_start:.3f}" data-media-start="0" muted playsinline></video>
<video id="av-hold" class="av-bar" src="assets/avatar_hold_bar_centered.mp4" data-start="{total - 0.25:.3f}" data-duration="0.300" data-media-start="0" muted playsinline></video>
<div id="av-divider"></div>

<div id="storyrail" data-layout-ignore="true">
  <div class="rl">OS CINCO DESTA SEMANA</div>
  <div class="ritems">
    <div class="ritem" data-k="ming"><i></i><span>MING-IMAGE</span></div>
    <div class="ritem" data-k="ernie"><i></i><span>ERNIE-5.5</span></div>
    <div class="ritem" data-k="wemm"><i></i><span>WEMM-ECOM</span></div>
    <div class="ritem" data-k="nemotron"><i></i><span>NEMOTRON</span></div>
    <div class="ritem" data-k="radar"><i></i><span>ALERTA GGUF</span></div>
  </div>
</div>
<div id="captions"><div id="cap-box"><span id="cap-text"></span></div></div>
<audio id="main-audio" src="assets/final_top5.wav" data-start="0" data-duration="{total:.3f}"></audio>
</div>

<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script>
  const DUR = {total:.3f};
  const AV1_END = {av1_end:.3f};
  const AV2_START = {av2_start:.3f};
  const CORE_START = {core_start:.3f};
  const CORE_END = {core_end:.3f};
  const CAPS = {json.dumps(caps, ensure_ascii=False)};
  const HUD = {json.dumps(hud, ensure_ascii=False)};
  const RAIL_KEY = [[], 'ming', 'ernie', 'wemm', 'nemotron', 'radar', []];
  const capEl = document.getElementById('captions');
  const capTxt = document.getElementById('cap-text');
  const hudCnt = document.getElementById('hud-counter');
  const hudClock = document.getElementById('hud-clock');
  const avDiv = document.getElementById('av-divider');
  const corebar = document.getElementById('corebar');
  for (let i = 0; i < 5; i++) {{
    const el = document.createElement('i');
    el.innerHTML = '<b></b>';
    corebar.appendChild(el);
  }}
  const barFills = Array.from(corebar.querySelectorAll('b'));

  function fmt(t) {{
    const m = Math.floor(t / 60).toString().padStart(2, '0');
    const s = Math.floor(t % 60).toString().padStart(2, '0');
    return m + ':' + s;
  }}

  function syncUI(t) {{
    const avActive = (t <= AV1_END + 0.14) || (t >= AV2_START - 0.02);
    avDiv.style.opacity = avActive ? '1' : '0';
    capEl.style.top = avActive ? '1332px' : '1512px';

    for (const h of HUD) {{ if (t >= h.s && t < h.e) {{ hudCnt.textContent = h.lbl; break; }} }}

    const coreT = Math.max(0, Math.min(CORE_END - CORE_START, t - CORE_START));
    hudClock.textContent = 'NUCLEO ' + fmt(coreT);
    const per = (CORE_END - CORE_START) / 5;
    for (let i = 0; i < 5; i++) {{
      const p = Math.max(0, Math.min(1, (coreT - i * per) / per));
      barFills[i].style.width = (p * 100).toFixed(1) + '%';
    }}

    let cur = null;
    for (const c of CAPS) {{ if (t >= c.s && t <= c.e + 0.35) {{ cur = c; break; }} }}
    if (!cur) cur = CAPS[CAPS.length - 1];
    let text = cur.t;
    const words = text.split(' ');
    const frac = Math.max(0, Math.min(0.995, (t - cur.s) / Math.max(0.6, cur.e - cur.s)));
    if (words.length > 8) {{
      const per2 = Math.ceil(words.length / 8);
      const chunk = Math.floor(frac * per2) * 8;
      text = words.slice(chunk, chunk + 8).join(' ');
    }}
    capTxt.textContent = text;

    const rail = document.querySelectorAll('#storyrail .ritem');
    let segIdx = 0;
    for (let i = 0; i < CAPS.length; i++) {{ if (t >= CAPS[i].s) segIdx = i; }}
    const activeKey = RAIL_KEY[segIdx] || '';
    for (let i = 0; i < rail.length; i++) {{
      rail[i].classList.toggle('on', rail[i].getAttribute('data-k') === activeKey);
    }}
  }}
  syncUI(0);
  const tl = gsap.timeline({{ paused: true }});
  tl.to({{ p: 0 }}, {{ p: 1, duration: DUR, ease: 'none', onUpdate: () => syncUI(tl.time()) }}, 0);
  window.__timelines = window.__timelines || {{}}; window.__timelines['root'] = tl;
</script></body></html>"""
    return body


def main() -> int:
    manifest = json.loads(AUDIO_MANIFEST.read_text(encoding="utf-8"))
    segs = manifest["segments"]
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    COMPS_DIR.mkdir(parents=True, exist_ok=True)

    _copy_if_exists(BASE_DIR / "audio" / "final_top5.wav", ASSETS_DIR / "final_top5.wav")
    _copy_if_exists(BASE_DIR / "blender" / "weights_hero.mp4", ASSETS_DIR / "weights_hero.mp4")
    _copy_if_exists(BASE_DIR / "blender" / "weights_hero_still.png", ASSETS_DIR / "weights_hero_still.png")
    for item in ITEMS:
        _copy_if_exists(MEDIA_DIR / item["logo"], ASSETS_DIR / item["logo"])
        _copy_if_exists(MEDIA_DIR / item["hdr"], ASSETS_DIR / item["hdr"])
        _copy_if_exists(MEDIA_DIR / item["card"], ASSETS_DIR / item["card"])
    for av in (
        "avatar_seg_01_centered.mp4", "avatar_seg_02_calm_centered.mp4",
        "avatar_hold_bar_centered.mp4",
    ):
        _copy_if_exists(BASE_DIR / "avatar_out" / av, ASSETS_DIR / av)

    (COMPS_DIR / "ov_01.html").write_text(
        _definicao_comp(segs[1]["start"], _beats(segs[0], BLOCKS[0].get("labels"), BLOCKS[0].get("scenes"))), encoding="utf-8")
    for i in range(5):
        item = ITEMS[i]
        start = segs[i + 1]["start"]
        end = segs[i + 2]["start"] if i + 2 < len(segs) else segs[-1]["end"]
        (COMPS_DIR / f"ov_{i+2:02d}.html").write_text(
            _item_comp(item, end - start, i + 1,
                       _beats(segs[i + 1], BLOCKS[i + 1].get("labels"), BLOCKS[i + 1].get("scenes"))), encoding="utf-8"
        )
    (COMPS_DIR / "ov_07.html").write_text(
        _fechamento_comp(float(manifest["total_duration"]) - segs[6]["start"]), encoding="utf-8"
    )

    av1_end = segs[0]["end"]
    av2_start = segs[6]["start"]
    (HF_DIR / "index.html").write_text(
        _root_html(manifest, av1_end=av1_end, av2_start=av2_start), encoding="utf-8"
    )
    print(f"[OK] HyperFrames V2 `led-press-ticker` -> {HF_DIR}", flush=True)
    print(f"     total={manifest['total_duration']:.3f}s | avatar 0-{av1_end:.3f}s / {av2_start:.3f}-{manifest['total_duration']:.3f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
