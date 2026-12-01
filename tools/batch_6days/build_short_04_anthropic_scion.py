"""Bespoke HyperFrames generator for Short 04: Anthropic Git -> Scion (Style: visual-investigation + transit-map)."""

from __future__ import annotations

import html
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
SHORT_DIR = REPO_ROOT / "output" / "2026-11-26" / "short_04_sex_anthropic_scion"
SRC_MEDIA = SHORT_DIR / "source_media"
HF_DIR = SHORT_DIR / "hyperframes"
ASSETS_DIR = HF_DIR / "assets"
COMP_DIR = HF_DIR / "compositions"
OUT_MP4 = SHORT_DIR / "final_short_04_sex_anthropic_scion.mp4"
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
  <link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,wght@0,700;1,600&family=Inter:wght@600;700;800&family=JetBrains+Mono:wght@600;700;800&display=swap" rel="stylesheet" />
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: 1080px; height: 1920px; overflow: hidden; background: transparent; font-family: Inter, sans-serif; }
    #root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #0B0C0E; }
    canvas.stage-cv { position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 2; }
    .hdr-plate {
      position: absolute; left: 48px; right: 48px; top: 146px; z-index: 6;
      background: #141619; border: 1.5px solid #2E3238; border-left: 8px solid #FF4A2E;
      border-radius: 12px; padding: 14px 22px; display: flex; justify-content: space-between; align-items: center; gap: 14px;
      box-shadow: 0 12px 30px rgba(0,0,0,0.65);
    }
    .hdr-copy { flex: 1; min-width: 0; }
    .hdr-kicker { font-family: "JetBrains Mono", monospace; font-size: 16px; font-weight: 800; color: #FF4A2E; letter-spacing: 0.08em; }
    .hdr-title { font-family: "Source Serif 4", serif; font-size: 40px; font-weight: 700; line-height: 1.08; color: #ECEAE4; }
    .hdr-sub { margin-top: 4px; font-size: 18px; font-weight: 600; color: #CBD5E1; }
    .logo-row { display: flex; align-items: center; gap: 8px; }
    .logo-pill { display: inline-flex; align-items: center; gap: 6px; padding: 6px 10px; border-radius: 8px; background: #1C1F24; border: 1.5px solid #2E3238; color: #ECEAE4; font-family: "JetBrains Mono", monospace; font-size: 13px; font-weight: 800; }
    .logo-pill img { height: 22px; width: auto; display: block; }
    .glass-stage { perspective: 1400px; pointer-events: none; }
    .glass-blade {
      position: relative; overflow: hidden; border-radius: 14px; padding: 10px 12px;
      background: linear-gradient(145deg, rgba(228,224,212,0.22), rgba(20,22,25,0.88) 58%, rgba(11,12,14,0.95));
      border: 1.5px solid rgba(255,74,46,0.55); box-shadow: 0 24px 48px rgba(0,0,0,0.78);
      transform-style: preserve-3d;
    }
    .glass-bar { display: flex; justify-content: space-between; align-items: center; background: #0B0C0E; border-radius: 8px; padding: 6px 12px; margin-bottom: 8px; font-family: "JetBrains Mono", monospace; font-size: 15px; font-weight: 800; color: #ECEAE4; border: 1px solid #2E3238; }
    .glass-sheen { position: absolute; top: -40%; bottom: -40%; width: 22%; left: -30%; pointer-events: none; z-index: 8; background: linear-gradient(105deg, transparent 0%, rgba(255,255,255,0.3) 50%, transparent 100%); }
    .cutout-wrap { position: relative; border-radius: 8px; overflow: hidden; background: #F5F2EB; }
    .cutout-wrap img { width: 100%; height: auto; display: block; }
    .hl-stroke { position: absolute; border-radius: 4px; transform-origin: left center; mix-blend-mode: multiply; pointer-events: none; z-index: 5; }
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
        <div class="hdr-kicker">SEX · INVESTIGAÇÃO · ANTHROPIC ENGINEERING</div>
        <div class="hdr-title">Agentes Escreveram Rápido Demais Pro Git</div>
        <div class="hdr-sub">Monorepo atingiu escala de máquina antes da infraestrutura humana</div>
      </div>
      <div class="logo-row">
        <div class="logo-pill"><img src="../assets/logo_anthropic.svg" alt="Anthropic" /></div>
        <div class="logo-pill"><img src="../assets/logo_git.svg" alt="Git" /></div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#0B0C0E"; ctx.fillRect(0, 0, 1080, 1920);
      const bx = 52, by = 304, bw = 976, bh = 860;
      ctx.fillStyle = "#141619"; rr(bx, by, bw, bh, 16); ctx.fill(); ctx.strokeStyle = "#2E3238"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#FF4A2E"; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("T+00.0s · FILA DE MERGES DO MONOREPO vs. GARGALO GIT", bx + 28, by + 38);

      // Left: Human Git Commit Lane -> Right: Claude Agents Flooding
      for (let i = 0; i < 10; i++) {{
        const px = bx + 48 + ((t * 210 + i * 72) % 440), py = by + 160 + (i % 4) * 74;
        ctx.fillStyle = i % 2 === 0 ? "#F59E0B" : "#FF4A2E"; rr(px, py, 44, 24, 5); ctx.fill();
      }}
      ctx.strokeStyle = "#ECEAE4"; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(bx + 520, by + 130); ctx.lineTo(bx + 520, by + 440); ctx.stroke();
      ctx.fillStyle = "#2B1215"; rr(bx + 548, by + 150, 390, 270, 14); ctx.fill(); ctx.strokeStyle = "#FF4A2E"; ctx.lineWidth = 3; ctx.stroke();
      ctx.fillStyle = "#FF4A2E"; ctx.font = "800 26px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
      ctx.fillText("⚠ GIT LOCK CONTENTION", bx + 743, by + 230);
      ctx.fillStyle = "#ECEAE4"; ctx.font = "800 54px 'JetBrains Mono', monospace";
      ctx.fillText(String(Math.floor(2500 + Math.min(1, t / 4.2) * 27901)).replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, ".") + "/DIA", bx + 743, by + 310);
      ctx.fillStyle = "#CBD5E1"; ctx.font = "700 18px Inter, sans-serif"; ctx.fillText("merges diários de agentes Claude", bx + 743, by + 360);

      // Evidence summary strip
      const metrics = [["MAIN BRANCH", "~100 GB", "#F59E0B"], ["CHECKOUTS CI", "25M / DIA", "#ECEAE4"], ["TROCA DE VCS", "5 MESES", "#FF4A2E"]];
      metrics.forEach(([k, v, c], idx) => {{
        const mx = bx + 28 + idx * 314;
        ctx.fillStyle = "#0B0C0E"; rr(mx, by + 510, 292, 290, 14); ctx.fill(); ctx.strokeStyle = c; ctx.lineWidth = 2; ctx.stroke();
        ctx.fillStyle = "#8B9097"; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText(k, mx + 146, by + 575);
        ctx.fillStyle = c; ctx.font = "800 44px 'JetBrains Mono', monospace"; ctx.fillText(v, mx + 146, by + 685);
      }});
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
    #ant-stage {{ position: absolute; left: 52px; top: 300px; width: 976px; z-index: 6; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_02" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">02 · EVIDÊNCIA OFICIAL · MAI → SET/2026</div>
        <div class="hdr-title">De 2.500 Para 30.000+ Merges/Dia</div>
        <div class="hdr-sub">~100 GB no histórico do main · 25 milhões de checkouts diários em CI</div>
      </div>
      <div class="logo-pill"><img src="../assets/logo_claude.svg" alt="Claude" /><span>CLAUDE</span></div>
    </div>
    <div id="ant-stage" class="glass-stage">
      <div id="ant-blade" class="glass-blade">
        <div class="glass-bar"><span>anthropic.com/engineering/redesigning-source-control</span><span style="color:#FF4A2E;">EVIDÊNCIA PRIMÁRIA</span></div>
        <div class="cutout-wrap">
          <img src="../assets/site_anthropic_scion.png" alt="Anthropic Redesigning Source Control" />
          <div id="hl-2500" class="hl-stroke" style="left:48.8%;top:35.0%;width:24.8%;height:4.0%;background:rgba(245,158,11,0.58);"></div>
          <div id="hl-30k" class="hl-stroke" style="left:46.8%;top:40.0%;width:15.8%;height:4.0%;background:rgba(255,74,46,0.55);"></div>
        </div>
        <div id="sheen-02" class="glass-sheen"></div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const blade = document.getElementById("ant-blade"), sheen = document.getElementById("sheen-02"), hl1 = document.getElementById("hl-2500"), hl2 = document.getElementById("hl-30k");
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#0B0C0E"; ctx.fillRect(0, 0, 1080, 1920);
      blade.style.transform = `translateY(${{(Math.sin(t * 1.6) * 4).toFixed(1)}}px) rotateX(2.0deg) rotateY(${{(Math.sin(t * 0.85) * 3.0).toFixed(2)}}deg)`;
      sheen.style.left = (((t * 0.34) % 1.8) * 100 - 35).toFixed(1) + "%";
      hl1.style.transform = `scaleX(${{smoothstep(1.2, 3.8, t).toFixed(3)}})`;
      hl2.style.transform = `scaleX(${{smoothstep(4.2, 6.5, t).toFixed(3)}})`;

      // Forensic Evidence Strip below glass blade (y=1015..1470)
      const bx = 52, by = 1015, bw = 976, bh = 455;
      ctx.fillStyle = "#141619"; rr(bx, by, bw, bh, 16); ctx.fill(); ctx.strokeStyle = "#2E3238"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#ECEAE4"; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("CUSTO DE TRÁFEGO GIT SEM CACHE vs. CARGA EM SERVIDOR", bx + 28, by + 38);
      const pts = [[0, 2500], [1, 4800], [2, 9200], [3, 18500], [4, 30401]];
      const prog = smoothstep(0.8, 9.5, t);
      ctx.strokeStyle = "#FF4A2E"; ctx.lineWidth = 5; ctx.beginPath();
      for (let i = 0; i < pts.length; i++) {{
        const px = bx + 65 + (pts[i][0] / 4) * 520 * prog, py = by + 365 - (pts[i][1] / 32000) * 265;
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }}
      ctx.stroke();
      [["MAI/26", "2.500/dia", by + 110, "#94A3B8"], ["SET/26", "30.401/dia", by + 205, "#FF4A2E"], ["CHECKOUTS", "25M / dia", by + 300, "#F59E0B"]].forEach(([dt, vl, y, cl]) => {{
        ctx.fillStyle = "#0B0C0E"; rr(bx + 625, y, 320, 78, 10); ctx.fill(); ctx.strokeStyle = cl; ctx.lineWidth = 2; ctx.stroke();
        ctx.fillStyle = "#8B9097"; ctx.font = "800 15px 'JetBrains Mono', monospace"; ctx.fillText(dt, bx + 645, y + 30);
        ctx.fillStyle = cl; ctx.font = "800 26px 'JetBrains Mono', monospace"; ctx.fillText(vl, bx + 645, y + 60);
      }});
      ctx.fillStyle = "#ECEAE4"; ctx.font = "700 19px Inter, sans-serif";
      ctx.fillText("25 milhões de checkouts em ~25 GB compactado > 600 PB/dia sem otimização", bx + 28, by + bh - 24);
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
    #ant2-stage {{ position: absolute; left: 52px; top: 960px; width: 976px; z-index: 6; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_03" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">03 · SCION + ANTIQUE · DEBATE COM META MONONOKE</div>
        <div class="hdr-title">Scion no Servidor em 5 Meses (Com Claude)</div>
        <div class="hdr-sub">Controle de versão sem clone local + atualização reconhecendo Mononoke</div>
      </div>
      <div class="logo-pill"><img src="../assets/logo_meta.svg" alt="Meta" /><span>MONONOKE</span></div>
    </div>
    <div id="ant2-stage" class="glass-stage">
      <div id="ant2-blade" class="glass-blade" style="border-color:rgba(245,158,11,0.55);">
        <div class="glass-bar"><span>anthropic.com/engineering/building-c-compiler</span><span style="color:#F59E0B;">PARALELISMO CLAUDE</span></div>
        <div class="cutout-wrap"><img src="../assets/site_anthropic_compiler.png" alt="Anthropic Building C Compiler" /></div>
        <div id="sheen-03" class="glass-sheen"></div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const blade = document.getElementById("ant2-blade"), sheen = document.getElementById("sheen-03");
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#0B0C0E"; ctx.fillRect(0, 0, 1080, 1920);
      blade.style.transform = `translateY(${{(Math.sin(t * 1.6) * 4).toFixed(1)}}px) rotateX(2.0deg) rotateY(${{(Math.sin(t * 0.85) * 3.0).toFixed(2)}}deg)`;
      sheen.style.left = (((t * 0.34) % 1.8) * 100 - 35).toFixed(1) + "%";

      // Transit-Map Architecture: Client Agents -> Scion Server -> Antique Review (y=302..935)
      const bx = 52, by = 302, bw = 976, bh = 632;
      ctx.fillStyle = "#141619"; rr(bx, by, bw, bh, 16); ctx.fill(); ctx.strokeStyle = "#FF4A2E"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = "#FF4A2E"; ctx.font = "800 19px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("MAPA DE TRÂNSITO VCS: AGENTES → SCION SERVER → ANTIQUE", bx + 28, by + 38);

      const stations = [[bx + 150, "AGENTES CLAUDE", "Sem clone 100 GB", "#F59E0B"], [bx + 490, "SCION (5 MESES)", "Estado no Servidor", "#FF4A2E"], [bx + 826, "ANTIQUE", "Revisão & Merge", "#10B981"]];
      ctx.strokeStyle = "#ECEAE4"; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(bx + 150, by + 195); ctx.lineTo(bx + 826, by + 195); ctx.stroke();
      for (let p = 0; p < 4; p++) {{
        const px = bx + 150 + ((t * 240 + p * 170) % 676);
        ctx.fillStyle = "#FF4A2E"; ctx.beginPath(); ctx.arc(px, by + 195, 11, 0, Math.PI * 2); ctx.fill();
      }}
      stations.forEach(([sx, ttl, sub, cl]) => {{
        ctx.fillStyle = "#0B0C0E"; rr(sx - 125, by + 115, 250, 160, 14); ctx.fill(); ctx.strokeStyle = cl; ctx.lineWidth = 3; ctx.stroke();
        ctx.fillStyle = cl; ctx.font = "800 22px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText(ttl, sx, by + 186);
        ctx.fillStyle = "#CBD5E1"; ctx.font = "700 18px Inter, sans-serif"; ctx.fillText(sub, sx, by + 228);
      }});

      // Community Debate Telegram Card (Meta Mononoke recognition)
      const dy = by + 320, rev = smoothstep(5.5, 8.2, t);
      ctx.fillStyle = "#E4E0D4"; rr(bx + 36, dy, bw - 72, 276, 12); ctx.fill();
      ctx.strokeStyle = "#FF4A2E"; ctx.lineWidth = 3; ctx.stroke();
      ctx.fillStyle = "#1D1D1B"; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("TELEGRAMA DE AUDITORIA · HACKER NEWS & META MONONOKE", bx + 64, dy + 44);
      ctx.fillStyle = "#1D1D1B"; ctx.font = "700 24px Inter, sans-serif";
      ctx.fillText("Engenheiros apontaram paralelos com o Mononoke (Meta, open source).", bx + 64, dy + 104);
      ctx.fillStyle = `rgba(255, 74, 46, ${{(0.25 + 0.75 * rev).toFixed(2)}})`; rr(bx + 64, dy + 144, bw - 128, 96, 8); ctx.fill();
      ctx.fillStyle = "#FFFFFF"; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
      ctx.fillText("✓ ATUALIZAÇÃO: Anthropic citou Mononoke & Sapling (Meta)", bx + bw / 2, dy + 200);
      ctx.textAlign = "left";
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
    #cta-pill {{ position: absolute; left: 52px; right: 52px; top: 1084px; height: 74px; background: #141619; border: 2.5px solid #FF4A2E; border-radius: 999px; display: flex; align-items: center; justify-content: center; font-family: "JetBrains Mono", monospace; font-size: 23px; font-weight: 800; color: #FF4A2E; z-index: 6; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_04" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">2 ARTIGOS DA ANTHROPIC NA DESCRIÇÃO</div>
        <div class="hdr-title">O Gargalo Mudou: Não Falta Código</div>
        <div class="hdr-sub">Revisão, build, CI e controle de versão na era dos agentes</div>
      </div>
      <div class="logo-row">
        <div class="logo-pill"><img src="../assets/logo_anthropic.svg" alt="Anthropic" /></div>
        <div class="logo-pill"><img src="../assets/logo_git.svg" alt="Git" /></div>
      </div>
    </div>
    <div id="cta-pill">E AÍ: SEU TIME JÁ SENTIU ESSE GARGALO?</div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#0B0C0E"; ctx.fillRect(0, 0, 1080, 1920);
      const rows = [
        ["MERGES / DIA", "2.500 → 30.000+", "12x em 4 meses", "#FF4A2E"],
        ["CHECKOUTS CI", "25 milhões / dia", "Infra além do Git", "#F59E0B"],
        ["SOLUÇÃO INTERNA", "Scion + Antique", "Migrado em 5 meses", "#ECEAE4"],
      ];
      rows.forEach(([k, v, s, c], i) => {{
        const y = 320 + i * 246, wPulse = 0.72 + 0.28 * Math.sin(t * 3 + i);
        ctx.fillStyle = "#141619"; rr(52, y, 976, 222, 16); ctx.fill(); ctx.strokeStyle = c; ctx.lineWidth = 2.5; ctx.stroke();
        ctx.fillStyle = "#8B9097"; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "left"; ctx.fillText(k, 86, y + 52);
        ctx.fillStyle = c; ctx.font = "800 54px 'JetBrains Mono', monospace"; ctx.fillText(v, 86, y + 125);
        ctx.fillStyle = "#CBD5E1"; ctx.font = "700 22px Inter, sans-serif"; ctx.fillText(s, 86, y + 178);
        ctx.fillStyle = c; ctx.globalAlpha = 0.25 + 0.55 * wPulse; rr(740, y + 72, 240, 76, 10); ctx.fill(); ctx.globalAlpha = 1;
        ctx.fillStyle = "#0B0C0E"; ctx.font = "800 22px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText("VERIFICADO ✓", 860, y + 118);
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
    acc1, acc2, bg = "#FF4A2E", "#F59E0B", "#0B0C0E"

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
    .st-seg {{ height: 8px; border-radius: 99px; background: rgba(255, 74, 46, 0.24); overflow: hidden; }}
    .st-fill {{ height: 100%; width: 100%; background: {acc1}; transform-origin: left center; }}
    #hud-meta {{ display: flex; justify-content: space-between; align-items: center; }}
    .brand-plate {{ padding: 8px 22px; background: {acc1}; color: #FFFFFF; border-left: 6px solid {acc2}; font-family: "JetBrains Mono", monospace; font-size: 20px; font-weight: 800; transform: skewX(-10deg); }}
    .brand-plate > span {{ display: inline-block; transform: skewX(10deg); }}
    .hud-pill {{ padding: 8px 18px; border-radius: 10px; background: #141619; border: 1.5px solid {acc1}; color: #ECEAE4; font-family: "JetBrains Mono", monospace; font-size: 18px; font-weight: 800; }}
    #wipe-band {{ position: absolute; inset: 0; z-index: 36; pointer-events: none; overflow: hidden; }}
    #wipe-strip {{ position: absolute; top: 0; bottom: 0; left: 0; width: 84px; display: flex; }}
    #av-divider {{ position: absolute; left: 0; top: 1341px; width: 1080px; height: 4px; background: {acc1}; z-index: 30; pointer-events: none; }}
    #captions {{ position: absolute; left: 44px; right: 44px; top: 1188px; z-index: 42; display: flex; justify-content: center; pointer-events: none; }}
    .cap-box {{ display: flex; align-items: center; gap: 18px; background: rgba(11, 12, 14, 0.95); border: 2px solid {acc1}; border-radius: 16px; padding: 14px 24px; color: #F8FAFC; font-size: 32px; font-weight: 800; line-height: 1.22; text-align: center; }}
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
    spec = next(s for s in SHORTS_6DAYS if s["slug"] == "short_04_sex_anthropic_scion")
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
    for asset in ("site_anthropic_scion.png", "site_anthropic_compiler.png", "logo_anthropic.svg", "logo_claude.svg", "logo_git.svg", "logo_meta.svg"):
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
    print(f"[OK] Built Short 04 HyperFrames project -> {HF_DIR}", flush=True)

    if "--render" in sys.argv:
        os.environ["PATH"] = r"D:\Utilitarios\ffmpeg\bin;" + os.environ.get("PATH", "")
        for gate in (
            [NPX_EXE, "-y", "hyperframes", "lint", "--json"],
            [NPX_EXE, "-y", "hyperframes", "validate", "--json"],
            [NPX_EXE, "-y", "hyperframes", "render", "--strict", "--output", str(OUT_MP4)],
        ):
            subprocess.run(gate, cwd=str(HF_DIR), check=True)
        print(f"[OK] Rendered Short 04 -> {OUT_MP4}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
