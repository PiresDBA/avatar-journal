"""Bespoke HyperFrames generator for How-To BrowserOS neo (Style: desktop-flythrough + hologram-hud)."""

from __future__ import annotations

import html
import json
import os
import shutil
from pathlib import Path

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
OUT_DIR = REPO_ROOT / "output" / "2026-11-27" / "howto_01_browseros_neo"
SRC_MEDIA = OUT_DIR / "source_media"
AUDIO_DIR = OUT_DIR / "audio"
AVATAR_DIR = OUT_DIR / "avatar_out"
HF_DIR = OUT_DIR / "hyperframes"
ASSETS_DIR = HF_DIR / "assets"
COMP_DIR = HF_DIR / "compositions"
OUT_MP4 = OUT_DIR / "final_howto_01_browseros_neo.mp4"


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
    if total_len <= 82 or len(raw_chunks) < 3:
        return [(t0, t1, format_caption_html(raw_chunks))]
    n = len(raw_chunks)
    if total_len > 155 and n >= 5:
        thirds = [raw_chunks[: n // 3], raw_chunks[n // 3 : (2 * n) // 3], raw_chunks[(2 * n) // 3 :]]
        ws = [max(1, sum(len(t) for t, _ in g)) for g in thirds]
        tot_w = sum(ws)
        cur = t0
        out = []
        for idx, (g, w) in enumerate(zip(thirds, ws)):
            nxt = t1 if idx == len(thirds) - 1 else round(cur + (t1 - t0) * (w / tot_w), 3)
            out.append((cur, nxt, format_caption_html(g)))
            cur = nxt
        return out
    mid = n // 2
    left, right = raw_chunks[:mid], raw_chunks[mid:]
    wl, wr = max(1, sum(len(t) for t, _ in left)), max(1, sum(len(t) for t, _ in right))
    t_mid = round(t0 + (t1 - t0) * (wl / (wl + wr)), 3)
    return [(t0, t_mid, format_caption_html(left)), (t_mid, t1, format_caption_html(right))]


SHARED_HEAD = """  <meta charset="UTF-8" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@600;700;800&family=JetBrains+Mono:wght@600;700;800&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet" />
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: 1080px; height: 1920px; overflow: hidden; background: transparent; font-family: Inter, sans-serif; }
    #root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #060A14; }
    canvas.stage-cv { position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 2; }
    .hdr-plate {
      position: absolute; left: 48px; right: 48px; top: 146px; z-index: 6;
      background: #0B1222; border: 2px solid #22D3EE; border-left: 8px solid #0254EC;
      border-radius: 14px; padding: 14px 22px; display: flex; justify-content: space-between; align-items: center; gap: 14px;
      box-shadow: 0 14px 32px rgba(0,0,0,0.65);
    }
    .hdr-copy { flex: 1; min-width: 0; }
    .hdr-kicker { font-family: "JetBrains Mono", monospace; font-size: 16px; font-weight: 800; color: #22D3EE; letter-spacing: 0.06em; }
    .hdr-title { font-family: "Space Grotesk", Inter, sans-serif; font-size: 36px; font-weight: 700; line-height: 1.08; color: #F8FAFC; }
    .hdr-sub { margin-top: 4px; font-size: 18px; font-weight: 600; color: #CBD5E1; }
    .logo-row { display: flex; align-items: center; gap: 8px; }
    .logo-pill { display: inline-flex; align-items: center; gap: 6px; padding: 6px 10px; border-radius: 8px; background: #0F172A; border: 1.5px solid #22D3EE; font-family: "JetBrains Mono", monospace; font-size: 13px; font-weight: 800; color: #F8FAFC; }
    .logo-pill img { height: 22px; width: auto; display: block; }
    .glass-stage { perspective: 1400px; pointer-events: none; }
    .glass-blade {
      position: relative; overflow: hidden; border-radius: 16px; padding: 10px 12px;
      background: linear-gradient(145deg, rgba(34,211,238,0.16), rgba(11,18,34,0.92) 55%, rgba(6,10,20,0.96));
      border: 1.5px solid rgba(34,211,238,0.58); box-shadow: 0 24px 50px rgba(0,0,0,0.8);
      transform-style: preserve-3d;
    }
    .glass-bar { display: flex; justify-content: space-between; align-items: center; background: #070B16; border-radius: 8px; padding: 6px 12px; margin-bottom: 8px; font-family: "JetBrains Mono", monospace; font-size: 15px; font-weight: 800; color: #F8FAFC; border: 1px solid rgba(34,211,238,0.35); }
    .glass-sheen { position: absolute; inset: 0; border-radius: 16px; pointer-events: none; z-index: 8; box-shadow: inset 0 1px 0 rgba(34,211,238,0.32), inset 0 0 26px rgba(34,211,238,0.06); }
    .cutout-wrap { position: relative; border-radius: 8px; overflow: hidden; background: #0B1120; }
    .cutout-wrap img { width: 100%; height: auto; display: block; }
    .hl-stroke { position: absolute; border-radius: 5px; transform-origin: left center; pointer-events: none; z-index: 5; border: 2px solid #F59E0B; }
  </style>"""


def build_ov_01(dur: float) -> str:
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
{SHARED_HEAD}
  <style>
    #brand-banner {{
      position: absolute; left: 52px; right: 52px; top: 300px; z-index: 5;
      background: #0B1222; border: 2px solid #0254EC; border-radius: 14px;
      padding: 12px 20px; display: flex; align-items: center; justify-content: space-between; gap: 16px;
    }}
    #brand-banner img {{ height: 42px; width: auto; display: block; }}
    .rail-steps {{
      position: absolute; left: 52px; right: 52px; top: 1218px; z-index: 6;
      display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px;
    }}
    .rstep {{
      background: #0B1222; border: 2px solid #1E293B; border-radius: 10px;
      padding: 10px 12px; font-family: "JetBrains Mono", monospace; font-size: 15px; font-weight: 800; color: #CBD5E1; text-align: center;
    }}
    .rstep.on {{ border-color: #22D3EE; color: #22D3EE; background: #0F1A30; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_01" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">HOW-TO OFICIAL · browseros-ai/BrowserOS</div>
        <div class="hdr-title">Navegador Feito Para Agentes de IA</div>
        <div class="hdr-sub">Roda local no seu PC usando suas sessões já logadas</div>
      </div>
      <div class="logo-pill"><span>AGPL-3.0</span></div>
    </div>
    <div id="brand-banner">
      <img src="../assets/logo_browseros.svg" alt="BrowserOS neo" />
      <span style="font-family:'JetBrains Mono',monospace;font-size:16px;font-weight:800;color:#22D3EE;">14.522 ★ · RUST</span>
    </div>
    <div class="rail-steps">
      <div class="rstep on">01 INSTALAR</div>
      <div class="rstep">02 CHROME 1-CLIQUE</div>
      <div class="rstep">03 MCP LOCAL</div>
      <div class="rstep">04 AGENTE AO VIVO</div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    function draw(t) {{
      ctx.fillStyle = "#060A14"; ctx.fillRect(0, 0, 1080, 1920);
      // Hologram HUD dot mat
      ctx.fillStyle = "rgba(34,211,238,0.12)";
      for (let gx = 60; gx <= 1020; gx += 48) for (let gy = 400; gy <= 1200; gy += 48) {{
        ctx.beginPath(); ctx.arc(gx, gy, 2, 0, Math.PI * 2); ctx.fill();
      }}
      // Desktop Flythrough multi-window browser card showing Agent Tab Groups vs User Tabs
      const bx = 52, by = 386, bw = 976, bh = 812;
      ctx.fillStyle = "#0B1222"; rr(bx, by, bw, bh, 20); ctx.fill();
      ctx.strokeStyle = "#22D3EE"; ctx.lineWidth = 2.5; ctx.stroke();

      // Chrome top tab strip
      ctx.fillStyle = "#0F172A"; rr(bx + 16, by + 16, bw - 32, 64, 10); ctx.fill();
      const tabs = [
        ["claude / pr-review", "#0254EC", "#F8FAFC", 1.0],
        ["codex / pesquisa-voo", "#0E7490", "#F8FAFC", smoothstep(1.2, 2.4, t)],
        ["suas-abas (isoladas)", "#1E293B", "#22D3EE", 1.0],
      ];
      let tx = bx + 30;
      tabs.forEach(([lbl, bgc, fgc, sc], i) => {{
        const w = 290;
        ctx.save(); ctx.globalAlpha = 0.35 + 0.65 * sc;
        ctx.fillStyle = bgc; rr(tx, by + 26, w, 44, 8); ctx.fill();
        ctx.fillStyle = fgc; ctx.font = "800 17px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
        ctx.fillText(lbl, tx + w / 2, by + 54);
        ctx.restore();
        tx += w + 16;
      }});

      // Problem vs Solution split inside the desktop card
      const splitY = by + 104, cw = (bw - 52) / 2, ch = 682;
      // Left: Old Headless Bots
      ctx.fillStyle = "#111827"; rr(bx + 18, splitY, cw, ch, 14); ctx.fill();
      ctx.strokeStyle = "#EF4444"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = "#FCA5A5"; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("✗ ANTES: CHROME FANTASMA", bx + 40, splitY + 46);
      const bads = [
        ["Sem seus logins", "Preso em telas de sign-in"],
        ["Prints pesados", "Queima ~35k tokens por tarefa"],
        ["Nuven / IP bloqueado", "Captchas e travamentos"],
      ];
      bads.forEach(([ttl, sub], i) => {{
        const cy = splitY + 86 + i * 188, p = smoothstep(0.2 + i * 0.7, 1.0 + i * 0.7, t);
        ctx.save(); ctx.globalAlpha = 0.35 + 0.65 * p;
        ctx.fillStyle = "#1F2937"; rr(bx + 36, cy, cw - 36, 160, 12); ctx.fill();
        ctx.strokeStyle = "#EF4444"; ctx.lineWidth = 2; ctx.stroke();
        ctx.fillStyle = "#F8FAFC"; ctx.font = "800 24px Inter, sans-serif"; ctx.fillText(ttl, bx + 56, cy + 64);
        ctx.fillStyle = "#FCA5A5"; ctx.font = "600 19px Inter, sans-serif"; ctx.fillText(sub, bx + 56, cy + 110);
        ctx.restore();
      }});

      // Right: BrowserOS neo
      const rx = bx + 34 + cw;
      ctx.fillStyle = "#09182E"; rr(rx, splitY, cw, ch, 14); ctx.fill();
      ctx.strokeStyle = "#10B981"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = "#6EE7B7"; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("✓ COM BROWSEROS NEO", rx + 22, splitY + 46);
      const goods = [
        ["127.0.0.1 Local", "Suas sessões já logadas"],
        ["Leitura em Texto", "-40% tokens · ~63% rápido"],
        ["Abas Separadas", "Você vê & assume no hand-off"],
      ];
      goods.forEach(([ttl, sub], i) => {{
        const cy = splitY + 86 + i * 188, p = smoothstep(2.2 + i * 0.9, 3.2 + i * 0.9, t);
        ctx.save(); ctx.globalAlpha = 0.3 + 0.7 * p;
        ctx.fillStyle = "#0F2942"; rr(rx + 18, cy, cw - 36, 160, 12); ctx.fill();
        ctx.strokeStyle = "#22D3EE"; ctx.lineWidth = 2; ctx.stroke();
        ctx.fillStyle = "#F8FAFC"; ctx.font = "800 24px Inter, sans-serif"; ctx.fillText(ttl, rx + 38, cy + 64);
        ctx.fillStyle = "#6EE7B7"; ctx.font = "600 19px Inter, sans-serif"; ctx.fillText(sub, rx + 38, cy + 110);
        ctx.restore();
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
    #gh-stage {{ position: absolute; left: 52px; top: 300px; width: 976px; z-index: 6; }}
    .hl-star {{ left: 89.2%; top: 21.0%; width: 8.6%; height: 5.0%; background: rgba(245,158,11,0.38); }}
    .hl-lic {{ left: 75.2%; top: 83.4%; width: 19.6%; height: 4.8%; background: rgba(34,211,238,0.34); border-color: #22D3EE; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_02" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">PASSO 01 · REPOSITÓRIO OFICIAL &amp; INSTALAÇÃO</div>
        <div class="hdr-title">14.522 Estrelas · Rust + Chromium (AGPL-3.0)</div>
        <div class="hdr-sub">Baixe o instalador pronto ou instale direto via terminal</div>
      </div>
      <div class="logo-row">
        <div class="logo-pill"><img src="../assets/logo_github.svg" alt="GitHub" /></div>
        <div class="logo-pill"><img src="../assets/logo_rust.svg" alt="Rust" /></div>
      </div>
    </div>
    <div id="gh-stage" class="glass-stage">
      <div id="gh-blade" class="glass-blade">
        <div class="glass-bar">
          <span>github.com/browseros-ai/BrowserOS · REPO OFICIAL</span>
          <span style="color:#F59E0B;">14.5K ★ · 4.6K COMMITS</span>
        </div>
        <div class="cutout-wrap">
          <img src="../assets/site_gh_browseros.png" alt="BrowserOS GitHub" />
          <div id="hl-star" class="hl-stroke hl-star"></div>
          <div id="hl-lic" class="hl-stroke hl-lic"></div>
        </div>
        <div id="sheen-02" class="glass-sheen"></div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const blade = document.getElementById("gh-blade"), sheen = document.getElementById("sheen-02");
    const hlStar = document.getElementById("hl-star"), hlLic = document.getElementById("hl-lic");
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    const BREW = "brew tap browseros-ai/tap && brew install --cask browseros-neo";
    function draw(t) {{
      ctx.fillStyle = "#060A14"; ctx.fillRect(0, 0, 1080, 1920);
      blade.style.transform = `translateY(${{(Math.sin(t * 1.5) * 4).toFixed(1)}}px) rotateX(2.0deg) rotateY(${{(Math.sin(t * 0.8) * 2.8).toFixed(2)}}deg)`;
      sheen.style.opacity = (0.45 + 0.40 * Math.sin(t * 1.4)).toFixed(2);
      hlStar.style.transform = `scaleX(${{smoothstep(1.0, 3.2, t).toFixed(3)}})`;
      hlLic.style.transform = `scaleX(${{smoothstep(4.0, 6.5, t).toFixed(3)}})`;

      // Lower Installation Cards + Animated Terminal (y=810..1468)
      const bx = 52, by = 812, bw = 976, bh = 656;
      ctx.fillStyle = "#0B1222"; rr(bx, by, bw, bh, 18); ctx.fill();
      ctx.strokeStyle = "#0254EC"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = "#22D3EE"; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("PASSO 1 · INSTALADORES OFICIAIS (WINDOWS · MAC · LINUX)", bx + 28, by + 44);

      const osCards = [
        ["WINDOWS", "BrowserOS_neo_", "installer.exe", "Instalador nativo Win", "#0254EC", 7.0],
        ["macOS", "BrowserOS_neo.dmg", "ou via Homebrew", "Apple Silicon & Intel", "#22D3EE", 9.0],
        ["LINUX", ".AppImage ou", "pacote .deb", "Debian / Ubuntu / Arch", "#F59E0B", 11.0],
      ];
      osCards.forEach(([osn, bin1, bin2, sub, col, tOn], i) => {{
        const cx = bx + 26 + i * 314, cy = by + 72, active = smoothstep(tOn, tOn + 1.2, t);
        ctx.fillStyle = "#0F172A"; rr(cx, cy, 296, 250, 14); ctx.fill();
        ctx.strokeStyle = col; ctx.lineWidth = active > 0.5 ? 3.5 : 2; ctx.stroke();
        ctx.fillStyle = col; ctx.font = "800 26px 'JetBrains Mono', monospace"; ctx.fillText(osn, cx + 22, cy + 48, 252);
        ctx.fillStyle = "#F8FAFC"; ctx.font = "700 18px 'JetBrains Mono', monospace"; ctx.fillText(bin1, cx + 22, cy + 98, 252);
        ctx.fillStyle = "#F8FAFC"; ctx.font = "700 18px 'JetBrains Mono', monospace"; ctx.fillText(bin2, cx + 22, cy + 124, 252);
        ctx.fillStyle = "#CBD5E1"; ctx.font = "600 18px Inter, sans-serif"; ctx.fillText(sub, cx + 22, cy + 174, 252);
        ctx.fillStyle = "#10B981"; ctx.font = "800 16px 'JetBrains Mono', monospace"; ctx.fillText("✓ VERIFICADO NO README", cx + 22, cy + 222, 252);
      }});

      // Live Hologram HUD Terminal typing brew install
      const ty = by + 350, th = 278;
      ctx.fillStyle = "#070B16"; rr(bx + 26, ty, bw - 52, th, 14); ctx.fill();
      ctx.strokeStyle = "#22D3EE"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#94A3B8"; ctx.font = "800 16px 'JetBrains Mono', monospace";
      ctx.fillText("TERMINAL · INSTALAÇÃO RÁPIDA VIA HOMEBREW", bx + 48, ty + 38);
      const nChars = Math.floor(smoothstep(10.0, 15.8, t) * BREW.length);
      const shown = "$ " + BREW.slice(0, nChars) + (Math.floor(t * 4) % 2 === 0 ? "▌" : "");
      ctx.fillStyle = "#22D3EE"; ctx.font = "700 21px 'JetBrains Mono', monospace";
      ctx.fillText(shown, bx + 48, ty + 116);
      const done = smoothstep(15.5, 17.0, t);
      ctx.save(); ctx.globalAlpha = done;
      ctx.fillStyle = "#064E3B"; rr(bx + 48, ty + 166, bw - 96, 74, 10); ctx.fill();
      ctx.strokeStyle = "#10B981"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#ECFDF5"; ctx.font = "800 22px 'JetBrains Mono', monospace";
      ctx.fillText("✓ BrowserOS neo instalado em 127.0.0.1 — pronto para Passo 2", bx + 68, ty + 211);
      ctx.restore();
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
    #docs-stage {{ position: absolute; left: 52px; top: 300px; width: 976px; z-index: 6; }}
    .hl-mcp {{ left: 28.5%; top: 65.2%; width: 42.2%; height: 7.8%; background: rgba(34,211,238,0.28); border-color: #22D3EE; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_03" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">PASSOS 02 &amp; 03 · IMPORTAR CHROME + AUTO-CONEXÃO MCP</div>
        <div class="hdr-title">1 Clique no Chrome + 1 URL Local Para Agentes</div>
        <div class="hdr-sub">Detecta Claude Code, Codex, Cursor, VS Code, Antigravity e Zed</div>
      </div>
      <div class="logo-row">
        <div class="logo-pill"><img src="../assets/logo_chrome.svg" alt="Chrome" /></div>
        <div class="logo-pill"><img src="../assets/logo_claude.svg" alt="Claude" /></div>
      </div>
    </div>
    <div id="docs-stage" class="glass-stage">
      <div id="docs-blade" class="glass-blade">
        <div class="glass-bar">
          <span>docs.browseros.com/neo/mcp · ENDPOINT LOCAL</span>
          <span style="color:#22D3EE;">127.0.0.1:9200/mcp</span>
        </div>
        <div class="cutout-wrap">
          <img src="../assets/site_docs_mcp.png" alt="BrowserOS MCP Docs" />
          <div id="hl-mcp" class="hl-stroke hl-mcp"></div>
        </div>
        <div id="sheen-03" class="glass-sheen"></div>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const blade = document.getElementById("docs-blade"), sheen = document.getElementById("sheen-03"), hl = document.getElementById("hl-mcp");
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    const AGENTS = ["Claude Code", "Codex", "Cursor", "VS Code", "Antigravity", "Zed"];
    function draw(t) {{
      ctx.fillStyle = "#060A14"; ctx.fillRect(0, 0, 1080, 1920);
      blade.style.transform = `translateY(${{(Math.sin(t * 1.5) * 4).toFixed(1)}}px) rotateX(2.0deg) rotateY(${{(Math.sin(t * 0.85) * 2.8).toFixed(2)}}deg)`;
      sheen.style.opacity = (0.45 + 0.40 * Math.sin(t * 1.4)).toFixed(2);
      hl.style.transform = `scaleX(${{smoothstep(6.0, 9.5, t).toFixed(3)}})`;

      // Lower Hologram HUD Bus: Chrome Import -> 127.0.0.1 MCP -> 6 Agent Clients (y=860..1468)
      const bx = 52, by = 860, bw = 976, bh = 608;
      ctx.fillStyle = "#0B1222"; rr(bx, by, bw, bh, 18); ctx.fill();
      ctx.strokeStyle = "#22D3EE"; ctx.lineWidth = 2.5; ctx.stroke();

      // Step 2 top bar (Chrome 1-click import)
      ctx.fillStyle = "#0F172A"; rr(bx + 24, by + 22, bw - 48, 128, 12); ctx.fill();
      ctx.strokeStyle = "#F59E0B"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = "#F59E0B"; ctx.font = "800 19px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("PASSO 2 · IMPORTAR DO CHROME EM 1 CLIQUE", bx + 46, by + 58);
      ctx.fillStyle = "#F8FAFC"; ctx.font = "700 22px Inter, sans-serif";
      ctx.fillText("Logins ativos + Favoritos + Extensões → salvos localmente no PC", bx + 46, by + 104);

      // Step 3 Hub: 127.0.0.1:9200/mcp routing animated data packets to 6 detected agents
      const hubX = bx + 190, hubY = by + 364;
      ctx.fillStyle = "#0254EC"; rr(hubX - 140, hubY - 72, 280, 144, 14); ctx.fill();
      ctx.strokeStyle = "#22D3EE"; ctx.lineWidth = 3; ctx.stroke();
      ctx.fillStyle = "#F8FAFC"; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
      ctx.fillText("PASSO 3 · MCP", hubX, hubY - 16);
      ctx.fillStyle = "#E0F2FE"; ctx.font = "700 17px 'JetBrains Mono', monospace";
      ctx.fillText("127.0.0.1:9200", hubX, hubY + 26);

      AGENTS.forEach((ag, i) => {{
        const col = i % 2, row = Math.floor(i / 2);
        const ax = bx + 410 + col * 276, ay = by + 188 + row * 124;
        const p = smoothstep(5.5 + i * 1.1, 7.2 + i * 1.1, t);
        // Conduit line & moving glowing packet
        ctx.strokeStyle = p > 0.5 ? "#22D3EE" : "#1E293B"; ctx.lineWidth = 2.5;
        ctx.beginPath(); ctx.moveTo(hubX + 140, hubY); ctx.lineTo(ax, ay + 46); ctx.stroke();
        if (p > 0.1) {{
          const ph = (t * 0.8 + i * 0.16) % 1.0;
          const px = (hubX + 140) + (ax - (hubX + 140)) * ph;
          const py = hubY + (ay + 46 - hubY) * ph;
          ctx.fillStyle = "#22D3EE"; ctx.beginPath(); ctx.arc(px, py, 6, 0, Math.PI * 2); ctx.fill();
        }}
        ctx.fillStyle = p > 0.5 ? "#0F2942" : "#0F172A"; rr(ax, ay, 248, 92, 10); ctx.fill();
        ctx.strokeStyle = p > 0.5 ? "#10B981" : "#334155"; ctx.lineWidth = 2.5; ctx.stroke();
        ctx.fillStyle = "#F8FAFC"; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
        ctx.fillText(ag, ax + 18, ay + 42);
        ctx.fillStyle = p > 0.5 ? "#6EE7B7" : "#94A3B8"; ctx.font = "700 15px 'JetBrains Mono', monospace";
        ctx.fillText(p > 0.5 ? "● CONECTADO AUTO" : "○ ESCANEANDO...", ax + 18, ay + 72);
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
    #retina-shell {{
      position: absolute; left: 52px; top: 300px; width: 976px; height: 672px; z-index: 6;
      border-radius: 24px; padding: 16px 20px 20px 20px;
      background: linear-gradient(155deg, #334155 0%, #0F172A 55%, #1E293B 100%);
      border: 3px solid #64748B; box-shadow: 0 26px 56px rgba(0,0,0,0.82), inset 0 1px 0 rgba(255,255,255,0.22);
    }}
    .ret-top {{ display: flex; justify-content: space-between; font-family: "JetBrains Mono", monospace; font-size: 15px; font-weight: 800; color: #22D3EE; margin-bottom: 10px; }}
    .ret-screen {{ width: 100%; height: 590px; background: #000000; border-radius: 12px; overflow: hidden; border: 2px solid #0254EC; display: flex; align-items: center; justify-content: center; }}
    .ret-screen video {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_04" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">PASSO 04 · DEMO OFICIAL AO VIVO (README)</div>
        <div class="hdr-title">Abas Próprias, Texto Curto e Hand-off Ao Vivo</div>
        <div class="hdr-sub">Agente opera dentro de um grupo próprio de abas com suas sessões</div>
      </div>
      <div class="logo-pill"><span>LIVE DEMO</span></div>
    </div>
    <div id="retina-shell">
      <div class="ret-top"><span>TELA RETINA 3D · docs/images/readme/neo-in-action.gif</span><span style="color:#10B981;">● AO VIVO NO PC</span></div>
      <div class="ret-screen">
        <video id="neo-demo" src="../assets/neo_demo.mp4" data-start="0" data-duration="{dur:.3f}" data-media-start="0" muted playsinline></video>
      </div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    const FEATS = [
      ["01 · GRUPO DE ABAS", "Cada agente abre seu próprio grupo — suas abas intactas", "#0254EC", 1.0],
      ["02 · TEXTO CURTO (ZERO PRINT)", "Lê a árvore ARIA/texto em vez de mandar screenshots caros", "#22D3EE", 5.2],
      ["03 · HAND-OFF HUMANO", "Travou em login ou pagamento? Chama você e continua depois", "#F59E0B", 9.6],
      ["04 · PRIVACIDADE LOCAL", "Sessões, cookies e replays gravados no seu computador", "#10B981", 13.5],
    ];
    function draw(t) {{
      ctx.fillStyle = "#060A14"; ctx.fillRect(0, 0, 1080, 1920);
      const bx = 52, by = 992, bw = 976, bh = 478;
      ctx.fillStyle = "#0B1222"; rr(bx, by, bw, bh, 18); ctx.fill();
      ctx.strokeStyle = "#22D3EE"; ctx.lineWidth = 2.5; ctx.stroke();
      FEATS.forEach(([ttl, sub, col, tOn], i) => {{
        const cy = by + 22 + i * 112, p = smoothstep(tOn, tOn + 1.2, t);
        const pulse = p > 0.8 ? (1 + 0.015 * Math.sin((t - tOn) * 4)) : 1;
        ctx.fillStyle = p > 0.5 ? "#0F1B33" : "#0D1322"; rr(bx + 22, cy, bw - 44, 96, 12); ctx.fill();
        ctx.strokeStyle = col; ctx.lineWidth = p > 0.5 ? 3 : 1.5; ctx.stroke();
        ctx.fillStyle = col; ctx.font = "800 18px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
        ctx.fillText(ttl, bx + 44, cy + 36);
        ctx.fillStyle = "#F8FAFC"; ctx.font = "700 20px Inter, sans-serif";
        ctx.fillText(sub, bx + 44, cy + 72);
        // animated progress dot on right
        ctx.fillStyle = p > 0.5 ? "#10B981" : "#334155";
        ctx.beginPath(); ctx.arc(bx + bw - 54, cy + 48, 10 * pulse, 0, Math.PI * 2); ctx.fill();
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


def build_ov_05(dur: float) -> str:
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
{SHARED_HEAD}
</head>
<body>
  <div id="root" data-composition-id="ov_05" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">TELEMETRIA &amp; TRANSPARÊNCIA · README OFICIAL</div>
        <div class="hdr-title">Velocidade, Tokens e Taxa de Conclusão</div>
        <div class="hdr-sub">Números aproximados divulgados pelo projeto (relatório completo pendente)</div>
      </div>
      <div class="logo-pill" style="border-color:#F59E0B;color:#F59E0B;"><span>APROXIMADO</span></div>
    </div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const smoothstep = (a, b, x) => {{ const p = clamp01((x - a) / (b - a)); return p * p * (3 - 2 * p); }};
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    const ROWS = [
      ["BrowserOS neo", 102, 21.6, 96, "#22D3EE", true],
      ["chrome-devtools-mcp", 192, 29.4, 84, "#64748B", false],
      ["playwright-mcp", 214, 31.2, 76, "#64748B", false],
      ["Claude Built-in", 264, 35.4, 0, "#475569", false],
      ["ChatGPT Built-in", 276, 35.8, 0, "#475569", false],
    ];
    function draw(t) {{
      ctx.fillStyle = "#060A14"; ctx.fillRect(0, 0, 1080, 1920);
      // Top hero metric cards (y=302..524)
      const kpis = [
        ["~63%", "Mais rápido vs embutidos", "#22D3EE"],
        ["-40%", "Menos tokens por tarefa", "#F59E0B"],
        ["~96%", "Tarefas concluídas (vs 84%)", "#10B981"],
      ];
      kpis.forEach(([val, lbl, col], i) => {{
        const x = 52 + i * 330, p = smoothstep(0.4 + i * 1.8, 2.0 + i * 1.8, t);
        ctx.fillStyle = "#0B1222"; rr(x, 304, 314, 214, 16); ctx.fill();
        ctx.strokeStyle = col; ctx.lineWidth = 3; ctx.stroke();
        ctx.fillStyle = col; ctx.font = "800 66px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
        ctx.fillText(val, x + 157, 408);
        ctx.fillStyle = "#E2E8F0"; ctx.font = "700 18px Inter, sans-serif";
        ctx.fillText(lbl, x + 157, 472);
        ctx.globalAlpha = 1;
      }});

      // Main telemetry benchmark bars (y=542..1350)
      const bx = 52, by = 542, bw = 976, bh = 790;
      ctx.fillStyle = "#0B1222"; rr(bx, by, bw, bh, 18); ctx.fill();
      ctx.strokeStyle = "#0254EC"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = "#22D3EE"; ctx.font = "800 20px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
      ctx.fillText("TEMPO MÉDIO POR TAREFA (SEGUNDOS — MENOR É MELHOR)", bx + 28, by + 44);

      ROWS.forEach(([name, sec, tok, pct, col, best], i) => {{
        const y = by + 84 + i * 134, p = smoothstep(3.0 + i * 1.2, 6.2 + i * 1.2, t);
        ctx.fillStyle = best ? "#0E223D" : "#0F172A"; rr(bx + 24, y, bw - 48, 114, 12); ctx.fill();
        ctx.strokeStyle = best ? "#22D3EE" : "#1E293B"; ctx.lineWidth = best ? 3 : 1.5; ctx.stroke();

        ctx.fillStyle = "#F8FAFC"; ctx.font = "800 22px Inter, sans-serif"; ctx.textAlign = "left";
        ctx.fillText(name, bx + 44, y + 38);
        ctx.fillStyle = "#CBD5E1"; ctx.font = "700 17px 'JetBrains Mono', monospace";
        const pctTxt = pct > 0 ? ` · ${{pct}}% concl.` : " · n/a";
        ctx.fillText(`~${{tok.toFixed(1)}}k tokens` + pctTxt, bx + 44, y + 72);

        // Bar
        const maxW = 470, barW = Math.max(10, (sec / 290.0) * maxW * p);
        ctx.fillStyle = col; rr(bx + 420, y + 34, barW, 42, 8); ctx.fill();
        ctx.fillStyle = best ? "#22D3EE" : "#E2E8F0"; ctx.font = "800 26px 'JetBrains Mono', monospace"; ctx.textAlign = "right";
        ctx.fillText(`~${{Math.round(sec * p)}}s`, bx + bw - 44, y + 66);
      }});

      // Transparency disclaimer bar (y=1352..1468)
      ctx.fillStyle = "#1E1B12"; rr(52, 1354, 976, 112, 14); ctx.fill();
      ctx.strokeStyle = "#F59E0B"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.fillStyle = "#FDE68A"; ctx.font = "700 20px Inter, sans-serif"; ctx.textAlign = "center";
      ctx.fillText("⚠ Nota do README: valores aproximados divulgados pelos criadores", 540, 1398, 928);
      ctx.fillText("(benchmark completo ainda em publicação)", 540, 1432, 928);
    }}
    draw(0);
    const tl = gsap.timeline({{ paused: true }});
    tl.to({{}}, {{ duration: DUR, onUpdate: () => draw(tl.time()) }}, 0);
    window.__timelines = window.__timelines || {{}};
    window.__timelines["ov_05"] = tl;
  </script>
</body>
</html>
"""


def build_ov_06(dur: float) -> str:
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
{SHARED_HEAD}
  <style>
    #hiw-stage {{ position: absolute; left: 52px; top: 300px; width: 976px; z-index: 6; }}
    #cta-pill {{
      position: absolute; left: 52px; right: 52px; top: 1236px; height: 74px;
      background: #0B1222; border: 2.5px solid #22D3EE; border-radius: 999px;
      display: flex; align-items: center; justify-content: center;
      font-family: "JetBrains Mono", monospace; font-size: 21px; font-weight: 800; color: #22D3EE; z-index: 6;
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="ov_06" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur:.3f}">
    <canvas id="cv" class="stage-cv" width="1080" height="1920"></canvas>
    <div class="hdr-plate">
      <div class="hdr-copy">
        <div class="hdr-kicker">LINKS OFICIAIS NA DESCRIÇÃO · HOW-TO BROWSEROS NEO</div>
        <div class="hdr-title">4 Passos Para Automatizar Seu Navegador</div>
        <div class="hdr-sub">GitHub + Instaladores + Guia MCP completos na descrição</div>
      </div>
      <div class="logo-pill"><span>AGPL-3.0</span></div>
    </div>
    <div id="hiw-stage" class="glass-stage">
      <div id="hiw-blade" class="glass-blade">
        <div class="glass-bar">
          <span>ARQUITETURA OFICIAL · how-it-works.png (BrowserOS)</span>
          <span style="color:#10B981;">100% LOCAL</span>
        </div>
        <div class="cutout-wrap" style="background:#FFFFFF;">
          <img src="../assets/how-it-works.png" alt="How BrowserOS neo works" />
        </div>
        <div id="sheen-06" class="glass-sheen"></div>
      </div>
    </div>
    <div id="cta-pill">COMENTE: QUAL TAREFA VOCÊ DELEGARIA PRIMEIRO?</div>
  </div>
  <script>
    const cv = document.getElementById("cv"), ctx = cv.getContext("2d"), DUR = {dur:.3f};
    const blade = document.getElementById("hiw-blade"), sheen = document.getElementById("sheen-06");
    const rr = (x, y, w, h, r) => {{ ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }};
    const STEPS = [
      ["1. INSTALAR", "Win / Mac / Linux", "#0254EC"],
      ["2. IMPORTAR", "Logins do Chrome", "#22D3EE"],
      ["3. CONECTAR", "127.0.0.1:9200/mcp", "#F59E0B"],
      ["4. DELEGAR", "Abas próprias + hand-off", "#10B981"],
    ];
    function draw(t) {{
      ctx.fillStyle = "#060A14"; ctx.fillRect(0, 0, 1080, 1920);
      blade.style.transform = `translateY(${{(Math.sin(t * 1.4) * 3).toFixed(1)}}px) rotateX(1.6deg) rotateY(${{(Math.sin(t * 0.75) * 2.2).toFixed(2)}}deg)`;
      sheen.style.opacity = (0.45 + 0.40 * Math.sin(t * 1.4)).toFixed(2);

      // 2x2 recap grid below official diagram (y=930..1218)
      STEPS.forEach(([ttl, sub, col], i) => {{
        const c = i % 2, r = Math.floor(i / 2);
        const x = 52 + c * 498, y = 936 + r * 144, p = 0.75 + 0.25 * Math.sin(t * 3 + i);
        ctx.fillStyle = "#0B1222"; rr(x, y, 478, 128, 14); ctx.fill();
        ctx.strokeStyle = col; ctx.lineWidth = 2.5; ctx.stroke();
        ctx.fillStyle = col; ctx.font = "800 22px 'JetBrains Mono', monospace"; ctx.textAlign = "left";
        ctx.fillText(ttl, x + 22, y + 48);
        ctx.fillStyle = "#F8FAFC"; ctx.font = "700 20px Inter, sans-serif";
        ctx.fillText(sub, x + 22, y + 92);
        ctx.fillStyle = "#10B981"; ctx.globalAlpha = p;
        ctx.beginPath(); ctx.arc(x + 442, y + 64, 9, 0, Math.PI * 2); ctx.fill();
        ctx.globalAlpha = 1;
      }});
    }}
    draw(0);
    const tl = gsap.timeline({{ paused: true }});
    tl.to({{}}, {{ duration: DUR, onUpdate: () => draw(tl.time()) }}, 0);
    window.__timelines = window.__timelines || {{}};
    window.__timelines["ov_06"] = tl;
  </script>
</body>
</html>
"""


def build_root_index(timings: dict) -> str:
    total_dur = float(timings["total_duration"])
    segs = timings["segments"]
    bounds = [
        (0.0, float(segs[1]["start"])),
        (float(segs[1]["start"]), float(segs[2]["start"])),
        (float(segs[2]["start"]), float(segs[3]["start"])),
        (float(segs[3]["start"]), float(segs[4]["start"])),
        (float(segs[4]["start"]), float(segs[5]["start"])),
        (float(segs[5]["start"]), total_dur),
    ]

    raw_caps = [
        [("Agente travando em login? ", False), ("BrowserOS neo", True), (" roda direto no seu PC", False)],
        [
            ("14.5k estrelas no GitHub · ", False), ("Rust + Chromium (AGPL-3.0)", True),
            ("Passo 1: ", True), ("baixe .exe/.dmg/.deb ou rode brew install --cask browseros-neo", False),
        ],
        [
            ("Passo 2: ", True), ("importe logins e extensões do Chrome em 1 clique", False),
            ("Passo 3: ", True), ("conecta Claude Code, Codex, Cursor e VS Code em 127.0.0.1", False),
        ],
        [
            ("Passo 4: ", True), ("cada agente abre seu próprio grupo de abas ao vivo", False),
            ("Lê texto curto sem print pesado e chama no ", False), ("hand-off", True), (" se precisar", False),
        ],
        [
            ("Dados preliminares: ", False), ("~63% mais rápido e -40% tokens", True),
            ("96% das tarefas", True), (" contra 84% do chrome-devtools-mcp", False),
        ],
        [("GitHub, instaladores e guia MCP na descrição. ", False), ("Qual tarefa delegaria primeiro?", True)],
    ]
    labels = ["01 · GANCHO", "02 · INSTALAR", "03 · CHROME & MCP", "04 · AO VIVO", "05 · BENCHMARKS", "06 · RESUMO"]
    cols = ["#22D3EE", "#0254EC", "#22D3EE", "#10B981", "#F59E0B", "#22D3EE"]

    cues = []
    for idx, (wt0, wt1) in enumerate(bounds):
        for ct0, ct1, chtml in split_caption_cues(raw_caps[idx], wt0, wt1):
            cues.append({"t0": round(ct0, 3), "t1": round(ct1, 3), "lbl": labels[idx], "col": cols[idx], "cap": chtml})
    cues[0]["t0"] = 0.0
    cues[-1]["t1"] = round(total_dur + 0.1, 3)

    cuts = [round(b[0], 3) for b in bounds[1:]]
    av1_dur = round(bounds[0][1], 3)
    av_hold1_start = round(max(0.0, av1_dur - 0.08), 3)
    av6_start = round(bounds[5][0], 3)
    av6_dur = round(bounds[5][1] - av6_start, 3)
    av_hold2_start = round(max(av6_start, total_dur - 0.25), 3)
    av_hold2_dur = round(max(0.25, total_dur - av_hold2_start + 0.05), 3)

    durs = [round(b[1] - b[0], 3) for b in bounds]
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <title>How-To BrowserOS neo — Desktop Flythrough + Hologram HUD</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@600;700;800&family=JetBrains+Mono:wght@600;700;800&display=swap" rel="stylesheet" />
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #060A14; font-family: Inter, sans-serif; color: #F8FAFC; }}
    #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #060A14; }}
    .ov-comp {{ position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 20; }}
    .av-bar {{ position: absolute; left: 0; top: 1488px; width: 1080px; height: 432px; z-index: 27; object-fit: cover; }}
    #av-hold-01, #av-hold {{ z-index: 28; }}
    #av-divider {{
      position: absolute; left: 0; right: 0; top: 1485px; height: 4px;
      background: linear-gradient(90deg, #0254EC, #22D3EE, #10B981); z-index: 30;
    }}
    #hud {{ position: absolute; left: 0; right: 0; top: 28px; padding: 0 48px; z-index: 40; display: flex; flex-direction: column; gap: 14px; pointer-events: none; }}
    #progress-row {{ display: flex; gap: 8px; height: 6px; width: 100%; }}
    .seg-track {{ flex: 1; background: rgba(255,255,255,0.16); border-radius: 99px; overflow: hidden; }}
    .seg-fill {{ width: 100%; height: 100%; background: #22D3EE; transform-origin: left center; transform: scaleX(0); }}
    #hud-top {{ display: flex; justify-content: space-between; align-items: center; }}
    #hud-brand {{
      display: inline-flex; align-items: center; gap: 10px;
      background: #22D3EE; color: #060A14; padding: 8px 18px; border-radius: 6px;
      font-family: "JetBrains Mono", monospace; font-size: 20px; font-weight: 800; letter-spacing: 0.06em;
      border-left: 6px solid #0254EC;
    }}
    #hud-counter {{
      background: #0B1222; border: 1.5px solid #22D3EE; padding: 6px 14px; border-radius: 8px;
      font-family: "JetBrains Mono", monospace; font-size: 18px; font-weight: 800; color: #F8FAFC;
    }}
    #captions {{ position: absolute; left: 48px; right: 48px; top: 1332px; z-index: 45; pointer-events: none; }}
    .cap-card {{
      background: #0B1222; border: 2px solid #22D3EE; border-radius: 16px;
      padding: 15px 22px; display: flex; align-items: center; gap: 16px;
      box-shadow: 0 12px 30px rgba(0,0,0,0.68);
    }}
    #eq {{ display: flex; align-items: flex-end; gap: 4px; height: 30px; min-width: 34px; }}
    .eq-b {{ width: 4px; height: 28px; background: #22D3EE; border-radius: 2px; transform-origin: bottom center; }}
    #cap-text {{ flex: 1; font-size: 32px; font-weight: 800; line-height: 1.24; color: #F8FAFC; text-align: center; }}
    .cap-hl {{ color: #F59E0B; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="root" data-width="1080" data-height="1920" data-fps="30" data-duration="{total_dur:.3f}">
    <audio id="main-audio" src="assets/final_mix.wav" data-start="0" data-duration="{total_dur:.3f}"></audio>

    <div id="ov-01" class="ov-comp" data-composition-id="ov_01" data-composition-src="compositions/ov_01.html" data-start="0" data-duration="{durs[0]:.3f}"></div>
    <div id="ov-02" class="ov-comp" data-composition-id="ov_02" data-composition-src="compositions/ov_02.html" data-start="{bounds[1][0]:.3f}" data-duration="{durs[1]:.3f}"></div>
    <div id="ov-03" class="ov-comp" data-composition-id="ov_03" data-composition-src="compositions/ov_03.html" data-start="{bounds[2][0]:.3f}" data-duration="{durs[2]:.3f}"></div>
    <div id="ov-04" class="ov-comp" data-composition-id="ov_04" data-composition-src="compositions/ov_04.html" data-start="{bounds[3][0]:.3f}" data-duration="{durs[3]:.3f}"></div>
    <div id="ov-05" class="ov-comp" data-composition-id="ov_05" data-composition-src="compositions/ov_05.html" data-start="{bounds[4][0]:.3f}" data-duration="{durs[4]:.3f}"></div>
    <div id="ov-06" class="ov-comp" data-composition-id="ov_06" data-composition-src="compositions/ov_06.html" data-start="{bounds[5][0]:.3f}" data-duration="{durs[5]:.3f}"></div>

    <video id="av-seg-01" class="av-bar" src="assets/avatar_seg_01.mp4" data-start="0" data-duration="{av1_dur:.3f}" data-media-start="0" muted playsinline></video>
    <video id="av-hold-01" class="av-bar" src="assets/avatar_hold_bar.mp4" data-start="{av_hold1_start:.3f}" data-duration="0.20" data-media-start="0" muted playsinline></video>
    <video id="av-seg-02" class="av-bar" src="assets/avatar_seg_02.mp4" data-start="{av6_start:.3f}" data-duration="{av6_dur:.3f}" data-media-start="0" muted playsinline></video>
    <video id="av-hold" class="av-bar" src="assets/avatar_hold_bar.mp4" data-start="{av_hold2_start:.3f}" data-duration="{av_hold2_dur:.3f}" data-media-start="0" muted playsinline></video>

    <div id="av-divider"></div>
    <div id="hud">
      <div id="progress-row">
        <div class="seg-track"><div class="seg-fill"></div></div>
        <div class="seg-track"><div class="seg-fill"></div></div>
        <div class="seg-track"><div class="seg-fill"></div></div>
        <div class="seg-track"><div class="seg-fill"></div></div>
        <div class="seg-track"><div class="seg-fill"></div></div>
        <div class="seg-track"><div class="seg-fill"></div></div>
      </div>
      <div id="hud-top">
        <span id="hud-brand">HOW-TO · BROWSEROS NEO</span>
        <span id="hud-counter">01 · GANCHO</span>
      </div>
    </div>
    <div id="captions">
      <div class="cap-card" id="cap-card">
        <div id="eq"><div class="eq-b"></div><div class="eq-b"></div><div class="eq-b"></div><div class="eq-b"></div></div>
        <div id="cap-text"></div>
      </div>
    </div>
  </div>
  <script>
    const DUR = {total_dur:.3f};
    const CUTS = {json.dumps(cuts)};
    const CUES = {json.dumps(cues, ensure_ascii=False)};
    const AV_HOLD1_T0 = {av_hold1_start:.3f};
    const AV_SEG2_T0 = {av6_start:.3f};

    const segBounds = [[0, CUTS[0]], [CUTS[0], CUTS[1]], [CUTS[1], CUTS[2]], [CUTS[2], CUTS[3]], [CUTS[3], CUTS[4]], [CUTS[4], DUR]];
    const fills = Array.from(document.querySelectorAll(".seg-fill"));
    const eqBars = Array.from(document.querySelectorAll(".eq-b"));
    const capEl = document.getElementById("cap-text"), capCard = document.getElementById("cap-card"), captionsWrap = document.getElementById("captions");
    const counterEl = document.getElementById("hud-counter"), dividerEl = document.getElementById("av-divider");

    function updateHUD(t) {{
      let active = CUES[0];
      for (let i = 0; i < CUES.length; i++) {{ if (t >= CUES[i].t0 && t < CUES[i].t1) {{ active = CUES[i]; break; }} }}
      if (capEl.innerHTML !== active.cap) capEl.innerHTML = active.cap;
      counterEl.textContent = active.lbl;
      capCard.style.borderColor = active.col;
      const avActive = (t < CUTS[0]) || (t >= AV_SEG2_T0);
      dividerEl.style.opacity = avActive ? "1" : "0";
      captionsWrap.style.top = avActive ? "1332px" : "1512px";
      for (let i = 0; i < fills.length; i++) {{
        const [a, b] = segBounds[i];
        fills[i].style.transform = `scaleX(${{Math.max(0, Math.min(1, (t - a) / (b - a))).toFixed(4)}})`;
      }}
      for (let j = 0; j < eqBars.length; j++) {{
        eqBars[j].style.transform = `scaleY(${{(0.34 + 0.66 * Math.abs(Math.sin(t * 10.5 + j * 0.9))).toFixed(3)}})`;
      }}
    }}
    updateHUD(0);
    const tl = gsap.timeline({{ paused: true }});
    tl.to({{}}, {{ duration: DUR, onUpdate: () => updateHUD(tl.time()) }}, 0);
    window.__timelines = window.__timelines || {{}};
    window.__timelines["root"] = tl;
  </script>
</body>
</html>
"""


def main() -> int:
    timings = json.loads((AUDIO_DIR / "timings.json").read_text(encoding="utf-8"))
    HF_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    COMP_DIR.mkdir(parents=True, exist_ok=True)

    link_or_copy(AUDIO_DIR / "final_mix.wav", ASSETS_DIR / "final_mix.wav")
    for fn in ("avatar_seg_01.mp4", "avatar_seg_02.mp4", "avatar_hold_bar.mp4"):
        link_or_copy(AVATAR_DIR / fn, ASSETS_DIR / fn)

    for fn in (
        "logo_browseros.svg", "logo_github.svg", "logo_rust.svg", "logo_chrome.svg", "logo_claude.svg",
        "site_gh_browseros.png", "site_docs_mcp.png", "how-it-works.png", "neo_demo.mp4",
    ):
        link_or_copy(SRC_MEDIA / fn, ASSETS_DIR / fn)

    segs = timings["segments"]
    total_dur = float(timings["total_duration"])
    durs = [
        float(segs[1]["start"]),
        float(segs[2]["start"]) - float(segs[1]["start"]),
        float(segs[3]["start"]) - float(segs[2]["start"]),
        float(segs[4]["start"]) - float(segs[3]["start"]),
        float(segs[5]["start"]) - float(segs[4]["start"]),
        total_dur - float(segs[5]["start"]),
    ]

    (COMP_DIR / "ov_01.html").write_text(build_ov_01(durs[0]), encoding="utf-8")
    (COMP_DIR / "ov_02.html").write_text(build_ov_02(durs[1]), encoding="utf-8")
    (COMP_DIR / "ov_03.html").write_text(build_ov_03(durs[2]), encoding="utf-8")
    (COMP_DIR / "ov_04.html").write_text(build_ov_04(durs[3]), encoding="utf-8")
    (COMP_DIR / "ov_05.html").write_text(build_ov_05(durs[4]), encoding="utf-8")
    (COMP_DIR / "ov_06.html").write_text(build_ov_06(durs[5]), encoding="utf-8")
    (HF_DIR / "index.html").write_text(build_root_index(timings), encoding="utf-8")
    print(f"[OK] Built BrowserOS neo HyperFrames project -> {HF_DIR}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
