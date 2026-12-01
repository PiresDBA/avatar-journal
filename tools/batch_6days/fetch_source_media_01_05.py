"""Capture real official website cutouts, calibration grids, brand logos, and demos for Shorts 01-05."""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
OUT_ROOT = REPO_ROOT / "output" / "2026-11-26"
SHORT06_MEDIA = OUT_ROOT / "short_06_dom_world_models" / "source_media"
FFMPEG = r"D:\Utilitarios\ffmpeg\bin\ffmpeg.exe"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.capture_site_cutout import capture_cutout  # noqa: E402

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def download_first(cands: list[str], dst: Path) -> bool:
    dst.parent.mkdir(parents=True, exist_ok=True)
    for u in cands:
        try:
            req = urllib.request.Request(u, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as r:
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
        col_x = (56, 189, 248) if pct % 10 == 0 else (148, 163, 184)
        col_y = (245, 158, 11) if pct % 10 == 0 else (148, 163, 184)
        dr.line([(x, 0), (x, h)], fill=col_x, width=2 if pct % 10 == 0 else 1)
        dr.line([(0, y), (w, y)], fill=col_y, width=2 if pct % 10 == 0 else 1)
        if pct % 10 == 0:
            dr.rectangle([x + 2, 4, x + 36, 22], fill=(0, 0, 0))
            dr.text((x + 5, 6), f"{pct}%", fill=(56, 189, 248))
            dr.rectangle([4, y + 2, 40, y + 20], fill=(0, 0, 0))
            dr.text((7, y + 4), f"{pct}%", fill=(245, 158, 11))
    im.save(cal_path)


def safe_cutout(url: str, out_p: Path, *, width: int = 1280, height: int = 920, crop=None, resize_w: int = 980, wait_ms: int = 5500, cal: bool = False) -> bool:
    try:
        capture_cutout(url, out_p, width=width, height=height, scale=2, crop=crop, resize_width=resize_w, wait_ms=wait_ms)
        if cal:
            make_calibration_grid(out_p, out_p.with_name("cal_" + out_p.name))
        print(f"[CAP OK] {url} -> {out_p.name}", flush=True)
        return True
    except Exception as e:
        print(f"[CAP WARN] {url}: {e}", flush=True)
        return False


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", errors="replace")


def fetch_short_01() -> None:
    d = OUT_ROOT / "short_01_seg_ltx25" / "source_media"
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SHORT06_MEDIA / "logo_arxiv.svg", d / "logo_arxiv.svg")
    download_first(["https://huggingface.co/datasets/huggingface/brand-assets/resolve/main/hf-logo.svg"], d / "logo_hf.svg")
    download_first(["https://cdn.simpleicons.org/github/FFFFFF", "https://upload.wikimedia.org/wikipedia/commons/c/c2/GitHub_Invertocat_Logo.svg"], d / "logo_github.svg")

    safe_cutout("https://huggingface.co/Lightricks/LTX-2.5", d / "site_hf_ltx25.png", crop=(24, 60, 1256, 560), resize_w=980, cal=True)
    safe_cutout("https://github.com/Lightricks/LTX-2", d / "site_gh_ltx2.png", crop=(20, 60, 1260, 640), resize_w=980, cal=True)
    safe_cutout("https://ltx.io", d / "site_ltx_io.png", crop=(20, 0, 1260, 720), resize_w=980, wait_ms=6500)

    # Try fetching official LTX-2 demo video / GIF / teaser image from GitHub README or HF
    try:
        gh_html = fetch_text("https://raw.githubusercontent.com/Lightricks/LTX-2/main/README.md")
        media_urls = re.findall(r"https://[^\s\)\"'>]+\.(?:mp4|gif|webp|png|jpg)", gh_html, flags=re.IGNORECASE)
        print("[LTX-2 README media candidates]", media_urls[:8], flush=True)
        for mu in media_urls:
            ext = Path(mu.split("?")[0]).suffix.lower()
            if ext in (".mp4", ".gif"):
                raw_vid = d / f"ltx_demo_raw{ext}"
                if download_first([mu], raw_vid):
                    out_mp4 = d / "ltx_demo.mp4"
                    subprocess.run([
                        FFMPEG, "-y", "-v", "error", "-stream_loop", "-1", "-i", str(raw_vid),
                        "-t", "10.0", "-vf", "scale=960:540:force_original_aspect_ratio=decrease,pad=960:540:(ow-iw)/2:(oh-ih)/2:color=#060911,fps=30",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-g", "15", "-an", str(out_mp4),
                    ], check=True)
                    print("[OK] Built ltx_demo.mp4", flush=True)
                    break
            elif ext in (".png", ".jpg", ".webp") and not (d / "ltx_teaser.png").is_file():
                tmp_im = d / f"ltx_teaser_raw{ext}"
                if download_first([mu], tmp_im):
                    Image.open(tmp_im).convert("RGB").save(d / "ltx_teaser.png")
    except Exception as e:
        print("[LTX-2 README fetch warn]", e, flush=True)


def fetch_short_02() -> None:
    d = OUT_ROOT / "short_02_ter_visual_reasoning" / "source_media"
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SHORT06_MEDIA / "logo_arxiv.svg", d / "logo_arxiv.svg")
    download_first(["https://cdn.simpleicons.org/meta/0081FB", "https://upload.wikimedia.org/wikipedia/commons/7/7b/Meta_Platforms_Inc._logo.svg"], d / "logo_meta.svg")
    download_first(["https://upload.wikimedia.org/wikipedia/commons/d/d0/Princeton_seal.svg", "https://upload.wikimedia.org/wikipedia/commons/8/87/Princeton_Tigers_logo.svg"], d / "logo_princeton.svg")

    safe_cutout("https://arxiv.org/abs/2611.34935", d / "site_arxiv_2611.png", crop=(36, 170, 1244, 690), resize_w=980, cal=True)
    try:
        html_doc = fetch_text("https://arxiv.org/html/2611.34935v1")
        imgs = re.findall(r'src="([^"]+\.(?:png|jpg|jpeg))"', html_doc, flags=re.IGNORECASE)
        for im_rel in imgs:
            if "arxiv-logo" in im_rel.lower():
                continue
            full = im_rel if im_rel.startswith("http") else f"https://arxiv.org/html/2611.34935v1/{im_rel.lstrip('/')}"
            if download_first([full], d / "paper_2611_fig.png"):
                break
    except Exception as e:
        print("[2611 HTML warn]", e, flush=True)


def fetch_short_03() -> None:
    d = OUT_ROOT / "short_03_qua_batalha_local" / "source_media"
    d.mkdir(parents=True, exist_ok=True)
    download_first(["https://huggingface.co/datasets/huggingface/brand-assets/resolve/main/hf-logo.svg"], d / "logo_hf.svg")
    download_first(["https://cdn.simpleicons.org/github/FFFFFF", "https://upload.wikimedia.org/wikipedia/commons/c/c2/GitHub_Invertocat_Logo.svg"], d / "logo_github.svg")
    download_first(["https://upload.wikimedia.org/wikipedia/commons/1/10/Apache_Software_Foundation_Logo_%282016%29.svg"], d / "logo_apache.svg")

    safe_cutout("https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF", d / "site_hf_bonsai.png", crop=(24, 60, 1256, 610), resize_w=980, cal=True)
    safe_cutout("https://huggingface.co/thinkingmachines/Inkling-2-Mini", d / "site_hf_inkling.png", crop=(24, 60, 1256, 610), resize_w=980, cal=True)
    safe_cutout("https://huggingface.co/unsloth/Inkling-2-Mini-GGUF", d / "site_hf_unsloth.png", crop=(24, 60, 1256, 560), resize_w=980)
    safe_cutout("https://prismml.com", d / "site_prismml.png", crop=(20, 0, 1260, 660), resize_w=980, wait_ms=6500)


def fetch_short_04() -> None:
    d = OUT_ROOT / "short_04_sex_anthropic_scion" / "source_media"
    d.mkdir(parents=True, exist_ok=True)
    download_first(["https://cdn.simpleicons.org/anthropic/D97757", "https://upload.wikimedia.org/wikipedia/commons/7/78/Anthropic_logo.svg"], d / "logo_anthropic.svg")
    download_first(["https://cdn.simpleicons.org/claude/D97757"], d / "logo_claude.svg")
    download_first(["https://cdn.simpleicons.org/git/F05032", "https://upload.wikimedia.org/wikipedia/commons/e/e0/Git-logo.svg"], d / "logo_git.svg")
    download_first(["https://cdn.simpleicons.org/meta/0081FB", "https://upload.wikimedia.org/wikipedia/commons/7/7b/Meta_Platforms_Inc._logo.svg"], d / "logo_meta.svg")

    safe_cutout("https://www.anthropic.com/engineering/redesigning-source-control", d / "site_anthropic_scion.png", crop=(60, 110, 1220, 740), resize_w=980, cal=True, wait_ms=7000)
    safe_cutout("https://www.anthropic.com/engineering/building-c-compiler", d / "site_anthropic_compiler.png", crop=(60, 110, 1220, 680), resize_w=980, wait_ms=7000)


def fetch_short_05() -> None:
    d = OUT_ROOT / "short_05_sab_lado_b_mcp" / "source_media"
    d.mkdir(parents=True, exist_ok=True)
    download_first(["https://cdn.simpleicons.org/github/FFFFFF", "https://upload.wikimedia.org/wikipedia/commons/c/c2/GitHub_Invertocat_Logo.svg"], d / "logo_github.svg")
    download_first(["https://cdn.simpleicons.org/sqlite/003B57", "https://upload.wikimedia.org/wikipedia/commons/3/38/SQLite370.svg"], d / "logo_sqlite.svg")
    download_first(["https://cdn.simpleicons.org/spring/6DB33F", "https://upload.wikimedia.org/wikipedia/commons/4/44/Spring_Framework_Logo_2018.svg"], d / "logo_spring.svg")

    safe_cutout("https://github.com/advisories/GHSA-q433-mp6c-8v4f", d / "site_ghsa_sqlite.png", crop=(32, 85, 1248, 690), resize_w=980, cal=True, wait_ms=6500)
    safe_cutout("https://github.com/advisories/GHSA-qjp4-4jvr-xqg3", d / "site_ghsa_spring.png", crop=(32, 85, 1248, 690), resize_w=980, cal=True, wait_ms=6500)


def main() -> int:
    fetch_short_01()
    fetch_short_02()
    fetch_short_03()
    fetch_short_04()
    fetch_short_05()
    print("[ALL SOURCE MEDIA COMPLETE]", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
