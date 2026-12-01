"""Bespoke HyperFrames generator for Short 01: Lightricks/LTX-2.5 (Style: kino-montage + living-screencast)."""

from __future__ import annotations

import html
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
SHORT_DIR = REPO_ROOT / "output" / "2026-11-26" / "short_01_seg_ltx25"
SRC_MEDIA = SHORT_DIR / "source_media"
HF_DIR = SHORT_DIR / "hyperframes"
ASSETS_DIR = HF_DIR / "assets"
COMP_DIR = HF_DIR / "compositions"
OUT_MP4 = SHORT_DIR / "final_short_01_seg_ltx25.mp4"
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
  <link href="https://fonts.googleapis.com/css2?family=Oswald:wght@600;700&family=Inter:wght@600;700;800&family=JetBrains+Mono:wght@600;700;800&display=swap" rel="stylesheet" />
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: 1080px; height: 1920px; overflow: hidden; background: transparent; font-family: Inter, sans-serif; }
    #root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #0B0D12; }
    canvas.stage-cv { position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 2; }
    .hdr-plate {
      position: absolute; left: 48px; right: 48px; top: 146px; z-index: 6;
      background: #141210; border: 2px solid #38BDF8; border-left: 8px solid #D52B1E;
      border-radius: 12px; padding: 14px 22px; display: flex; justify-content: space-between; align-items: center; gap: 16px;
      box-shadow: 0 14px 32px rgba(0, 0, 0, 0.68);
    }
    .hdr-copy { flex: 1; min-width: 0; }
    .hdr-kicker { font-family: "JetBrains Mono", monospace; font-size: 17px; font-weight: 800; color: #38BDF8; letter-spacing: 0.08em; }
    .hdr-title { font-family: "Oswald", sans-serif; font-size: 46px; font-weight: 700; line-height: 1.04; color: #EDE4D0; text-transform: uppercase; }
    .hdr-sub { margin-top: 4px; font-size: 19px; font-weight: 600; color: #CBD5E1; }
    .logo-pill { display: inline-flex; align-items: center; gap: 8px; padding: 6px 12px; border-radius: 8px; background: #1E293B; border: 1.5px solid #38BDF8; color: #EDE4D0; font-family: "JetBrains Mono", monospace; font-size: 14px; font-weight: 800; }
    .logo-pill img { height: 24px; width: auto; display: block; }
    .glass-stage { perspective: 1400px; pointer-events: none; }
    .glass-blade {
      position: relative; overflow: hidden; border-radius: 14px; padding: 10px 12px;
      background: linear-gradient(145deg, rgba(56, 189, 248, 0.22), rgba(14, 20, 32, 0.88) 55%, rgba(11, 13, 18, 0.94));
      border: 1.5px solid rgba(56, 189, 248, 0.55); box-shadow: 0 24px 48px rgba(0, 0, 0, 0.78);
      transform-style: preserve-3d;
    }
    .glass-bar { display: flex; justify-content: space-between; align-items: center; background: #0B0D12; border-radius: 8px; padding: 6px 12px; margin-bottom: 8px; font-family: "JetBrains Mono", monospace; font-size: 15px; font-weight: 800; color: #EDE4D0; border: 1px solid rgba(56, 189, 248, 0.4); }
    .glass-sheen { position: absolute; top: -40%; bottom: -40%; width: 22%; left: -30%; pointer-events: none; z-index: 8; background: linear-gradient(105deg, transparent 0%, rgba(255, 255, 255, 0.30) 50%, transparent 100%); }
    .cutout-wrap { position: relative; border-radius: 8px; overflow: hidden; background: #0D1117; }
    .cutout-wrap img { width: 100%; height: auto; display: block; }
    .hl-stroke { position: absolute; border-radius: 4px; transform-origin: left center; pointer-events: none; z-index: 5; }
  </style>"""


def build_ov_01(dur: float) -> str:
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
{SHARED_HEAD}
  <style>
    #hf-stage {{ position: absolute; left: 68px; top: 300px; width: 944px; z-index: 6; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_01" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">SEG · RADAR OPEN SOURCE · MONTAGEM ÁUDIO-VISUAL</div>
        <div class="hdr-title">Vídeo e Som Juntos em 1 Passada</div>
        <div class="hdr-sub">Lightricks/LTX-2.5 · +3,08M downloads no último mês no Hugging Face</div>
      </div>
      <div class="logo-pill"><img src="../assets/logo_hf.svg" alt="Hugging Face" /><span>HF</span></div>
    </div>
    <div id="hf-stage" class="glass-stage">
      <div id="hf-blade" class="glass-blade">
        <div class="glass-bar">
          <span>huggingface.co/Lightricks/LTX-2.5 · PÁGINA OFICIAL</span>
          <span style="color:#F59E0B;">3.080.701 DOWNLOADS</span>
        </div>
        <div class="cutout-wrap">
          <img src="../assets/site_hf_ltx25.png" alt="Hugging Face Lightricks LTX-2.5" />
          <div id="hl-dl" class="hl-stroke" style="left:60.5%;top:52.0%;width:10.5%;height:5.0%;background:rgba(245,158,11,0.55);"></div>
        </div>
        <div id="sheen-01" class="glass-sheen"></div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const blade = document.getElementById("hf-blade"), sheen = document.getElementById("sheen-01"), hl = document.getElementById("hl-dl");
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#0B0D12"; ctx.fillRect(0, 0, 1080, 1920);
      // Constructivist diagonal stripe & 16mm cinema sprockets
      ctx.save(); ctx.translate(540, 740); ctx.rotate(-0.31);
      ctx.fillStyle = "rgba(213, 43, 30, 0.16)"; ctx.fillRect(-700, -90, 1400, 180);
      ctx.fillStyle = "rgba(56, 189, 248, 0.08)"; ctx.fillRect(-700, 110, 1400, 70);
      ctx.restore();
      const sprY = (t * 90) % 52;
      ctx.fillStyle = "#141210"; ctx.fillRect(0, 290, 34, 890); ctx.fillRect(1046, 290, 34, 890);
      ctx.fillStyle = "#EDE4D0";
      for (let y = 290 - sprY; y < 1180; y += 52) {{ rr(9, y, 16, 28, 3); ctx.fill(); rr(1055, y, 16, 28, 3); ctx.fill(); }}

      blade.style.transform = `translateY(${{(Math.sin(t * 1.8) * 4).toFixed(1)}}px) rotateX(2.4deg) rotateY(${{(Math.sin(t * 1.1) * 3.8).toFixed(2)}}deg)`;
      sheen.style.left = (((t * 0.36) % 1.8) * 100 - 35).toFixed(1) + "%";
      hl.style.transform = `scaleX(${{smoothstep(0.6, 2.2, t).toFixed(3)}})`;

      // Bottom synchronized cinema waveform strip (y=755..1160)
      const bx = 68, by = 760, bw = 944, bh = 398;
      ctx.fillStyle = "#11151E"; rr(bx, by, bw, bh, 14); ctx.fill();
      ctx.strokeStyle = "#38BDF8"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#38BDF8"; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("CH1: FRAMES DE VÍDEO (24 FPS) + CH2: ÁUDIO SINCRONIZADO NA MESMA PASSADA", bx + 24, by + 34);
      for (let i = 0; i < 6; i++) {{
        const fx = bx + 24 + i * 150, act = i === Math.floor((t * 4.5) % 6);
        ctx.fillStyle = act ? "#1E293B" : "#0B0D12"; rr(fx, by + 56, 138, 92, 8); ctx.fill();
        ctx.strokeStyle = act ? "#D52B1E" : "#334155"; ctx.lineWidth = 2; ctx.stroke();
        ctx.fillStyle = act ? "#F59E0B" : "#94A3B8"; ctx.font = "800 17px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
        ctx.fillText("FRAME 0" + (i + 1), fx + 69, by + 109);
      }}
      for (let b = 0; b < 32; b++) {{
        const amp = 24 + 98 * Math.abs(Math.sin(t * 7.2 + b * 0.42)) * Math.sin((b / 31) * Math.PI);
        ctx.fillStyle = b % 4 === 0 ? "#D52B1E" : (b % 2 === 0 ? "#F59E0B" : "#38BDF8");
        rr(bx + 32 + b * 28, by + 272 - amp * 0.5, 18, amp, 4); ctx.fill();
      }}
      ctx.fillStyle = "#EDE4D0"; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
      ctx.fillText("ZERO DUBLAGEM DEPOIS: SOM & IMAGEM NASCEM JUNTOS", bx + bw / 2, by + bh - 24);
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
    #retina-cinema {{
      position: absolute; left: 48px; top: 300px; width: 984px; height: 590px; border-radius: 22px;
      background: linear-gradient(155deg, #273244 0%, #0A0E16 55%, #161F2D 100%);
      border: 3px solid #64748B; padding: 12px 16px; z-index: 4; overflow: hidden;
      box-shadow: 0 24px 52px rgba(0, 0, 0, 0.82), inset 0 1px 0 rgba(255, 255, 255, 0.25);
    }}
    .ret-bar {{ display: flex; justify-content: space-between; align-items: center; font-family: "JetBrains Mono", monospace; font-size: 15px; font-weight: 800; color: #EDE4D0; margin-bottom: 6px; }}
    .dots {{ display: flex; align-items: center; gap: 7px; }}
    .dot {{ width: 11px; height: 11px; border-radius: 50%; }}
    #ret-prog {{ position: absolute; left: 20px; right: 20px; bottom: 10px; height: 6px; background: rgba(56, 189, 248, 0.2); border-radius: 99px; overflow: hidden; }}
    #ret-fill {{ height: 100%; width: 100%; background: #D52B1E; transform-origin: left center; }}
    #arxiv-stage {{ position: absolute; left: 68px; top: 920px; width: 944px; z-index: 6; opacity: 0; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_02" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">02 · LIGHTRICKS LTX-2.5 · ARQUITETURA DiT DUAL-STREAM</div>
        <div class="hdr-title">Vídeo + Áudio no Mesmo Fluxo DiT</div>
        <div class="hdr-sub">Bidirecional: fluxo de vídeo troca atenção cruzada com áudio nativo</div>
      </div>
      <div class="logo-pill"><img src="../assets/logo_github.svg" alt="GitHub" /><span>LTX-2</span></div>
    </div>
    <div id="retina-cinema">
      <div class="ret-bar">
        <span class="dots"><span class="dot" style="background:#D52B1E;"></span><span class="dot" style="background:#F59E0B;"></span><span class="dot" style="background:#38BDF8;"></span><span>VÍDEO OFICIAL · LTX-2.5</span></span>
        <span id="tc-lbl" style="color:#38BDF8;">TC 00:00:00 · 30 FPS</span>
      </div>
      <div id="ret-prog"><div id="ret-fill"></div></div>
      <div id="sheen-ret" class="glass-sheen"></div>
    </div>
    <div id="arxiv-stage" class="glass-stage">
      <div id="arxiv-blade" class="glass-blade">
        <div class="glass-bar">
          <span style="display:flex;align-items:center;gap:8px;"><span class="logo-pill" style="background:#fff;padding:3px 8px;"><img src="../assets/logo_arxiv.svg" alt="arXiv" style="height:18px;" /></span><span>arXiv:2601.03233 · PAPER OFICIAL LTX-2</span></span>
          <span style="color:#F59E0B;">DUAL-STREAM DiT</span>
        </div>
        <div class="cutout-wrap">
          <img src="../assets/site_arxiv_2601.png" alt="arXiv 2601.03233 LTX-2" />
          <div id="hl-dit" class="hl-stroke" style="left:21%;top:43%;width:72%;height:4.2%;background:rgba(245,158,11,0.52);"></div>
        </div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const tcLbl = document.getElementById("tc-lbl"), retFill = document.getElementById("ret-fill"), sheenRet = document.getElementById("sheen-ret");
    const arxStage = document.getElementById("arxiv-stage"), arxBlade = document.getElementById("arxiv-blade"), hlDit = document.getElementById("hl-dit");
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#0B0D12"; ctx.fillRect(0, 0, 1080, 1920);
      const fr = Math.floor(t * 30);
      tcLbl.textContent = `TC 00:${{String(Math.floor(t)).padStart(2, "0")}}:${{String(fr % 30).padStart(2, "0")}} · DEMO OFICIAL`;
      retFill.style.transform = `scaleX(${{clamp01(t / DUR).toFixed(4)}})`;
      sheenRet.style.left = (((t * 0.28) % 1.8) * 100 - 35).toFixed(1) + "%";

      const showPaper = smoothstep(6.2, 7.1, t);
      arxStage.style.opacity = showPaper.toFixed(3);
      arxBlade.style.transform = `translateY(${{(Math.sin(t * 1.7) * 4).toFixed(1)}}px) rotateX(2.2deg) rotateY(${{(Math.sin(t * 0.9) * 3.2).toFixed(2)}}deg)`;
      hlDit.style.transform = `scaleX(${{smoothstep(7.2, 9.2, t).toFixed(3)}})`;

      // Lower stage: before paper reveal show full Dual-Stream DiT schematic (y=915..1470)
      if (showPaper < 0.98) {{
        ctx.save(); ctx.globalAlpha = 1 - showPaper;
        const bx = 48, by = 915, bw = 984, bh = 550;
        ctx.fillStyle = "#101520"; rr(bx, by, bw, bh, 16); ctx.fill();
        ctx.strokeStyle = "#38BDF8"; ctx.lineWidth = 2; ctx.stroke();
        ctx.fillStyle = "#EDE4D0"; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
        ctx.fillText("BLOCO DIFFUSION TRANSFORMER (DiT): ATENÇÃO CRUZADA VÍDEO ⇄ ÁUDIO", bx + 26, by + 38);
        const vy = by + 135, ay = by + 405;
        ctx.fillStyle = "#132336"; rr(bx + 44, vy - 55, bw - 88, 110, 12); ctx.fill(); ctx.strokeStyle = "#38BDF8"; ctx.lineWidth = 2.5; ctx.stroke();
        ctx.fillStyle = "#38BDF8"; ctx.font = "800 26px 'Oswald', sans-serif"; ctx.fillText("FLUXO DE VÍDEO (14B) · TOKENS ESPAÇO-TEMPORAIS", bx + 72, vy + 8);
        ctx.fillStyle = "#2A1614"; rr(bx + 44, ay - 55, bw - 88, 110, 12); ctx.fill(); ctx.strokeStyle = "#F59E0B"; ctx.lineWidth = 2.5; ctx.stroke();
        ctx.fillStyle = "#F59E0B"; ctx.fillText("FLUXO DE ÁUDIO (5B) · FOLEY, VOZ & AMBIENTE", bx + 72, ay + 8);
        for (let k = 0; k < 6; k++) {{
          const px = bx + 120 + k * 148, p = (t * 1.4 + k * 0.16) % 1;
          ctx.strokeStyle = "rgba(237,228,208,0.35)"; ctx.lineWidth = 2.5; ctx.setLineDash([7, 6]);
          ctx.beginPath(); ctx.moveTo(px, vy + 55); ctx.lineTo(px, ay - 55); ctx.stroke(); ctx.setLineDash([]);
          const dotY = vy + 55 + (ay - vy - 110) * (k % 2 === 0 ? p : 1 - p);
          ctx.fillStyle = k % 2 === 0 ? "#38BDF8" : "#F59E0B"; ctx.beginPath(); ctx.arc(px, dotY, 10, 0, Math.PI * 2); ctx.fill();
        }}
        ctx.fillStyle = "#D52B1E"; rr(bx + 320, (vy + ay) / 2 - 24, 344, 48, 8); ctx.fill();
        ctx.fillStyle = "#EDE4D0"; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
        ctx.fillText("ATENÇÃO CRUZADA BIDIRECIONAL", bx + bw / 2, (vy + ay) / 2 + 7);
        ctx.restore();
      }}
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


def build_ov_03(dur: float, split_t: float) -> str:
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
{SHARED_HEAD}
  <style>
    #gh-stage {{ position: absolute; left: 58px; top: 300px; width: 964px; z-index: 6; }}
    #lic-stage {{ position: absolute; left: 58px; top: 300px; width: 964px; z-index: 6; opacity: 0; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_03" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate" id="hdr-03">
      <div class="hdr-copy">
        <div class="hdr-kicker" id="k-03">03 · MULTIPLATAFORMA & CHECAGEM DE LICENÇA</div>
        <div class="hdr-title" id="t-03">Texto, Imagem ou Áudio · Linux, Win e Mac</div>
        <div class="hdr-sub" id="s-03">Repositório oficial github.com/Lightricks/LTX-2 em produção</div>
      </div>
      <div class="logo-pill"><img src="../assets/logo_github.svg" alt="GitHub" /><span>REPO</span></div>
    </div>
    <div id="gh-stage" class="glass-stage">
      <div id="gh-blade" class="glass-blade">
        <div class="glass-bar"><span>github.com/Lightricks/LTX-2 · REPOSITÓRIO OFICIAL</span><span style="color:#38BDF8;">10.4K ★ · 62 COMMITS</span></div>
        <div class="cutout-wrap"><img src="../assets/site_gh_ltx2.png" alt="GitHub Lightricks LTX-2" /></div>
        <div id="sheen-gh" class="glass-sheen"></div>
      </div>
    </div>
    <div id="lic-stage" class="glass-stage">
      <div id="lic-blade" class="glass-blade" style="border-color:#D52B1E;">
        <div class="glass-bar" style="border-color:#D52B1E;"><span>⚠ ATENÇÃO À LICENÇA OFICIAL · HUGGING FACE</span><span style="color:#F59E0B;">MARCAÇÃO DE RISCO</span></div>
        <div class="cutout-wrap">
          <img src="../assets/site_hf_ltx25.png" alt="LTX-2.5 Community License" />
          <div id="hl-lic" class="hl-stroke" style="left:72%;top:22%;width:26%;height:5.5%;background:rgba(213,43,30,0.62);"></div>
        </div>
        <div id="sheen-lic" class="glass-sheen"></div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f}, SPLIT = {split_t:.3f};
    const hdr03 = document.getElementById("hdr-03"), k03 = document.getElementById("k-03"), t03 = document.getElementById("t-03"), s03 = document.getElementById("s-03");
    const ghStage = document.getElementById("gh-stage"), ghBlade = document.getElementById("gh-blade"), shGh = document.getElementById("sheen-gh");
    const licStage = document.getElementById("lic-stage"), licBlade = document.getElementById("lic-blade"), shLic = document.getElementById("sheen-lic"), hlLic = document.getElementById("hl-lic");
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    let mode = "";
    function draw(t) {{
      ctx.fillStyle = "#0B0D12"; ctx.fillRect(0, 0, 1080, 1920);
      const isLic = t >= SPLIT;
      if (!isLic) {{
        if (mode !== "a") {{ mode = "a"; hdr03.style.borderLeftColor = "#38BDF8"; k03.textContent = "03 · ENTRADAS & SISTEMAS SUPORTADOS"; t03.textContent = "Texto, Imagem e Áudio · Linux, Win e Mac"; s03.textContent = "Código oficial github.com/Lightricks/LTX-2 multiplataforma"; }}
        ghStage.style.opacity = "1"; licStage.style.opacity = "0";
        ghBlade.style.transform = `translateY(${{(Math.sin(t * 1.6) * 4).toFixed(1)}}px) rotateX(2.4deg) rotateY(${{(Math.sin(t * 0.9) * 3.6).toFixed(2)}}deg)`;
        shGh.style.left = (((t * 0.32) % 1.8) * 100 - 35).toFixed(1) + "%";
        const bx = 58, by = 825, bw = 964, bh = 640;
        ctx.fillStyle = "#101520"; rr(bx, by, bw, bh, 16); ctx.fill(); ctx.strokeStyle = "#38BDF8"; ctx.lineWidth = 2; ctx.stroke();
        const ins = [["TEXTO (PROMPT)", "#38BDF8"], ["IMAGEM REF.", "#F59E0B"], ["ÁUDIO GUIA", "#D52B1E"]];
        ins.forEach(([lbl, col], i) => {{
          const iy = by + 56 + i * 168;
          ctx.fillStyle = "#161F2D"; rr(bx + 36, iy, 280, 114, 12); ctx.fill(); ctx.strokeStyle = col; ctx.lineWidth = 2.5; ctx.stroke();
          ctx.fillStyle = col; ctx.font = "800 22px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText(lbl, bx + 176, iy + 65);
          ctx.strokeStyle = col; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(bx + 316, iy + 57); ctx.lineTo(bx + 540, by + 315); ctx.stroke();
          const px = bx + 316 + 224 * ((t * 1.1 + i * 0.25) % 1), py = iy + 57 + (by + 315 - (iy + 57)) * ((t * 1.1 + i * 0.25) % 1);
          ctx.fillStyle = "#EDE4D0"; ctx.beginPath(); ctx.arc(px, py, 8, 0, Math.PI * 2); ctx.fill();
        }});
        ctx.fillStyle = "#1B2838"; rr(bx + 540, by + 185, 388, 260, 16); ctx.fill(); ctx.strokeStyle = "#EDE4D0"; ctx.lineWidth = 3; ctx.stroke();
        ctx.fillStyle = "#EDE4D0"; ctx.font = "800 34px 'Oswald', sans-serif"; ctx.textAlign = "center"; ctx.fillText("LTX-2.5 INFERÊNCIA", bx + 734, by + 270);
        ["LINUX · CUDA", "WINDOWS · CUDA", "MACOS · MLX"].forEach((osName, i) => {{
          ctx.fillStyle = "#0B0D12"; rr(bx + 568, by + 296 + i * 44, 332, 34, 6); ctx.fill();
          ctx.fillStyle = "#38BDF8"; ctx.font = "800 17px 'JetBrains Mono', monospace"; ctx.fillText("✓ " + osName, bx + 734, by + 319 + i * 44);
        }});
      }} else {{
        if (mode !== "b") {{ mode = "b"; hdr03.style.borderLeftColor = "#D52B1E"; k03.textContent = "⚠ ALERTA DE PROCEDÊNCIA & LICENÇA"; t03.textContent = "Pesos Abertos ≠ Licença MIT Irrestrita"; s03.textContent = "Leia a LTX-2.x Community License antes do uso comercial"; }}
        const ts = t - SPLIT;
        ghStage.style.opacity = "0"; licStage.style.opacity = "1";
        licBlade.style.transform = `translateY(${{(Math.sin(ts * 1.7) * 4).toFixed(1)}}px) rotateX(2.4deg) rotateY(${{(Math.sin(ts * 0.9) * 3.2).toFixed(2)}}deg)`;
        shLic.style.left = (((ts * 0.34) % 1.8) * 100 - 35).toFixed(1) + "%";
        hlLic.style.transform = `scaleX(${{smoothstep(0.4, 2.0, ts).toFixed(3)}})`;
        const bx = 58, by = 775, bw = 964, bh = 690;
        ctx.fillStyle = "#150D10"; rr(bx, by, bw, bh, 16); ctx.fill(); ctx.strokeStyle = "#D52B1E"; ctx.lineWidth = 3; ctx.stroke();
        ctx.fillStyle = "#D52B1E"; rr(bx + 28, by + 26, bw - 56, 76, 10); ctx.fill();
        ctx.fillStyle = "#EDE4D0"; ctx.font = "800 32px 'Oswald', sans-serif"; ctx.textAlign = "center"; ctx.fillText("PESOS ABERTOS · LICENÇA COMUNITÁRIA PRÓPRIA", bx + bw / 2, by + 76);
        const cards = [["✕ NÃO É MIT IRRESTRITA", "Possui cláusulas de receita e termos da Lightricks", "#D52B1E", 0.3], ["✓ PESOS ABERTOS PARA TESTAR", "Acesso público no Hugging Face após aceitar os termos", "#F59E0B", 0.6], ["✓ CÓDIGO OFICIAL MULTI-SO", "Suporte oficial para Linux, Windows e Mac no GitHub", "#38BDF8", 0.9]];
        cards.forEach(([hd, desc, col, dl], idx) => {{
          const cy = by + 132 + idx * 172, alpha = smoothstep(dl - 0.2, dl + 0.3, ts);
          ctx.save(); ctx.globalAlpha = 0.25 + 0.75 * alpha;
          ctx.fillStyle = "#0D1017"; rr(bx + 36, cy, bw - 72, 144, 12); ctx.fill(); ctx.strokeStyle = col; ctx.lineWidth = 2.5; ctx.stroke();
          ctx.fillStyle = col; ctx.font = "800 28px 'Oswald', sans-serif"; ctx.textAlign = "left"; ctx.fillText(hd, bx + 64, cy + 56);
          ctx.fillStyle = "#E2E8F0"; ctx.font = "600 22px Inter, sans-serif"; ctx.fillText(desc, bx + 64, cy + 104);
          ctx.restore();
        }});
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
    #cta-pill {{ position: absolute; left: 52px; right: 52px; top: 1084px; height: 74px; background: #141210; border: 2.5px solid #F59E0B; border-radius: 999px; display: flex; align-items: center; justify-content: center; font-family: "JetBrains Mono", monospace; font-size: 24px; font-weight: 800; color: #F59E0B; z-index: 6; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_04" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">MODELO + CÓDIGO + PAPER NA DESCRIÇÃO</div>
        <div class="hdr-title">Qual Cena Você Testaria no LTX-2.5?</div>
        <div class="hdr-sub">Hugging Face (3,08M/mês) + GitHub oficial Lightricks/LTX-2</div>
      </div>
      <div class="logo-pill"><img src="../assets/logo_hf.svg" alt="Hugging Face" /><span>+ GIT</span></div>
    </div>
    <div id="cta-pill">E VOCÊ: QUAL CENA TESTARIA NELE HOJE?</div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#0B0D12"; ctx.fillRect(0, 0, 1080, 1920);
      const cards = [["01 · TEXTO -> CENA", "Roteiro vira vídeo + som", "#38BDF8"], ["02 · IMAGEM -> VÍDEO", "Foto ganha movimento e foley", "#F59E0B"], ["03 · ÁUDIO -> VÍDEO", "Batida ou voz guia a cena", "#D52B1E"], ["04 · LICENÇA", "Checar termos LTX-2.x", "#EDE4D0"]];
      cards.forEach(([title, sub, col], i) => {{
        const x = 52 + (i % 2) * 498, y = 314 + Math.floor(i / 2) * 372;
        ctx.fillStyle = "#111622"; rr(x, y, 476, 348, 16); ctx.fill(); ctx.strokeStyle = col; ctx.lineWidth = 2.5; ctx.stroke();
        ctx.fillStyle = col; ctx.font = "800 28px 'Oswald', sans-serif"; ctx.textAlign = "left"; ctx.fillText(title, x + 28, y + 52);
        ctx.fillStyle = "#CBD5E1"; ctx.font = "600 20px Inter, sans-serif"; ctx.fillText(sub, x + 28, y + 86);
        for (let b = 0; b < 11; b++) {{
          const h = 36 + 115 * Math.abs(Math.sin(t * 4.5 + i + b * 0.55));
          ctx.fillStyle = col; rr(x + 32 + b * 38, y + 290 - h, 24, h, 4); ctx.fill();
        }}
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
    acc1, acc2, bg = "#38BDF8", "#F59E0B", "#0B0D12"

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <title>{html.escape(spec["title"])}</title>
  <link href="https://fonts.googleapis.com/css2?family=Oswald:wght@700&family=Inter:wght@700;800&family=JetBrains+Mono:wght@700;800&display=swap" rel="stylesheet" />
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {bg}; font-family: Inter, sans-serif; }}
    #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: {bg}; }}
    #root > div[data-composition-src] {{ position: absolute; inset: 0; }}
    #stories-hud {{ position: absolute; top: 34px; left: 48px; right: 48px; z-index: 40; display: flex; flex-direction: column; gap: 12px; pointer-events: none; }}
    #stories-track {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }}
    .st-seg {{ height: 8px; border-radius: 99px; background: rgba(56, 189, 248, 0.24); overflow: hidden; }}
    .st-fill {{ height: 100%; width: 100%; background: {acc1}; transform-origin: left center; }}
    #hud-meta {{ display: flex; justify-content: space-between; align-items: center; }}
    .brand-plate {{ padding: 8px 22px; background: {acc1}; color: {bg}; border-left: 6px solid #D52B1E; font-family: "Oswald", sans-serif; font-size: 22px; font-weight: 700; transform: skewX(-10deg); }}
    .brand-plate > span {{ display: inline-block; transform: skewX(10deg); }}
    .hud-pill {{ padding: 8px 18px; border-radius: 10px; background: #11151E; border: 1.5px solid {acc1}; color: #EDE4D0; font-family: "JetBrains Mono", monospace; font-size: 18px; font-weight: 800; }}
    #wipe-band {{ position: absolute; inset: 0; z-index: 36; pointer-events: none; overflow: hidden; }}
    #wipe-strip {{ position: absolute; top: 0; bottom: 0; left: 0; width: 84px; display: flex; }}
    #av-divider {{ position: absolute; left: 0; top: 1341px; width: 1080px; height: 4px; background: {acc1}; z-index: 30; pointer-events: none; }}
    #captions {{ position: absolute; left: 44px; right: 44px; top: 1188px; z-index: 42; display: flex; justify-content: center; pointer-events: none; }}
    .cap-box {{ display: flex; align-items: center; gap: 18px; background: rgba(11, 13, 18, 0.95); border: 2px solid {acc1}; border-radius: 16px; padding: 14px 24px; color: #F8FAFC; font-size: 32px; font-weight: 800; line-height: 1.22; text-align: center; }}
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
    <video id="ltx-vid" data-media="video" src="assets/ltx_demo.mp4" data-start="{s1_t0:.3f}" data-duration="{s1_dur:.3f}" data-media-start="0" muted playsinline style="position:absolute;left:70px;top:350px;width:940px;height:510px;object-fit:contain;background:#060911;z-index:14;pointer-events:none;border-radius:10px;border:1.5px solid #334155;"></video>
    <div id="host-03" data-composition-id="ov_03" data-composition-src="compositions/ov_03.html" data-start="{s2_t0:.3f}" data-duration="{s2_dur:.3f}" style="z-index:15;"></div>
    <div id="host-04" data-composition-id="ov_04" data-composition-src="compositions/ov_04.html" data-start="{s3_t0:.3f}" data-duration="{s3_dur:.3f}" style="z-index:17;"></div>
    <video id="av-seg-01" data-media="video" src="assets/avatar_seg_01.mp4" data-start="0" data-duration="{s0_dur:.3f}" data-media-start="0" muted playsinline style="position:absolute;left:0;top:1344px;width:1080px;height:576px;object-fit:cover;z-index:27;pointer-events:none;"></video>
    <video id="av-hold-01" data-media="video" src="assets/avatar_hold_bar.mp4" data-start="{av_hold1_start:.3f}" data-duration="{av_hold1_dur:.3f}" data-media-start="0" muted playsinline style="position:absolute;left:0;top:1344px;width:1080px;height:576px;object-fit:cover;z-index:28;pointer-events:none;"></video>
    <video id="av-seg-02" data-media="video" src="assets/avatar_seg_02.mp4" data-start="{s3_t0:.3f}" data-duration="{av_seg2_dur:.3f}" data-media-start="0" muted playsinline style="position:absolute;left:0;top:1344px;width:1080px;height:576px;object-fit:cover;z-index:27;pointer-events:none;"></video>
    <video id="av-hold" data-media="video" src="assets/avatar_hold_bar.mp4" data-start="{av_hold2_start:.3f}" data-duration="{av_hold2_dur:.3f}" data-media-start="0" muted playsinline style="position:absolute;left:0;top:1344px;width:1080px;height:576px;object-fit:cover;z-index:28;pointer-events:none;"></video>
    <div id="av-divider"></div>
    <div id="wipe-band"><div id="wipe-strip"><div style="width:64px;height:100%;background:#D52B1E;"></div><div style="width:6px;height:100%;background:#0B0D12;"></div><div style="width:14px;height:100%;background:{acc1};"></div></div></div>
    <div id="stories-hud">
      <div id="stories-track"><div class="st-seg"><div class="st-fill" id="sf-1"></div></div><div class="st-seg"><div class="st-fill" id="sf-2"></div></div><div class="st-seg"><div class="st-fill" id="sf-3"></div></div><div class="st-seg"><div class="st-fill" id="sf-4"></div></div></div>
      <div id="hud-meta"><div class="brand-plate"><span>{html.escape(spec["hud_brand"])}</span></div><span class="hud-pill" id="hud-counter">{html.escape(spec["scenes"][0]["lbl"])}</span></div>
    </div>
    <div id="captions"><div class="cap-box"><div class="vp-bars"><div class="vp-b" id="vp-1"></div><div class="vp-b" id="vp-2"></div><div class="vp-b" id="vp-3"></div><div class="vp-b" id="vp-4"></div><div class="vp-b" id="vp-5"></div></div><div id="cap-text"></div></div></div>
  </div>
  <script>
    const cuts = {json.dumps(cuts)}, cues = {json.dumps(cues, ensure_ascii=False)};
    const segBounds = {json.dumps([[round(t0, 3), round(t1, 3), acc1] for (t0, t1) in seg_windows])};
    const S0_END = {s0_dur:.3f}, S3_START = {s3_t0:.3f}, L0 = {s1_t0:.3f}, L1 = {s1_end:.3f};
    const counterEl = document.getElementById("hud-counter"), capWrap = document.getElementById("captions"), capEl = document.getElementById("cap-text"), avDiv = document.getElementById("av-divider"), wipeEl = document.getElementById("wipe-strip"), ltxEl = document.getElementById("ltx-vid");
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
      ltxEl.style.opacity = (t >= L0 && t < L1) ? "1" : "0";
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
    spec = next(s for s in SHORTS_6DAYS if s["slug"] == "short_01_seg_ltx25")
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
    for asset in ("site_hf_ltx25.png", "site_gh_ltx2.png", "site_arxiv_2601.png", "ltx_demo.mp4", "logo_hf.svg", "logo_github.svg", "logo_arxiv.svg"):
        link_or_copy(SRC_MEDIA / asset, ASSETS_DIR / asset)

    durs = [
        round(float(segs[1]["start"]), 3),
        round(float(segs[2]["start"]) - float(segs[1]["start"]), 3),
        round(float(segs[3]["start"]) - float(segs[2]["start"]), 3),
        round(total_dur - float(segs[3]["start"]), 3),
    ]
    (COMP_DIR / "ov_01.html").write_text(build_ov_01(durs[0]), encoding="utf-8")
    (COMP_DIR / "ov_02.html").write_text(build_ov_02(durs[1]), encoding="utf-8")
    (COMP_DIR / "ov_03.html").write_text(build_ov_03(durs[2], round(durs[2] * 0.52, 3)), encoding="utf-8")
    (COMP_DIR / "ov_04.html").write_text(build_ov_04(durs[3]), encoding="utf-8")
    (HF_DIR / "index.html").write_text(build_root_index(spec, timings), encoding="utf-8")
    print(f"[OK] Built Short 01 HyperFrames project -> {HF_DIR}", flush=True)

    if "--render" in sys.argv:
        os.environ["PATH"] = r"D:\Utilitarios\ffmpeg\bin;" + os.environ.get("PATH", "")
        for gate in (
            [NPX_EXE, "-y", "hyperframes", "lint", "--json"],
            [NPX_EXE, "-y", "hyperframes", "validate", "--json"],
            [NPX_EXE, "-y", "hyperframes", "render", "--strict", "--output", str(OUT_MP4)],
        ):
            subprocess.run(gate, cwd=str(HF_DIR), check=True)
        print(f"[OK] Rendered Short 01 -> {OUT_MP4}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
