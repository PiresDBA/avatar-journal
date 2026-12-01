"""Bespoke HyperFrames generator for Short 05: MCP Security Advisories (Style: ascii-crt + security-xray)."""

from __future__ import annotations

import html
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
SHORT_DIR = REPO_ROOT / "output" / "2026-11-26" / "short_05_sab_lado_b_mcp"
SRC_MEDIA = SHORT_DIR / "source_media"
HF_DIR = SHORT_DIR / "hyperframes"
ASSETS_DIR = HF_DIR / "assets"
COMP_DIR = HF_DIR / "compositions"
OUT_MP4 = SHORT_DIR / "final_short_05_sab_lado_b_mcp.mp4"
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
    #root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #07080B; }
    canvas.stage-cv { position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 2; }
    .hdr-plate {
      position: absolute; left: 48px; right: 48px; top: 146px; z-index: 6;
      background: #0D1016; border: 2px solid #EF4444; border-left: 8px solid #F59E0B;
      border-radius: 14px; padding: 14px 22px; display: flex; justify-content: space-between; align-items: center; gap: 14px;
      box-shadow: 0 12px 30px rgba(0,0,0,0.75);
    }
    .hdr-copy { flex: 1; min-width: 0; }
    .hdr-kicker { font-family: "JetBrains Mono", monospace; font-size: 16px; font-weight: 800; color: #F59E0B; letter-spacing: 0.08em; }
    .hdr-title { font-family: "JetBrains Mono", monospace; font-size: 32px; font-weight: 800; line-height: 1.1; color: #F8FAFC; }
    .hdr-sub { margin-top: 4px; font-size: 18px; font-weight: 600; color: #CBD5E1; }
    .logo-row { display: flex; align-items: center; gap: 8px; }
    .logo-pill { display: inline-flex; align-items: center; gap: 6px; padding: 6px 10px; border-radius: 8px; background: #141820; border: 1.5px solid #F59E0B; color: #F8FAFC; font-family: "JetBrains Mono", monospace; font-size: 13px; font-weight: 800; }
    .logo-pill img { height: 22px; width: auto; display: block; }
    .glass-stage { perspective: 1400px; pointer-events: none; }
    .glass-blade {
      position: relative; overflow: hidden; border-radius: 14px; padding: 10px 12px;
      background: linear-gradient(145deg, rgba(239,68,68,0.22), rgba(14,16,22,0.9) 58%, rgba(7,8,11,0.96));
      border: 1.5px solid rgba(239,68,68,0.58); box-shadow: 0 24px 48px rgba(0,0,0,0.82);
      transform-style: preserve-3d;
    }
    .glass-bar { display: flex; justify-content: space-between; align-items: center; background: #07080B; border-radius: 8px; padding: 6px 12px; margin-bottom: 8px; font-family: "JetBrains Mono", monospace; font-size: 15px; font-weight: 800; color: #F8FAFC; border: 1px solid rgba(245,158,11,0.4); }
    .glass-sheen { position: absolute; top: -40%; bottom: -40%; width: 22%; left: -30%; pointer-events: none; z-index: 8; background: linear-gradient(105deg, transparent 0%, rgba(255,255,255,0.26) 50%, transparent 100%); }
    .cutout-wrap { position: relative; border-radius: 8px; overflow: hidden; background: #0D1117; }
    .cutout-wrap img { width: 100%; height: auto; display: block; }
    .hl-stroke { position: absolute; border-radius: 4px; transform-origin: left center; pointer-events: none; z-index: 5; }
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
        <div class="hdr-kicker">SÁB · O LADO B DA IA · GITHUB SECURITY ADVISORIES</div>
        <div class="hdr-title">Modo "Somente Leitura" Furado no MCP</div>
        <div class="hdr-sub">2 falhas reais de severidade High expõem bancos e rede interna</div>
      </div>
      <div class="logo-row">
        <div class="logo-pill"><img src="../assets/logo_github.svg" alt="GitHub" /><span>GHSA</span></div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#07080B"; ctx.fillRect(0, 0, 1080, 1920);
      const bx = 52, by = 306, bw = 976, bh = 858;
      // Retina CRT Phosphor Terminal Frame
      ctx.fillStyle = "#0B0D12"; rr(bx, by, bw, bh, 20); ctx.fill(); ctx.strokeStyle = "#F59E0B"; ctx.lineWidth = 3; ctx.stroke();
      ctx.fillStyle = "#12161E"; rr(bx + 16, by + 16, bw - 32, 46, 8); ctx.fill();
      ctx.fillStyle = "#F59E0B"; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("CRT-MCP // AUDITORIA DE PERMISSÕES · [READ-ONLY BYPASS DETECTADO]", bx + 32, by + 46);

      // Phosphor scanlines
      ctx.fillStyle = "rgba(245, 158, 11, 0.04)";
      for (let y = by + 76; y < by + bh - 20; y += 8) ctx.fillRect(bx + 16, y, bw - 32, 2);

      const blink = Math.floor(t * 2.5) % 2 === 0;
      const lines = [
        ["> mcp-agent.config :: mode = 'READ_ONLY'", "#22C55E", 0.2],
        ["> verificando rótulo vs. execução real...", "#F59E0B", 0.8],
        ["! ALERTA [CVE-2026-130008] CVSS 8.2 HIGH (sqlite-mcp)", "#EF4444", 1.8],
        ["  ↳ bypass via ';' chaining após SELECT", "#FCA5A5", 2.4],
        ["! ALERTA [CVE-2026-45609]  CVSS 7.2 HIGH (mcp-security)", "#EF4444", 3.4],
        ["  ↳ SSRF na rede interna via OAuth DCR", "#FCA5A5", 4.0],
        ["> RÓTULO 'SOMENTE LEITURA' SEM SANDBOX ≠ PROTEÇÃO" + (blink ? " ▌" : ""), "#F59E0B", 5.0],
      ];
      lines.forEach(([txt, col, dl], i) => {{
        if (t < dl) return;
        const chars = Math.min(txt.length, Math.floor((t - dl) * 58));
        ctx.fillStyle = col; ctx.font = "800 23px 'JetBrains Mono', monospace";
        ctx.fillText(txt.slice(0, chars), bx + 40, by + 135 + i * 64);
      }});

      // Bottom 2 CVE Badges pulsing
      [[bx + 36, "CVE-2026-130008", "CVSS 8.2 · sqlite-mcp", "#EF4444"], [bx + 506, "CVE-2026-45609", "CVSS 7.2 · Spring AI", "#F59E0B"]].forEach(([cx, cve, sub, cl]) => {{
        ctx.fillStyle = "#141016"; rr(cx, by + 610, 434, 210, 14); ctx.fill(); ctx.strokeStyle = cl; ctx.lineWidth = 3; ctx.stroke();
        ctx.fillStyle = cl; ctx.font = "800 32px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText(cve, cx + 217, by + 695);
        ctx.fillStyle = "#F8FAFC"; ctx.font = "700 21px Inter, sans-serif"; ctx.fillText(sub, cx + 217, by + 755);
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
    #ghsa1-stage {{ position: absolute; left: 52px; top: 298px; width: 976px; z-index: 6; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_02" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">02 · GHSA-q433-mp6c-8v4f · StacklokLabs/sqlite-mcp</div>
        <div class="hdr-title">CVSS 8.2: 1 Ponto e Vírgula Furou Read-Only</div>
        <div class="hdr-sub">Só checava se começava com SELECT · Patch oficial: v0.1.2</div>
      </div>
      <div class="logo-row">
        <div class="logo-pill"><img src="../assets/logo_sqlite.svg" alt="SQLite" /><span>SQLITE</span></div>
      </div>
    </div>
    <div id="ghsa1-stage" class="glass-stage">
      <div id="ghsa1-blade" class="glass-blade">
        <div class="glass-bar"><span>github.com/advisories/GHSA-q433-mp6c-8v4f</span><span style="color:#EF4444;">CVSS 8.2 HIGH</span></div>
        <div class="cutout-wrap">
          <img src="../assets/site_ghsa_sqlite.png" alt="GHSA sqlite-mcp CVE-2026-130008" />
          <div id="hl-cvss1" class="hl-stroke" style="left:79.4%;top:38.8%;width:7.2%;height:4.5%;background:rgba(239,68,68,0.55);"></div>
          <div id="hl-sel" class="hl-stroke" style="left:46.8%;top:85.8%;width:5.5%;height:4.0%;background:rgba(245,158,11,0.55);"></div>
          <div id="hl-inj" class="hl-stroke" style="left:34.4%;top:89.8%;width:6.8%;height:4.0%;background:rgba(239,68,68,0.58);"></div>
        </div>
        <div id="sheen-02" class="glass-sheen"></div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const blade = document.getElementById("ghsa1-blade"), sheen = document.getElementById("sheen-02");
    const h1 = document.getElementById("hl-cvss1"), h2 = document.getElementById("hl-sel"), h3 = document.getElementById("hl-inj");
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#07080B"; ctx.fillRect(0, 0, 1080, 1920);
      blade.style.transform = `translateY(${{(Math.sin(t * 1.6) * 4).toFixed(1)}}px) rotateX(2.0deg) rotateY(${{(Math.sin(t * 0.85) * 3.0).toFixed(2)}}deg)`;
      sheen.style.left = (((t * 0.34) % 1.8) * 100 - 35).toFixed(1) + "%";
      h1.style.transform = `scaleX(${{smoothstep(0.6, 2.0, t).toFixed(3)}})`;
      h2.style.transform = `scaleX(${{smoothstep(3.0, 5.0, t).toFixed(3)}})`;
      h3.style.transform = `scaleX(${{smoothstep(5.4, 7.6, t).toFixed(3)}})`;

      // Lower Retina CRT SQL Injection X-Ray (y=860..1470)
      const bx = 52, by = 860, bw = 976, bh = 610;
      ctx.fillStyle = "#0C0E14"; rr(bx, by, bw, bh, 20); ctx.fill(); ctx.strokeStyle = "#EF4444"; ctx.lineWidth = 3; ctx.stroke();
      ctx.fillStyle = "#F59E0B"; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("RAIO-X DO BYPASS EM execute_query() + describe_table()", bx + 28, by + 38);

      // Query box
      ctx.fillStyle = "#07080B"; rr(bx + 28, by + 62, bw - 56, 130, 12); ctx.fill(); ctx.strokeStyle = "#334155"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#22C55E"; ctx.font = "800 32px 'JetBrains Mono', monospace"; ctx.fillText("SELECT 1", bx + 56, by + 138);
      const semi = smoothstep(4.5, 6.2, t);
      if (semi > 0.02) {{
        ctx.fillStyle = "#F59E0B"; ctx.fillText(";", bx + 225, by + 138);
        const cmd = " ATTACH DATABASE '/app/pwn.db' AS pwn;";
        ctx.fillStyle = "#EF4444"; ctx.font = "800 26px 'JetBrains Mono', monospace";
        ctx.fillText(cmd.slice(0, Math.floor(semi * cmd.length)), bx + 245, by + 138);
      }}

      // Gate check: startsWith("SELECT") == TRUE -> Bypassed!
      const pCheck = smoothstep(3.0, 7.0, t);
      [[bx + 28, "1. FILTRO INGÊNUO", "startsWith('SELECT') → PASSOU ✓", "#F59E0B"], [bx + 506, "2. DRIVER EXECUTA TUDO", "Grava em banco protegido! ✗", "#EF4444"]].forEach(([cx, hd, desc, cl], idx) => {{
        ctx.fillStyle = idx === 1 && pCheck > 0.6 ? "#2B1015" : "#11141C"; rr(cx, by + 228, 442, 195, 14); ctx.fill();
        ctx.strokeStyle = cl; ctx.lineWidth = 2.5; ctx.stroke();
        ctx.fillStyle = cl; ctx.font = "800 22px 'JetBrains Mono', monospace"; ctx.textAlign = "left"; ctx.fillText(hd, cx + 26, by + 280);
        ctx.fillStyle = "#F8FAFC"; ctx.font = "700 22px Inter, sans-serif"; ctx.fillText(desc, cx + 26, by + 345);
      }});

      ctx.fillStyle = "#064E3B"; rr(bx + 28, by + 455, bw - 56, 122, 12); ctx.fill(); ctx.strokeStyle = "#22C55E"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = "#22C55E"; ctx.font = "800 28px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
      ctx.fillText("✓ CORREÇÃO DISPONÍVEL: sqlite-mcp >= v0.1.2", bx + bw / 2, by + 510);
      ctx.fillStyle = "#E2F3DC"; ctx.font = "700 20px Inter, sans-serif"; ctx.fillText("Bloqueia múltiplas declarações + parametriza describe_table", bx + bw / 2, by + 548);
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
    #ghsa2-stage {{ position: absolute; left: 52px; top: 298px; width: 976px; z-index: 6; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_03" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate" style="border-color:#22C55E;">
      <div class="hdr-copy">
        <div class="hdr-kicker">03 · GHSA-qjp4-4jvr-xqg3 · spring-ai-community/mcp-security</div>
        <div class="hdr-title">CVSS 7.2: SSRF via OAuth Sem Filtro</div>
        <div class="hdr-sub">URLs internas acessadas no fluxo DCR · Corrigido em v0.1.9</div>
      </div>
      <div class="logo-pill" style="border-color:#22C55E;"><img src="../assets/logo_spring.svg" alt="Spring" /><span>v0.1.9</span></div>
    </div>
    <div id="ghsa2-stage" class="glass-stage">
      <div id="ghsa2-blade" class="glass-blade" style="border-color:rgba(245,158,11,0.58);">
        <div class="glass-bar"><span>github.com/advisories/GHSA-qjp4-4jvr-xqg3</span><span style="color:#F59E0B;">CVSS 7.2 · SSRF</span></div>
        <div class="cutout-wrap">
          <img src="../assets/site_ghsa_spring.png" alt="GHSA Spring AI MCP Security" />
          <div id="hl-ssrf" class="hl-stroke" style="left:41.2%;top:11.8%;width:8.2%;height:5.2%;background:rgba(239,68,68,0.55);"></div>
          <div id="hl-dcr" class="hl-stroke" style="left:20.6%;top:76.2%;width:20.8%;height:4.2%;background:rgba(245,158,11,0.55);"></div>
        </div>
        <div id="sheen-03" class="glass-sheen"></div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const blade = document.getElementById("ghsa2-blade"), sheen = document.getElementById("sheen-03"), h1 = document.getElementById("hl-ssrf"), h2 = document.getElementById("hl-dcr");
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#07080B"; ctx.fillRect(0, 0, 1080, 1920);
      blade.style.transform = `translateY(${{(Math.sin(t * 1.6) * 4).toFixed(1)}}px) rotateX(2.0deg) rotateY(${{(Math.sin(t * 0.85) * 3.0).toFixed(2)}}deg)`;
      sheen.style.left = (((t * 0.34) % 1.8) * 100 - 35).toFixed(1) + "%";
      h1.style.transform = `scaleX(${{smoothstep(0.6, 2.2, t).toFixed(3)}})`;
      h2.style.transform = `scaleX(${{smoothstep(2.6, 4.8, t).toFixed(3)}})`;

      // Lower SSRF Network Trace & Patch Shield (y=860..1470)
      const bx = 52, by = 860, bw = 976, bh = 610, patched = t >= 8.2;
      ctx.fillStyle = "#0C0E14"; rr(bx, by, bw, bh, 20); ctx.fill();
      ctx.strokeStyle = patched ? "#22C55E" : "#EF4444"; ctx.lineWidth = 3; ctx.stroke();
      ctx.fillStyle = patched ? "#22C55E" : "#F59E0B"; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText(patched ? "✓ PATCH v0.1.9 ATIVADO: VALIDAÇÃO DE URL + BLOQUEIO DE IP PRIVADO" : "TRÁFEGO SSRF: LINK OAUTH DCR ATRAVESSA REDE INTERNA", bx + 28, by + 38);

      const ny = by + 175;
      [[bx + 44, "SERVIDOR MCP", "URL de login não validada", "#F59E0B"], [bx + 372, patched ? "SHIELD v0.1.9" : "PROXY ABERTO", patched ? "Rejeita 127.0.0.1 / 169.254" : "Sem checar IP interno", patched ? "#22C55E" : "#EF4444"], [bx + 700, "REDE INTERNA", "169.254.169.254 / Admin", "#EF4444"]].forEach(([nx, hd, sub, cl]) => {{
        ctx.fillStyle = "#12161E"; rr(nx, ny - 70, 232, 140, 12); ctx.fill(); ctx.strokeStyle = cl; ctx.lineWidth = 2.5; ctx.stroke();
        ctx.fillStyle = cl; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText(hd, nx + 116, ny - 12);
        ctx.fillStyle = "#CBD5E1"; ctx.font = "700 16px Inter, sans-serif"; ctx.fillText(sub, nx + 116, ny + 26);
      }});
      const pktX = patched ? bx + 276 + ((t * 160) % 90) : bx + 276 + ((t * 240) % 420);
      ctx.fillStyle = patched ? "#22C55E" : "#EF4444"; ctx.beginPath(); ctx.arc(pktX, ny, 10, 0, Math.PI * 2); ctx.fill();

      // 3 Defense Checklist Rows
      [["1. ATUALIZE IMEDIATAMENTE", "sqlite-mcp >= 0.1.2 · mcp-security >= 0.1.9", "#22C55E"], ["2. MENOR PRIVILÉGIO NO SO", "Banco read-only real em filesystem / container", "#F59E0B"], ["3. NUNCA CONFIE SÓ NO RÓTULO", "Audite escopos e aprove chamadas sensíveis", "#38BDF8"]].forEach(([t1, t2, cl], idx) => {{
        const ry = by + 292 + idx * 98;
        ctx.fillStyle = "#10141C"; rr(bx + 28, ry, bw - 56, 82, 10); ctx.fill(); ctx.strokeStyle = cl; ctx.lineWidth = 2; ctx.stroke();
        ctx.fillStyle = cl; ctx.font = "800 21px 'JetBrains Mono', monospace"; ctx.textAlign = "left"; ctx.fillText(t1, bx + 52, ry + 34);
        ctx.fillStyle = "#E2E8F0"; ctx.font = "700 18px Inter, sans-serif"; ctx.fillText(t2, bx + 52, ry + 65);
      }});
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
    #cta-pill {{ position: absolute; left: 52px; right: 52px; top: 1084px; height: 74px; background: #0D1016; border: 2.5px solid #22C55E; border-radius: 999px; display: flex; align-items: center; justify-content: center; font-family: "JetBrains Mono", monospace; font-size: 23px; font-weight: 800; color: #22C55E; z-index: 6; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_04" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate" style="border-color:#22C55E;">
      <div class="hdr-copy">
        <div class="hdr-kicker">BOLETINS OFICIAIS GHSA &amp; NVD NA DESCRIÇÃO</div>
        <div class="hdr-title">Checklist de Defesa Para Seus MCPs</div>
        <div class="hdr-sub">Não confie só em rótulo "read-only": atualize e isole o processo</div>
      </div>
      <div class="logo-row">
        <div class="logo-pill"><img src="../assets/logo_github.svg" alt="GitHub" /></div>
        <div class="logo-pill"><img src="../assets/logo_spring.svg" alt="Spring" /></div>
      </div>
    </div>
    <div id="cta-pill">E VOCÊ: AUDITA OS SEUS PLUGINS MCP?</div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#07080B"; ctx.fillRect(0, 0, 1080, 1920);
      const items = [
        ["PATCH #1", "sqlite-mcp >= v0.1.2", "Bloqueia ';' após SELECT (CVSS 8.2)", "#EF4444"],
        ["PATCH #2", "mcp-security >= v0.1.9", "Mitiga SSRF no OAuth DCR (CVSS 7.2)", "#F59E0B"],
        ["REGRA OURO", "Sandbox & Menor Privilégio", "Rótulo na UI não substitui permissão no SO", "#22C55E"],
      ];
      items.forEach(([tag, ttl, sub, cl], i) => {{
        const y = 320 + i * 246, pulse = 0.7 + 0.3 * Math.sin(t * 3.5 + i);
        ctx.fillStyle = "#0D1016"; rr(52, y, 976, 222, 16); ctx.fill(); ctx.strokeStyle = cl; ctx.lineWidth = 2.5; ctx.stroke();
        ctx.fillStyle = cl; rr(82, y + 40, 175, 44, 8); ctx.fill();
        ctx.fillStyle = "#07080B"; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText(tag, 169, y + 69);
        ctx.fillStyle = "#F8FAFC"; ctx.font = "800 36px 'JetBrains Mono', monospace"; ctx.textAlign = "left"; ctx.fillText(ttl, 82, y + 135);
        ctx.fillStyle = "#CBD5E1"; ctx.font = "700 22px Inter, sans-serif"; ctx.fillText(sub, 82, y + 180);
        ctx.fillStyle = `rgba(34,197,94,${{(0.3 + 0.7 * pulse).toFixed(2)}})`; rr(820, y + 72, 175, 76, 10); ctx.fill();
        ctx.fillStyle = "#07080B"; ctx.font = "800 22px 'JetBrains Mono', monospace"; ctx.textAlign = "center"; ctx.fillText("AUDITADO ✓", 907, y + 118);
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
    acc1, acc2, bg = "#EF4444", "#F59E0B", "#07080B"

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
    .st-seg {{ height: 8px; border-radius: 99px; background: rgba(239, 68, 68, 0.24); overflow: hidden; }}
    .st-fill {{ height: 100%; width: 100%; background: {acc1}; transform-origin: left center; }}
    #hud-meta {{ display: flex; justify-content: space-between; align-items: center; }}
    .brand-plate {{ padding: 8px 22px; background: {acc1}; color: #FFFFFF; border-left: 6px solid {acc2}; font-family: "JetBrains Mono", monospace; font-size: 20px; font-weight: 800; transform: skewX(-10deg); }}
    .brand-plate > span {{ display: inline-block; transform: skewX(10deg); }}
    .hud-pill {{ padding: 8px 18px; border-radius: 10px; background: #0D1016; border: 1.5px solid {acc2}; color: #F8FAFC; font-family: "JetBrains Mono", monospace; font-size: 18px; font-weight: 800; }}
    #wipe-band {{ position: absolute; inset: 0; z-index: 36; pointer-events: none; overflow: hidden; }}
    #wipe-strip {{ position: absolute; top: 0; bottom: 0; left: 0; width: 84px; display: flex; }}
    #av-divider {{ position: absolute; left: 0; top: 1341px; width: 1080px; height: 4px; background: {acc2}; z-index: 30; pointer-events: none; }}
    #captions {{ position: absolute; left: 44px; right: 44px; top: 1188px; z-index: 42; display: flex; justify-content: center; pointer-events: none; }}
    .cap-box {{ display: flex; align-items: center; gap: 18px; background: rgba(7, 8, 11, 0.95); border: 2px solid {acc2}; border-radius: 16px; padding: 14px 24px; color: #F8FAFC; font-size: 32px; font-weight: 800; line-height: 1.22; text-align: center; }}
    .cap-hl {{ color: {acc2}; }}
    .vp-bars {{ display: flex; align-items: flex-end; gap: 4px; height: 28px; flex-shrink: 0; }}
    .vp-b {{ width: 5px; height: 28px; border-radius: 3px; background: {acc2}; transform-origin: bottom center; }}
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
    const segBounds = {json.dumps([[round(t0, 3), round(t1, 3), acc2] for (t0, t1) in seg_windows])};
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
    spec = next(s for s in SHORTS_6DAYS if s["slug"] == "short_05_sab_lado_b_mcp")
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
    for asset in ("site_ghsa_sqlite.png", "site_ghsa_spring.png", "logo_github.svg", "logo_sqlite.svg", "logo_spring.svg"):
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
    print(f"[OK] Built Short 05 HyperFrames project -> {HF_DIR}", flush=True)

    if "--render" in sys.argv:
        os.environ["PATH"] = r"D:\Utilitarios\ffmpeg\bin;" + os.environ.get("PATH", "")
        for gate in (
            [NPX_EXE, "-y", "hyperframes", "lint", "--json"],
            [NPX_EXE, "-y", "hyperframes", "validate", "--json"],
            [NPX_EXE, "-y", "hyperframes", "render", "--strict", "--output", str(OUT_MP4)],
        ):
            subprocess.run(gate, cwd=str(HF_DIR), check=True)
        print(f"[OK] Rendered Short 05 -> {OUT_MP4}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
