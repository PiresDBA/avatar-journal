"""Bespoke HyperFrames generator for Short 03: Ternary-Bonsai vs Inkling-2-Mini (Style: teardown + blueprint)."""

from __future__ import annotations

import html
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
SHORT_DIR = REPO_ROOT / "output" / "2026-11-26" / "short_03_qua_batalha_local"
SRC_MEDIA = SHORT_DIR / "source_media"
HF_DIR = SHORT_DIR / "hyperframes"
ASSETS_DIR = HF_DIR / "assets"
COMP_DIR = HF_DIR / "compositions"
OUT_MP4 = SHORT_DIR / "final_short_03_qua_batalha_local.mp4"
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
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@600;700;800&family=JetBrains+Mono:wght@600;700;800&display=swap" rel="stylesheet" />
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: 1080px; height: 1920px; overflow: hidden; background: transparent; font-family: Inter, sans-serif; }
    #root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #0D0E10; }
    canvas.stage-cv { position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 2; }
    .hdr-plate {
      position: absolute; left: 48px; right: 48px; top: 146px; z-index: 6;
      background: #14161D; border: 2px solid #10B981; border-left: 8px solid #FF6B3D;
      border-radius: 14px; padding: 14px 22px; display: flex; justify-content: space-between; align-items: center; gap: 14px;
      box-shadow: 0 12px 30px rgba(0,0,0,0.65);
    }
    .hdr-copy { flex: 1; min-width: 0; }
    .hdr-kicker { font-family: "JetBrains Mono", monospace; font-size: 17px; font-weight: 800; color: #FF6B3D; letter-spacing: 0.06em; }
    .hdr-title { font-size: 38px; font-weight: 800; line-height: 1.08; color: #F1EFE9; }
    .hdr-sub { margin-top: 4px; font-size: 19px; font-weight: 600; color: #CBD5E1; }
    .logo-pill { display: inline-flex; align-items: center; gap: 6px; padding: 6px 12px; border-radius: 8px; background: #1E2430; border: 1.5px solid #10B981; color: #F1EFE9; font-family: "JetBrains Mono", monospace; font-size: 14px; font-weight: 800; }
    .logo-pill img { height: 24px; width: auto; display: block; }
    .glass-stage { perspective: 1400px; pointer-events: none; }
    .glass-blade {
      position: relative; overflow: hidden; border-radius: 16px; padding: 10px 12px;
      background: linear-gradient(145deg, rgba(16,185,129,0.20), rgba(15,18,26,0.90) 58%, rgba(13,14,16,0.95));
      border: 1.5px solid rgba(16,185,129,0.55); box-shadow: 0 24px 48px rgba(0,0,0,0.78);
      transform-style: preserve-3d;
    }
    .glass-bar { display: flex; justify-content: space-between; align-items: center; background: #0D0E10; border-radius: 8px; padding: 6px 12px; margin-bottom: 8px; font-family: "JetBrains Mono", monospace; font-size: 15px; font-weight: 800; color: #F1EFE9; border: 1px solid rgba(16,185,129,0.4); }
    .glass-sheen { position: absolute; top: -40%; bottom: -40%; width: 22%; left: -30%; pointer-events: none; z-index: 8; background: linear-gradient(105deg, transparent 0%, rgba(255,255,255,0.28) 50%, transparent 100%); }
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
    #prism-stage {{ position: absolute; left: 110px; top: 302px; width: 860px; z-index: 6; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_01" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">QUA · BATALHA DE IAS LOCAIS · ~27B PARÂMETROS</div>
        <div class="hdr-title">Espremer 27B em Casa: 2 Receitas</div>
        <div class="hdr-sub">Ternary-Bonsai 1,76-bit (5,93 GB) vs. Inkling-2-Mini MoE Looped</div>
      </div>
      <div class="logo-pill"><img src="../assets/logo_apache.svg" alt="Apache-2.0" /><span>APACHE-2</span></div>
    </div>
    <div id="prism-stage" class="glass-stage">
      <div id="prism-blade" class="glass-blade">
        <div class="glass-bar"><span>prismml.com · SITE OFICIAL BONSAI 2.5</span><span style="color:#10B981;">27B ULTRA-DENSO</span></div>
        <div class="cutout-wrap"><img src="../assets/site_prismml.png" alt="PrismML Bonsai 2.5" /></div>
        <div id="sheen-01" class="glass-sheen"></div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const blade = document.getElementById("prism-blade"), sheen = document.getElementById("sheen-01");
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#0D0E10"; ctx.fillRect(0, 0, 1080, 1920);
      ctx.strokeStyle = "rgba(16,185,129,0.09)"; ctx.lineWidth = 1;
      for (let x = 48; x <= 1032; x += 64) {{ ctx.beginPath(); ctx.moveTo(x, 290); ctx.lineTo(x, 1180); ctx.stroke(); }}
      blade.style.transform = `translateY(${{(Math.sin(t * 1.7) * 4).toFixed(1)}}px) rotateX(2.4deg) rotateY(${{(Math.sin(t * 0.9) * 3.6).toFixed(2)}}deg)`;
      sheen.style.left = (((t * 0.34) % 1.8) * 100 - 35).toFixed(1) + "%";

      // Split Teardown Blueprint Cards (y=800..1160)
      const y0 = 808, h = 350;
      const cards = [
        [52, "RECEITA A · TERNARY 1,76-BIT", "Bonsai 2.5 27B", "5,93 GB (-9x menor)", "#10B981", -1],
        [554, "RECEITA B · LOOPED MoE", "Inkling-2-Mini", "~20 GB / 16,6 GB", "#818CF8", 1],
      ];
      cards.forEach(([x, k, nm, sz, col, dir]) => {{
        ctx.fillStyle = "#13161E"; rr(x, y0, 474, h, 16); ctx.fill(); ctx.strokeStyle = col; ctx.lineWidth = 2.5; ctx.stroke();
        ctx.fillStyle = col; ctx.font = "800 17px 'JetBrains Mono', monospace"; ctx.textAlign = "left"; ctx.fillText(k, x + 24, y0 + 40);
        ctx.fillStyle = "#F1EFE9"; ctx.font = "800 32px Inter, sans-serif"; ctx.fillText(nm, x + 24, y0 + 84);
        ctx.fillStyle = col; ctx.font = "800 28px 'JetBrains Mono', monospace"; ctx.fillText(sz, x + 24, y0 + 126);
        for (let b = 0; b < 5; b++) {{
          const lift = Math.sin(t * 2.5 + b * 0.6) * 6;
          ctx.fillStyle = b === 2 ? col : "#1E2533"; rr(x + 36, y0 + 165 + b * 32 + lift * 0.4, 402, 20, 5); ctx.fill();
        }}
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
    #hf-bonsai-stage {{ position: absolute; left: 52px; top: 300px; width: 976px; z-index: 6; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_02" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">02 · LADO A · prism-ml/Ternary-Bonsai-2.5-27B</div>
        <div class="hdr-title">27B Espremido de 53,8 GB Para 5,93 GB</div>
        <div class="hdr-sub">1,76 bit/peso (-1, 0, +1) mantendo 77,2 vs. 77,7 em tool-calling</div>
      </div>
      <div class="logo-pill"><img src="../assets/logo_hf.svg" alt="Hugging Face" /><span>BONSAI</span></div>
    </div>
    <div id="hf-bonsai-stage" class="glass-stage">
      <div id="bonsai-blade" class="glass-blade">
        <div class="glass-bar"><span>huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF</span><span style="color:#10B981;">382K DOWNLOADS</span></div>
        <div class="cutout-wrap">
          <img src="../assets/site_hf_bonsai.png" alt="HF Ternary Bonsai 2.5" />
          <div id="hl-ap" class="hl-stroke" style="left:20%;top:22.2%;width:12.5%;height:4.4%;background:rgba(16,185,129,0.52);"></div>
          <div id="hl-27b" class="hl-stroke" style="left:80.2%;top:61.2%;width:8.2%;height:4.2%;background:rgba(255,107,61,0.55);"></div>
        </div>
        <div id="sheen-02" class="glass-sheen"></div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const blade = document.getElementById("bonsai-blade"), sheen = document.getElementById("sheen-02"), hl1 = document.getElementById("hl-ap"), hl2 = document.getElementById("hl-27b");
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#0D0E10"; ctx.fillRect(0, 0, 1080, 1920);
      blade.style.transform = `translateY(${{(Math.sin(t * 1.6) * 4).toFixed(1)}}px) rotateX(2.0deg) rotateY(${{(Math.sin(t * 0.85) * 3.0).toFixed(2)}}deg)`;
      sheen.style.left = (((t * 0.34) % 1.8) * 100 - 35).toFixed(1) + "%";
      hl1.style.transform = `scaleX(${{smoothstep(0.5, 1.9, t).toFixed(3)}})`;
      hl2.style.transform = `scaleX(${{smoothstep(2.0, 3.6, t).toFixed(3)}})`;

      // Exploded Weight Compression Teardown (y=795..1470)
      const bx = 52, by = 795, bw = 976, bh = 675, p = smoothstep(2.0, 7.5, t);
      ctx.fillStyle = "#12151D"; rr(bx, by, bw, bh, 18); ctx.fill();
      ctx.strokeStyle = "#10B981"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = "#FF6B3D"; ctx.font = "800 19px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("TEARDOWN DE QUANTIZAÇÃO TERNÁRIA: 16-BIT → 1,76-BIT {{-1, 0, +1}}", bx + 28, by + 38);

      // Left: FP16 53.8 GB stack vs Right: 1.76-bit 5.93 GB stack
      const fpH = 380, tnH = 42 + (1 - p) * 260;
      ctx.fillStyle = "#1F2937"; rr(bx + 60, by + 76, 390, fpH, 12); ctx.fill(); ctx.strokeStyle = "#94A3B8"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#F1EFE9"; ctx.font = "800 34px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText("53,8 GB", bx + 255, by + 250);
      ctx.fillStyle = "#94A3B8"; ctx.font = "700 18px 'JetBrains Mono', monospace"; ctx.fillText("FP16 ORIGINAL (16 bits)", bx + 255, by + 290);

      // Dimension compression arrow
      ctx.strokeStyle = "#FF6B3D"; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(bx + 468, by + 266); ctx.lineTo(bx + 545, by + 266); ctx.stroke();
      ctx.fillStyle = "#FF6B3D"; ctx.font = "800 26px 'JetBrains Mono', monospace"; ctx.fillText("-9,1x", bx + 506, by + 245);

      const tY = by + 76 + (fpH - tnH);
      ctx.fillStyle = "#064E3B"; rr(bx + 560, tY, 360, tnH, 12); ctx.fill(); ctx.strokeStyle = "#10B981"; ctx.lineWidth = 3; ctx.stroke();
      ctx.fillStyle = "#10B981"; ctx.font = "800 38px 'JetBrains Mono', monospace"; ctx.fillText("5,93 GB", bx + 740, tY + tnH * 0.5 + 10);
      ctx.fillStyle = "#E2F3DC"; ctx.font = "700 17px 'JetBrains Mono', monospace"; ctx.fillText("1,76 BIT {{-1, 0, +1}}", bx + 740, by + fpH + 105);

      // Bottom Tool-Calling Retention Meter
      const my = by + 515;
      ctx.fillStyle = "#0D0E10"; rr(bx + 28, my, bw - 56, 132, 12); ctx.fill(); ctx.strokeStyle = "#334155"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#F1EFE9"; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("ACURÁCIA EM TOOL CALLING (PRECISÃO RETIDA)", bx + 52, my + 36);
      [[my + 52, "FP16 BASE", 77.7, "#94A3B8"], [my + 90, "BONSAI 1,76-BIT", 77.2, "#10B981"]].forEach(([ry, lb, sc, cl]) => {{
        ctx.fillStyle = cl; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "left"; ctx.fillText(lb, bx + 52, ry + 22);
        rr(bx + 280, ry, (sc / 100) * 560 * smoothstep(6.0, 10.5, t), 26, 6); ctx.fill();
        ctx.textAlign = "right"; ctx.fillText(sc.toFixed(1) + " pts", bx + bw - 52, ry + 22);
      }});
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
    #hf-ink-stage {{ position: absolute; left: 52px; top: 300px; width: 976px; z-index: 6; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_03" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate" style="border-color:#818CF8;">
      <div class="hdr-copy">
        <div class="hdr-kicker" style="color:#818CF8;">03 · LADO B · thinkingmachines/Inkling-2-Mini</div>
        <div class="hdr-title">24 Camadas MoE Repetidas 3x em Loop</div>
        <div class="hdr-sub">12 do meio rodam 3x (= 48 passagens) · ~20 GB ou 16,61 GB Q4 Unsloth</div>
      </div>
      <div class="logo-pill" style="border-color:#818CF8;"><img src="../assets/logo_github.svg" alt="Repo" /><span>INKLING</span></div>
    </div>
    <div id="hf-ink-stage" class="glass-stage">
      <div id="ink-blade" class="glass-blade" style="border-color:rgba(129,140,248,0.58);">
        <div class="glass-bar"><span>huggingface.co/thinkingmachines/Inkling-2-Mini</span><span style="color:#818CF8;">26B MoE · TEXTO + VISÃO</span></div>
        <div class="cutout-wrap">
          <img src="../assets/site_hf_inkling.png" alt="HF Inkling-2-Mini" />
          <div id="hl-loop" class="hl-stroke" style="left:31.5%;top:15.2%;width:8.2%;height:4.2%;background:rgba(129,140,248,0.55);"></div>
          <div id="hl-img" class="hl-stroke" style="left:60.5%;top:88.2%;width:13.8%;height:4.0%;background:rgba(255,107,61,0.55);"></div>
        </div>
        <div id="sheen-03" class="glass-sheen"></div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const blade = document.getElementById("ink-blade"), sheen = document.getElementById("sheen-03"), hl1 = document.getElementById("hl-loop"), hl2 = document.getElementById("hl-img");
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#0D0E10"; ctx.fillRect(0, 0, 1080, 1920);
      blade.style.transform = `translateY(${{(Math.sin(t * 1.6) * 4).toFixed(1)}}px) rotateX(2.0deg) rotateY(${{(Math.sin(t * 0.85) * 3.0).toFixed(2)}}deg)`;
      sheen.style.left = (((t * 0.34) % 1.8) * 100 - 35).toFixed(1) + "%";
      hl1.style.transform = `scaleX(${{smoothstep(0.6, 2.2, t).toFixed(3)}})`;
      hl2.style.transform = `scaleX(${{smoothstep(2.4, 4.0, t).toFixed(3)}})`;

      // Exploded 24-Layer Recurrent MoE Diagram (y=805..1470)
      const bx = 52, by = 805, bw = 976, bh = 665, loopIdx = (Math.floor(t * 1.4) % 3) + 1;
      ctx.fillStyle = "#111420"; rr(bx, by, bw, bh, 18); ctx.fill(); ctx.strokeStyle = "#818CF8"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = "#818CF8"; ctx.font = "800 19px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("ARQUITETURA LOOPED MoE: 24 CAMADAS → 48 PASSAGENS / TOKEN", bx + 28, by + 38);

      const cy = by + 235;
      // Input block (6 layers)
      ctx.fillStyle = "#1E293B"; rr(bx + 44, cy - 85, 190, 170, 12); ctx.fill(); ctx.strokeStyle = "#64748B"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#F1EFE9"; ctx.font = "800 22px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText("6 CAMADAS", bx + 139, cy - 10);
      ctx.fillStyle = "#94A3B8"; ctx.font = "700 17px Inter, sans-serif"; ctx.fillText("Entrada Texto+Img", bx + 139, cy + 25);

      // Middle 12-Layer Recurrent Loop
      ctx.fillStyle = "#1E1B4B"; rr(bx + 290, cy - 125, 396, 250, 16); ctx.fill(); ctx.strokeStyle = "#818CF8"; ctx.lineWidth = 3.5; ctx.stroke();
      ctx.fillStyle = "#F1EFE9"; ctx.font = "800 26px 'JetBrains Mono', monospace"; ctx.fillText("12 CAMADAS DO MEIO", bx + 488, cy - 68);
      ctx.fillStyle = "#FF6B3D"; ctx.font = "800 32px 'JetBrains Mono', monospace"; ctx.fillText(`LOOP ${{loopIdx}} / 3  (×3)`, bx + 488, cy - 14);
      for (let r = 0; r < 3; r++) {{
        ctx.fillStyle = r + 1 === loopIdx ? "#818CF8" : "#312E81";
        rr(bx + 325 + r * 116, cy + 24, 96, 56, 8); ctx.fill();
        ctx.fillStyle = "#F1EFE9"; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.fillText("PASS " + (r + 1), bx + 373 + r * 116, cy + 59);
      }}
      // Return arc
      ctx.strokeStyle = "#FF6B3D"; ctx.lineWidth = 4; ctx.setLineDash([7, 5]);
      ctx.beginPath(); ctx.arc(bx + 488, cy - 125, 110, Math.PI, 0); ctx.stroke(); ctx.setLineDash([]);

      // Output block (6 layers)
      ctx.fillStyle = "#1E293B"; rr(bx + 742, cy - 85, 190, 170, 12); ctx.fill(); ctx.strokeStyle = "#10B981"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#F1EFE9"; ctx.font = "800 22px 'JetBrains Mono', monospace"; ctx.fillText("6 CAMADAS", bx + 837, cy - 10);
      ctx.fillStyle = "#10B981"; ctx.font = "700 17px Inter, sans-serif"; ctx.fillText("48 Passagens Totais", bx + 837, cy + 25);

      // Footer Unsloth GGUF Gauge
      const fy = by + 440;
      ctx.fillStyle = "#0D0E10"; rr(bx + 28, fy, bw - 56, 196, 14); ctx.fill(); ctx.strokeStyle = "#334155"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#F1EFE9"; ctx.font = "800 22px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("MEMÓRIA LOCAL (INKLING-2-MINI):", bx + 54, fy + 44);
      ctx.fillStyle = "#818CF8"; ctx.font = "800 30px 'JetBrains Mono', monospace"; ctx.fillText("~20 GB NATIVO", bx + 54, fy + 100);
      ctx.fillStyle = "#10B981"; ctx.fillText("16,61 GB GGUF Q4_K_M (UNSLOTH · 97,9%)", bx + 54, fy + 150);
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
    #cta-pill {{ position: absolute; left: 52px; right: 52px; top: 1084px; height: 74px; background: #14161D; border: 2.5px solid #10B981; border-radius: 999px; display: flex; align-items: center; justify-content: center; font-family: "JetBrains Mono", monospace; font-size: 24px; font-weight: 800; color: #10B981; z-index: 6; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_04" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">AMBOS APACHE-2.0 · LINKS OFICIAIS NA DESCRIÇÃO</div>
        <div class="hdr-title">Qual Dos Dois Roda Melhor no Seu PC?</div>
        <div class="hdr-sub">Compare VRAM disponível vs. necessidade de visão multimodal</div>
      </div>
      <div class="logo-pill"><img src="../assets/logo_apache.svg" alt="Apache-2.0" /><span>APACHE</span></div>
    </div>
    <div id="cta-pill">E VOCÊ: QUAL RODARIA NO SEU PC?</div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#0D0E10"; ctx.fillRect(0, 0, 1080, 1920);
      const cols = [
        [52, "TERNARY-BONSAI 2.5", "5,93 GB DISCO", "1,76-bit Q2_0", "Ferramentas & código 8 GB VRAM", "#10B981"],
        [554, "INKLING-2-MINI", "16,61 GB GGUF", "24 Camadas 3x Loop", "Texto + Imagem em 24-32 GB", "#818CF8"],
      ];
      cols.forEach(([x, ttl, sz, arch, fit, col], i) => {{
        const glow = 0.5 + 0.5 * Math.sin(t * 3 + i * Math.PI);
        ctx.fillStyle = "#12151E"; rr(x, 314, 474, 740, 18); ctx.fill(); ctx.strokeStyle = col; ctx.lineWidth = 3; ctx.stroke();
        ctx.fillStyle = col; ctx.font = "800 26px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText(ttl, x + 237, 380);
        ctx.fillStyle = "#F1EFE9"; ctx.font = "800 54px 'JetBrains Mono', monospace"; ctx.fillText(sz, x + 237, 480);
        ctx.fillStyle = "#94A3B8"; ctx.font = "700 21px Inter, sans-serif"; ctx.fillText(arch, x + 237, 540);
        ctx.fillStyle = "#0D0E10"; rr(x + 36, 610, 402, 160, 12); ctx.fill(); ctx.strokeStyle = col; ctx.lineWidth = 1.5; ctx.stroke();
        ctx.fillStyle = "#F1EFE9"; ctx.font = "700 22px Inter, sans-serif"; ctx.fillText(fit, x + 237, 698);
        ctx.fillStyle = col; ctx.globalAlpha = 0.35 + 0.65 * glow; rr(x + 90, 860, 294, 72, 99); ctx.fill(); ctx.globalAlpha = 1;
        ctx.fillStyle = "#0D0E10"; ctx.font = "800 22px 'JetBrains Mono', monospace"; ctx.fillText("LICENÇA APACHE-2.0 ✓", x + 237, 904);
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
    acc1, acc2, bg = "#10B981", "#FF6B3D", "#0D0E10"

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
    .st-seg {{ height: 8px; border-radius: 99px; background: rgba(16, 185, 129, 0.24); overflow: hidden; }}
    .st-fill {{ height: 100%; width: 100%; background: {acc1}; transform-origin: left center; }}
    #hud-meta {{ display: flex; justify-content: space-between; align-items: center; }}
    .brand-plate {{ padding: 8px 22px; background: {acc1}; color: {bg}; border-left: 6px solid {acc2}; font-family: "JetBrains Mono", monospace; font-size: 20px; font-weight: 800; transform: skewX(-10deg); }}
    .brand-plate > span {{ display: inline-block; transform: skewX(10deg); }}
    .hud-pill {{ padding: 8px 18px; border-radius: 10px; background: #14161D; border: 1.5px solid {acc1}; color: #F1EFE9; font-family: "JetBrains Mono", monospace; font-size: 18px; font-weight: 800; }}
    #wipe-band {{ position: absolute; inset: 0; z-index: 36; pointer-events: none; overflow: hidden; }}
    #wipe-strip {{ position: absolute; top: 0; bottom: 0; left: 0; width: 84px; display: flex; }}
    #av-divider {{ position: absolute; left: 0; top: 1341px; width: 1080px; height: 4px; background: {acc1}; z-index: 30; pointer-events: none; }}
    #captions {{ position: absolute; left: 44px; right: 44px; top: 1188px; z-index: 42; display: flex; justify-content: center; pointer-events: none; }}
    .cap-box {{ display: flex; align-items: center; gap: 18px; background: rgba(13, 14, 16, 0.95); border: 2px solid {acc1}; border-radius: 16px; padding: 14px 24px; color: #F8FAFC; font-size: 32px; font-weight: 800; line-height: 1.22; text-align: center; }}
    .cap-hl {{ color: #F59E0B; }}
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
    spec = next(s for s in SHORTS_6DAYS if s["slug"] == "short_03_qua_batalha_local")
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
    for asset in ("site_prismml.png", "site_hf_bonsai.png", "site_hf_inkling.png", "logo_hf.svg", "logo_github.svg", "logo_apache.svg"):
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
    print(f"[OK] Built Short 03 HyperFrames project -> {HF_DIR}", flush=True)

    if "--render" in sys.argv:
        os.environ["PATH"] = r"D:\Utilitarios\ffmpeg\bin;" + os.environ.get("PATH", "")
        for gate in (
            [NPX_EXE, "-y", "hyperframes", "lint", "--json"],
            [NPX_EXE, "-y", "hyperframes", "validate", "--json"],
            [NPX_EXE, "-y", "hyperframes", "render", "--strict", "--output", str(OUT_MP4)],
        ):
            subprocess.run(gate, cwd=str(HF_DIR), check=True)
        print(f"[OK] Rendered Short 03 -> {OUT_MP4}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
