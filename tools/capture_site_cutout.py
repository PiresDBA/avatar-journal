"""Capture crisp headless Chromium screenshots and clean cropped cutouts of official pages."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

CHROME_CANDIDATES = [
    Path(r"C:\Users\Pires\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"),
    Path(r"C:\Users\Pires\AppData\Local\ms-playwright\chromium-1243\chrome-win64\chrome.exe"),
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
]


def find_chrome() -> Path:
    """Return the first available local Chromium/Chrome binary."""
    for p in CHROME_CANDIDATES:
        if p.is_file():
            return p
    raise FileNotFoundError("No local Chrome/Chromium executable found for capture_site_cutout.py")


def capture_cutout(
    url: str,
    out_path: Path,
    width: int = 1280,
    height: int = 900,
    scale: int = 2,
    crop: tuple[int, int, int, int] | None = None,
    resize_width: int | None = None,
    wait_ms: int = 7000,
) -> Path:
    """Capture URL with headless Chromium and save an optionally cropped high-DPI PNG."""
    chrome = find_chrome()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="site_cutout_") as td:
        raw_png = Path(td) / "raw.png"
        cmd = [
            str(chrome),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            f"--force-device-scale-factor={scale}",
            f"--window-size={width},{height}",
            f"--virtual-time-budget={wait_ms}",
            f"--screenshot={raw_png}",
            url,
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not raw_png.is_file() or raw_png.stat().st_size < 1000:
            raise RuntimeError(f"Empty screenshot returned for {url}")
        im = Image.open(raw_png).convert("RGB")
        if crop is not None:
            x0, y0, x1, y1 = [int(v * scale) for v in crop]
            im = im.crop((max(0, x0), max(0, y0), min(im.width, x1), min(im.height, y1)))
        if resize_width and im.width != resize_width:
            nh = max(1, int(round(im.height * (resize_width / im.width))))
            im = im.resize((resize_width, nh), Image.Resampling.LANCZOS)
        im.save(out_path)
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Capture crisp official site/paper cutout")
    ap.add_argument("--url", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--scale", type=int, default=2)
    ap.add_argument("--crop", default="", help="Logical pixel crop x0,y0,x1,y1")
    ap.add_argument("--resize-width", type=int, default=0)
    ap.add_argument("--wait-ms", type=int, default=7000)
    args = ap.parse_args()

    crop_box = None
    if args.crop.strip():
        parts = [int(p.strip()) for p in args.crop.split(",")]
        if len(parts) != 4:
            raise ValueError("--crop must have 4 integers: x0,y0,x1,y1")
        crop_box = (parts[0], parts[1], parts[2], parts[3])

    out = capture_cutout(
        url=args.url,
        out_path=Path(args.out),
        width=args.width,
        height=args.height,
        scale=args.scale,
        crop=crop_box,
        resize_width=args.resize_width or None,
        wait_ms=args.wait_ms,
    )
    im = Image.open(out)
    print(f"[OK] {out} ({im.width}x{im.height}, {out.stat().st_size//1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
