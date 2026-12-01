"""Build HyperFrames project for How-To MAGI-2 (Sand.ai) — Moving 3D Retina Cinema Screens + Optical Glass + GLSL."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
BASE_DIR = REPO_ROOT / "output" / "2026-11-28" / "howto_02_magi2"
HF_DIR = BASE_DIR / "hyperframes"
ASSETS_DIR = HF_DIR / "assets"
COMPS_DIR = HF_DIR / "compositions"
MEDIA_DIR = BASE_DIR / "source_media"
AUDIO_MANIFEST = BASE_DIR / "audio" / "audio_manifest.json"


def _copy_if_exists(src: Path, dst: Path) -> None:
    if src.is_file():
        shutil.copy2(src, dst)


def _shared_css() -> str:
    return """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1080px; height: 1920px; overflow: hidden;
    background: transparent; color: #F8FAFC;
    font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
  }
  #stage {
    width: 1080px; height: 1920px;
    padding: 152px 52px 436px 52px;
    display: flex; flex-direction: column; justify-content: space-between;
    position: relative;
  }
  .glass-hdr {
    background: linear-gradient(135deg, rgba(12, 18, 36, 0.92), rgba(18, 26, 52, 0.88));
    border: 2px solid rgba(56, 189, 248, 0.55);
    box-shadow: 0 0 28px rgba(56, 189, 248, 0.16), inset 0 1px 0 rgba(255, 255, 255, 0.12);
    border-radius: 18px;
    padding: 16px 22px;
    display: flex; align-items: center; justify-content: space-between; gap: 16px;
  }
  .hdr-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 16px; font-weight: 800; letter-spacing: 0.08em;
    color: #38BDF8; text-transform: uppercase; margin-bottom: 4px;
  }
  .hdr-title {
    font-family: 'Space Grotesk', 'Inter', sans-serif;
    font-size: 32px; font-weight: 800; line-height: 1.12; color: #F8FAFC;
  }
  .hdr-sub {
    font-size: 18px; font-weight: 600; color: #CBD5E1; margin-top: 4px;
  }
  .badge-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 16px; font-weight: 800; color: #060A14;
    background: linear-gradient(135deg, #38BDF8, #A855F7);
    padding: 8px 14px; border-radius: 10px; white-space: nowrap;
  }
  .glass-frame {
    position: relative;
    background: linear-gradient(160deg, rgba(10, 15, 30, 0.94), rgba(15, 23, 42, 0.90));
    border: 2px solid rgba(56, 189, 248, 0.45);
    box-shadow: 0 18px 46px rgba(0, 0, 0, 0.55), 0 0 22px rgba(168, 85, 247, 0.14);
    border-radius: 20px;
    overflow: hidden;
  }
  .retina-stage {
    perspective: 1350px;
    display: flex; align-items: center; justify-content: center;
  }
  .retina-3d {
    width: 100%; height: 100%;
    border-radius: 20px;
    border: 3px solid rgba(148, 163, 184, 0.60);
    background: #070B16;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.72), 0 0 34px rgba(56, 189, 248, 0.22);
    overflow: hidden;
    display: flex; flex-direction: column;
    transform-style: preserve-3d;
  }
  .retina-top {
    display: flex; align-items: center; justify-content: space-between;
    padding: 10px 18px;
    background: linear-gradient(90deg, #0B1222, #131E3D);
    border-bottom: 1.5px solid rgba(56, 189, 248, 0.35);
    font-family: 'JetBrains Mono', monospace; font-size: 15px; font-weight: 800;
  }
  .retina-body {
    position: relative; flex: 1; overflow: hidden; background: #050811;
  }
  .retina-vid {
    position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover;
  }
  .vid-hud {
    position: absolute; left: 16px; right: 16px; bottom: 14px; z-index: 5;
    display: flex; align-items: center; justify-content: space-between;
    background: rgba(6, 10, 20, 0.80); border: 1.5px solid rgba(56, 189, 248, 0.45);
    border-radius: 10px; padding: 8px 14px;
    font-family: 'JetBrains Mono', monospace; font-size: 15px; font-weight: 700; color: #F8FAFC;
  }
  .frame-bar {
    display: flex; align-items: center; justify-content: space-between;
    padding: 10px 18px;
    background: rgba(7, 11, 22, 0.95);
    border-bottom: 1.5px solid rgba(56, 189, 248, 0.28);
    font-family: 'JetBrains Mono', monospace; font-size: 15px; font-weight: 700;
  }
  .hl-sweep {
    position: absolute; height: 34px; border-radius: 6px;
    background: rgba(245, 158, 11, 0.30);
    border: 2px solid #F59E0B;
    transform-origin: left center;
    pointer-events: none;
  }
"""


def _comp_ov01(dur: float) -> str:
    # Avatar opening active -> use stage-av (bottom ends at y=1318, cleanly above #captions at 1332)
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><style>{_shared_css()}
  .hero-wrap {{ flex: 1; display: flex; flex-direction: column; gap: 16px; margin-top: 14px; }}
  .screen-area {{ height: 550px; }}
  .cmp-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; flex: 1; }}
  .cmp-card {{
    background: #0B1222; border-radius: 18px; padding: 18px 20px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .cmp-bad {{ border: 2px solid rgba(244, 63, 94, 0.65); }}
  .cmp-good {{ border: 2.5px solid #38BDF8; box-shadow: 0 0 26px rgba(56, 189, 248, 0.22); }}
  .cmp-tag {{ font-family: 'JetBrains Mono', monospace; font-size: 16px; font-weight: 800; }}
  .cmp-big {{ font-family: 'Space Grotesk', sans-serif; font-size: 40px; font-weight: 900; line-height: 1.05; }}
  .cmp-desc {{ font-size: 18px; font-weight: 600; color: #CBD5E1; line-height: 1.28; }}
</style></head><body>
<div id="stage" style="padding: 152px 52px 602px 52px;" data-composition-id="ov_01" data-start="0" data-duration="{dur:.3f}" data-width="1080" data-height="1920">
  <div class="glass-hdr">
    <div>
      <div class="hdr-kicker">RADAR CRIADORES · @BENCORD &amp; @OHENRIQUEDAIA</div>
      <div class="hdr-title">Vídeo 1080p + Áudio Por Centavos</div>
      <div class="hdr-sub">MAGI-2 (Sand.ai) — 480B MoE sem mensalidade fixa</div>
    </div>
    <div class="badge-pill">US$ 0,08 / SEG</div>
  </div>
  <div class="hero-wrap">
    <div class="retina-stage screen-area">
      <div id="scr-01" class="retina-3d">
        <div class="retina-top">
          <span style="color:#38BDF8;">● MAGI-2 CINEMA OUTPUT · 1080P 25FPS</span>
          <span style="color:#F59E0B;">ÁUDIO + VÍDEO SINCRONIZADOS</span>
        </div>
        <div class="retina-body">
          <video id="v01a" class="retina-vid clip" src="../assets/cinema_01_car.mp4" data-start="0" data-duration="6.000" data-media-start="0" muted playsinline></video>
          <video id="v01b" class="retina-vid clip" src="../assets/cinema_04_scifi.mp4" data-start="5.800" data-duration="{max(1.0, dur - 5.8):.3f}" data-media-start="0" muted playsinline></video>
          <div class="vid-hud">
            <span>Cena: Tempestade / Mundo 3D</span>
            <span style="color:#6EE7B7;">US$ 0,08 / seg</span>
          </div>
        </div>
      </div>
    </div>
    <div class="cmp-grid">
      <div class="cmp-card cmp-bad">
        <div class="cmp-tag" style="color:#FB7185;">✗ ASSINATURAS TRADICIONAIS</div>
        <div class="cmp-big" style="color:#FECDD3;">Até 6x mais caro</div>
        <div class="cmp-desc">Mensalidade fixa e créditos que expiram todo mês</div>
      </div>
      <div class="cmp-card cmp-good">
        <div class="cmp-tag" style="color:#38BDF8;">✓ MAGI-2 (PAY-PER-SECOND)</div>
        <div class="cmp-big" style="color:#6EE7B7;">US$ 0,08 / s</div>
        <div class="cmp-desc">~R$ 5 por 10s em 1080p com fala, SFX e trilha</div>
      </div>
    </div>
  </div>
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script>
  const DUR = {dur:.3f};
  const tl = gsap.timeline({{ paused: true }});
  tl.fromTo('#scr-01',
    {{ rotateY: -7, rotateX: 4, y: 10 }},
    {{ rotateY: 7, rotateX: -3, y: -10, duration: DUR * 0.5, ease: 'sine.inOut', yoyo: true, repeat: 1 }},
    0
  );
  window.__timelines = window.__timelines || {{}}; window.__timelines['ov_01'] = tl;
</script></body></html>"""


def _comp_ov02(dur: float) -> str:
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><style>{_shared_css()}
  .cutout-card {{ height: 550px; margin-top: 14px; display: flex; flex-direction: column; }}
  .cutout-img {{ width: 100%; height: 496px; object-fit: cover; object-position: top center; display: block; }}
  .lower-row {{ flex: 1; margin-top: 16px; display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 16px; }}
  #c02 {{ width: 540px; height: 560px; display: block; }}
  .side-vid-wrap {{ height: 560px; }}
</style></head><body>
<div id="stage" data-composition-id="ov_02" data-start="0" data-duration="{dur:.3f}" data-width="1080" data-height="1920">
  <div class="glass-hdr">
    <div>
      <div class="hdr-kicker">ARQUITETURA OFICIAL · SAND-AI / MAGI-2</div>
      <div class="hdr-title">480B MoE (28B Ativos) + 4T Tokens</div>
      <div class="hdr-sub">Vídeo 1080p e áudio sincronizado em um único modelo</div>
    </div>
    <div class="badge-pill">APACHE 2.0 PREVIEW</div>
  </div>
  <div class="glass-frame cutout-card">
    <div class="frame-bar">
      <span style="color:#F8FAFC;">huggingface.co/sand-ai/MAGI-2-preview</span>
      <span style="color:#38BDF8;">OFICIAL · 385 LIKES</span>
    </div>
    <div style="position:relative;flex:1;overflow:hidden;">
      <img class="cutout-img" src="../assets/hf_magi2_preview.png" alt="Hugging Face MAGI-2 Preview"/>
      <div id="hl1" class="hl-sweep" style="left:210px;top:98px;width:215px;"></div>
      <div id="hl2" class="hl-sweep" style="left:335px;top:134px;width:140px;"></div>
    </div>
  </div>
  <div class="lower-row">
    <div class="glass-frame"><canvas id="c02" width="540" height="560"></canvas></div>
    <div class="retina-stage side-vid-wrap">
      <div id="scr-02" class="retina-3d">
        <div class="retina-top"><span style="color:#A855F7;">● DEMO EMOÇÃO</span><span style="color:#6EE7B7;">25 FPS</span></div>
        <div class="retina-body">
          <video id="v02a" class="retina-vid clip" src="../assets/cinema_02_portrait.mp4" data-start="0" data-duration="8.000" data-media-start="0" muted playsinline></video>
          <video id="v02b" class="retina-vid clip" src="../assets/cinema_03_product.mp4" data-start="7.800" data-duration="8.000" data-media-start="0" muted playsinline></video>
          <video id="v02c" class="retina-vid clip" src="../assets/cinema_01_car.mp4" data-start="15.600" data-duration="8.000" data-media-start="0" muted playsinline></video>
          <video id="v02d" class="retina-vid clip" src="../assets/cinema_04_scifi.mp4" data-start="23.400" data-duration="{max(1.0, dur - 23.4):.3f}" data-media-start="0" muted playsinline></video>
          <div class="vid-hud"><span>Fala + SFX + Trilha</span><span style="color:#38BDF8;">1 Passo</span></div>
        </div>
      </div>
    </div>
  </div>
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script>
  const DUR = {dur:.3f};
  const c = document.getElementById('c02'), ctx = c.getContext('2d');
  const hl1 = document.getElementById('hl1'), hl2 = document.getElementById('hl2');
  const ss = (a, b, x) => {{ const u = Math.max(0, Math.min(1, (x - a) / (b - a))); return u * u * (3 - 2 * u); }};
  function draw(t) {{
    ctx.clearRect(0, 0, 540, 560);
    hl1.style.transform = `scaleX(${{ss(1.5, 4.0, t).toFixed(3)}})`;
    hl2.style.transform = `scaleX(${{ss(4.2, 6.8, t).toFixed(3)}})`;

    ctx.fillStyle = '#38BDF8'; ctx.font = "800 17px 'JetBrains Mono', monospace"; ctx.textAlign = 'left';
    ctx.fillText('ARQUITETURA MOE UNIFICADA', 24, 38, 492);

    const cards = [
      ['480B', 'Parâmetros Totais', '#38BDF8'],
      ['28B', 'Ativos por Token', '#A855F7'],
      ['4T', 'Tokens Treinados', '#10B981'],
    ];
    cards.forEach(([num, ttl, col], i) => {{
      const y = 58 + i * 104;
      ctx.fillStyle = '#0F172A'; ctx.beginPath(); ctx.roundRect(24, y, 492, 88, 12); ctx.fill();
      ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = col; ctx.font = "900 36px 'Space Grotesk', sans-serif";
      ctx.fillText(num, 44, y + 56, 130);
      ctx.fillStyle = '#F8FAFC'; ctx.font = "700 22px Inter, sans-serif";
      ctx.fillText(ttl, 188, y + 54, 310);
    }});

    ctx.fillStyle = '#070B16'; ctx.beginPath(); ctx.roundRect(24, 382, 492, 152, 12); ctx.fill();
    ctx.strokeStyle = 'rgba(56,189,248,0.4)'; ctx.lineWidth = 2; ctx.stroke();
    ctx.fillStyle = '#E2E8F0'; ctx.font = "800 15px 'JetBrains Mono', monospace";
    ctx.fillText('ÁUDIO SINCRONIZADO EM TEMPO REAL', 42, 412, 456);
    const tracks = [['DIÁLOGO', '#38BDF8', 442], ['SFX', '#F59E0B', 478], ['TRILHA', '#A855F7', 514]];
    tracks.forEach(([lbl, col, y], idx) => {{
      ctx.fillStyle = '#CBD5E1'; ctx.font = "700 14px 'JetBrains Mono', monospace";
      ctx.fillText(lbl, 42, y + 5, 90);
      const fillW = Math.max(24, 340 * (0.45 + 0.45 * Math.sin(t * 2.5 + idx * 1.4) * 0.5 + 0.25));
      ctx.fillStyle = '#1E293B'; ctx.beginPath(); ctx.roundRect(148, y - 10, 346, 16, 8); ctx.fill();
      ctx.fillStyle = col; ctx.beginPath(); ctx.roundRect(148, y - 10, fillW, 16, 8); ctx.fill();
    }});
  }}
  draw(0);
  const tl = gsap.timeline({{ paused: true }});
  tl.to({{}}, {{ duration: DUR, onUpdate: () => draw(tl.time()) }}, 0);
  tl.fromTo('#scr-02',
    {{ rotateY: 6, rotateX: -3, y: 8 }},
    {{ rotateY: -6, rotateX: 3, y: -8, duration: DUR * 0.5, ease: 'sine.inOut', yoyo: true, repeat: 1 }},
    0
  );
  window.__timelines = window.__timelines || {{}}; window.__timelines['ov_02'] = tl;
</script></body></html>"""


def _comp_ov03(dur: float) -> str:
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><style>{_shared_css()}
  .screen-main {{ height: 610px; margin-top: 16px; }}
  .modes-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 16px; }}
  .m-card {{
    background: #0B1222; border-radius: 16px; padding: 18px;
    border: 2px solid rgba(56, 189, 248, 0.45);
    display: flex; flex-direction: column; gap: 8px;
  }}
  .m-k {{ font-family: 'JetBrains Mono', monospace; font-size: 16px; font-weight: 800; color: #38BDF8; }}
  .m-t {{ font-size: 20px; font-weight: 800; color: #F8FAFC; }}
  .m-s {{ font-size: 16px; font-weight: 600; color: #94A3B8; }}
  .pay-bar {{
    margin-top: 16px; flex: 1; background: #0B1222; border-radius: 18px; padding: 20px 26px;
    border: 2px solid #10B981; display: flex; align-items: center; justify-content: space-between;
  }}
</style></head><body>
<div id="stage" data-composition-id="ov_03" data-start="0" data-duration="{dur:.3f}" data-width="1080" data-height="1920">
  <div class="glass-hdr">
    <div>
      <div class="hdr-kicker">PASSOS 01 &amp; 02 · WEB OU API SEM ASSINATURA</div>
      <div class="hdr-title">Recarga de US$ 5 + 3 Modos de Criação</div>
      <div class="hdr-sub">Veja os gêneros rodando ao vivo em 1080p @ 25fps</div>
    </div>
    <div class="badge-pill">PASSO 1 &amp; 2</div>
  </div>

  <div class="retina-stage screen-main">
    <div id="scr-03" class="retina-3d">
      <div class="retina-top">
        <span style="color:#38BDF8;">sand.ai / studio · PREVIEW AO VIVO</span>
        <span style="color:#6EE7B7;">T2V · I2V · OMNI-REFERENCE</span>
      </div>
      <div class="retina-body">
        <video id="v03a" class="retina-vid clip" src="../assets/cinema_03_product.mp4" data-start="0" data-duration="7.000" data-media-start="0" muted playsinline></video>
        <video id="v03b" class="retina-vid clip" src="../assets/cinema_01_car.mp4" data-start="6.800" data-duration="7.000" data-media-start="0" muted playsinline></video>
        <video id="v03c" class="retina-vid clip" src="../assets/cinema_02_portrait.mp4" data-start="13.600" data-duration="{max(1.0, dur - 13.6):.3f}" data-media-start="0" muted playsinline></video>
        <div class="vid-hud">
          <span>Ação em Caverna → Tempestade → Trilha</span>
          <span style="color:#F59E0B;">4s – 30s</span>
        </div>
      </div>
    </div>
  </div>

  <div class="modes-grid">
    <div class="m-card"><div class="m-k">01 · TEXTO → VÍDEO</div><div class="m-t">Cena do Zero</div><div class="m-s">Prompt + câmera + som</div></div>
    <div class="m-card" style="border-color:#A855F7;"><div class="m-k" style="color:#C084FC;">02 · IMAGEM → VÍDEO</div><div class="m-t">Início &amp; Fim</div><div class="m-s">Transição controlada</div></div>
    <div class="m-card" style="border-color:#F59E0B;"><div class="m-k" style="color:#FCD34D;">03 · OMNI-REF</div><div class="m-t">20 Arquivos</div><div class="m-s">Rosto + produto + áudio</div></div>
  </div>

  <div class="pay-bar">
    <div>
      <div style="font-family:'JetBrains Mono',monospace;font-size:17px;font-weight:800;color:#6EE7B7;">PASSO 1 · RECARGA MÍNIMA US$ 5,00 (SEM MENSALIDADE)</div>
      <div style="font-size:24px;font-weight:800;color:#F8FAFC;margin-top:6px;">~R$ 5 por cena de 10 segundos · créditos não expiram</div>
    </div>
    <div style="font-family:'Space Grotesk',sans-serif;font-size:44px;font-weight:900;color:#6EE7B7;">$0.08/s</div>
  </div>
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script>
  const DUR = {dur:.3f};
  const tl = gsap.timeline({{ paused: true }});
  tl.fromTo('#scr-03',
    {{ rotateY: -8, rotateX: 3, scale: 0.98 }},
    {{ rotateY: 8, rotateX: -3, scale: 1.0, duration: DUR * 0.5, ease: 'sine.inOut', yoyo: true, repeat: 1 }},
    0
  );
  window.__timelines = window.__timelines || {{}}; window.__timelines['ov_03'] = tl;
</script></body></html>"""


def _comp_ov04(dur: float) -> str:
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><style>{_shared_css()}
  .dual-screens {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; height: 470px; margin-top: 14px; }}
  .prompt-stack {{ flex: 1; display: flex; flex-direction: column; justify-content: space-between; margin-top: 16px; gap: 12px; }}
  .p-row {{
    flex: 1; background: #0B1222; border-radius: 14px; padding: 14px 20px;
    border: 2px solid rgba(56,189,248,0.45);
    display: flex; flex-direction: column; justify-content: center; gap: 4px;
  }}
  .p-k {{ font-family: 'JetBrains Mono', monospace; font-size: 16px; font-weight: 800; }}
  .p-v {{ font-size: 21px; font-weight: 700; color: #F8FAFC; }}
</style></head><body>
<div id="stage" data-composition-id="ov_04" data-start="0" data-duration="{dur:.3f}" data-width="1080" data-height="1920">
  <div class="glass-hdr">
    <div>
      <div class="hdr-kicker">PASSO 03 · OMNI-REFERENCE &amp; FÓRMULA DE PROMPT</div>
      <div class="hdr-title">Até 20 Arquivos + 4 Camadas de Prompt</div>
      <div class="hdr-sub">Múltiplas telas geradas mantendo rosto, produto e áudio</div>
    </div>
    <div class="badge-pill">20 REFS MAX</div>
  </div>

  <div class="dual-screens">
    <div class="retina-stage">
      <div id="scr-04a" class="retina-3d">
        <div class="retina-top"><span style="color:#38BDF8;">● REF: PERSONAGEM</span><span style="color:#6EE7B7;">85MM</span></div>
        <div class="retina-body">
          <video id="v04a" class="retina-vid clip" src="../assets/cinema_02_portrait.mp4" data-start="0" data-duration="8.000" data-media-start="0" muted playsinline></video>
          <video id="v04a2" class="retina-vid clip" src="../assets/cinema_04_scifi.mp4" data-start="7.800" data-duration="8.000" data-media-start="0" muted playsinline></video>
          <video id="v04a3" class="retina-vid clip" src="../assets/cinema_01_car.mp4" data-start="15.600" data-duration="{max(1.0, dur - 15.6):.3f}" data-media-start="0" muted playsinline></video>
          <div class="vid-hud"><span>Rosto + Voz Ref</span><span style="color:#38BDF8;">1080p</span></div>
        </div>
      </div>
    </div>
    <div class="retina-stage">
      <div id="scr-04b" class="retina-3d">
        <div class="retina-top"><span style="color:#F59E0B;">● REF: PRODUTO</span><span style="color:#C084FC;">MACRO</span></div>
        <div class="retina-body">
          <video id="v04b" class="retina-vid clip" src="../assets/cinema_03_product.mp4" data-start="0" data-duration="8.000" data-media-start="0" muted playsinline></video>
          <video id="v04b2" class="retina-vid clip" src="../assets/cinema_01_car.mp4" data-start="7.800" data-duration="8.000" data-media-start="0" muted playsinline></video>
          <video id="v04b3" class="retina-vid clip" src="../assets/cinema_04_scifi.mp4" data-start="15.600" data-duration="{max(1.0, dur - 15.6):.3f}" data-media-start="0" muted playsinline></video>
          <div class="vid-hud"><span>Produto + SFX</span><span style="color:#F59E0B;">4s–30s</span></div>
        </div>
      </div>
    </div>
  </div>

  <div class="prompt-stack">
    <div class="p-row" style="border-color:#38BDF8;"><div class="p-k" style="color:#38BDF8;">01 · LENTE &amp; CÂMERA</div><div class="p-v">Tracking shot suave, lente 35mm anamórfica, foco raso</div></div>
    <div class="p-row" style="border-color:#A855F7;"><div class="p-k" style="color:#C084FC;">02 · SUJEITO &amp; AÇÃO</div><div class="p-v">Carro ou personagem em movimento real sob chuva leve</div></div>
    <div class="p-row" style="border-color:#10B981;"><div class="p-k" style="color:#6EE7B7;">03 · ILUMINAÇÃO</div><div class="p-v">Luz neon ciano no rosto e recorte dourado ao fundo</div></div>
    <div class="p-row" style="border-color:#F59E0B;"><div class="p-k" style="color:#FCD34D;">04 · SOM EXPLÍCITO</div><div class="p-v">Motor + passos no asfalto molhado + voz clara</div></div>
  </div>
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script>
  const DUR = {dur:.3f};
  const tl = gsap.timeline({{ paused: true }});
  tl.fromTo('#scr-04a', {{ rotateY: -10, y: 12 }}, {{ rotateY: 6, y: -10, duration: DUR * 0.5, ease: 'sine.inOut', yoyo: true, repeat: 1 }}, 0);
  tl.fromTo('#scr-04b', {{ rotateY: 10, y: -12 }}, {{ rotateY: -6, y: 10, duration: DUR * 0.5, ease: 'sine.inOut', yoyo: true, repeat: 1 }}, 0);
  window.__timelines = window.__timelines || {{}}; window.__timelines['ov_04'] = tl;
</script></body></html>"""


def _comp_ov05(dur: float) -> str:
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><style>{_shared_css()}
  .split-cinema {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; height: 470px; margin-top: 14px; }}
  .cutout-card {{ height: 390px; margin-top: 16px; display: flex; flex-direction: column; }}
  .cutout-img {{ width: 100%; height: 342px; object-fit: cover; object-position: top center; display: block; }}
  .honest-note {{
    margin-top: 16px; flex: 1; background: #291D09; border: 2px solid #F59E0B; border-radius: 16px;
    padding: 16px 24px; display: flex; flex-direction: column; justify-content: center; text-align: center;
  }}
</style></head><body>
<div id="stage" data-composition-id="ov_05" data-start="0" data-duration="{dur:.3f}" data-width="1080" data-height="1920">
  <div class="glass-hdr">
    <div>
      <div class="hdr-kicker">COMPARAÇÃO HONESTA · @BENCORD + HUGGING FACE</div>
      <div class="hdr-title">Mesmo Nível de Cinema · Até 6x Menor</div>
      <div class="hdr-sub">MAGI-2 (US$ 0,08/s) vs Seedance 2.5 vs Open Preview (8× Hopper)</div>
    </div>
    <div class="badge-pill">COMPARAÇÃO</div>
  </div>

  <div class="split-cinema">
    <div class="retina-stage">
      <div id="scr-05a" class="retina-3d" style="border-color:#FB7185;">
        <div class="retina-top"><span style="color:#FB7185;">SEEDANCE 2.5 / PRO</span><span style="color:#FECDD3;">ALTO CUSTO</span></div>
        <div class="retina-body">
          <video id="v05a" class="retina-vid clip" src="../assets/cinema_01_car.mp4" data-start="0" data-duration="8.000" data-media-start="0" muted playsinline></video>
          <video id="v05a2" class="retina-vid clip" src="../assets/cinema_04_scifi.mp4" data-start="7.800" data-duration="8.000" data-media-start="0" muted playsinline></video>
          <video id="v05a3" class="retina-vid clip" src="../assets/cinema_02_portrait.mp4" data-start="15.600" data-duration="8.000" data-media-start="0" muted playsinline></video>
          <video id="v05a4" class="retina-vid clip" src="../assets/cinema_03_product.mp4" data-start="23.400" data-duration="{max(1.0, dur - 23.4):.3f}" data-media-start="0" muted playsinline></video>
          <div class="vid-hud"><span>Teste às cegas</span><span style="color:#FB7185;">Até 6x mais caro</span></div>
        </div>
      </div>
    </div>
    <div class="retina-stage">
      <div id="scr-05b" class="retina-3d" style="border-color:#10B981;">
        <div class="retina-top"><span style="color:#6EE7B7;">MAGI-2 (SAND.AI)</span><span style="color:#38BDF8;">$0.08/S</span></div>
        <div class="retina-body">
          <video id="v05b" class="retina-vid clip" src="../assets/cinema_04_scifi.mp4" data-start="0" data-duration="8.000" data-media-start="0" muted playsinline></video>
          <video id="v05b2" class="retina-vid clip" src="../assets/cinema_03_product.mp4" data-start="7.800" data-duration="8.000" data-media-start="0" muted playsinline></video>
          <video id="v05b3" class="retina-vid clip" src="../assets/cinema_01_car.mp4" data-start="15.600" data-duration="8.000" data-media-start="0" muted playsinline></video>
          <video id="v05b4" class="retina-vid clip" src="../assets/cinema_02_portrait.mp4" data-start="23.400" data-duration="{max(1.0, dur - 23.4):.3f}" data-media-start="0" muted playsinline></video>
          <div class="vid-hud"><span>1080p + Áudio</span><span style="color:#6EE7B7;">~R$ 5 / 10s</span></div>
        </div>
      </div>
    </div>
  </div>

  <div class="glass-frame cutout-card">
    <div class="frame-bar">
      <span style="color:#F8FAFC;">github.com/SandAI-org/MAGI-1 &amp; MAGI-2-preview</span>
      <span style="color:#10B981;">APACHE 2.0 · 114B / 307 GB</span>
    </div>
    <div style="position:relative;flex:1;overflow:hidden;">
      <img class="cutout-img" src="../assets/gh_magi1.png" alt="SandAI GitHub"/>
    </div>
  </div>

  <div class="honest-note">
    <div style="font-size:21px;font-weight:800;color:#FDE68A;">Preview aberto (114B / 307 GB) exige 8× GPUs Hopper</div>
    <div style="font-size:18px;font-weight:600;color:#FCD34D;margin-top:4px;">Para PC comum, rodar na nuvem pagando US$ 0,08/s é o caminho prático.</div>
  </div>
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script>
  const DUR = {dur:.3f};
  const tl = gsap.timeline({{ paused: true }});
  tl.fromTo('#scr-05a', {{ rotateY: -8, y: 10 }}, {{ rotateY: 5, y: -8, duration: DUR * 0.5, ease: 'sine.inOut', yoyo: true, repeat: 1 }}, 0);
  tl.fromTo('#scr-05b', {{ rotateY: 8, y: -10 }}, {{ rotateY: -5, y: 8, duration: DUR * 0.5, ease: 'sine.inOut', yoyo: true, repeat: 1 }}, 0);
  window.__timelines = window.__timelines || {{}}; window.__timelines['ov_05'] = tl;
</script></body></html>"""


def _comp_ov06(dur: float) -> str:
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><style>{_shared_css()}
  .screen-calc {{ height: 500px; margin-top: 14px; }}
  .price-row {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 16px; }}
  .p-card {{
    background: #0F172A; border-radius: 16px; padding: 20px;
    border: 2px solid #38BDF8; display: flex; flex-direction: column; gap: 8px;
  }}
  .p-tag {{ font-family: 'JetBrains Mono', monospace; font-size: 16px; font-weight: 800; }}
  .p-num {{ font-family: 'Space Grotesk', sans-serif; font-size: 46px; font-weight: 900; color: #F8FAFC; }}
  .p-sub {{ font-size: 16px; font-weight: 600; color: #CBD5E1; }}
  .zero-waste {{
    margin-top: 16px; flex: 1; background: #064E3B; border: 2.5px solid #10B981; border-radius: 18px;
    padding: 20px 26px; display: flex; flex-direction: column; justify-content: center; text-align: center;
  }}
</style></head><body>
<div id="stage" data-composition-id="ov_06" data-start="0" data-duration="{dur:.3f}" data-width="1080" data-height="1920">
  <div class="glass-hdr">
    <div>
      <div class="hdr-kicker">CALCULADORA NA PRÁTICA · PAY-PER-SECOND</div>
      <div class="hdr-title">Quanto Custa Cada Cena no MAGI-2?</div>
      <div class="hdr-sub">Pague só pelos segundos gerados — zero desperdício mensal</div>
    </div>
    <div class="badge-pill">US$ 0,08 / SEG</div>
  </div>

  <div class="retina-stage screen-calc">
    <div id="scr-06" class="retina-3d">
      <div class="retina-top"><span style="color:#A855F7;">● MUNDO 3D · 30 SEGUNDOS</span><span style="color:#6EE7B7;">1080P + ÁUDIO</span></div>
      <div class="retina-body">
        <video id="v06a" class="retina-vid clip" src="../assets/cinema_04_scifi.mp4" data-start="0" data-duration="8.000" data-media-start="0" muted playsinline></video>
        <video id="v06b" class="retina-vid clip" src="../assets/cinema_03_product.mp4" data-start="7.800" data-duration="{max(1.0, dur - 7.8):.3f}" data-media-start="0" muted playsinline></video>
        <div class="vid-hud"><span>4s = US$ 0,32 · 10s = US$ 0,80 · 30s = US$ 2,40</span><span style="color:#6EE7B7;">PAY-PER-SEC</span></div>
      </div>
    </div>
  </div>

  <div class="price-row">
    <div class="p-card"><div class="p-tag" style="color:#38BDF8;">4 SEGUNDOS</div><div class="p-num">$0,32</div><div class="p-sub">Take curto B-roll</div></div>
    <div class="p-card" style="border-color:#A855F7;"><div class="p-tag" style="color:#C084FC;">10 SEGUNDOS</div><div class="p-num">$0,80</div><div class="p-sub">~R$ 5 com áudio</div></div>
    <div class="p-card" style="border-color:#10B981;"><div class="p-tag" style="color:#6EE7B7;">30 SEGUNDOS</div><div class="p-num">$2,40</div><div class="p-sub">Cena longa contínua</div></div>
  </div>

  <div class="zero-waste">
    <div style="font-family:'Space Grotesk',sans-serif;font-size:30px;font-weight:900;color:#ECFDF5;">ZERO ASSINATURA PARADA NO FIM DO MÊS</div>
    <div style="font-size:20px;font-weight:600;color:#A7F3D0;margin-top:8px;">Você recarrega US$ 5 e usa no seu ritmo, quando precisar.</div>
  </div>
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script>
  const DUR = {dur:.3f};
  const tl = gsap.timeline({{ paused: true }});
  tl.fromTo('#scr-06',
    {{ rotateY: 7, rotateX: -3, y: 10 }},
    {{ rotateY: -7, rotateX: 3, y: -10, duration: DUR * 0.5, ease: 'sine.inOut', yoyo: true, repeat: 1 }},
    0
  );
  window.__timelines = window.__timelines || {{}}; window.__timelines['ov_06'] = tl;
</script></body></html>"""


def _comp_ov07(dur: float) -> str:
    # Avatar closing active -> use stage-av (bottom ends at y=1318, cleanly above #captions at 1332)
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><style>{_shared_css()}
  .sum-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 14px; flex: 1; }}
  .sum-card {{
    background: #0B1222; border-radius: 16px; padding: 18px 20px;
    border: 2px solid rgba(56, 189, 248, 0.55);
    display: flex; flex-direction: column; justify-content: center; gap: 6px;
  }}
  .sum-num {{ font-family: 'JetBrains Mono', monospace; font-size: 17px; font-weight: 800; color: #38BDF8; }}
  .sum-ttl {{ font-family: 'Space Grotesk', sans-serif; font-size: 27px; font-weight: 800; color: #F8FAFC; }}
  .sum-sub {{ font-size: 18px; font-weight: 600; color: #CBD5E1; }}
  .cta-pill {{
    margin-top: 14px; padding: 16px 22px; border-radius: 14px;
    background: linear-gradient(135deg, rgba(56,189,248,0.20), rgba(168,85,247,0.24));
    border: 2.5px solid #38BDF8; text-align: center;
    font-family: 'JetBrains Mono', monospace; font-size: 20px; font-weight: 800; color: #F8FAFC;
  }}
</style></head><body>
<div id="stage" style="padding: 152px 52px 602px 52px;" data-composition-id="ov_07" data-start="0" data-duration="{dur:.3f}" data-width="1080" data-height="1920">
  <div class="glass-hdr">
    <div>
      <div class="hdr-kicker">LINKS OFICIAIS NA DESCRIÇÃO · RESUMO MAGI-2</div>
      <div class="hdr-title">4 Pontos Para Lembrar Antes de Testar</div>
      <div class="hdr-sub">Sand.ai + Hugging Face + Repositório Aberto na descrição</div>
    </div>
    <div class="badge-pill">RESUMO</div>
  </div>
  <div class="sum-grid">
    <div class="sum-card"><div class="sum-num">01 · SEM PLANO</div><div class="sum-ttl">Pay-per-Second</div><div class="sum-sub">Recarga US$ 5 · US$ 0,08/s</div></div>
    <div class="sum-card" style="border-color:#A855F7;"><div class="sum-num" style="color:#C084FC;">02 · CONSISTÊNCIA</div><div class="sum-ttl">Omni-Reference</div><div class="sum-sub">Até 20 arquivos juntos</div></div>
    <div class="sum-card" style="border-color:#10B981;"><div class="sum-num" style="color:#6EE7B7;">03 · AUDIOVISUAL</div><div class="sum-ttl">1080p + Áudio</div><div class="sum-sub">Fala, SFX e trilha em 1 passo</div></div>
    <div class="sum-card" style="border-color:#F59E0B;"><div class="sum-num" style="color:#FCD34D;">04 · OPEN PREVIEW</div><div class="sum-ttl">Apache 2.0</div><div class="sum-sub">114B no Hugging Face</div></div>
  </div>
  <div class="cta-pill">COMENTE: QUAL CENA VOCÊ CRIARIA PRIMEIRO?</div>
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script>
  const DUR = {dur:.3f};
  const tl = gsap.timeline({{ paused: true }});
  tl.fromTo('.sum-card', {{ y: 16, opacity: 0.92 }}, {{ y: 0, opacity: 1, stagger: 0.15, duration: 0.8 }}, 0);
  window.__timelines = window.__timelines || {{}}; window.__timelines['ov_07'] = tl;
</script></body></html>"""


def _clean_caption(txt: str) -> str:
    repls = [
        ("I Á", "IA"), ("mil e oitenta pê", "1080p"), ("Mági Dois", "MAGI-2"),
        ("Sénd êi ái", "Sand.ai"), ("Míxtiur óf Éxperts", "Mixture of Experts"),
        ("tôukens", "tokens"), ("uéb", "web"), ("Á Pê Í", "API"),
        ("Ômni Réferênce", "Omni-Reference"), ("prômpt", "prompt"),
        ("Sídênce dois ponto cinco", "Seedance 2.5"), ("Prevíu", "Preview"),
        ("Apáche dois ponto zero", "Apache 2.0"), ("Râguim Fêice", "Hugging Face"),
        ("Gê Pê Ús Róper", "GPUs Hopper"), ("têique", "take"),
    ]
    out = txt
    for k, v in repls:
        out = out.replace(k, v)
    return out


def _build_root_html(manifest: dict, av1_end: float, av2_start: float) -> str:
    total = float(manifest["total_duration"])
    segs = manifest["segments"]
    caps = [{"s": s["start"], "e": s["end"], "t": _clean_caption(s["text"])} for s in segs]
    hud_steps = [
        {"s": segs[0]["start"], "e": segs[1]["start"], "lbl": "01 · GANCHO"},
        {"s": segs[1]["start"], "e": segs[2]["start"], "lbl": "02 · ARQUITETURA"},
        {"s": segs[2]["start"], "e": segs[3]["start"], "lbl": "03 · PASSO 1 & 2"},
        {"s": segs[3]["start"], "e": segs[4]["start"], "lbl": "04 · OMNI & PROMPT"},
        {"s": segs[4]["start"], "e": segs[5]["start"], "lbl": "05 · COMPARAÇÃO"},
        {"s": segs[5]["start"], "e": segs[6]["start"], "lbl": "06 · CUSTO REAL"},
        {"s": segs[6]["start"], "e": total, "lbl": "07 · RESUMO"},
    ]
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@600;700;800&family=JetBrains+Mono:wght@700;800&family=Space+Grotesk:wght@800;900&display=swap" rel="stylesheet">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px; height: 1920px; overflow: hidden;
    background: #060A14; color: #F8FAFC;
    font-family: 'Inter', sans-serif;
  }}
  #bg-glow {{
    position: absolute; inset: 0; z-index: 1;
    background: radial-gradient(circle at 20% 25%, rgba(56,189,248,0.14), transparent 45%),
                radial-gradient(circle at 80% 70%, rgba(168,85,247,0.14), transparent 45%);
  }}
  #hud {{
    position: absolute; top: 44px; left: 52px; right: 52px; height: 74px; z-index: 40;
    display: flex; align-items: center; justify-content: space-between;
  }}
  #hud-brand {{
    background: linear-gradient(135deg, #38BDF8, #A855F7); color: #060A14;
    font-family: 'JetBrains Mono', monospace; font-size: 20px; font-weight: 800;
    padding: 10px 20px; border-radius: 10px; letter-spacing: 0.05em;
  }}
  #hud-counter {{
    background: #0B1222; border: 2px solid rgba(56,189,248,0.55); color: #F8FAFC;
    font-family: 'JetBrains Mono', monospace; font-size: 20px; font-weight: 800;
    padding: 10px 18px; border-radius: 10px;
  }}
  .ov-scene {{ position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 15; }}
  .av-bar {{
    position: absolute; left: 0; top: 1488px; width: 1080px; height: 432px;
    object-fit: cover;
  }}
  #av-seg-01, #av-seg-02 {{ z-index: 27; }}
  #av-hold-01, #av-hold {{ z-index: 28; }}
  #av-divider {{
    position: absolute; left: 0; top: 1485px; width: 1080px; height: 4px; z-index: 30;
    background: linear-gradient(90deg, #38BDF8, #A855F7, #F59E0B);
    opacity: 0;
  }}
  #captions {{
    position: absolute; left: 52px; right: 52px; top: 1332px; z-index: 35;
    display: flex; justify-content: center;
  }}
  #cap-box {{
    background: rgba(11, 18, 34, 0.94);
    border: 2px solid rgba(56, 189, 248, 0.55);
    border-radius: 16px; padding: 14px 24px; max-width: 976px;
    text-align: center;
  }}
  #cap-text {{
    font-size: 27px; font-weight: 800; line-height: 1.25; color: #F8FAFC;
  }}
</style></head><body>
<div id="root" data-composition-id="root" data-start="0" data-duration="{total:.3f}" data-width="1080" data-height="1920" style="position:relative;width:1080px;height:1920px;">
<div id="bg-glow"></div>
<div id="hud">
  <div id="hud-brand">HOW-TO · MAGI-2 (SAND.AI)</div>
  <div id="hud-counter">01 · GANCHO</div>
</div>

<div id="ov-01" class="ov-scene clip" data-composition-src="compositions/ov_01.html" data-composition-id="ov_01" data-start="0" data-duration="{segs[1]['start']:.3f}"></div>
<div id="ov-02" class="ov-scene clip" data-composition-src="compositions/ov_02.html" data-composition-id="ov_02" data-start="{segs[1]['start']:.3f}" data-duration="{segs[2]['start'] - segs[1]['start']:.3f}"></div>
<div id="ov-03" class="ov-scene clip" data-composition-src="compositions/ov_03.html" data-composition-id="ov_03" data-start="{segs[2]['start']:.3f}" data-duration="{segs[3]['start'] - segs[2]['start']:.3f}"></div>
<div id="ov-04" class="ov-scene clip" data-composition-src="compositions/ov_04.html" data-composition-id="ov_04" data-start="{segs[3]['start']:.3f}" data-duration="{segs[4]['start'] - segs[3]['start']:.3f}"></div>
<div id="ov-05" class="ov-scene clip" data-composition-src="compositions/ov_05.html" data-composition-id="ov_05" data-start="{segs[4]['start']:.3f}" data-duration="{segs[5]['start'] - segs[4]['start']:.3f}"></div>
<div id="ov-06" class="ov-scene clip" data-composition-src="compositions/ov_06.html" data-composition-id="ov_06" data-start="{segs[5]['start']:.3f}" data-duration="{segs[6]['start'] - segs[5]['start']:.3f}"></div>
<div id="ov-07" class="ov-scene clip" data-composition-src="compositions/ov_07.html" data-composition-id="ov_07" data-start="{segs[6]['start']:.3f}" data-duration="{total - segs[6]['start']:.3f}"></div>

<video id="av-seg-01" class="av-bar" src="assets/avatar_seg_01.mp4" data-start="0" data-duration="{av1_end:.3f}" data-media-start="0" muted playsinline></video>
<video id="av-hold-01" class="av-bar" src="assets/avatar_hold_bar.mp4" data-start="{av1_end - 0.08:.3f}" data-duration="0.220" data-media-start="0" muted playsinline></video>
<video id="av-seg-02" class="av-bar" src="assets/avatar_seg_02.mp4" data-start="{av2_start:.3f}" data-duration="{total - av2_start:.3f}" data-media-start="0" muted playsinline></video>
<video id="av-hold" class="av-bar" src="assets/avatar_hold_bar.mp4" data-start="{total - 0.25:.3f}" data-duration="0.280" data-media-start="0" muted playsinline></video>
<div id="av-divider"></div>

<div id="captions"><div id="cap-box"><span id="cap-text"></span></div></div>
<audio id="main-audio" src="assets/final_magi2.wav" data-start="0" data-duration="{total:.3f}"></audio>
</div>

<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script>
  const DUR = {total:.3f};
  const AV1_END = {av1_end:.3f};
  const AV2_START = {av2_start:.3f};
  const CAPS = {json.dumps(caps, ensure_ascii=False)};
  const HUD = {json.dumps(hud_steps, ensure_ascii=False)};
  const capEl = document.getElementById('captions');
  const capTxt = document.getElementById('cap-text');
  const hudCnt = document.getElementById('hud-counter');
  const avDiv = document.getElementById('av-divider');

  function syncUI(t) {{
    const avActive = (t <= AV1_END + 0.14) || (t >= AV2_START - 0.02);
    avDiv.style.opacity = avActive ? '1' : '0';
    capEl.style.top = avActive ? '1332px' : '1512px';

    for (const h of HUD) {{
      if (t >= h.s && t < h.e) {{ hudCnt.textContent = h.lbl; break; }}
    }}
    let activeCap = '';
    for (const c of CAPS) {{
      if (t >= c.s && t <= c.e + 0.4) {{ activeCap = c.t; break; }}
    }}
    if (!activeCap) activeCap = CAPS[CAPS.length - 1].t;
    if (activeCap.length > 115) {{
      const words = activeCap.split(' ');
      const cur = CAPS.find(c => t >= c.s && t <= c.e + 0.4) || CAPS[CAPS.length - 1];
      const frac = Math.max(0, Math.min(0.99, (t - cur.s) / Math.max(0.5, cur.e - cur.s)));
      const chunk = Math.floor(frac * Math.ceil(words.length / 10)) * 10;
      activeCap = words.slice(chunk, chunk + 10).join(' ');
    }}
    capTxt.textContent = activeCap;
  }}
  syncUI(0);
  const tl = gsap.timeline({{ paused: true }});
  tl.to({{}}, {{ duration: DUR, onUpdate: () => syncUI(tl.time()) }}, 0);
  window.__timelines = window.__timelines || {{}}; window.__timelines['root'] = tl;
</script></body></html>"""


def main() -> int:
    manifest = json.loads(AUDIO_MANIFEST.read_text(encoding="utf-8"))
    segs = manifest["segments"]
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    COMPS_DIR.mkdir(parents=True, exist_ok=True)

    _copy_if_exists(BASE_DIR / "audio" / "final_magi2.wav", ASSETS_DIR / "final_magi2.wav")
    _copy_if_exists(MEDIA_DIR / "hf_magi2_preview.png", ASSETS_DIR / "hf_magi2_preview.png")
    _copy_if_exists(MEDIA_DIR / "gh_magi1.png", ASSETS_DIR / "gh_magi1.png")
    for vid in ["cinema_01_car.mp4", "cinema_02_portrait.mp4", "cinema_03_product.mp4", "cinema_04_scifi.mp4"]:
        _copy_if_exists(MEDIA_DIR / vid, ASSETS_DIR / vid)

    d1 = segs[1]["start"]
    d2 = segs[2]["start"] - segs[1]["start"]
    d3 = segs[3]["start"] - segs[2]["start"]
    d4 = segs[4]["start"] - segs[3]["start"]
    d5 = segs[5]["start"] - segs[4]["start"]
    d6 = segs[6]["start"] - segs[5]["start"]
    d7 = float(manifest["total_duration"]) - segs[6]["start"]

    (COMPS_DIR / "ov_01.html").write_text(_comp_ov01(d1), encoding="utf-8")
    (COMPS_DIR / "ov_02.html").write_text(_comp_ov02(d2), encoding="utf-8")
    (COMPS_DIR / "ov_03.html").write_text(_comp_ov03(d3), encoding="utf-8")
    (COMPS_DIR / "ov_04.html").write_text(_comp_ov04(d4), encoding="utf-8")
    (COMPS_DIR / "ov_05.html").write_text(_comp_ov05(d5), encoding="utf-8")
    (COMPS_DIR / "ov_06.html").write_text(_comp_ov06(d6), encoding="utf-8")
    (COMPS_DIR / "ov_07.html").write_text(_comp_ov07(d7), encoding="utf-8")

    (HF_DIR / "index.html").write_text(_build_root_html(manifest, av1_end=10.90, av2_start=128.20), encoding="utf-8")
    print(f"[OK] Built MAGI-2 Cinema Screens HyperFrames project -> {HF_DIR}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
