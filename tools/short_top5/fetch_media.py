"""Captura os recortes oficiais + logotipos de marca do episodio `short_top5_semana`.

Fontes 100% oficiais:
  - Hugging Face (paginas de modelo)  -> recorte do cabecalho + card (contem logo oficial)
  - GitHub (gguf-radar)               -> recorte do repositorio + painel About
  - simple-icons / Wikimedia Commons  -> marcas oficiais (Ant Group, Tencent, Baidu, NVIDIA, GitHub)

Nada aqui e gerado por IA: sao paginas oficiais renderizadas em Chromium headless.
"""

from __future__ import annotations

import subprocess
import tempfile
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
MEDIA_DIR = REPO_ROOT / "output" / "2026-11-29" / "short_top5_semana" / "source_media"

CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")

DARK = (11, 14, 20)  # #0B0E14 - fundo dos selos de marca

# --------------------------------------------------------------------------- #
# Recortes oficiais das paginas (coordenadas logicas do viewport 1280x1100)
# --------------------------------------------------------------------------- #
HF_CAPTURES = {
    "hf_ming_02_full.png": ("ming", (10, 58, 1270, 150), (10, 150, 1270, 640)),
    "hf_ernie_55_flash.png": ("ernie", (10, 58, 1270, 150), (10, 150, 1270, 640)),
    "hf_wemm_full.png": ("wemm", (10, 58, 1270, 150), (10, 150, 1270, 640)),
    "hf_nemotron_full.png": ("nemotron", (10, 58, 1270, 150), (10, 150, 1270, 640)),
    "gh_gguf_radar_full.png": ("radar", (10, 58, 1270, 150), (10, 185, 1270, 612)),
}

# --------------------------------------------------------------------------- #
# Logotipos oficiais de marca
# --------------------------------------------------------------------------- #
SVG_LOGOS = {
    "logo_baidu": "https://cdn.simpleicons.org/baidu",
    "logo_nvidia": "https://cdn.simpleicons.org/nvidia",
    "logo_github": "https://cdn.simpleicons.org/github/ffffff",
}

PNG_LOGOS = {
    "logo_tencent": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/2/22/Tencent_Logo.svg/960px-Tencent_Logo.svg.png"
    ),
    "logo_antgroup": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/7/78/Ant_group1.png/960px-Ant_group1.png"
    ),
}


def _fetch(url: str, dest: Path) -> Path:
    req = urllib.request.Request(url, headers={"User-Agent": "avatar-journal/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        dest.write_bytes(resp.read())
    return dest


def _render_svg_to_png(svg_url: str, out_png: Path, size: int = 420) -> Path:
    """Renderiza um SVG oficial em PNG sobre o fundo escuro do episode."""
    with tempfile.TemporaryDirectory(prefix="logo_") as td:
        td_path = Path(td)
        svg = td_path / "logo.svg"
        _fetch(svg_url, svg)
        html = td_path / "page.html"
        html.write_text(
            f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
            html,body{{margin:0;padding:0;background:rgb{DARK};width:{size}px;height:{size}px;
              display:flex;align-items:center;justify-content:center;}}
            img{{width:{int(size * 0.72)}px;height:{int(size * 0.72)}px;object-fit:contain;}}
            </style></head><body><img src="logo.svg"/></body></html>""",
            encoding="utf-8",
        )
        raw = td_path / "raw.png"
        subprocess.run(
            [
                str(CHROME), "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                f"--window-size={size},{size}", "--virtual-time-budget=6000",
                f"--screenshot={raw}", html.as_uri(),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        img = Image.open(raw).convert("RGB")
        img.save(out_png)
    return out_png


def _normalize_png_logo(src: Path, out_png: Path, size: int = 420, plate: bool = False) -> Path:
    """Recorta a area util, torna o branco transparente e centraliza no fundo escuro."""
    img = Image.open(src).convert("RGBA")
    alpha = img.getchannel("A")
    bbox = alpha.point(lambda v: 255 if v > 12 else 0).getbbox()
    if bbox:
        img = img.crop(bbox)
    w, h = img.size
    scale = min((size * 0.78) / w, (size * 0.78) / h)
    img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
    if plate:
        # logotipo de marca escura: prato claro em formato de selo circular
        canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        plate_img = Image.new("RGBA", (size, size), (245, 247, 250, 255))
        plate_img.alpha_composite(img, ((size - img.width) // 2, (size - img.height) // 2))
        mask = Image.new("L", (size, size), 0)
        ImageDraw.Draw(mask).ellipse((2, 2, size - 2, size - 2), fill=255)
        canvas = Image.composite(plate_img, Image.new("RGBA", (size, size), (0, 0, 0, 0)), mask)
        canvas.convert("RGB").save(out_png)
        return out_png
    canvas = Image.new("RGBA", (size, size), DARK + (255,))
    canvas.alpha_composite(img, ((size - img.width) // 2, (size - img.height) // 2))
    canvas.convert("RGB").save(out_png)
    return out_png


def _crop(src: Path, box: tuple[int, int, int, int], out_png: Path, width: int = 1180) -> Path:
    im = Image.open(src).convert("RGB")
    x0, y0, x1, y1 = [v * 2 for v in box]  # escala 2 do capture
    im = im.crop((x0, y0, min(im.width, x1), min(im.height, y1)))
    if im.width != width:
        im = im.resize((width, max(1, int(round(im.height * width / im.width)))), Image.LANCZOS)
    im.save(out_png)
    return out_png


def main() -> int:
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)

    for fname, (key, hdr_box, card_box) in HF_CAPTURES.items():
        src = MEDIA_DIR / fname
        if not src.is_file():
            print(f"[SKIP] {fname} ausente")
            continue
        _crop(src, hdr_box, MEDIA_DIR / f"hdr_{key}.png")
        _crop(src, card_box, MEDIA_DIR / f"card_{key}.png")
        print(f"[OK] recortes {key}")

    for name, url in SVG_LOGOS.items():
        _render_svg_to_png(url, MEDIA_DIR / f"{name}.png")
        print(f"[OK] {name}.png")

    for name, url in PNG_LOGOS.items():
        tmp = MEDIA_DIR / f"_raw_{name}.png"
        _fetch(url, tmp)
        if name == "logo_antgroup":
            # arquivo oficial traz Ant Group + Alipay na mesma faixa: fica so a marca Ant
            raw = Image.open(tmp).convert("RGBA")
            raw = raw.crop((0, 0, int(raw.width * 0.46), raw.height))
            raw.save(tmp)
        # marcas com wordmark escuro (Ant Group, Tencent) vao em selo circular claro
        _normalize_png_logo(tmp, MEDIA_DIR / f"{name}.png", plate=True)
        tmp.unlink(missing_ok=True)
        print(f"[OK] {name}.png")

    # selo do ERNIE: logo oficial "Baidu | ERNIE" impresso no proprio model card
    ernie = MEDIA_DIR / "hf_ernie_55_flash.png"
    if ernie.is_file():
        _crop(ernie, (160, 350, 470, 400), MEDIA_DIR / "logo_baidu_ernie.png", width=540)
        print("[OK] logo_baidu_ernie.png")

    for f in sorted(MEDIA_DIR.glob("*.png")):
        if f.name.startswith("thumb_") or f.name.startswith("hf_") or f.name.startswith("gh_"):
            continue
        print(f"   {f.name}: {Image.open(f).size}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
