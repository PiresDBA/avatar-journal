"""Bespoke HyperFrames generator for Short 06 (World Models 3D Physics + MEMO 4D + Embodied Security).

Reuses ONLY the verified PT-BR mix (`audio/final_mix.wav`), `audio/timings.json`, and
V17C Avatar clips (`avatar_out/avatar_seg_01.mp4`, `avatar_seg_02.mp4`, `avatar_hold_bar.mp4`).
"""

from __future__ import annotations

import html
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
SHORT_DIR = REPO_ROOT / "output" / "2026-11-26" / "short_06_dom_world_models"
SRC_MEDIA = SHORT_DIR / "source_media"
HF_DIR = SHORT_DIR / "hyperframes"
ASSETS_DIR = HF_DIR / "assets"
COMP_DIR = HF_DIR / "compositions"
OUT_MP4 = SHORT_DIR / "final_short_06_dom_world_models.mp4"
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
    parts = []
    for txt, hl in chunks:
        esc = html.escape(txt)
        parts.append(f'<span class="cap-hl">{esc}</span>' if hl else esc)
    return "".join(parts)


def split_caption_cues(raw_chunks: list[tuple[str, bool]], t0: float, t1: float) -> list[tuple[float, float, str]]:
    total_len = sum(len(t) for t, _ in raw_chunks)
    if total_len <= 92 or len(raw_chunks) < 3:
        return [(t0, t1, format_caption_html(raw_chunks))]
    acc = 0
    best_idx = None
    best_dist = 10**9
    target = total_len * 0.5
    for i, (txt, _) in enumerate(raw_chunks):
        if i > 0 and acc >= 32 and txt and txt[0].isupper():
            dist = abs(acc - target)
            if dist < best_dist:
                best_dist = dist
                best_idx = i
        acc += len(txt)
    if best_idx is None:
        best_idx = max(1, len(raw_chunks) // 2)
    left, right = raw_chunks[:best_idx], raw_chunks[best_idx:]
    w_left = max(1, sum(len(t) for t, _ in left))
    w_right = max(1, sum(len(t) for t, _ in right))
    t_mid = round(t0 + (t1 - t0) * (w_left / (w_left + w_right)), 3)
    return [(t0, t_mid, format_caption_html(left)), (t_mid, t1, format_caption_html(right))]


SHARED_HEAD = """  <meta charset="UTF-8" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800&family=Inter:wght@600;700;800&family=JetBrains+Mono:wght@500;700;800&display=swap" rel="stylesheet" />
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: 1080px; height: 1920px; overflow: hidden; background: transparent; font-family: Inter, system-ui, sans-serif; }
    #root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #05080A; }
    .hdr-plate {
      position: absolute; left: 48px; right: 48px; top: 146px;
      background: #080E12; border: 1.5px solid #2A4F42; border-left: 6px solid #FFB347;
      border-radius: 14px; padding: 14px 22px; z-index: 6;
      box-shadow: 0 12px 30px rgba(0, 0, 0, 0.55);
      display: flex; justify-content: space-between; align-items: center; gap: 16px;
    }
    .hdr-copy { flex: 1; min-width: 0; }
    .hdr-kicker {
      font-family: "JetBrains Mono", monospace; font-size: 18px; font-weight: 800;
      letter-spacing: 0.08em; color: #FFB347; text-transform: uppercase; margin-bottom: 4px;
    }
    .hdr-title {
      font-family: "Barlow Condensed", sans-serif; font-size: 46px; font-weight: 800;
      line-height: 1.04; color: #E2F3DC; letter-spacing: 0.01em;
    }
    .hdr-sub {
      margin-top: 4px; font-family: Inter, sans-serif; font-size: 20px; font-weight: 600; color: #C2D4C8;
    }
    .logo-pill {
      display: inline-flex; align-items: center; gap: 7px; padding: 3px 10px; border-radius: 7px;
      background: #FFFFFF; border: 1.5px solid rgba(255, 255, 255, 0.85);
      color: #0F172A; font-family: "JetBrains Mono", monospace; font-size: 13px; font-weight: 800;
    }
    .logo-pill.dark { background: #0C181C; border-color: #5C9A7A; color: #FFB347; }
    .logo-pill img { height: 22px; width: auto; display: block; }
    canvas.stage-cv { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 2; }
    .glass-stage { perspective: 1400px; pointer-events: none; }
    .glass-blade {
      position: relative; overflow: hidden; border-radius: 16px; padding: 10px 12px;
      background: linear-gradient(145deg, rgba(226, 243, 220, 0.22), rgba(14, 28, 34, 0.78) 55%, rgba(8, 14, 18, 0.90));
      border: 1.5px solid rgba(226, 243, 220, 0.48);
      box-shadow: 0 24px 48px rgba(0, 0, 0, 0.72), 0 0 0 1px rgba(131, 196, 149, 0.25) inset;
      transform-style: preserve-3d; transform-origin: center center;
    }
    .glass-bar {
      display: flex; justify-content: space-between; align-items: center;
      background: rgba(8, 14, 18, 0.92); border-radius: 8px; padding: 5px 12px; margin-bottom: 8px;
      font-family: "JetBrains Mono", monospace; font-size: 15px; font-weight: 800; color: #E2F3DC;
      border: 1px solid rgba(131, 196, 149, 0.35);
    }
    .glass-sheen {
      position: absolute; top: -40%; bottom: -40%; width: 22%; left: -30%; pointer-events: none; z-index: 8;
      background: linear-gradient(105deg, transparent 0%, rgba(255, 255, 255, 0.32) 50%, transparent 100%);
    }
    .cutout-wrap { position: relative; border-radius: 8px; overflow: hidden; background: #FFFFFF; }
    .cutout-wrap img { width: 100%; height: auto; display: block; }
    .hl-stroke {
      position: absolute; border-radius: 4px; transform-origin: left center;
      mix-blend-mode: multiply; pointer-events: none; z-index: 4;
    }
  </style>"""


def build_ov_01(dur: float) -> str:
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
{SHARED_HEAD}
</head>
<body>
  <div id="root" data-composition-id="ov_01" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">DOM · VISÃO DO FUTURO · EVOLUÇÃO DA IA</div>
        <div class="hdr-title">Do Chat e Vídeo 2D Para a Física Real 3D</div>
        <div class="hdr-sub">Para onde converge a pesquisa além dos modelos de texto e pixel</div>
      </div>
      <div class="logo-pill"><img src="../assets/logo_arxiv.svg" alt="arXiv" /></div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    let seed = 42061;
    function rnd() {{ seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }}
    const CLOUD = Array.from({{ length: 420 }}, () => {{
      const gx = (rnd() - 0.5) * 2.0, gz = (rnd() - 0.5) * 2.0;
      const ridge = Math.exp(-((gx - 0.25) ** 2 + (gz + 0.1) ** 2) * 3.5) * 0.55;
      const mound = Math.exp(-((gx + 0.45) ** 2 + (gz - 0.35) ** 2) * 5.0) * 0.38;
      const y = 0.04 * Math.sin(gx * 5) * Math.cos(gz * 5) + ridge + mound;
      return {{ x: gx, y, z: gz, h: Math.min(1, (y + 0.05) / 0.62) }};
    }});
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    const hCol = h => h < 0.33 ? "#1F3F35" : (h < 0.68 ? "#5C9A7A" : "#E2F3DC");

    function draw(t) {{
      ctx.fillStyle = "#05080A"; ctx.fillRect(0, 0, 1080, 1920);
      ctx.strokeStyle = "rgba(92, 154, 122, 0.13)"; ctx.lineWidth = 1;
      for (let x = 60; x <= 1020; x += 60) {{ ctx.beginPath(); ctx.moveTo(x, 290); ctx.lineTo(x, 1180); ctx.stroke(); }}
      for (let y = 300; y <= 1160; y += 60) {{ ctx.beginPath(); ctx.moveTo(48, y); ctx.lineTo(1032, y); ctx.stroke(); }}

      const phaseIdx = t < 2.15 ? 0 : (t < 4.05 ? 1 : 2);
      const steps = ["1. CHAT · TEXTO 1D", "2. VÍDEO · PIXELS 2D", "3. MUNDO 3D · FÍSICA"];
      for (let i = 0; i < 3; i++) {{
        const sx = 54 + i * 330, act = i === phaseIdx, done = i < phaseIdx;
        ctx.fillStyle = act ? "#12231D" : "#080E12"; rr(sx, 298, 312, 46, 8); ctx.fill();
        ctx.strokeStyle = act ? "#FFB347" : (done ? "#5C9A7A" : "#213830"); ctx.lineWidth = act ? 2.5 : 1.5; ctx.stroke();
        ctx.fillStyle = act ? "#FFB347" : (done ? "#83C495" : "#8FA99B");
        ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
        ctx.fillText(steps[i], sx + 156, 327);
      }}

      const scan1 = smoothstep(1.95, 2.55, t), scan2 = smoothstep(3.80, 4.45, t);
      const boxX = 56, boxY = 368, boxW = 968, boxH = 770;
      const split1X = boxX + boxW * (1 - scan1), split2X = boxX + boxW * (1 - scan2);

      if (scan1 < 1) {{
        ctx.save(); ctx.beginPath(); ctx.rect(boxX, boxY, Math.max(0, split1X - boxX), boxH); ctx.clip();
        ctx.fillStyle = "#091015"; rr(boxX, boxY, boxW, boxH, 16); ctx.fill();
        ctx.strokeStyle = "#315346"; ctx.lineWidth = 2; ctx.stroke();
        ctx.fillStyle = "#0D171E"; rr(boxX + 16, boxY + 16, boxW - 32, 48, 8); ctx.fill();
        ctx.fillStyle = "#83C495"; ctx.font = "700 19px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
        ctx.fillText("TERMINAL LLM · CONTEXTO 1D DE TOKENS", boxX + 36, boxY + 46);
        ctx.fillStyle = "#12212A"; rr(boxX + 44, boxY + 98, 760, 108, 12); ctx.fill();
        ctx.strokeStyle = "#5C9A7A"; ctx.lineWidth = 1.5; ctx.stroke();
        ctx.fillStyle = "#FFB347"; ctx.font = "800 20px 'JetBrains Mono', monospace";
        ctx.fillText("USUÁRIO >", boxX + 68, boxY + 136);
        const promptTxt = "Preveja a colisão deste braço com a caixa na mesa.";
        ctx.fillStyle = "#E2F3DC"; ctx.font = "700 25px Inter, sans-serif";
        ctx.fillText(promptTxt.slice(0, Math.floor(clamp01(t / 1.1) * promptTxt.length)), boxX + 68, boxY + 178);
        ctx.fillStyle = "#0D151B"; rr(boxX + 96, boxY + 236, 832, 310, 12); ctx.fill();
        ctx.strokeStyle = "#2A4A3E"; ctx.lineWidth = 1.5; ctx.stroke();
        ctx.fillStyle = "#83C495"; ctx.font = "800 20px 'JetBrains Mono', monospace";
        ctx.fillText("IA TEXTO (SEM SIMULAÇÃO FÍSICA):", boxX + 122, boxY + 276);
        const lines = [
          "token[01..12]: 'Provavelmente o braço toca a caixa...'",
          "token[13..24]: 'sem coordenadas (x,y,z), massa ou atrito'",
          "token[25..36]: 'apenas texto probabilístico em sequência 1D'",
        ];
        for (let k = 0; k < 3; k++) {{
          const rv = smoothstep(0.35 + k * 0.35, 0.8 + k * 0.35, t);
          ctx.fillStyle = `rgba(200, 214, 205, ${{0.2 + 0.8 * rv}})`;
          ctx.font = "600 20px 'JetBrains Mono', monospace";
          ctx.fillText(lines[k], boxX + 122, boxY + 336 + k * 56);
        }}
        for (let b = 0; b < 14; b++) {{
          ctx.fillStyle = `rgba(92, 154, 122, ${{(t * 8) % 14 > b ? 1 : 0.25}})`;
          rr(boxX + 60 + b * 61, boxY + 600, 48, 86, 6); ctx.fill();
        }}
        ctx.fillStyle = "#FFB347"; ctx.font = "800 22px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
        ctx.fillText("LIMITAÇÃO: SÓ TOKENS 1D · ZERO GEOMETRIA", boxX + boxW / 2, boxY + 730);
        ctx.restore();
      }}

      if (scan1 > 0 && scan2 < 1) {{
        ctx.save(); ctx.beginPath();
        const l2x = Math.max(boxX, split1X);
        ctx.rect(l2x, boxY, Math.max(0, split2X - l2x), boxH); ctx.clip();
        ctx.fillStyle = "#081016"; rr(boxX, boxY, boxW, boxH, 16); ctx.fill();
        ctx.strokeStyle = "#5C9A7A"; ctx.lineWidth = 2; ctx.stroke();
        ctx.fillStyle = "#0E1A22"; rr(boxX + 36, boxY + 36, boxW - 72, 430, 12); ctx.fill();
        ctx.strokeStyle = "#3B6454"; ctx.lineWidth = 1.5; ctx.stroke();
        const vt = t - 2.0, gx = boxX + 180 + Math.sin(vt * 2.8) * 140;
        ctx.fillStyle = "#19303D"; ctx.fillRect(boxX + 90, boxY + 360, boxW - 180, 14);
        ctx.beginPath(); ctx.arc(gx + 300, boxY + 360 + Math.sin(vt * 5) * 42, 46, 0, Math.PI * 2);
        ctx.fillStyle = "rgba(251, 113, 133, 0.85)"; ctx.fill();
        ctx.strokeStyle = "#FDA4AF"; ctx.lineWidth = 3; ctx.stroke();
        ctx.fillStyle = "#FDA4AF"; ctx.font = "800 22px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
        ctx.fillText("VÍDEO 2D BONITO · MAS OBJETO ATRAVESSA O PISO ✗", boxX + 64, boxY + 88);
        for (let f = 0; f < 6; f++) {{
          const fx = boxX + 36 + f * 152, sel = f === Math.floor((t * 4) % 6);
          ctx.fillStyle = sel ? "#19332A" : "#0D171C"; rr(fx, boxY + 500, 136, 110, 8); ctx.fill();
          ctx.strokeStyle = sel ? "#FFB347" : "#2A473B"; ctx.lineWidth = 2; ctx.stroke();
          ctx.fillStyle = "#C8B38C"; ctx.font = "700 18px 'JetBrains Mono', monospace";
          ctx.fillText("F_0" + (f + 1), fx + 44, boxY + 562);
        }}
        ctx.fillStyle = "#FFB347"; ctx.font = "800 23px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
        ctx.fillText("SOU PIXEL 2D: NÃO SEI MASSA, GRAVIDADE OU CONTATO", boxX + boxW / 2, boxY + 695);
        ctx.restore();
      }}

      if (scan2 > 0) {{
        ctx.save(); ctx.beginPath(); ctx.rect(split2X, boxY, Math.max(0, boxX + boxW - split2X), boxH); ctx.clip();
        ctx.fillStyle = "#060B0E"; rr(boxX, boxY, boxW, boxH, 16); ctx.fill();
        ctx.strokeStyle = "#5C9A7A"; ctx.lineWidth = 2; ctx.stroke();
        const p3 = smoothstep(3.9, 4.9, t), yaw = -0.55 + (t - 4.0) * 0.28;
        const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(0.42), sp = Math.sin(0.42);
        const proj = (x, y, z) => {{
          const rx = x * cy - z * sy, rz0 = x * sy + z * cy;
          const ry = y * cp - rz0 * sp, rz = y * sp + rz0 * cp + 3.1, s = 540 / rz;
          return {{ sx: boxX + boxW * 0.5 + rx * s, sy: boxY + boxH * 0.56 - ry * s, sc: s }};
        }};
        ctx.strokeStyle = "rgba(92, 154, 122, 0.35)"; ctx.lineWidth = 1.3;
        for (let g = -1.0; g <= 1.001; g += 0.25) {{
          const a = proj(g, 0, -1), b = proj(g, 0, 1), c = proj(-1, 0, g), d = proj(1, 0, g);
          ctx.beginPath(); ctx.moveTo(a.sx, a.sy); ctx.lineTo(b.sx, b.sy); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(c.sx, c.sy); ctx.lineTo(d.sx, d.sy); ctx.stroke();
        }}
        for (const pt of CLOUD) {{
          const p = proj(pt.x, pt.y * p3, pt.z);
          ctx.fillStyle = hCol(pt.h); ctx.beginPath(); ctx.arc(p.sx, p.sy, 2.8, 0, Math.PI * 2); ctx.fill();
        }}
        const bt = Math.max(0, t - 4.15), cyc = bt % 2.4, bx3 = -0.7 + (bt / 2.8) * 1.1;
        const calcY = c => c < 1.1 ? Math.max(0.11, 0.85 - 0.5 * 1.38 * c * c) : Math.max(0.11, 0.11 + 0.72 * (c - 1.1) - 0.5 * 1.38 * (c - 1.1) ** 2);
        const by3 = calcY(cyc), bz3 = 0.15 * Math.sin(bt * 1.4);
        ctx.strokeStyle = "#FFB347"; ctx.lineWidth = 3; ctx.setLineDash([8, 6]); ctx.beginPath();
        for (let k = 0; k <= 24; k++) {{
          const ft = bt + k * 0.05, fp = proj(-0.7 + (ft / 2.8) * 1.1, calcY(ft % 2.4), 0.15 * Math.sin(ft * 1.4));
          if (k === 0) ctx.moveTo(fp.sx, fp.sy); else ctx.lineTo(fp.sx, fp.sy);
        }}
        ctx.stroke(); ctx.setLineDash([]);
        const sh = proj(bx3, 0, bz3), sp3 = proj(bx3, by3, bz3), rad = 0.11 * sp3.sc;
        ctx.fillStyle = "rgba(255, 179, 71, 0.25)"; ctx.beginPath(); ctx.ellipse(sh.sx, sh.sy, 26, 11, 0, 0, Math.PI * 2); ctx.fill();
        const grad = ctx.createRadialGradient(sp3.sx - rad * 0.3, sp3.sy - rad * 0.35, 3, sp3.sx, sp3.sy, rad);
        grad.addColorStop(0, "#FFF4DC"); grad.addColorStop(0.55, "#FFB347"); grad.addColorStop(1, "#9A5408");
        ctx.beginPath(); ctx.arc(sp3.sx, sp3.sy, rad, 0, Math.PI * 2); ctx.fillStyle = grad; ctx.fill();
        ctx.strokeStyle = "#D4FFF0"; ctx.lineWidth = 2; ctx.beginPath();
        ctx.moveTo(sp3.sx + rad * 0.7, sp3.sy - rad * 0.7); ctx.lineTo(sp3.sx + 95, sp3.sy - 90); ctx.lineTo(sp3.sx + 290, sp3.sy - 90); ctx.stroke();
        ctx.fillStyle = "#080E12"; rr(sp3.sx + 95, sp3.sy - 134, 240, 42, 6); ctx.fill();
        ctx.strokeStyle = "#FFB347"; ctx.lineWidth = 1.5; ctx.stroke();
        ctx.fillStyle = "#FFB347"; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
        ctx.fillText(`Y=${{by3.toFixed(2)}}m · g=9.81`, sp3.sx + 108, sp3.sy - 107);
        ctx.fillStyle = "rgba(8, 14, 18, 0.92)"; rr(boxX + 26, boxY + 24, 515, 88, 10); ctx.fill();
        ctx.strokeStyle = "#5C9A7A"; ctx.lineWidth = 1.5; ctx.stroke();
        ctx.fillStyle = "#83C495"; ctx.font = "800 18px 'JetBrains Mono', monospace";
        ctx.fillText("CONVERGÊNCIA: MODELO DE MUNDO 3D", boxX + 44, boxY + 56);
        ctx.fillStyle = "#E2F3DC"; ctx.font = "700 16px 'JetBrains Mono', monospace";
        ctx.fillText("420 PONTOS LIDAR · COLISÃO & GRAVIDADE REAIS", boxX + 44, boxY + 88);
        const badges = ["arXiv:2609.16697 SURVEY", "arXiv:2611.34939 MEMO 4D", "arXiv:2607.28226 SEGURANÇA"];
        for (let i = 0; i < 3; i++) {{
          const rx = boxX + 28 + i * 308;
          ctx.fillStyle = "#091116"; rr(rx, boxY + boxH - 76, 294, 50, 8); ctx.fill();
          ctx.strokeStyle = i === 0 ? "#83C495" : (i === 1 ? "#FFB347" : "#FB7185"); ctx.lineWidth = 1.8; ctx.stroke();
          ctx.fillStyle = "#E2F3DC"; ctx.font = "800 16px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
          ctx.fillText(badges[i], rx + 147, boxY + boxH - 45);
        }}
        ctx.restore();
      }}
      for (const sw of [scan1, scan2]) {{
        if (sw > 0.01 && sw < 0.99) {{
          const sx = boxX + boxW * (1 - sw);
          ctx.fillStyle = "#D4FFF0"; ctx.fillRect(sx - 2, boxY, 4, boxH);
        }}
      }}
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
    #paper-stage {{ position: absolute; left: 52px; top: 298px; width: 976px; z-index: 6; }}
    #teaser-img {{ width: 100%; height: 174px; object-fit: contain; display: block; border-radius: 8px; background: #FFFFFF; margin-top: 8px; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_02" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">arXiv:2609.16697 · WORLD MODELS FOR EMBODIED INTELLIGENCE</div>
        <div class="hdr-title">Além de Vídeo Bonito: 3 Degraus da Física</div>
        <div class="hdr-sub">Simulação determinística: Plausível → Controlável → Acionável</div>
      </div>
      <div class="logo-pill"><img src="../assets/logo_arxiv.svg" alt="arXiv" /></div>
    </div>
    <div id="paper-stage" class="glass-stage">
      <div id="paper-plate" class="glass-blade">
        <div class="glass-bar">
          <span style="display:flex;align-items:center;gap:10px;"><span class="logo-pill"><img src="../assets/logo_arxiv.svg" alt="arXiv" /></span><span>arxiv.org/abs/2609.16697 · PAPER OFICIAL</span></span>
          <span style="color:#FFB347;">MARCAÇÃO DO SURVEY</span>
        </div>
        <div class="cutout-wrap">
          <img src="../assets/site_arxiv_2609.png" alt="arXiv 2609.16697 official abstract page" />
          <div id="hl-2609" class="hl-stroke" style="left:46.2%;top:52.5%;width:51.0%;height:15.0%;background:rgba(255,222,45,0.62);"></div>
        </div>
        <img id="teaser-img" src="../assets/survey_2609_teaser.png" alt="From Plausible to Controllable to Actionable" />
        <div id="sheen-02" class="glass-sheen"></div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d");
    const plate = document.getElementById("paper-plate"), hl = document.getElementById("hl-2609"), sheen = document.getElementById("sheen-02"), DUR = {dur:.3f};
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};

    function solveIK(tx, ty, L1, L2) {{
      const d = Math.min(L1 + L2 - 2, Math.max(20, Math.hypot(tx, ty))), a = Math.atan2(ty, tx);
      const cA = Math.max(-1, Math.min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)));
      const cB = Math.max(-1, Math.min(1, (L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2)));
      return [a + Math.acos(cA), -(Math.PI - Math.acos(cB))];
    }}

    function drawHdr(x, y, w, num, title, sub, active, accent) {{
      ctx.fillStyle = active ? "#0C181C" : "#070D10"; rr(x, y, w, 52, 10); ctx.fill();
      ctx.strokeStyle = active ? accent : "#213830"; ctx.lineWidth = active ? 2.5 : 1.5; ctx.stroke();
      ctx.fillStyle = active ? accent : "#335447"; rr(x + 12, y + 9, 38, 34, 6); ctx.fill();
      ctx.fillStyle = active ? "#05080A" : "#E2F3DC"; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
      ctx.fillText(num, x + 31, y + 33);
      ctx.fillStyle = active ? "#E2F3DC" : "#A7BEB1"; ctx.font = "800 25px 'Barlow Condensed', sans-serif"; ctx.textAlign = "left";
      ctx.fillText(title, x + 64, y + 34);
      ctx.fillStyle = active ? accent : "#83A394"; ctx.font = "700 17px 'JetBrains Mono', monospace"; ctx.textAlign = "right";
      ctx.fillText(sub, x + w - 18, y + 33);
    }}

    function draw(t) {{
      ctx.fillStyle = "#05080A"; ctx.fillRect(0, 0, 1080, 1920);
      ctx.strokeStyle = "rgba(92, 154, 122, 0.11)"; ctx.lineWidth = 1;
      for (let x = 52; x <= 1028; x += 64) {{ ctx.beginPath(); ctx.moveTo(x, 296); ctx.lineTo(x, 1480); ctx.stroke(); }}
      for (let y = 300; y <= 1470; y += 64) {{ ctx.beginPath(); ctx.moveTo(52, y); ctx.lineTo(1028, y); ctx.stroke(); }}

      const fold = smoothstep(4.2, 5.1, t);
      if (fold < 0.99) {{
        const floatY = Math.sin(t * 1.6) * 4 - fold * 45;
        const rotY = Math.sin(t * 0.9) * 3.2;
        plate.style.opacity = (1 - fold).toFixed(3);
        plate.style.transform = `translateY(${{floatY.toFixed(1)}}px) rotateX(2.4deg) rotateY(${{rotY.toFixed(2)}}deg) scale(${{(1 - fold * 0.06).toFixed(3)}})`;
        hl.style.transform = `scaleX(${{smoothstep(0.55, 2.55, t).toFixed(3)}}) rotate(-0.4deg)`;
        sheen.style.left = (((t * 0.35) % 1.8) * 100 - 35).toFixed(1) + "%";
      }} else {{ plate.style.opacity = "0"; }}

      const act1 = t >= 6.4 && t < 9.8, act2 = t >= 9.8 && t < 11.9, act3 = t >= 11.9;
      const topY = 738 - fold * 434, chH = (1470 - topY - 32) / 3, bx = 52, bw = 976;
      const c1y = topY, c2y = topY + chH + 16, c3y = topY + (chH + 16) * 2;

      // 1. PLAUSIBLE NA FÍSICA
      ctx.fillStyle = act1 ? "#091317" : "#070C0F"; rr(bx, c1y, bw, chH, 14); ctx.fill();
      ctx.strokeStyle = act1 ? "#FFB347" : "#253D34"; ctx.lineWidth = act1 ? 2.5 : 1.5; ctx.stroke();
      drawHdr(bx, c1y, bw, "01", "PLAUSIBLE · LEIS DA FÍSICA & CONTATO", "g = 9.81 m/s²", act1, "#FFB347");
      const b1Y = c1y + 54, b1H = chH - 58, splitX = bx + 360, lFl = b1Y + b1H - 22;
      ctx.strokeStyle = "rgba(251, 113, 133, 0.35)"; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(splitX, b1Y + 6); ctx.lineTo(splitX, b1Y + b1H - 6); ctx.stroke();
      ctx.fillStyle = "#2A151B"; ctx.fillRect(bx + 24, lFl, 310, 8);
      ctx.beginPath(); ctx.arc(bx + 180 + Math.cos(t * 3.1) * 70, lFl - 18 + Math.sin(t * 5.2) * 34, 21, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(251, 113, 133, 0.85)"; ctx.fill();
      ctx.fillStyle = "#FDA4AF"; ctx.font = "800 17px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("✗ VÍDEO: ATRAVESSA PISO", bx + 26, b1Y + 26);

      const rx0 = splitX + 24;
      ctx.fillStyle = "#244237"; ctx.fillRect(rx0, lFl, 560, 8);
      ctx.fillStyle = "#193028"; ctx.beginPath();
      ctx.moveTo(rx0, lFl); ctx.lineTo(rx0, b1Y + 40); ctx.lineTo(rx0 + 210, lFl); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = "#83C495"; ctx.lineWidth = 2; ctx.stroke();
      const p1 = ((t + 0.5) % 3.2) / 3.2, imp = 0.50;
      const k1 = p1 < imp ? (p1 / imp) ** 2 : (p1 - imp) / (1 - imp);
      const ballX = p1 < imp ? rx0 + 18 + k1 * 235 : rx0 + 253 + k1 * 75;
      const ballY = p1 < imp ? b1Y + 24 + k1 * (lFl - 18 - (b1Y + 24)) : lFl - 18 - Math.abs(Math.sin(k1 * Math.PI * 1.4)) * 18 * (1 - k1);
      const after = Math.max(0, (p1 - imp) / (1 - imp));
      for (const b of [{{ x0: rx0+305, y0: lFl-44, dx: 95, dy: -22, ang: 1.25 }}, {{ x0: rx0+305, y0: lFl-88, dx: 155, dy: -44, ang: 2.35 }}, {{ x0: rx0+356, y0: lFl-44, dx: 190, dy: 0, ang: 0.85 }}]) {{
        const curX = b.x0 + after * b.dx, curY = b.y0 + (lFl - 40 - b.y0) * smoothstep(0.15, 0.85, after) + b.dy * Math.sin(after * Math.PI);
        ctx.save(); ctx.translate(curX + 18, curY + 20); ctx.rotate(after * b.ang);
        ctx.fillStyle = after > 0.02 ? "#FFB347" : "#5C9A7A"; ctx.fillRect(-17, -19, 34, 38);
        ctx.strokeStyle = "#E2F3DC"; ctx.lineWidth = 1.5; ctx.strokeRect(-17, -19, 34, 38); ctx.restore();
      }}
      ctx.save(); ctx.translate(ballX, ballY); ctx.rotate(p1 * 8.5);
      ctx.beginPath(); ctx.arc(0, 0, 17, 0, Math.PI * 2); ctx.fillStyle = "#83C495"; ctx.fill();
      ctx.strokeStyle = "#E2F3DC"; ctx.lineWidth = 2; ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-13, 0); ctx.lineTo(13, 0); ctx.stroke(); ctx.restore();
      ctx.fillStyle = "#83C495"; ctx.font = "800 17px 'JetBrains Mono', monospace";
      ctx.fillText("✓ GRAVIDADE + IMPULSO + COLISÃO REAL", rx0 + 185, b1Y + 26);

      // 2. CONTROLLABLE POR AÇÃO
      ctx.fillStyle = act2 ? "#09151B" : "#070C0F"; rr(bx, c2y, bw, chH, 14); ctx.fill();
      ctx.strokeStyle = act2 ? "#83C495" : "#253D34"; ctx.lineWidth = act2 ? 2.5 : 1.5; ctx.stroke();
      drawHdr(bx, c2y, bw, "02", "CONTROLLABLE · PREVER EFEITO DE AÇÕES u(t)", "CONTRAFACTUAL", act2, "#83C495");
      const b2Y = c2y + 54, b2H = chH - 58, cyM = b2Y + b2H * 0.54, p2 = ((t + 1.1) % 3.4) / 3.4, up = Math.sin(t * 0.9) >= 0;
      const stX = bx + 95, fkX = bx + 305, enX = bx + 770, obX = bx + 490;
      ctx.fillStyle = "#3A1620"; rr(obX - 24, cyM - 26, 48, 52, 8); ctx.fill();
      ctx.strokeStyle = "#FB7185"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#FDA4AF"; ctx.font = "800 14px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
      ctx.fillText("COLISÃO", obX, cyM + 44);
      ctx.setLineDash([7, 6]);
      for (const [isUp, yDst, yCtrl, sel] of [[true, b2Y + 38, b2Y + 30, up], [false, b2Y + b2H - 38, b2Y + b2H - 30, !up]]) {{
        ctx.strokeStyle = sel ? "#FFB347" : "rgba(131,196,149,0.45)"; ctx.lineWidth = sel ? 4 : 2;
        ctx.beginPath(); ctx.moveTo(stX, cyM); ctx.lineTo(fkX, cyM);
        ctx.bezierCurveTo(fkX + 125, cyM, obX - 15, yCtrl, enX, yDst); ctx.stroke();
      }}
      ctx.strokeStyle = "rgba(251, 113, 133, 0.7)"; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(fkX, cyM); ctx.lineTo(obX - 28, cyM); ctx.stroke(); ctx.setLineDash([]);
      let ax, ay;
      if (p2 < 0.28) {{ ax = stX + (p2 / 0.28) * (fkX - stX); ay = cyM; }}
      else {{
        const u = (p2 - 0.28) / 0.72, inv = 1 - u, yD = up ? (b2Y + 38) : (b2Y + b2H - 38), yC = up ? (b2Y + 30) : (b2Y + b2H - 30);
        ax = inv*inv*inv*fkX + 3*inv*inv*u*(fkX+125) + 3*inv*u*u*(obX-15) + u*u*u*enX;
        ay = inv*inv*inv*cyM + 3*inv*inv*u*cyM + 3*inv*u*u*yC + u*u*u*yD;
      }}
      if (p2 >= 0.22 && p2 <= 0.55) {{
        const d = up ? -1 : 1; ctx.strokeStyle = "#FFB347"; ctx.lineWidth = 4;
        ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(ax + 12, ay + d * 44); ctx.stroke();
        ctx.fillStyle = "#FFB347"; ctx.font = "800 17px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
        ctx.fillText(up ? "AÇÃO u=+1" : "AÇÃO u=-1", ax + 22, ay + d * 30);
      }}
      ctx.beginPath(); ctx.arc(ax, ay, 15, 0, Math.PI * 2); ctx.fillStyle = "#FFB347"; ctx.fill();
      ctx.strokeStyle = "#E2F3DC"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = "#83C495"; ctx.font = "800 17px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("u=+1 LIVRE ✓", enX + 20, b2Y + 44); ctx.fillText("u=-1 LIVRE ✓", enX + 20, b2Y + b2H - 32);

      // 3. ACTIONABLE ROBO 2-EIXOS (IK REAL)
      ctx.fillStyle = act3 ? "#0A1719" : "#070C0F"; rr(bx, c3y, bw, chH, 14); ctx.fill();
      ctx.strokeStyle = act3 ? "#D4FFF0" : "#253D34"; ctx.lineWidth = act3 ? 2.5 : 1.5; ctx.stroke();
      drawHdr(bx, c3y, bw, "03", "ACTIONABLE · BRAÇO ROBÓTICO EXECUTA NO MUNDO", "IK 2-EIXOS REAL", act3, "#D4FFF0");
      const b3Y = c3y + 54, b3H = chH - 58, fl3 = b3Y + b3H - 34, bPX = bx + 275, bPY = fl3 - 10;
      ctx.fillStyle = "#1E382F"; ctx.fillRect(bx + 60, fl3, bw - 120, 8);
      ctx.fillStyle = "#173226"; rr(bx + 640, fl3 - 8, 170, 10, 4); ctx.fill();
      ctx.strokeStyle = "#83C495"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#83C495"; ctx.font = "800 15px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
      ctx.fillText("ALVO DE ENTREGA", bx + 725, fl3 + 25);

      const p3 = ((t + 0.4) % 3.6) / 3.6, pkX = bx + 455, pkY = fl3 - 18, plX = bx + 725, plY = fl3 - 26, rsX = bx + 415, rsY = fl3 - 120;
      let hX, hY, cX, cY, gO = 14;
      if (p3 < 0.30) {{ const k = smoothstep(0, 0.30, p3); hX = rsX + (pkX - rsX)*k; hY = rsY + (pkY - 22 - rsY)*k; cX = pkX; cY = pkY; gO = 18 - k*4; }}
      else if (p3 < 0.72) {{ const k = smoothstep(0.30, 0.72, p3); hX = pkX + (plX - pkX)*k; hY = (pkY - 22) + (plY - pkY)*k - Math.sin(k*Math.PI)*105; cX = hX; cY = hY + 20; gO = 11; }}
      else {{ const k = smoothstep(0.72, 1.0, p3); hX = plX + (rsX - plX)*k; hY = (plY - 12) + (rsY - plY)*k; cX = plX; cY = plY; gO = 18; }}

      const scA = Math.min(1.0, b3H / 220), L1 = 155 * scA + 65, L2 = 145 * scA + 55;
      const [q1, q2] = solveIK(hX - bPX, -(hY - bPY), L1, L2);
      const eX = bPX + Math.cos(q1) * L1, eY = bPY - Math.sin(q1) * L1;
      const tipX = eX + Math.cos(q1 + q2) * L2, tipY = eY - Math.sin(q1 + q2) * L2;

      ctx.fillStyle = "#5C9A7A"; rr(bPX - 28, bPY - 8, 56, 20, 6); ctx.fill();
      ctx.strokeStyle = "#83C495"; ctx.lineWidth = 14; ctx.lineCap = "round";
      ctx.beginPath(); ctx.moveTo(bPX, bPY); ctx.lineTo(eX, eY); ctx.stroke();
      ctx.strokeStyle = "#D4FFF0"; ctx.lineWidth = 10;
      ctx.beginPath(); ctx.moveTo(eX, eY); ctx.lineTo(tipX, tipY); ctx.stroke();
      for (const [jx, jy, r] of [[bPX, bPY, 12], [eX, eY, 10], [tipX, tipY, 8]]) {{
        ctx.beginPath(); ctx.arc(jx, jy, r, 0, Math.PI * 2); ctx.fillStyle = "#FFB347"; ctx.fill();
        ctx.strokeStyle = "#05080A"; ctx.lineWidth = 2.5; ctx.stroke();
      }}
      ctx.strokeStyle = "#E2F3DC"; ctx.lineWidth = 4; ctx.beginPath();
      ctx.moveTo(tipX - gO, tipY + 2); ctx.lineTo(tipX - gO, tipY + 22);
      ctx.moveTo(tipX + gO, tipY + 2); ctx.lineTo(tipX + gO, tipY + 22); ctx.stroke();
      ctx.fillStyle = "#FFB347"; rr(cX - 16, cY - 16, 32, 32, 5); ctx.fill();
      ctx.strokeStyle = "#FFF4DC"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#D4FFF0"; ctx.font = "800 17px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText(p3 >= 0.72 ? "✓ TAREFA EXECUTADA" : "▶ INTERCEPTANDO ALVO", bx + 64, b3Y + 32);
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


def build_ov_03(dur: float, act_b_offset: float) -> str:
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
{SHARED_HEAD}
  <style>
    #memo-site-stage {{ position: absolute; left: 250px; top: 292px; width: 580px; z-index: 6; }}
    #sec-site-stage {{ position: absolute; left: 110px; top: 292px; width: 860px; z-index: 6; opacity: 0; }}
    #memo-chrome {{ position: absolute; left: 44px; top: 520px; width: 992px; height: 424px; border-radius: 22px; background: linear-gradient(155deg, #27343C 0%, #091014 55%, #162228 100%); border: 3px solid #8AA096; padding: 10px 16px 12px 16px; z-index: 4; overflow: hidden; box-shadow: 0 24px 52px rgba(0,0,0,0.8), inset 0 1px 0 rgba(255,255,255,0.25); }}
    #memo-top-bar {{ display: flex; justify-content: space-between; align-items: center; font-family: "JetBrains Mono", monospace; font-size: 15px; font-weight: 800; color: #E2F3DC; margin-bottom: 5px; }}
    .mac-dots {{ display: flex; align-items: center; gap: 7px; }}
    .mac-d {{ width: 11px; height: 11px; border-radius: 50%; }}
    .cam-dot {{ width: 9px; height: 9px; border-radius: 50%; background: #0F172A; border: 1.5px solid #64748B; }}
    .col-hdrs {{ display: grid; grid-template-columns: repeat(3, 1fr); text-align: center; font-family: "JetBrains Mono", monospace; font-size: 14px; font-weight: 800; color: #FFB347; margin-bottom: 4px; }}
    #retina-prog {{ position: absolute; left: 20px; right: 20px; bottom: 8px; height: 5px; background: rgba(131,196,149,0.22); border-radius: 99px; overflow: hidden; }}
    #retina-fill {{ height: 100%; width: 100%; background: #FFB347; transform-origin: left center; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_03" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate" id="hdr-plate-03">
      <div class="hdr-copy">
        <div class="hdr-kicker" id="hdr-kicker-03">arXiv:2611.34939 · MEMO (25/11/2026) · memo-4d.github.io</div>
        <div class="hdr-title" id="hdr-title-03">MEMO: Malha 3D Dinâmica a Cada Quadro</div>
        <div class="hdr-sub" id="hdr-sub-03">Gaussian 4D → Malha real em cenas velozes (testado em Blender-Moments)</div>
      </div>
      <div id="hdr-logo-03" class="logo-pill dark"><img src="../assets/logo_blender.svg" alt="Blender" /><span>BLENDER</span></div>
    </div>
    <div id="memo-site-stage" class="glass-stage">
      <div id="memo-blade" class="glass-blade">
        <div class="glass-bar">
          <span style="display:flex;align-items:center;gap:8px;"><span class="logo-pill"><img src="../assets/logo_arxiv.svg" alt="arXiv" /></span><span>memo-4d.github.io</span></span>
          <span style="color:#83C495;">SITE OFICIAL</span>
        </div>
        <div class="cutout-wrap"><img src="../assets/site_memo_4d.png" alt="MEMO official website" /></div>
        <div id="sheen-memo" class="glass-sheen"></div>
      </div>
    </div>
    <div id="memo-chrome">
      <div id="memo-top-bar">
        <span class="mac-dots"><span class="mac-d" style="background:#FB7185;"></span><span class="mac-d" style="background:#FFB347;"></span><span class="mac-d" style="background:#83C495;"></span><span class="logo-pill dark"><img src="../assets/logo_blender.svg" alt="Blender" /><span>BLENDER-MOMENTS</span></span></span>
        <span class="cam-dot" aria-hidden="true"></span>
        <span id="memo-frame-lbl" style="color:#83C495;">QUADRO #001 · RETINA DEMO</span>
      </div>
      <div class="col-hdrs"><span>1. RENDER / VÍDEO RGB</span><span>2. MALHA 3D EXTRAÍDA</span><span>3. MAPA DE NORMAIS</span></div>
      <div id="retina-prog"><div id="retina-fill"></div></div>
      <div id="sheen-retina" class="glass-sheen"></div>
    </div>
    <div id="sec-site-stage" class="glass-stage">
      <div id="sec-blade" class="glass-blade" style="border-color:rgba(251,113,133,0.55);">
        <div class="glass-bar" style="border-color:rgba(251,113,133,0.45);">
          <span style="display:flex;align-items:center;gap:8px;"><span class="logo-pill"><img src="../assets/logo_arxiv.svg" alt="arXiv" /></span><span>arxiv.org/abs/2607.28226</span></span>
          <span style="color:#FDA4AF;">MARCAÇÃO DO ARTIGO</span>
        </div>
        <div class="cutout-wrap">
          <img src="../assets/site_arxiv_2607.png" alt="arXiv 2607.28226 abstract" />
          <div id="sec-hl-1" class="hl-stroke" style="left:48.6%;top:82.0%;width:14.0%;height:5.8%;background:rgba(255,222,45,0.62);"></div>
          <div id="sec-hl-2" class="hl-stroke" style="left:60.0%;top:93.2%;width:23.2%;height:5.8%;background:rgba(251,113,133,0.55);"></div>
        </div>
        <div id="sheen-sec" class="glass-sheen"></div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f}, ACT_B = {act_b_offset:.3f};
    const hdrPlate = document.getElementById("hdr-plate-03"), hdrKicker = document.getElementById("hdr-kicker-03");
    const hdrTitle = document.getElementById("hdr-title-03"), hdrSub = document.getElementById("hdr-sub-03"), hdrLogo = document.getElementById("hdr-logo-03");
    const memoChrome = document.getElementById("memo-chrome"), memoFrameLbl = document.getElementById("memo-frame-lbl"), retinaFill = document.getElementById("retina-fill"), sheenRet = document.getElementById("sheen-retina");
    const memoStage = document.getElementById("memo-site-stage"), memoBlade = document.getElementById("memo-blade"), sheenMemo = document.getElementById("sheen-memo");
    const secStage = document.getElementById("sec-site-stage"), secBlade = document.getElementById("sec-blade"), sheenSec = document.getElementById("sheen-sec");
    const secHl1 = document.getElementById("sec-hl-1"), secHl2 = document.getElementById("sec-hl-2");
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    const NX = 11, NZ = 9;

    function pLoop(arr, col, lw, close) {{
      ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.beginPath();
      arr.forEach((p, k) => k ? ctx.lineTo(p.sx, p.sy) : ctx.moveTo(p.sx, p.sy));
      if (close) ctx.closePath(); ctx.stroke();
    }}
    function drawMemoAct(t) {{
      memoFrameLbl.textContent = "QUADRO #" + String(Math.floor(t * 30) + 1).padStart(3, "0") + " · RETINA 30 FPS";
      memoBlade.style.transform = `translateY(${{(Math.sin(t * 1.8) * 4).toFixed(1)}}px) rotateX(2.8deg) rotateY(${{(Math.sin(t * 0.9) * 4.5).toFixed(2)}}deg)`;
      sheenMemo.style.left = (((t * 0.32) % 1.8) * 100 - 35).toFixed(1) + "%";
      sheenRet.style.left = (((t * 0.25 + 0.4) % 1.8) * 100 - 35).toFixed(1) + "%";
      retinaFill.style.transform = `scaleX(${{clamp01(t / ACT_B).toFixed(4)}})`;
      const bx = 48, by = 950, bw = 984, bh = 520;
      ctx.fillStyle = "#080E12"; rr(bx, by, bw, bh, 16); ctx.fill(); ctx.strokeStyle = "#315346"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#83C495"; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("PIPELINE MEMO 4D: NUVEM GAUSSIAN → MALHA TRIANGULADA QUADRO A QUADRO", bx + 24, by + 34);
      const scanX = bx + 110 + (0.5 + 0.22 * Math.sin(t * 1.15)) * (bw - 220);
      const yaw = -0.35 + t * 0.42, cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(0.48), sp = Math.sin(0.48);
      const p3d = (x, y, z) => {{ const rx = x * cy - z * sy, rz0 = x * sy + z * cy, ry = y * cp - rz0 * sp, s = 480 / (y * sp + rz0 * cp + 3.4); return {{ sx: bx + bw * 0.5 + rx * s, sy: by + bh * 0.57 - ry * s }}; }};
      const grid = Array.from({{ length: NX }}, (_, i) => {{ const u = (i / (NX - 1)) * 2 - 1; return Array.from({{ length: NZ }}, (_, j) => {{ const v = (j / (NZ - 1)) * 2 - 1; return p3d(u * 1.25, Math.cos(u * 1.4) * Math.cos(v * 1.3) * 0.36 + Math.sin(t * 4.2 + u * 2.2) * (0.26 * Math.abs(u) + 0.14), v * 0.85); }}); }});
      for (let i = 0; i < NX; i++) for (let j = 0; j < NZ; j++) {{
        const p = grid[i][j]; if (p.sx > scanX) continue;
        ctx.save(); ctx.translate(p.sx, p.sy); ctx.rotate(i * 0.7 + j * 1.1 + t * 0.8);
        ctx.fillStyle = (i + j) % 2 === 0 ? "rgba(255,179,71,0.48)" : "rgba(92,154,122,0.52)";
        ctx.beginPath(); ctx.ellipse(0, 0, 20, 8, 0, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = "rgba(226,243,220,0.4)"; ctx.lineWidth = 1; ctx.stroke(); ctx.restore();
      }}
      for (let i = 0; i < NX - 1; i++) for (let j = 0; j < NZ - 1; j++) {{
        const a = grid[i][j], b = grid[i+1][j], c = grid[i+1][j+1], d = grid[i][j+1];
        if (Math.max(a.sx, b.sx, c.sx, d.sx) >= scanX - 8) {{
          pLoop([a, b, c, d], "rgba(131,196,149,0.85)", 1.8, true); pLoop([a, c], "rgba(131,196,149,0.85)", 1.8, false);
          ctx.fillStyle = "#D4FFF0"; ctx.beginPath(); ctx.arc(a.sx, a.sy, 3.0, 0, Math.PI * 2); ctx.fill();
        }}
      }}
      ctx.fillStyle = "#D4FFF0"; ctx.fillRect(scanX - 2, by + 50, 4, bh - 108);
      ctx.fillStyle = "#FFB347"; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "left"; ctx.fillText("◀ GAUSSIAN SPLATS EM MOVIMENTO", bx + 28, by + bh - 24);
      ctx.fillStyle = "#D4FFF0"; ctx.textAlign = "right"; ctx.fillText("MALHA 3D SÓLIDA (TETRAEDRALIZAÇÃO) ▶", bx + bw - 28, by + bh - 24);
    }}
    function drawSecurityAct(ts) {{
      secBlade.style.transform = `translateY(${{(Math.sin(ts * 1.7) * 4).toFixed(1)}}px) rotateX(2.4deg) rotateY(${{(Math.sin(ts * 0.85) * 3.5).toFixed(2)}}deg)`;
      sheenSec.style.left = (((ts * 0.35) % 1.8) * 100 - 35).toFixed(1) + "%";
      secHl1.style.transform = `scaleX(${{smoothstep(0.45, 1.85, ts).toFixed(3)}}) rotate(-0.5deg)`;
      secHl2.style.transform = `scaleX(${{smoothstep(1.85, 3.55, ts).toFixed(3)}}) rotate(-0.4deg)`;
      const bx = 48, bw = 984, topY = 678, topH = 370, botY = 1062, botH = 408, driveP = clamp01(ts / 6.2), spoofOn = ts >= 1.4, pulse = 0.5 + 0.5 * Math.sin(ts * 14.0);
      ctx.fillStyle = "#080E12"; rr(bx, topY, bw, topH, 16); ctx.fill(); ctx.strokeStyle = spoofOn ? "#FB7185" : "#5C9A7A"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = "#83C495"; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "left"; ctx.fillText("MUNDO FÍSICO REAL · SENSOR LIDAR DO VEÍCULO", bx + 24, topY + 34);
      const roadY = topY + 96, roadH = 216, vehX = bx + 95 + driveP * 390, vehY = roadY + roadH / 2, obsX = bx + 805, distM = Math.max(0.4, (obsX - (vehX + 120)) / 95);
      ctx.fillStyle = "#0D151B"; rr(bx + 24, roadY, bw - 48, roadH, 12); ctx.fill(); ctx.strokeStyle = "#263B34"; ctx.lineWidth = 1.5; ctx.stroke();
      ctx.setLineDash([28, 22]); ctx.strokeStyle = "#3A5449"; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(bx + 44, vehY); ctx.lineTo(bx + bw - 44, vehY); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = "#FFB347"; rr(obsX - 24, vehY - 44, 48, 88, 10); ctx.fill(); ctx.strokeStyle = "#FFF4DC"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = "#05080A"; ctx.font = "800 15px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText("ALVO", obsX, vehY - 4); ctx.fillText("REAL", obsX, vehY + 16);
      const emitX = vehX + 118, emitY = vehY;
      for (let a = -0.32; a <= 0.321; a += 0.08) {{
        const hit = Math.abs(a) < 0.16 && !spoofOn, rLen = hit ? (obsX - 24 - emitX) : (spoofOn ? 180 + Math.sin(ts * 18 + a * 20) * 55 : 440), rx = emitX + Math.cos(a) * rLen, ry = emitY + Math.sin(a) * rLen;
        ctx.strokeStyle = spoofOn ? "rgba(251,113,133,0.72)" : (hit ? "#FFB347" : "rgba(131,196,149,0.55)"); ctx.lineWidth = hit ? 2.5 : 1.6;
        ctx.beginPath(); ctx.moveTo(emitX, emitY); ctx.lineTo(rx, ry); ctx.stroke();
        if (hit) {{ ctx.fillStyle = "#FFB347"; ctx.beginPath(); ctx.arc(rx, ry, 4.5, 0, Math.PI * 2); ctx.fill(); }}
      }}
      ctx.fillStyle = "#162A33"; rr(vehX - 18, vehY - 38, 136, 76, 12); ctx.fill(); ctx.strokeStyle = "#83C495"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = "#E2F3DC"; ctx.font = "800 16px 'JetBrains Mono', monospace"; ctx.fillText("ROBÔ / IA", vehX + 50, vehY + 6);
      if (spoofOn) {{
        for (let w = 0; w < 3; w++) {{ const rad = 24 + ((ts * 85 + w * 38) % 98); ctx.strokeStyle = `rgba(251,113,133,${{(1-rad/108).toFixed(2)}})`; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(emitX + 10, emitY, rad, -0.85, 0.85); ctx.stroke(); }}
        ctx.fillStyle = "#2E1019"; rr(bx + 42, topY + 46, 462, 38, 8); ctx.fill(); ctx.strokeStyle = "#FB7185"; ctx.lineWidth = 2; ctx.stroke();
        ctx.fillStyle = "#FDA4AF"; ctx.font = "800 17px 'JetBrains Mono', monospace"; ctx.textAlign = "left"; ctx.fillText("⚠ ATAQUE: SPOOFING INJETADO NO SENSOR", bx + 58, topY + 71);
      }}
      ctx.fillStyle = "#E2F3DC"; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "right"; ctx.fillText(`DISTÂNCIA REAL AO OBSTÁCULO: ${{distM.toFixed(1)}} m`, bx + bw - 28, topY + topH - 22);
      ctx.fillStyle = "#090D12"; rr(bx, botY, bw, botH, 16); ctx.fill(); ctx.strokeStyle = spoofOn ? "#FB7185" : "#315346"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = spoofOn ? "#FDA4AF" : "#83C495"; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "left"; ctx.fillText("INTERNO: O QUE O MODELO DE MUNDO PREVÊ AGORA", bx + 24, botY + 34);
      const mRoadY = botY + 52, mRoadH = 224, mVehY = mRoadY + mRoadH / 2;
      ctx.fillStyle = "#0B1117"; rr(bx + 24, mRoadY, bw - 48, mRoadH, 12); ctx.fill(); ctx.strokeStyle = "#243540"; ctx.lineWidth = 1.5; ctx.stroke();
      ctx.save(); ctx.setLineDash([6, 6]); ctx.strokeStyle = spoofOn ? "rgba(251,113,133,0.38)" : "#FFB347"; ctx.lineWidth = 2.5; rr(obsX - 24, mVehY - 42, 48, 84, 10); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = spoofOn ? "#FDA4AF" : "#FFB347"; ctx.font = "800 15px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText(spoofOn ? "APAGADO NA PERCEPÇÃO" : "OBSTÁCULO DETECTADO", obsX, mVehY - 56); ctx.restore();
      const tipX = spoofOn ? obsX + 125 : obsX - 42;
      ctx.strokeStyle = spoofOn ? "#83C495" : "#FFB347"; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(vehX + 118, mVehY); ctx.lineTo(tipX - 15, mVehY); ctx.stroke();
      ctx.fillStyle = spoofOn ? "#83C495" : "#FFB347"; ctx.beginPath(); ctx.moveTo(tipX, mVehY); ctx.lineTo(tipX - 22, mVehY - 14); ctx.lineTo(tipX - 22, mVehY + 14); ctx.closePath(); ctx.fill();
      ctx.fillStyle = "#172E28"; rr(vehX - 18, mVehY - 38, 136, 76, 12); ctx.fill(); ctx.strokeStyle = "#83C495"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = "#E2F3DC"; ctx.font = "800 16px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText("PLANEJADOR", vehX + 50, mVehY + 6);
      ctx.fillStyle = "#83C495"; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "left"; ctx.fillText(spoofOn ? "MODELO PREVÊ: ROTA 100% SEGURA ✓ (FALSO!)" : "MODELO PREVÊ: FREAR ANTES DO ALVO", bx + 42, mRoadY + 36);
      ctx.fillStyle = spoofOn ? `rgba(64,15,28,${{(0.85+0.15*pulse).toFixed(2)}})` : "#12211C"; rr(bx + 24, botY + botH - 112, bw - 48, 92, 12); ctx.fill();
      ctx.strokeStyle = spoofOn ? "#FB7185" : "#5C9A7A"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = spoofOn ? "#FDA4AF" : "#E2F3DC"; ctx.font = "800 32px 'Barlow Condensed', sans-serif"; ctx.textAlign = "center";
      ctx.fillText(spoofOn ? "⚠ ILUSÃO PREDITIVA DE SEGURANÇA (arXiv:2607.28226)" : "SENSOR LIMPO: OBSTÁCULO DETECTADO NA MALHA", bx + bw / 2, botY + botH - 68);
      ctx.fillStyle = "#F8FAFC"; ctx.font = "700 18px Inter, sans-serif"; ctx.fillText(spoofOn ? "Sem auditoria física do sensor, o agente acelera direto para a colisão" : "Injetando interferência adversária na percepção...", bx + bw / 2, botY + botH - 36);
    }}

    let modeSet = "";
    function draw(t) {{
      ctx.fillStyle = "#05080A"; ctx.fillRect(0, 0, 1080, 1920);
      const isSec = t >= ACT_B, transP = smoothstep(ACT_B - 0.20, ACT_B + 0.20, t);
      if (!isSec) {{
        if (modeSet !== "memo") {{
          modeSet = "memo"; hdrPlate.style.borderLeftColor = "#FFB347"; hdrKicker.style.color = "#FFB347";
          hdrKicker.textContent = "arXiv:2611.34939 · MEMO (25/11/2026) · memo-4d.github.io";
          hdrTitle.textContent = "MEMO: Malha 3D Dinâmica a Cada Quadro";
          hdrSub.textContent = "Extração de malhas 3D em cenas velozes — testado no Blender-Moments";
          hdrLogo.className = "logo-pill dark"; hdrLogo.innerHTML = '<img src="../assets/logo_blender.svg" alt="Blender" /><span>BLENDER</span>';
        }}
        const op = (1 - smoothstep(ACT_B - 0.20, ACT_B, t)).toFixed(3);
        memoChrome.style.opacity = op; memoStage.style.opacity = op; secStage.style.opacity = "0";
        drawMemoAct(t);
      }} else {{
        if (modeSet !== "sec") {{
          modeSet = "sec"; hdrPlate.style.borderLeftColor = "#FB7185"; hdrKicker.style.color = "#FDA4AF";
          hdrKicker.textContent = "arXiv:2607.28226 · SEGURANÇA EM IA FÍSICA";
          hdrTitle.textContent = "Sensores Enganados = Ilusão de Segurança";
          hdrSub.textContent = "Ataque no sensor engana o Modelo de Mundo e oculta riscos reais";
          hdrLogo.className = "logo-pill"; hdrLogo.innerHTML = '<img src="../assets/logo_arxiv.svg" alt="arXiv" />';
        }}
        memoChrome.style.opacity = "0"; memoStage.style.opacity = "0"; secStage.style.opacity = "1";
        drawSecurityAct(t - ACT_B);
      }}
      if (transP > 0.01 && transP < 0.99) {{ ctx.fillStyle = "#FB7185"; ctx.fillRect(0, 290 + transP * 1200 - 3, 1080, 6); }}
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
    #cta-pill {{
      position: absolute; left: 52px; right: 52px; top: 1084px; height: 74px;
      background: #080E12; border: 2.5px solid #FFB347; border-radius: 999px;
      display: flex; align-items: center; justify-content: center; gap: 12px;
      font-family: "JetBrains Mono", monospace; font-size: 24px; font-weight: 800;
      letter-spacing: 0.04em; color: #FFB347; z-index: 6;
      box-shadow: 0 12px 30px rgba(0, 0, 0, 0.55);
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_04" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">3 ARTIGOS ARXIV + PÁGINA DO MEMO NA DESCRIÇÃO</div>
        <div class="hdr-title">Onde Modelos de Mundo Chegam Primeiro?</div>
        <div class="hdr-sub">Indústria, veículos autônomos, simulação 3D ou robôs assistentes</div>
      </div>
      <div style="display:flex;flex-direction:column;gap:6px;align-items:flex-end;">
        <div class="logo-pill"><img src="../assets/logo_arxiv.svg" alt="arXiv" /></div>
        <div class="logo-pill dark"><img src="../assets/logo_blender.svg" alt="Blender" /><span>BLENDER</span></div>
      </div>
    </div>
    <div id="cta-pill">E VOCÊ: EM QUAL SETOR CHEGA PRIMEIRO?</div>
  </div>
  <script>
    const cv = document.getElementById("cv");
    const ctx = cv.getContext("2d");
    const DUR = {dur:.3f};
    function rr(x, y, w, h, r) {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }}

    function drawCardShell(x, y, w, h, idx, title, tag, col) {{
      ctx.fillStyle = "#080E12";
      rr(x, y, w, h, 16); ctx.fill();
      ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.stroke();

      ctx.fillStyle = col;
      rr(x + 18, y + 16, 44, 34, 6); ctx.fill();
      ctx.fillStyle = "#05080A";
      ctx.font = "800 20px 'JetBrains Mono', monospace";
      ctx.textAlign = "center";
      ctx.fillText(idx, x + 40, y + 40);

      ctx.fillStyle = "#E2F3DC";
      ctx.font = "800 32px 'Barlow Condensed', sans-serif";
      ctx.textAlign = "left";
      ctx.fillText(title, x + 76, y + 43);

      ctx.fillStyle = col;
      ctx.font = "700 17px 'JetBrains Mono', monospace";
      ctx.fillText(tag, x + 20, y + h - 20);
    }}

    function draw(t) {{
      ctx.clearRect(0, 0, 1080, 1920);
      ctx.fillStyle = "#05080A";
      ctx.fillRect(0, 0, 1080, 1920);

      // Grid backdrop (y=300..1075)
      ctx.strokeStyle = "rgba(92, 154, 122, 0.12)";
      ctx.lineWidth = 1;
      for (let x = 52; x <= 1028; x += 64) {{
        ctx.beginPath(); ctx.moveTo(x, 300); ctx.lineTo(x, 1075); ctx.stroke();
      }}

      const W = 472, H = 366, G = 28;
      const X1 = 54, X2 = X1 + W + G;
      const Y1 = 312, Y2 = Y1 + H + 24;

      // 1. FÁBRICAS (Robotic 2-link mount + moving conveyor parts)
      drawCardShell(X1, Y1, W, H, "01", "FÁBRICAS", "MANIPULAÇÃO & CONTATO", "#FFB347");
      const fy = Y1 + 245;
      ctx.fillStyle = "#192C25"; rr(X1 + 32, fy, W - 64, 16, 6); ctx.fill();
      for (let k = 0; k < 3; k++) {{
        const bx = X1 + 48 + ((t * 95 + k * 125) % (W - 120));
        ctx.fillStyle = k === 1 ? "#FFB347" : "#5C9A7A";
        rr(bx, fy - 34, 34, 34, 4); ctx.fill();
      }}
      const ang1 = -0.3 + Math.sin(t * 2.8) * 0.35;
      const sx1 = X1 + W * 0.28, sy1 = Y1 + 100;
      const jx1 = sx1 + 92, jy1 = sy1 + Math.sin(t * 2.8) * 18;
      const ex1 = jx1 + Math.cos(ang1 + 1.1) * 74, ey1 = jy1 + Math.sin(ang1 + 1.1) * 74;
      ctx.strokeStyle = "#5C9A7A"; ctx.lineWidth = 10; ctx.lineCap = "round";
      ctx.beginPath(); ctx.moveTo(sx1, sy1); ctx.lineTo(jx1, jy1); ctx.stroke();
      ctx.strokeStyle = "#E2F3DC"; ctx.lineWidth = 7;
      ctx.beginPath(); ctx.moveTo(jx1, jy1); ctx.lineTo(ex1, ey1); ctx.stroke();
      ctx.fillStyle = "#FFB347";
      ctx.beginPath(); ctx.arc(sx1, sy1, 8, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(jx1, jy1, 7, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(ex1, ey1, 8, 0, Math.PI * 2); ctx.fill();

      // 2. AUTÔNOMOS (Vehicle + LiDAR sweep cone + path)
      drawCardShell(X2, Y1, W, H, "02", "AUTÔNOMOS", "PERCEPÇÃO & SEGURANÇA", "#83C495");
      const vy = Y1 + 195;
      const vx = X2 + 95 + Math.sin(t * 1.4) * 35;
      const coneG = ctx.createRadialGradient(vx + 70, vy, 10, vx + 70, vy, 230);
      coneG.addColorStop(0, "rgba(131, 196, 149, 0.55)");
      coneG.addColorStop(1, "rgba(131, 196, 149, 0.02)");
      ctx.fillStyle = coneG;
      ctx.beginPath(); ctx.moveTo(vx + 70, vy);
      ctx.arc(vx + 70, vy, 230, -0.35 + Math.sin(t * 3) * 0.08, 0.35 + Math.sin(t * 3) * 0.08);
      ctx.closePath(); ctx.fill();
      ctx.fillStyle = "#19332A"; rr(vx - 15, vy - 26, 86, 52, 10); ctx.fill();
      ctx.strokeStyle = "#D4FFF0"; ctx.lineWidth = 2; ctx.stroke();

      // 3. SIMULAÇÃO 3D (Rotating wireframe 3D mesh grid - MEMO/Blender)
      drawCardShell(X1, Y2, W, H, "03", "SIMULAÇÃO 3D", "MEMO · MALHA DINÂMICA", "#D4FFF0");
      const cx3 = X1 + W / 2, cy3 = Y2 + 198, r3 = t * 0.7;
      const pts3 = [];
      for (let gi = 0; gi < 7; gi++) {{
        const row = [], u = (gi / 6) * 2 - 1;
        for (let gj = 0; gj < 6; gj++) {{
          const v = (gj / 5) * 2 - 1;
          const h = Math.sin(u * 2.5 + t * 3.5) * Math.cos(v * 2.2) * 34;
          const x3 = u * 135 * Math.cos(r3) - v * 85 * Math.sin(r3);
          const y3 = (u * 135 * Math.sin(r3) + v * 85 * Math.cos(r3)) * 0.42 - h;
          row.push([cx3 + x3, cy3 + y3]);
        }}
        pts3.push(row);
      }}
      ctx.strokeStyle = "rgba(131, 196, 149, 0.85)"; ctx.lineWidth = 1.6;
      for (let gi = 0; gi < 6; gi++) {{
        for (let gj = 0; gj < 5; gj++) {{
          const [x0,y0] = pts3[gi][gj], [x1,y1] = pts3[gi+1][gj], [x2,y2] = pts3[gi+1][gj+1], [x3,y3] = pts3[gi][gj+1];
          ctx.beginPath(); ctx.moveTo(x0,y0); ctx.lineTo(x1,y1); ctx.lineTo(x2,y2); ctx.lineTo(x3,y3); ctx.closePath(); ctx.stroke();
        }}
      }}

      // 4. ROBÓTICA ASSISTIVA (Mobile assistant + obstacle avoidance trajectory)
      drawCardShell(X2, Y2, W, H, "04", "ROBÓTICA", "NAVEGAÇÃO FÍSICA REAL", "#FDA4AF");
      const ry = Y2 + 195;
      const rx = X2 + 80 + ((t * 95) % 280);
      ctx.strokeStyle = "#FFB347"; ctx.setLineDash([6, 6]); ctx.lineWidth = 2.5;
      ctx.beginPath(); ctx.moveTo(X2 + 65, ry); ctx.quadraticCurveTo(X2 + W / 2, ry - 85, X2 + W - 65, ry); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = "#3A1620"; rr(X2 + W / 2 - 18, ry - 18, 36, 36, 6); ctx.fill();
      ctx.strokeStyle = "#FB7185"; ctx.lineWidth = 2; ctx.stroke();
      const rcy = ry - Math.sin(((rx - (X2 + 65)) / (W - 130)) * Math.PI) * 52;
      ctx.fillStyle = "#D4FFF0"; ctx.beginPath(); ctx.arc(rx, rcy, 15, 0, Math.PI * 2); ctx.fill();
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


def build_root_index(spec: dict, timings: dict, act_b_offset: float) -> str:
    total_dur = float(timings["total_duration"])
    segs = timings["segments"]
    s0_end = float(segs[1]["start"])
    s1_t0 = s0_end
    s1_end = float(segs[2]["start"])
    s2_t0 = s1_end
    s2_end = float(segs[3]["start"])
    s3_t0 = s2_end

    s0_dur = round(s0_end, 3)
    s1_dur = round(s1_end - s1_t0, 3)
    s2_dur = round(s2_end - s2_t0, 3)
    s3_dur = round(total_dur - s3_t0, 3)

    # Act 3A (MEMO official video inside Retina frame) plays until exact "Só que um terceiro artigo" onset
    memo_t0 = round(s2_t0, 3)
    memo_dur = round(act_b_offset, 3)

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
            cues.append({
                "t0": round(ct0, 3),
                "t1": round(ct1, 3),
                "lbl": sc["lbl"],
                "col": sc["col"],
                "cap": cap_html,
            })
    cues[0]["t0"] = 0.0
    cues[-1]["t1"] = round(total_dur + 0.1, 3)
    cuts = [round(s1_t0, 3), round(s2_t0, 3), round(s3_t0, 3)]

    acc1 = "#83C495"
    acc2 = "#FFB347"
    bg = "#05080A"

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <title>{html.escape(spec["title"])}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@700;800&family=Inter:wght@600;700;800&family=JetBrains+Mono:wght@600;700;800&display=swap" rel="stylesheet" />
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {bg}; font-family: Inter, system-ui, sans-serif; }}
    #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: {bg}; }}
    #root > div[data-composition-src] {{ position: absolute; inset: 0; }}

    #stories-hud {{
      position: absolute; top: 34px; left: 48px; right: 48px; z-index: 40;
      display: flex; flex-direction: column; gap: 12px; pointer-events: none;
    }}
    #stories-track {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }}
    .st-seg {{ height: 8px; border-radius: 99px; background: rgba(131, 196, 149, 0.24); overflow: hidden; }}
    .st-fill {{ height: 100%; width: 100%; background: {acc1}; transform-origin: left center; }}
    #hud-meta {{ display: flex; justify-content: space-between; align-items: center; }}
    .brand-plate {{
      padding: 8px 22px; background: {acc1}; color: {bg};
      border-left: 6px solid {acc2};
      font-family: "Barlow Condensed", sans-serif; font-size: 24px; font-weight: 800; letter-spacing: 0.05em;
      transform: skewX(-10deg);
      box-shadow: 0 6px 18px rgba(0, 0, 0, 0.45);
    }}
    .brand-plate > span {{ display: inline-block; transform: skewX(10deg); }}
    .hud-pill {{
      padding: 8px 18px; border-radius: 10px;
      background: #080E12; border: 1.5px solid {acc1};
      color: #E2F3DC; font-family: "JetBrains Mono", monospace; font-size: 19px; font-weight: 800; letter-spacing: 0.05em;
    }}

    #wipe-band {{ position: absolute; inset: 0; z-index: 36; pointer-events: none; overflow: hidden; }}
    #wipe-strip {{ position: absolute; top: 0; bottom: 0; left: 0; width: 84px; display: flex; }}
    .wb-accent {{ width: 64px; height: 100%; background: {acc1}; }}
    .wb-ink {{ width: 6px; height: 100%; background: {bg}; }}
    .wb-gold {{ width: 14px; height: 100%; background: {acc2}; }}

    #av-divider {{ position: absolute; left: 0; top: 1341px; width: 1080px; height: 4px; background: {acc1}; z-index: 30; pointer-events: none; }}

    #captions {{
      position: absolute; left: 44px; right: 44px; top: 1188px; z-index: 42;
      display: flex; justify-content: center; pointer-events: none;
    }}
    .cap-box {{
      display: flex; align-items: center; gap: 18px;
      background: rgba(5, 8, 10, 0.95); border: 2px solid {acc1};
      border-radius: 16px; padding: 14px 24px; color: #F8FAFC;
      font-family: Inter, sans-serif; font-size: 32px; font-weight: 800; line-height: 1.22;
      text-align: center; box-shadow: 0 16px 40px rgba(0, 0, 0, 0.65);
    }}
    .cap-hl {{ color: {acc2}; }}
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
    <video id="memo-vid" data-media="video" src="assets/memo_teaser.mp4" data-start="{memo_t0:.3f}" data-duration="{memo_dur:.3f}" data-media-start="0" muted playsinline style="position:absolute;left:64px;top:584px;width:952px;height:326px;object-fit:contain;background:#ffffff;z-index:16;pointer-events:none;border-radius:8px;border:1.5px solid #475D53;"></video>
    <div id="host-04" data-composition-id="ov_04" data-composition-src="compositions/ov_04.html" data-start="{s3_t0:.3f}" data-duration="{s3_dur:.3f}" style="z-index:17;"></div>

    <video id="av-seg-01" data-media="video" src="assets/avatar_seg_01.mp4" data-start="0" data-duration="{s0_dur:.3f}" data-media-start="0" muted playsinline style="position:absolute;left:0;top:1344px;width:1080px;height:576px;object-fit:cover;z-index:27;pointer-events:none;"></video>
    <video id="av-hold-01" data-media="video" src="assets/avatar_hold_bar.mp4" data-start="{av_hold1_start:.3f}" data-duration="{av_hold1_dur:.3f}" data-media-start="0" muted playsinline style="position:absolute;left:0;top:1344px;width:1080px;height:576px;object-fit:cover;z-index:28;pointer-events:none;"></video>
    <video id="av-seg-02" data-media="video" src="assets/avatar_seg_02.mp4" data-start="{s3_t0:.3f}" data-duration="{av_seg2_dur:.3f}" data-media-start="0" muted playsinline style="position:absolute;left:0;top:1344px;width:1080px;height:576px;object-fit:cover;z-index:27;pointer-events:none;"></video>
    <video id="av-hold" data-media="video" src="assets/avatar_hold_bar.mp4" data-start="{av_hold2_start:.3f}" data-duration="{av_hold2_dur:.3f}" data-media-start="0" muted playsinline style="position:absolute;left:0;top:1344px;width:1080px;height:576px;object-fit:cover;z-index:28;pointer-events:none;"></video>
    <div id="av-divider"></div>

    <div id="wipe-band">
      <div id="wipe-strip"><div class="wb-accent"></div><div class="wb-ink"></div><div class="wb-gold"></div></div>
    </div>

    <div id="stories-hud">
      <div id="stories-track">
        <div class="st-seg"><div class="st-fill" id="sf-1"></div></div>
        <div class="st-seg"><div class="st-fill" id="sf-2"></div></div>
        <div class="st-seg"><div class="st-fill" id="sf-3"></div></div>
        <div class="st-seg"><div class="st-fill" id="sf-4"></div></div>
      </div>
      <div id="hud-meta">
        <div class="brand-plate"><span>{html.escape(spec["hud_brand"])}</span></div>
        <span class="hud-pill" id="hud-counter">{html.escape(spec["scenes"][0]["lbl"])}</span>
      </div>
    </div>

    <div id="captions">
      <div class="cap-box">
        <div class="vp-bars" aria-hidden="true">
          <div class="vp-b" id="vp-1"></div><div class="vp-b" id="vp-2"></div><div class="vp-b" id="vp-3"></div><div class="vp-b" id="vp-4"></div><div class="vp-b" id="vp-5"></div>
        </div>
        <div id="cap-text"></div>
      </div>
    </div>
  </div>

  <script>
    const cuts = {json.dumps(cuts)};
    const cues = {json.dumps(cues, ensure_ascii=False)};
    const segBounds = {json.dumps([[round(t0, 3), round(t1, 3), "#83C495"] for (t0, t1) in seg_windows])};
    const S0_END = {s0_dur:.3f};
    const S3_START = {s3_t0:.3f};
    const MEMO_T0 = {memo_t0:.3f};
    const MEMO_T1 = {round(memo_t0 + memo_dur, 3):.3f};

    const counterEl = document.getElementById("hud-counter");
    const capWrap = document.getElementById("captions");
    const capEl = document.getElementById("cap-text");
    const avDiv = document.getElementById("av-divider");
    const wipeEl = document.getElementById("wipe-strip");
    const memoEl = document.getElementById("memo-vid");
    const fills = Array.from({{ length: 4 }}, (_, i) => document.getElementById("sf-" + (i + 1)));
    const vpBars = Array.from({{ length: 5 }}, (_, i) => document.getElementById("vp-" + (i + 1)));

    const tl = gsap.timeline({{ paused: true }});
    gsap.set(wipeEl, {{ x: -160 }});
    for (const tc of cuts) {{
      tl.fromTo(wipeEl, {{ x: -140 }}, {{ x: 1140, duration: 0.22, ease: "power2.inOut", immediateRender: false }}, Math.max(0, tc - 0.11));
    }}

    function updateHUD(t) {{
      const cue = cues.find(c => t >= c.t0 && t < c.t1) || cues[cues.length - 1];
      if (counterEl.textContent !== cue.lbl) {{
        counterEl.textContent = cue.lbl;
      }}
      if (capEl.innerHTML !== cue.cap) capEl.innerHTML = cue.cap;

      const avActive = (t < S0_END) || (t >= S3_START);
      capWrap.style.top = avActive ? "1188px" : "1512px";
      avDiv.style.opacity = avActive ? "1" : "0";
      memoEl.style.opacity = (t >= MEMO_T0 && t < MEMO_T1) ? "1" : "0";

      for (let i = 0; i < 4; i++) {{
        const [b0, b1, bCol] = segBounds[i];
        let p = 0;
        if (t >= b1) p = 1;
        else if (t > b0) p = (t - b0) / (b1 - b0);
        fills[i].style.transform = "scaleX(" + p.toFixed(4) + ")";
        fills[i].style.background = bCol;
      }}
      for (let k = 0; k < 5; k++) {{
        const amp = 0.25 + 0.72 * Math.abs(Math.sin(t * 11.5 + k * 1.35));
        vpBars[k].style.transform = "scaleY(" + amp.toFixed(3) + ")";
      }}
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
    spec = next(s for s in SHORTS_6DAYS if s["slug"] == "short_06_dom_world_models")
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
    link_or_copy(SRC_MEDIA / "survey_2609_teaser.png", ASSETS_DIR / "survey_2609_teaser.png")
    link_or_copy(SRC_MEDIA / "site_memo_4d.png", ASSETS_DIR / "site_memo_4d.png")
    link_or_copy(SRC_MEDIA / "site_arxiv_2609.png", ASSETS_DIR / "site_arxiv_2609.png")
    link_or_copy(SRC_MEDIA / "site_arxiv_2607.png", ASSETS_DIR / "site_arxiv_2607.png")
    link_or_copy(SRC_MEDIA / "memo_pipeline.png", ASSETS_DIR / "memo_pipeline.png")
    link_or_copy(SRC_MEDIA / "memo_teaser.mp4", ASSETS_DIR / "memo_teaser.mp4")
    link_or_copy(SRC_MEDIA / "logo_arxiv.svg", ASSETS_DIR / "logo_arxiv.svg")
    link_or_copy(SRC_MEDIA / "logo_blender.svg", ASSETS_DIR / "logo_blender.svg")

    act_b_offset = 10.25
    durs = [
        round(float(segs[1]["start"]), 3),
        round(float(segs[2]["start"]) - float(segs[1]["start"]), 3),
        round(float(segs[3]["start"]) - float(segs[2]["start"]), 3),
        round(total_dur - float(segs[3]["start"]), 3),
    ]
    (COMP_DIR / "ov_01.html").write_text(build_ov_01(durs[0]), encoding="utf-8")
    (COMP_DIR / "ov_02.html").write_text(build_ov_02(durs[1]), encoding="utf-8")
    (COMP_DIR / "ov_03.html").write_text(build_ov_03(durs[2], act_b_offset), encoding="utf-8")
    (COMP_DIR / "ov_04.html").write_text(build_ov_04(durs[3]), encoding="utf-8")
    (HF_DIR / "index.html").write_text(build_root_index(spec, timings, act_b_offset), encoding="utf-8")

    print(f"[OK] Built bespoke Short 06 HyperFrames project -> {HF_DIR}", flush=True)
    if "--render" in sys.argv:
        os.environ["PATH"] = r"D:\Utilitarios\ffmpeg\bin;" + os.environ.get("PATH", "")
        for gate in (
            [NPX_EXE, "-y", "hyperframes", "lint", "--json"],
            [NPX_EXE, "-y", "hyperframes", "validate", "--json"],
            [NPX_EXE, "-y", "hyperframes", "render", "--strict", "--output", str(OUT_MP4)],
        ):
            subprocess.run(gate, cwd=str(HF_DIR), check=True)
        print(f"[OK] Rendered Short 06 -> {OUT_MP4}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
