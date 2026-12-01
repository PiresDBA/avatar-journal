"""Fetch and prepare verified official BrowserOS neo media, cutouts, calibration grids, and SVG logos."""

from __future__ import annotations

import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
OUT_DIR = REPO_ROOT / "output" / "2026-11-27" / "howto_01_browseros_neo"
SRC_MEDIA = OUT_DIR / "source_media"
BATCH26 = REPO_ROOT / "output" / "2026-11-26"
FFMPEG = r"D:\Utilitarios\ffmpeg\bin\ffmpeg.exe"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.capture_site_cutout import capture_cutout  # noqa: E402

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def download_first(urls: list[str], dst: Path) -> bool:
    dst.parent.mkdir(parents=True, exist_ok=True)
    for u in urls:
        try:
            req = urllib.request.Request(u, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=25) as r:
                data = r.read()
                if len(data) < 120:
                    continue
                dst.write_bytes(data)
                print(f"[DL OK] {u} -> {dst.name} ({len(data)} B)", flush=True)
                return True
        except Exception as e:
            print(f"[DL WARN] {u}: {e}", flush=True)
    return False


def make_calibration_grid(img_path: Path, cal_path: Path) -> None:
    if not img_path.is_file():
        return
    im = Image.open(img_path).convert("RGB")
    dr = ImageDraw.Draw(im)
    w, h = im.size
    for pct in range(5, 100, 5):
        x = int(w * pct / 100.0)
        y = int(h * pct / 100.0)
        col_x = (34, 211, 238) if pct % 10 == 0 else (148, 163, 184)
        col_y = (245, 158, 11) if pct % 10 == 0 else (148, 163, 184)
        dr.line([(x, 0), (x, h)], fill=col_x, width=2 if pct % 10 == 0 else 1)
        dr.line([(0, y), (w, y)], fill=col_y, width=2 if pct % 10 == 0 else 1)
        if pct % 10 == 0:
            dr.rectangle([x + 2, 4, x + 36, 22], fill=(0, 0, 0))
            dr.text((x + 5, 6), f"{pct}%", fill=(34, 211, 238))
            dr.rectangle([4, y + 2, 40, y + 20], fill=(0, 0, 0))
            dr.text((7, y + 4), f"{pct}%", fill=(245, 158, 11))
    im.save(cal_path)


def safe_cutout(url: str, out_p: Path, *, width: int = 1280, height: int = 920, crop=None, resize_w: int = 960, wait_ms: int = 6500, cal: bool = False) -> bool:
    try:
        capture_cutout(url, out_p, width=width, height=height, scale=2, crop=crop, resize_width=resize_w, wait_ms=wait_ms)
        if cal:
            make_calibration_grid(out_p, out_p.with_name("cal_" + out_p.name))
        print(f"[CAP OK] {url} -> {out_p.name}", flush=True)
        return True
    except Exception as e:
        print(f"[CAP WARN] {url}: {e}", flush=True)
        return False


def main() -> int:
    SRC_MEDIA.mkdir(parents=True, exist_ok=True)

    # 1. Reuse verified SVG logos + fetch BrowserOS official banner SVG, Rust & Chrome SVG marks
    shutil.copy2(BATCH26 / "short_01_seg_ltx25" / "source_media" / "logo_github.svg", SRC_MEDIA / "logo_github.svg")
    shutil.copy2(BATCH26 / "short_04_sex_anthropic_scion" / "source_media" / "logo_claude.svg", SRC_MEDIA / "logo_claude.svg")

    download_first(
        ["https://raw.githubusercontent.com/browseros-ai/BrowserOS/main/docs/images/readme/banner-dark.svg"],
        SRC_MEDIA / "logo_browseros.svg",
    )
    if not download_first(["https://cdn.simpleicons.org/rust/F74C00"], SRC_MEDIA / "logo_rust.svg"):
        (SRC_MEDIA / "logo_rust.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="24" fill="none" stroke="#F74C00" stroke-width="6"/><text x="32" y="41" text-anchor="middle" font-family="monospace" font-size="26" font-weight="900" fill="#F8FAFC">R</text></svg>',
            encoding="utf-8",
        )
    if not download_first(["https://cdn.simpleicons.org/googlechrome/4285F4"], SRC_MEDIA / "logo_chrome.svg"):
        (SRC_MEDIA / "logo_chrome.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="26" fill="#1E293B" stroke="#4285F4" stroke-width="5"/><circle cx="32" cy="32" r="11" fill="#22D3EE"/></svg>',
            encoding="utf-8",
        )

    # 2. Official how-it-works diagram & animated neo-in-action.gif -> neo_demo.mp4 (28s seamless loop)
    download_first(
        ["https://raw.githubusercontent.com/browseros-ai/BrowserOS/main/docs/images/readme/how-it-works.png"],
        SRC_MEDIA / "how-it-works.png",
    )
    raw_gif = SRC_MEDIA / "neo-in-action.gif"
    if download_first(
        ["https://raw.githubusercontent.com/browseros-ai/BrowserOS/main/docs/images/readme/neo-in-action.gif"],
        raw_gif,
    ):
        demo_mp4 = SRC_MEDIA / "neo_demo.mp4"
        subprocess.run(
            [
                FFMPEG, "-y", "-v", "error", "-stream_loop", "-1", "-i", str(raw_gif),
                "-t", "28.0",
                "-vf", "scale=920:-2:flags=lanczos,fps=30",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-g", "15", "-an",
                str(demo_mp4),
            ],
            check=True,
        )
        subprocess.run(
            [
                FFMPEG, "-y", "-v", "error", "-ss", "3.0", "-i", str(demo_mp4),
                "-frames:v", "1", "-q:v", "2", str(SRC_MEDIA / "neo_demo_frame.png"),
            ],
            check=True,
        )
        print(f"[OK] Transcoded {demo_mp4.name} + neo_demo_frame.png", flush=True)

    # 3. Live official site cutouts with clean x0=0 & calibration grid
    safe_cutout(
        "https://github.com/browseros-ai/BrowserOS",
        SRC_MEDIA / "site_gh_browseros.png",
        width=1280,
        height=920,
        crop=(0, 60, 1280, 660),
        resize_w=960,
        cal=True,
    )
    ok_docs = safe_cutout(
        "https://docs.browseros.com/neo/mcp",
        SRC_MEDIA / "site_docs_mcp.png",
        width=1280,
        height=920,
        crop=(0, 0, 1280, 740),
        resize_w=960,
        cal=True,
    )
    if not ok_docs:
        safe_cutout(
            "https://BrowserOS.com",
            SRC_MEDIA / "site_docs_mcp.png",
            width=1280,
            height=920,
            crop=(0, 0, 1280, 740),
            resize_w=960,
            cal=True,
        )

    print("[DONE] source_media ready ->", SRC_MEDIA, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
