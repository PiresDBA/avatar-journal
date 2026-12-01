"""Bespoke HyperFrames generator for Short 02: Meta + Princeton Visual Reasoning (Style: ipad-sketch + telestrator)."""

from __future__ import annotations

import html
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
SHORT_DIR = REPO_ROOT / "output" / "2026-11-26" / "short_02_ter_visual_reasoning"
SRC_MEDIA = SHORT_DIR / "source_media"
HF_DIR = SHORT_DIR / "hyperframes"
ASSETS_DIR = HF_DIR / "assets"
COMP_DIR = HF_DIR / "compositions"
OUT_MP4 = SHORT_DIR / "final_short_02_ter_visual_reasoning.mp4"
NPX_EXE = r"C:\Program Files\nodejs\npx.cmd"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.batch_6days.specs import SHORTS_6DAYS  # noqa: E402


def link_or_copy(src: Path, dst: Path) -> None:
    if not src.is_file():
        raise FileNotFoundError(f"Missing required asset: {src}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        dst.unlink()
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def format_caption_html(chunks: list[tuple[str, bool]]) -> str:
    return "".join(f'<span class="cap-hl">{html.escape(t)}</span>' if hl else html.escape(t) for t, hl in chunks)


def split_caption_cues(raw_chunks: list[tuple[str, bool]], t0: float, t1: float) -> list[tuple[float, float, str]]:
    total_len = sum(len(t) for t, _ in raw_chunks)
    if total_len <= 86 or len(raw_chunks) < 3:
        return [(t0, t1, format_caption_html(raw_chunks))]
    acc, best_idx, best_dist, target = 0, None, 10**9, total_len * 0.5
    for i, (txt, _) in enumerate(raw_chunks):
        if i > 0 and acc >= 28 and txt and txt[0].isupper():
            d = abs(acc - target)
            if d < best_dist:
                best_dist, best_idx = d, i
        acc += len(txt)
    if best_idx is None:
        best_idx = max(1, len(raw_chunks) // 2)
    left, right = raw_chunks[:best_idx], raw_chunks[best_idx:]
    wl, wr = max(1, sum(len(t) for t, _ in left)), max(1, sum(len(t) for t, _ in right))
    t_mid = round(t0 + (t1 - t0) * (wl / (wl + wr)), 3)
    return [(t0, t_mid, format_caption_html(left)), (t_mid, t1, format_caption_html(right))]


SHARED_HEAD = """  <meta charset="UTF-8" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Caveat:wght@700&family=Inter:wght@600;700;800&family=JetBrains+Mono:wght@600;700;800&display=swap" rel="stylesheet" />
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: 1080px; height: 1920px; overflow: hidden; background: transparent; font-family: Inter, sans-serif; }
    #root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #14161D; }
    canvas.stage-cv { position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 2; }
    .hdr-plate {
      position: absolute; left: 48px; right: 48px; top: 146px; z-index: 6;
      background: #1C1E26; border: 2px solid #F1C04F; border-left: 8px solid #DC6A4C;
      border-radius: 14px; padding: 14px 22px; display: flex; justify-content: space-between; align-items: center; gap: 14px;
      box-shadow: 0 12px 30px rgba(0,0,0,0.58);
    }
    .hdr-copy { flex: 1; min-width: 0; }
    .hdr-kicker { font-family: "JetBrains Mono", monospace; font-size: 17px; font-weight: 800; color: #F1C04F; letter-spacing: 0.06em; }
    .hdr-title { font-family: Inter, sans-serif; font-size: 38px; font-weight: 800; line-height: 1.08; color: #F8FAFC; }
    .hdr-sub { margin-top: 4px; font-size: 19px; font-weight: 600; color: #CBD5E1; }
    .logo-row { display: flex; align-items: center; gap: 8px; }
    .logo-pill { display: inline-flex; align-items: center; gap: 6px; padding: 5px 10px; border-radius: 8px; background: #FFFFFF; border: 1.5px solid #CBD5E1; font-family: "JetBrains Mono", monospace; font-size: 13px; font-weight: 800; color: #0F172A; }
    .logo-pill img { height: 22px; width: auto; display: block; }
    .glass-stage { perspective: 1400px; pointer-events: none; }
    .glass-blade {
      position: relative; overflow: hidden; border-radius: 16px; padding: 10px 12px;
      background: linear-gradient(145deg, rgba(243,234,219,0.28), rgba(24,27,36,0.88) 58%, rgba(16,18,24,0.94));
      border: 1.5px solid rgba(241,192,79,0.55); box-shadow: 0 24px 48px rgba(0,0,0,0.75);
      transform-style: preserve-3d;
    }
    .glass-bar { display: flex; justify-content: space-between; align-items: center; background: #12141C; border-radius: 8px; padding: 6px 12px; margin-bottom: 8px; font-family: "JetBrains Mono", monospace; font-size: 15px; font-weight: 800; color: #F8FAFC; border: 1px solid rgba(241,192,79,0.35); }
    .glass-sheen { position: absolute; top: -40%; bottom: -40%; width: 22%; left: -30%; pointer-events: none; z-index: 8; background: linear-gradient(105deg, transparent 0%, rgba(255,255,255,0.32) 50%, transparent 100%); }
    .cutout-wrap { position: relative; border-radius: 8px; overflow: hidden; background: #FFFFFF; }
    .cutout-wrap img { width: 100%; height: auto; display: block; }
    .hl-stroke { position: absolute; border-radius: 4px; transform-origin: left center; mix-blend-mode: multiply; pointer-events: none; z-index: 5; }
  </style>"""


def build_ov_01(dur: float) -> str:
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
{SHARED_HEAD}
  <style>
    #ipad-frame {{
      position: absolute; left: 52px; top: 298px; width: 976px; height: 874px; border-radius: 28px;
      background: linear-gradient(155deg, #2C303A 0%, #14171F 60%, #1E222B 100%);
      border: 3px solid #64748B; padding: 18px 20px; z-index: 4;
      box-shadow: 0 24px 50px rgba(0,0,0,0.75), inset 0 1px 0 rgba(255,255,255,0.22);
    }}
    .ipad-top {{ display: flex; justify-content: space-between; align-items: center; color: #CBD5E1; font-family: "JetBrains Mono", monospace; font-size: 15px; font-weight: 800; margin-bottom: 10px; }}
    .sketch-sheet {{ background: #F3EADB; border-radius: 14px; padding: 18px; height: 780px; border: 2px solid #D6C7B2; display: flex; flex-direction: column; justify-content: space-between; }}
    .sketch-note {{ font-family: "Caveat", cursive; font-size: 40px; font-weight: 700; color: #43362E; line-height: 1.05; }}
    .fig-card {{ background: #FFFFFF; border: 2px solid #43362E; border-radius: 10px; padding: 10px; box-shadow: 6px 6px 0 rgba(67,54,46,0.18); }}
    .fig-card img {{ width: 100%; height: auto; display: block; border-radius: 6px; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_01" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">TER · RADAR DE PESQUISA · arXiv:2611.34935</div>
        <div class="hdr-title">Pedir Para IA Desenhar Piorou?</div>
        <div class="hdr-sub">Princeton University &amp; Meta AI testam 13 pares VLM + Gerador</div>
      </div>
      <div class="logo-row">
        <div class="logo-pill"><img src="../assets/logo_princeton.svg" alt="Princeton" /></div>
        <div class="logo-pill"><img src="../assets/logo_meta.svg" alt="Meta" /></div>
      </div>
    </div>
    <div id="ipad-frame">
      <div class="ipad-top"><span>RETINA SKETCHPAD · EXPERIMENTS 2611.34935</span><span style="color:#F1C04F;">STYLUS AO VIVO</span></div>
      <div class="sketch-sheet">
        <div>
          <div style="display:inline-block;background:#F1C04F;padding:3px 14px;border-radius:6px;font-family:'JetBrains Mono',monospace;font-size:17px;font-weight:800;color:#43362E;">HIPÓTESE: "PENSAR EM IMAGENS" AJUDA O VLM?</div>
          <div class="sketch-note" style="margin-top:8px;">Ideia parecia genial... mas os pixels gerados distorcem a cena real:</div>
        </div>
        <div class="fig-card"><img src="../assets/paper_fig1-24a.png" alt="Figure 1 stool color error" /></div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;">
          <div style="background:#FFF8EC;border:2px solid #43362E;border-radius:10px;padding:12px;">
            <div style="font-family:'JetBrains Mono',monospace;font-size:16px;font-weight:800;color:#065F46;">✓ VERDADE NA FOTO REAL</div>
            <div class="sketch-note" style="font-size:34px;">Banquinho AZUL</div>
          </div>
          <div style="background:#FEE2E2;border:2px solid #DC6A4C;border-radius:10px;padding:12px;">
            <div style="font-family:'JetBrains Mono',monospace;font-size:16px;font-weight:800;color:#7F1D1D;">✗ RASCUNHO GERADO</div>
            <div class="sketch-note" style="font-size:34px;color:#991B1B;">Gerou BRANCO → errou!</div>
          </div>
        </div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    function draw(t) {{
      ctx.fillStyle = "#14161D"; ctx.fillRect(0, 0, 1080, 1920);
      ctx.strokeStyle = "rgba(241,192,79,0.08)"; ctx.lineWidth = 1;
      for (let x = 52; x <= 1028; x += 64) {{ ctx.beginPath(); ctx.moveTo(x, 280); ctx.lineTo(x, 1200); ctx.stroke(); }}
    }}
    draw(0);
    const tl = gsap.timeline({{ paused: true }});
    tl.to({{}}, {{ duration: DUR, onUpdate: () => draw(tl.time()) }}, 0);
    window.__timelines = window.__timelines || {{}};
    window.__timelines["ov_01"] = tl;
  </script>
</body>
</html>
"""


def build_ov_02(dur: float) -> str:
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
{SHARED_HEAD}
  <style>
    #paper-stage {{ position: absolute; left: 52px; top: 300px; width: 976px; z-index: 6; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_02" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">02 · PRINCETON &amp; META AI · 13 PARES VLM + GERADOR</div>
        <div class="hdr-title">Média Caiu -3,7 p.p. em 9 de 10 Tarefas</div>
        <div class="hdr-sub">Recorte oficial arXiv:2611.34935 + gráfico empírico por tarefa</div>
      </div>
      <div class="logo-row">
        <div class="logo-pill"><img src="../assets/logo_arxiv.svg" alt="arXiv" /></div>
        <div class="logo-pill"><img src="../assets/logo_meta.svg" alt="Meta" /></div>
      </div>
    </div>
    <div id="paper-stage" class="glass-stage">
      <div id="paper-blade" class="glass-blade">
        <div class="glass-bar">
          <span>arxiv.org/abs/2611.34935 · PREPRINT OFICIAL (25/11/2026)</span>
          <span style="color:#F1C04F;">MARCAÇÃO DO PAPER</span>
        </div>
        <div class="cutout-wrap">
          <img src="../assets/site_arxiv_2611.png" alt="arXiv 2611.34935" />
          <div id="hl-avg" class="hl-stroke" style="left:31.5%;top:26.5%;width:46.5%;height:4.2%;background:rgba(241,192,79,0.62);"></div>
          <div id="hl-vstar" class="hl-stroke" style="left:53.5%;top:31.0%;width:11.0%;height:4.2%;background:rgba(220,106,76,0.58);"></div>
        </div>
        <div id="sheen-02" class="glass-sheen"></div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const blade = document.getElementById("paper-blade"), sheen = document.getElementById("sheen-02");
    const hl1 = document.getElementById("hl-avg"), hl2 = document.getElementById("hl-vstar");
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    const TASKS = [
      ["VSTAR (Espacial)", -10.47, "#EF4444"], ["ChartQAPro", -6.2, "#DC6A4C"], ["MathVista", -5.3, "#DC6A4C"],
      ["MMStar", -4.1, "#F59E0B"], ["MÉDIA 10 TAREFAS", -3.7, "#F1C04F"], ["Blink / Visão", -2.9, "#F59E0B"], ["ERQA (Base)", -4.3, "#DC6A4C"]
    ];
    function draw(t) {{
      ctx.fillStyle = "#14161D"; ctx.fillRect(0, 0, 1080, 1920);
      blade.style.transform = `translateY(${{(Math.sin(t * 1.6) * 4).toFixed(1)}}px) rotateX(2.1deg) rotateY(${{(Math.sin(t * 0.85) * 3.0).toFixed(2)}}deg)`;
      sheen.style.left = (((t * 0.32) % 1.8) * 100 - 35).toFixed(1) + "%";
      hl1.style.transform = `scaleX(${{smoothstep(1.2, 3.8, t).toFixed(3)}})`;
      hl2.style.transform = `scaleX(${{smoothstep(4.2, 6.2, t).toFixed(3)}})`;

      // Lower Sketchpad Analysis Board (y=935..1470)
      const bx = 52, by = 932, bw = 976, bh = 538;
      ctx.fillStyle = "#F3EADB"; rr(bx, by, bw, bh, 18); ctx.fill();
      ctx.strokeStyle = "#43362E"; ctx.lineWidth = 3; ctx.stroke();
      ctx.fillStyle = "#43362E"; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("DESVIO DE ACURÁCIA COM RASCUNHO VISUAL (13 PARES · 9/10 TAREFAS CAÍRAM)", bx + 26, by + 38);
      const zeroX = bx + 780;
      ctx.strokeStyle = "#43362E"; ctx.lineWidth = 2; ctx.setLineDash([6, 5]);
      ctx.beginPath(); ctx.moveTo(zeroX, by + 62); ctx.lineTo(zeroX, by + bh - 30); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = "#43362E"; ctx.font = "700 15px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText("0,0 BASE", zeroX, by + 56);

      TASKS.forEach(([lbl, val, col], i) => {{
        const y = by + 76 + i * 62, p = smoothstep(0.6 + i * 0.35, 2.2 + i * 0.35, t);
        const w = Math.abs(val) * 34 * p;
        ctx.fillStyle = "#43362E"; ctx.font = "800 19px Inter, sans-serif"; ctx.textAlign = "left"; ctx.fillText(lbl, bx + 28, y + 30);
        ctx.fillStyle = col; rr(zeroX - w, y + 6, Math.max(4, w), 36, 6); ctx.fill();
        ctx.strokeStyle = "#43362E"; ctx.lineWidth = 1.5; ctx.stroke();
        ctx.fillStyle = "#991B1B"; ctx.font = "800 19px 'JetBrains Mono', monospace"; ctx.textAlign = "right";
        ctx.fillText(`${{val.toFixed(val === -10.47 ? 2 : 1)}} pts`, zeroX - w - 12, y + 30);
      }});
      // Animated stylus dot riding the active bar
      const idx = Math.min(TASKS.length - 1, Math.floor((t * 0.9) % TASKS.length));
      const sy = by + 100 + idx * 62;
      ctx.fillStyle = "#DC6A4C"; ctx.beginPath(); ctx.arc(zeroX + 42, sy, 10, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#43362E"; ctx.font = "700 26px 'Caveat', cursive"; ctx.textAlign = "left"; ctx.fillText("← ruído visual!", zeroX + 58, sy + 8);
    }}
    draw(0);
    const tl = gsap.timeline({{ paused: true }});
    tl.to({{}}, {{ duration: DUR, onUpdate: () => draw(tl.time()) }}, 0);
    window.__timelines = window.__timelines || {{}};
    window.__timelines["ov_02"] = tl;
  </script>
</body>
</html>
"""


def build_ov_03(dur: float) -> str:
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
{SHARED_HEAD}
  <style>
    #ipad-demo {{
      position: absolute; left: 52px; top: 300px; width: 976px; height: 420px; border-radius: 24px;
      background: linear-gradient(155deg, #2C303A 0%, #14171F 60%, #1E222B 100%);
      border: 3px solid #64748B; padding: 12px 18px; z-index: 5;
      box-shadow: 0 22px 44px rgba(0,0,0,0.78);
    }}
    .pad-hdr {{ display: flex; justify-content: space-between; font-family: "JetBrains Mono", monospace; font-size: 14px; font-weight: 800; color: #F1C04F; margin-bottom: 8px; }}
    .pad-screen {{ background: #FFFFFF; border-radius: 12px; padding: 14px; height: 342px; display: flex; flex-direction: column; justify-content: space-around; border: 2px solid #43362E; }}
    .pad-screen img {{ width: 100%; height: auto; max-height: 220px; object-fit: contain; display: block; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_03" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">03 · UNIFICADOS (BAGEL / JANUS-PRO) vs. EXCEÇÃO ERQA</div>
        <div class="hdr-title">VSTAR -10,47 pts vs. ERQA +3 Após 10 Edições</div>
        <div class="hdr-sub">Mesmo modelos nativos unificados caíram em 8 de 10 benchmarks</div>
      </div>
      <div class="logo-pill"><img src="../assets/logo_princeton.svg" alt="Princeton" /><span>STUDY</span></div>
    </div>
    <div id="ipad-demo">
      <div class="pad-hdr"><span>FLUXO ITERATIVO DO PAPER (FIG. 2 · arXiv:2611.34935)</span><span>MULTI-TURN LOOP</span></div>
      <div class="pad-screen">
        <img src="../assets/paper_fig2-D.png" alt="Paper multi-turn visual loop" />
        <div style="font-family:'JetBrains Mono',monospace;font-size:17px;font-weight:800;color:#43362E;text-align:center;">
          1 rascunho distorce a cor/geometria → 10 edições seguidas foram necessárias para +3 pts no ERQA
        </div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#14161D"; ctx.fillRect(0, 0, 1080, 1920);
      const bx = 52, by = 740, bw = 976, bh = 730;
      ctx.fillStyle = "#F3EADB"; rr(bx, by, bw, bh, 20); ctx.fill();
      ctx.strokeStyle = "#43362E"; ctx.lineWidth = 3; ctx.stroke();

      // Top comparison cards: VSTAR, BAGEL/Janus-Pro, ChartQAPro/MathVista
      const cards = [
        ["VSTAR", "-10,47 pts", "Pior queda na amostra", "#DC2626", "#FEE2E2"],
        ["BAGEL & JANUS-PRO", "-8 de 10 tarefas", "Modelos unificados também caíram", "#B45309", "#FEF3C7"],
        ["CHARTQAPRO & MATHVISTA", "Abaixo da base", "Sem geração superou com desenho", "#991B1B", "#FFE4E6"],
      ];
      cards.forEach(([ttl, big, sub, fg, bgc], i) => {{
        const cy = by + 26 + i * 130, p = smoothstep(0.2 + i * 0.6, 1.0 + i * 0.6, t);
        ctx.save(); ctx.globalAlpha = 0.25 + 0.75 * p;
        ctx.fillStyle = bgc; rr(bx + 26, cy, bw - 52, 112, 12); ctx.fill();
        ctx.strokeStyle = fg; ctx.lineWidth = 2.5; ctx.stroke();
        ctx.fillStyle = "#43362E"; ctx.font = "800 23px 'JetBrains Mono', monospace"; ctx.textAlign = "left"; ctx.fillText(ttl, bx + 48, cy + 42);
        ctx.fillStyle = "#43362E"; ctx.font = "600 19px Inter, sans-serif"; ctx.fillText(sub, bx + 48, cy + 82);
        ctx.fillStyle = fg; ctx.font = "800 32px 'JetBrains Mono', monospace"; ctx.textAlign = "right"; ctx.fillText(big, bx + bw - 48, cy + 68);
        ctx.restore();
      }});

      // Bottom ERQA 10-Edits Progression Curve (y=1175..1445)
      const gx = bx + 26, gy = by + 424, gw = bw - 52, gh = 280;
      ctx.fillStyle = "#161922"; rr(gx, gy, gw, gh, 14); ctx.fill();
      ctx.strokeStyle = "#10B981"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = "#10B981"; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("ÚNICA EXCEÇÃO: ERQA APÓS 10 EDIÇÕES SEGUIDAS (+3,0 PTS)", gx + 24, gy + 36);
      const pts = [-4.3, -3.1, -2.2, -1.4, -0.5, 0.2, 0.9, 1.5, 2.1, 2.6, 3.0];
      const prog = smoothstep(3.0, 9.5, t), zeroY = gy + 150;
      ctx.strokeStyle = "rgba(255,255,255,0.22)"; ctx.setLineDash([6, 5]); ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(gx + 40, zeroY); ctx.lineTo(gx + gw - 40, zeroY); ctx.stroke(); ctx.setLineDash([]);
      const maxIdx = Math.max(1, Math.floor(prog * 10));
      ctx.strokeStyle = "#10B981"; ctx.lineWidth = 5; ctx.beginPath();
      for (let k = 0; k <= maxIdx; k++) {{
        const px = gx + 55 + (k / 10) * (gw - 110), py = zeroY - pts[k] * 22;
        if (k === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }}
      ctx.stroke();
      for (let k = 0; k <= maxIdx; k++) {{
        const px = gx + 55 + (k / 10) * (gw - 110), py = zeroY - pts[k] * 22;
        ctx.fillStyle = pts[k] >= 0 ? "#10B981" : "#DC6A4C"; ctx.beginPath(); ctx.arc(px, py, 7, 0, Math.PI * 2); ctx.fill();
        if (k % 2 === 0 || k === 10) {{ ctx.fillStyle = "#CBD5E1"; ctx.font = "700 14px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText("Ed." + k, px, gy + gh - 18); }}
      }}
    }}
    draw(0);
    const tl = gsap.timeline({{ paused: true }});
    tl.to({{}}, {{ duration: DUR, onUpdate: () => draw(tl.time()) }}, 0);
    window.__timelines = window.__timelines || {{}};
    window.__timelines["ov_03"] = tl;
  </script>
</body>
</html>
"""


def build_ov_04(dur: float) -> str:
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
{SHARED_HEAD}
  <style>
    #cta-pill {{ position: absolute; left: 52px; right: 52px; top: 1084px; height: 74px; background: #1C1E26; border: 2.5px solid #F1C04F; border-radius: 999px; display: flex; align-items: center; justify-content: center; font-family: "JetBrains Mono", monospace; font-size: 22px; font-weight: 800; color: #F1C04F; z-index: 6; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_04" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">PREPRINT arXiv:2611.34935 NA DESCRIÇÃO</div>
        <div class="hdr-title">Texto vs. Rascunho Visual em VLMs</div>
        <div class="hdr-sub">Princeton &amp; Meta mostram que pixels gerados ainda atrapalham</div>
      </div>
      <div class="logo-row">
        <div class="logo-pill"><img src="../assets/logo_arxiv.svg" alt="arXiv" /></div>
        <div class="logo-pill"><img src="../assets/logo_meta.svg" alt="Meta" /></div>
      </div>
    </div>
    <div id="cta-pill">E VOCÊ: JÁ USOU RASCUNHO VISUAL COM VLMS?</div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#14161D"; ctx.fillRect(0, 0, 1080, 1920);
      const bx = 52, by = 312, bw = 976, bh = 744;
      ctx.fillStyle = "#F3EADB"; rr(bx, by, bw, bh, 22); ctx.fill();
      ctx.strokeStyle = "#43362E"; ctx.lineWidth = 3; ctx.stroke();
      ctx.fillStyle = "#43362E"; ctx.font = "800 22px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("VEREDITO EMPÍRICO DO PAPER · 25/11/2026", bx + 32, by + 44);
      const stats = [
        ["-3,7 p.p.", "Queda média em 9/10 tarefas", "#DC6A4C"],
        ["-10,47", "Queda máxima no VSTAR", "#EF4444"],
        ["13 PARES", "VLMs + geradores avaliados", "#43362E"],
        ["+3,0 pts", "Só ERQA após 10 edições", "#10B981"],
      ];
      stats.forEach(([val, lbl, col], i) => {{
        const x = bx + 30 + (i % 2) * 468, y = by + 76 + Math.floor(i / 2) * 316, pulse = 1 + 0.03 * Math.sin(t * 4 + i);
        ctx.fillStyle = "#FFFFFF"; rr(x, y, 446, 290, 14); ctx.fill();
        ctx.strokeStyle = col; ctx.lineWidth = 3; ctx.stroke();
        ctx.save(); ctx.translate(x + 223, y + 135); ctx.scale(pulse, pulse);
        ctx.fillStyle = col; ctx.font = "800 72px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText(val, 0, 0); ctx.restore();
        ctx.fillStyle = "#43362E"; ctx.font = "700 22px Inter, sans-serif"; ctx.textAlign = "center"; ctx.fillText(lbl, x + 223, y + 220);
      }});
    }}
    draw(0);
    const tl = gsap.timeline({{ paused: true }});
    tl.to({{}}, {{ duration: DUR, onUpdate: () => draw(tl.time()) }}, 0);
    window.__timelines = window.__timelines || {{}};
    window.__timelines["ov_04"] = tl;
  </script>
</body>
</html>
"""


def build_root_index(spec: dict, timings: dict) -> str:
    total_dur = float(timings["total_duration"])
    segs = timings["segments"]
    s0_end = float(segs[1]["start"])
    s1_t0, s1_end = s0_end, float(segs[2]["start"])
    s2_t0, s2_end = s1_end, float(segs[3]["start"])
    s3_t0 = s2_end
    s0_dur, s1_dur, s2_dur, s3_dur = round(s0_end, 3), round(s1_end - s1_t0, 3), round(s2_end - s2_t0, 3), round(total_dur - s3_t0, 3)

    av_hold1_start = round(max(0.0, s0_dur - 0.08), 3)
    av_hold1_dur = 0.25
    av_seg2_dur = round(float(segs[3]["end"]) - s3_t0, 3)
    av_hold2_start = round(s3_t0 + max(0.2, av_seg2_dur - 0.08), 3)
    av_hold2_dur = round(max(0.18, total_dur - av_hold2_start), 3)

    seg_windows = [(0.0, s0_end), (s1_t0, s1_end), (s2_t0, s2_end), (s3_t0, total_dur)]
    cues = []
    for idx, (wt0, wt1) in enumerate(seg_windows):
        sc = spec["scenes"][idx]
        for ct0, ct1, cap_html in split_caption_cues(spec["captions"][idx], wt0, wt1):
            cues.append({"t0": round(ct0, 3), "t1": round(ct1, 3), "lbl": sc["lbl"], "col": sc["col"], "cap": cap_html})
    cues[0]["t0"], cues[-1]["t1"] = 0.0, round(total_dur + 0.1, 3)
    cuts = [round(s1_t0, 3), round(s2_t0, 3), round(s3_t0, 3)]
    acc1, acc2, bg = "#F1C04F", "#DC6A4C", "#14161D"

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <title>{html.escape(spec["title"])}</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@700;800&family=JetBrains+Mono:wght@700;800&display=swap" rel="stylesheet" />
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {bg}; font-family: Inter, sans-serif; }}
    #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: {bg}; }}
    #root > div[data-composition-src] {{ position: absolute; inset: 0; }}
    #stories-hud {{ position: absolute; top: 34px; left: 48px; right: 48px; z-index: 40; display: flex; flex-direction: column; gap: 12px; pointer-events: none; }}
    #stories-track {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }}
    .st-seg {{ height: 8px; border-radius: 99px; background: rgba(241, 192, 79, 0.25); overflow: hidden; }}
    .st-fill {{ height: 100%; width: 100%; background: {acc1}; transform-origin: left center; }}
    #hud-meta {{ display: flex; justify-content: space-between; align-items: center; }}
    .brand-plate {{ padding: 8px 22px; background: {acc1}; color: #14161D; border-left: 6px solid {acc2}; font-family: "JetBrains Mono", monospace; font-size: 20px; font-weight: 800; transform: skewX(-10deg); }}
    .brand-plate > span {{ display: inline-block; transform: skewX(10deg); }}
    .hud-pill {{ padding: 8px 18px; border-radius: 10px; background: #1C1E26; border: 1.5px solid {acc1}; color: #F8FAFC; font-family: "JetBrains Mono", monospace; font-size: 18px; font-weight: 800; }}
    #wipe-band {{ position: absolute; inset: 0; z-index: 36; pointer-events: none; overflow: hidden; }}
    #wipe-strip {{ position: absolute; top: 0; bottom: 0; left: 0; width: 84px; display: flex; }}
    #av-divider {{ position: absolute; left: 0; top: 1341px; width: 1080px; height: 4px; background: {acc1}; z-index: 30; pointer-events: none; }}
    #captions {{ position: absolute; left: 44px; right: 44px; top: 1188px; z-index: 42; display: flex; justify-content: center; pointer-events: none; }}
    .cap-box {{ display: flex; align-items: center; gap: 18px; background: rgba(20, 22, 29, 0.95); border: 2px solid {acc1}; border-radius: 16px; padding: 14px 24px; color: #F8FAFC; font-size: 32px; font-weight: 800; line-height: 1.22; text-align: center; }}
    .cap-hl {{ color: {acc1}; }}
    .vp-bars {{ display: flex; align-items: flex-end; gap: 4px; height: 28px; flex-shrink: 0; }}
    .vp-b {{ width: 5px; height: 28px; border-radius: 3px; background: {acc1}; transform-origin: bottom center; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="root" data-width="1080" data-height="1920" data-fps="30" data-duration="{total_dur:.3f}">
    <audio id="audio-mix" data-media="audio" src="assets/final_mix.wav" data-start="0"></audio>
    <div id="host-01" data-composition-id="ov_01" data-composition-src="compositions/ov_01.html" data-start="0" data-duration="{s0_dur:.3f}" style="z-index:11;"></div>
    <div id="host-02" data-composition-id="ov_02" data-composition-src="compositions/ov_02.html" data-start="{s1_t0:.3f}" data-duration="{s1_dur:.3f}" style="z-index:13;"></div>
    <div id="host-03" data-composition-id="ov_03" data-composition-src="compositions/ov_03.html" data-start="{s2_t0:.3f}" data-duration="{s2_dur:.3f}" style="z-index:15;"></div>
    <div id="host-04" data-composition-id="ov_04" data-composition-src="compositions/ov_04.html" data-start="{s3_t0:.3f}" data-duration="{s3_dur:.3f}" style="z-index:17;"></div>
    <video id="av-seg-01" data-media="video" src="assets/avatar_seg_01.mp4" data-start="0" data-duration="{s0_dur:.3f}" data-media-start="0" muted playsinline style="position:absolute;left:0;top:1344px;width:1080px;height:576px;object-fit:cover;z-index:27;pointer-events:none;"></video>
    <video id="av-hold-01" data-media="video" src="assets/avatar_hold_bar.mp4" data-start="{av_hold1_start:.3f}" data-duration="{av_hold1_dur:.3f}" data-media-start="0" muted playsinline style="position:absolute;left:0;top:1344px;width:1080px;height:576px;object-fit:cover;z-index:28;pointer-events:none;"></video>
    <video id="av-seg-02" data-media="video" src="assets/avatar_seg_02.mp4" data-start="{s3_t0:.3f}" data-duration="{av_seg2_dur:.3f}" data-media-start="0" muted playsinline style="position:absolute;left:0;top:1344px;width:1080px;height:576px;object-fit:cover;z-index:27;pointer-events:none;"></video>
    <video id="av-hold" data-media="video" src="assets/avatar_hold_bar.mp4" data-start="{av_hold2_start:.3f}" data-duration="{av_hold2_dur:.3f}" data-media-start="0" muted playsinline style="position:absolute;left:0;top:1344px;width:1080px;height:576px;object-fit:cover;z-index:28;pointer-events:none;"></video>
    <div id="av-divider"></div>
    <div id="wipe-band"><div id="wipe-strip"><div style="width:64px;height:100%;background:{acc1};"></div><div style="width:6px;height:100%;background:{bg};"></div><div style="width:14px;height:100%;background:{acc2};"></div></div></div>
    <div id="stories-hud">
      <div id="stories-track"><div class="st-seg"><div class="st-fill" id="sf-1"></div></div><div class="st-seg"><div class="st-fill" id="sf-2"></div></div><div class="st-seg"><div class="st-fill" id="sf-3"></div></div><div class="st-seg"><div class="st-fill" id="sf-4"></div></div></div>
      <div id="hud-meta"><div class="brand-plate"><span>{html.escape(spec["hud_brand"])}</span></div><span class="hud-pill" id="hud-counter">{html.escape(spec["scenes"][0]["lbl"])}</span></div>
    </div>
    <div id="captions"><div class="cap-box"><div class="vp-bars"><div class="vp-b" id="vp-1"></div><div class="vp-b" id="vp-2"></div><div class="vp-b" id="vp-3"></div><div class="vp-b" id="vp-4"></div><div class="vp-b" id="vp-5"></div></div><div id="cap-text"></div></div></div>
  </div>
  <script>
    const cuts = {json.dumps(cuts)}, cues = {json.dumps(cues, ensure_ascii=False)};
    const segBounds = {json.dumps([[round(t0, 3), round(t1, 3), acc1] for (t0, t1) in seg_windows])};
    const S0_END = {s0_dur:.3f}, S3_START = {s3_t0:.3f};
    const counterEl = document.getElementById("hud-counter"), capWrap = document.getElementById("captions"), capEl = document.getElementById("cap-text"), avDiv = document.getElementById("av-divider"), wipeEl = document.getElementById("wipe-strip");
    const fills = Array.from({{ length: 4 }}, (_, i) => document.getElementById("sf-" + (i + 1)));
    const vpBars = Array.from({{ length: 5 }}, (_, i) => document.getElementById("vp-" + (i + 1)));
    const tl = gsap.timeline({{ paused: true }});
    gsap.set(wipeEl, {{ x: -160 }});
    for (const tc of cuts) tl.fromTo(wipeEl, {{ x: -140 }}, {{ x: 1140, duration: 0.22, ease: "power2.inOut", immediateRender: false }}, Math.max(0, tc - 0.11));
    function updateHUD(t) {{
      const cue = cues.find(c => t >= c.t0 && t < c.t1) || cues[cues.length - 1];
      if (counterEl.textContent !== cue.lbl) counterEl.textContent = cue.lbl;
      if (capEl.innerHTML !== cue.cap) capEl.innerHTML = cue.cap;
      const avActive = (t < S0_END) || (t >= S3_START);
      capWrap.style.top = avActive ? "1188px" : "1512px";
      avDiv.style.opacity = avActive ? "1" : "0";
      for (let i = 0; i < 4; i++) {{
        const [b0, b1, bCol] = segBounds[i];
        fills[i].style.transform = "scaleX(" + (t >= b1 ? 1 : (t > b0 ? (t - b0) / (b1 - b0) : 0)).toFixed(4) + ")";
        fills[i].style.background = bCol;
      }}
      for (let k = 0; k < 5; k++) vpBars[k].style.transform = "scaleY(" + (0.25 + 0.72 * Math.abs(Math.sin(t * 11.5 + k * 1.35))).toFixed(3) + ")";
    }}
    updateHUD(0);
    tl.to({{}}, {{ duration: {total_dur:.3f}, onUpdate: () => updateHUD(tl.time()) }}, 0);
    window.__timelines = window.__timelines || {{}};
    window.__timelines["root"] = tl;
  </script>
</body>
</html>
"""


def main() -> int:
    spec = next(s for s in SHORTS_6DAYS if s["slug"] == "short_02_ter_visual_reasoning")
    timings = json.loads((SHORT_DIR / "audio" / "timings.json").read_text(encoding="utf-8"))
    segs = timings["segments"]
    total_dur = float(timings["total_duration"])

    if HF_DIR.exists():
        shutil.rmtree(HF_DIR)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    COMP_DIR.mkdir(parents=True, exist_ok=True)

    link_or_copy(SHORT_DIR / "audio" / "final_mix.wav", ASSETS_DIR / "final_mix.wav")
    for av in ("avatar_seg_01.mp4", "avatar_seg_02.mp4", "avatar_hold_bar.mp4"):
        link_or_copy(SHORT_DIR / "avatar_out" / av, ASSETS_DIR / av)
    for asset in ("site_arxiv_2611.png", "paper_fig1-24a.png", "paper_fig2-D.png", "logo_arxiv.svg", "logo_meta.svg", "logo_princeton.svg"):
        link_or_copy(SRC_MEDIA / asset, ASSETS_DIR / asset)

    durs = [
        round(float(segs[1]["start"]), 3),
        round(float(segs[2]["start"]) - float(segs[1]["start"]), 3),
        round(float(segs[3]["start"]) - float(segs[2]["start"]), 3),
        round(total_dur - float(segs[3]["start"]), 3),
    ]
    (COMP_DIR / "ov_01.html").write_text(build_ov_01(durs[0]), encoding="utf-8")
    (COMP_DIR / "ov_02.html").write_text(build_ov_02(durs[1]), encoding="utf-8")
    (COMP_DIR / "ov_03.html").write_text(build_ov_03(durs[2]), encoding="utf-8")
    (COMP_DIR / "ov_04.html").write_text(build_ov_04(durs[3]), encoding="utf-8")
    (HF_DIR / "index.html").write_text(build_root_index(spec, timings), encoding="utf-8")
    print(f"[OK] Built Short 02 HyperFrames project -> {HF_DIR}", flush=True)

    if "--render" in sys.argv:
        os.environ["PATH"] = r"D:\Utilitarios\ffmpeg\bin;" + os.environ.get("PATH", "")
        for gate in (
            [NPX_EXE, "-y", "hyperframes", "lint", "--json"],
            [NPX_EXE, "-y", "hyperframes", "validate", "--json"],
            [NPX_EXE, "-y", "hyperframes", "render", "--strict", "--output", str(OUT_MP4)],
        ):
            subprocess.run(gate, cwd=str(HF_DIR), check=True)
        print(f"[OK] Rendered Short 02 -> {OUT_MP4}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
