"""Build the 6-Avatar Expressive Rotation Pool (1080x432, 22.5% height, full hands + torso, zero distortion)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

SRC_ROOT = Path(r"D:\PROJETOS-IA\AVATAR_CLEAN")
POOL_DIR = Path(r"D:\Utilitarios\gerador-avatar\assets\pool")
FFMPEG = r"D:\Utilitarios\ffmpeg\bin\ffmpeg.exe"

BAR_W = 1080
BAR_H = 432  # 22.5% of 1920px 9:16 canvas -> exact 768x432 16:9 center + seamless blurred studio sides
CENTER_W = 768
FPS = 30.0
CRF = 15

POOL_SPECS: list[tuple[str, str, str]] = [
    ("avatar_01_speaking_hands.mp4", "Man_speaking_to_camera_ok1.mp4", "Gestos amplos com as duas mãos explicando"),
    ("avatar_02_studio_gestures.mp4", "Man_speaking_to_camera_1.mp4", "Ângulo de estúdio alternativo com gestos de mãos"),
    ("avatar_03_energetic_talk.mp4", "Man_speaking_to_camera_3.mp4", "Fala enérgica com mãos abertas"),
    ("avatar_04_pointing_smile.mp4", "Man_pointing_and_smiling_42329c73.mp4", "Apontando e sorrindo — ideal para CTAs"),
    ("avatar_05_pointing_studio.mp4", "Man_pointing_in_studio_2faebef8.mp4", "Apoiado descontraído apontando e sorrindo"),
    ("avatar_06_casual_lean.mp4", "Man_looking_at_camera_3b30a70c.mp4", "Postura descontraída inclinado falando à câmera"),
]


def _compose_frame_1080x432(frame_bgr: np.ndarray) -> np.ndarray:
    """Keep 100% vertical torso + hands in proportional 768x432 center with feathered studio edge fill."""
    fg = cv2.resize(frame_bgr, (CENTER_W, BAR_H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)

    strip_w = max(48, int(round(CENTER_W * 0.14)))
    side_w = (BAR_W - CENTER_W) // 2  # 156 px each side
    left_ext = cv2.resize(fg[:, :strip_w], (side_w, BAR_H), interpolation=cv2.INTER_AREA)
    right_ext = cv2.resize(fg[:, CENTER_W - strip_w :], (side_w, BAR_H), interpolation=cv2.INTER_AREA)
    # Flip horizontally at the outer edges for natural gradient continuity before Gaussian blur
    left_bg = cv2.GaussianBlur(left_ext[:, ::-1], (0, 0), sigmaX=28.0, sigmaY=28.0) * 0.82
    right_bg = cv2.GaussianBlur(right_ext[:, ::-1], (0, 0), sigmaX=28.0, sigmaY=28.0) * 0.82

    # Build full canvas with slight overlap under the 48 px cosine feather ramp
    pad_ov = 48
    out = np.zeros((BAR_H, BAR_W, 3), dtype=np.float32)
    out[:, : side_w + pad_ov] = cv2.resize(left_bg, (side_w + pad_ov, BAR_H), interpolation=cv2.INTER_LINEAR)
    out[:, BAR_W - side_w - pad_ov :] = cv2.resize(right_bg, (side_w + pad_ov, BAR_H), interpolation=cv2.INTER_LINEAR)

    x0 = side_w
    mask_1d = np.ones(CENTER_W, dtype=np.float32)
    t = np.linspace(0.0, 1.0, pad_ov, dtype=np.float32)
    smooth = 0.5 - 0.5 * np.cos(np.pi * t)
    mask_1d[:pad_ov] = smooth
    mask_1d[-pad_ov:] = smooth[::-1]
    alpha = mask_1d[None, :, None]

    out[:, x0 : x0 + CENTER_W] = out[:, x0 : x0 + CENTER_W] * (1.0 - alpha) + fg * alpha
    return np.clip(out, 0, 255).astype(np.uint8)


def _transcode_expressive_clip(src_mp4: Path, dst_mp4: Path) -> dict:
    cap = cv2.VideoCapture(str(src_mp4))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open source avatar clip: {src_mp4}")
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    raw_frames: list[np.ndarray] = []
    while True:
        ok, frm = cap.read()
        if not ok:
            break
        raw_frames.append(frm)
    cap.release()
    if len(raw_frames) < 10:
        raise RuntimeError(f"Too few frames ({len(raw_frames)}) in {src_mp4}")

    dur_s = len(raw_frames) / float(src_fps)
    n_out = max(12, int(round(dur_s * FPS)))
    resampled = [
        raw_frames[min(len(raw_frames) - 1, int(round(k * (len(raw_frames) - 1) / float(max(1, n_out - 1)))))]
        for k in range(n_out)
    ]

    dst_mp4.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen(
        [
            FFMPEG, "-y", "-v", "error",
            "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{BAR_W}x{BAR_H}", "-pix_fmt", "bgr24", "-r", f"{FPS:.6f}", "-i", "-",
            "-c:v", "libx264", "-preset", "medium", "-crf", str(CRF),
            "-g", "30", "-keyint_min", "30", "-movflags", "+faststart", "-pix_fmt", "yuv420p", "-an",
            str(dst_mp4),
        ],
        stdin=subprocess.PIPE,
    )
    assert proc.stdin is not None
    for frm in resampled:
        proc.stdin.write(_compose_frame_1080x432(frm).tobytes())
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg encode failed for {dst_mp4.name} (rc={rc})")

    return {
        "file": dst_mp4.name,
        "path": str(dst_mp4),
        "source": str(src_mp4),
        "width": BAR_W,
        "height": BAR_H,
        "fps": FPS,
        "frames": n_out,
        "duration_s": round(n_out / FPS, 3),
    }


def _build_preview_sheet(items: list[dict], out_png: Path) -> None:
    tw, th, pad = 540, 216, 12
    sheet = Image.new("RGB", (pad + 2 * (tw + pad), pad + len(items) * (th + pad)), (8, 12, 22))
    draw = ImageDraw.Draw(sheet)
    for r, item in enumerate(items):
        p = Path(item["path"])
        for c, ts in enumerate([1.5, 5.0]):
            cap = cv2.VideoCapture(str(p))
            cap.set(cv2.CAP_PROP_POS_FRAMES, min(item["frames"] - 1, int(round(ts * FPS))))
            ok, frm = cap.read()
            cap.release()
            if not ok:
                continue
            im = Image.fromarray(cv2.cvtColor(frm, cv2.COLOR_BGR2RGB)).resize((tw, th), Image.Resampling.LANCZOS)
            x = pad + c * (tw + pad)
            y = pad + r * (th + pad)
            sheet.paste(im, (x, y))
            draw.rectangle([x, y, x + 360, y + 24], fill=(6, 10, 20))
            draw.text((x + 8, y + 6), f"{item['file']} @ {ts:.1f}s", fill=(34, 211, 238))
    sheet.save(out_png)


def main() -> int:
    os.environ["PATH"] = r"D:\Utilitarios\ffmpeg\bin;" + os.environ.get("PATH", "")
    POOL_DIR.mkdir(parents=True, exist_ok=True)
    manifest_items = []
    for idx, (out_name, src_name, desc) in enumerate(POOL_SPECS, start=1):
        src_p = SRC_ROOT / src_name
        dst_p = POOL_DIR / out_name
        print(f"[{idx}/6] Building {out_name} <- {src_name}...", flush=True)
        meta = _transcode_expressive_clip(src_p, dst_p)
        meta["order"] = idx
        meta["description"] = desc
        manifest_items.append(meta)

    manifest = {
        "version": 1,
        "bar_width": BAR_W,
        "bar_height": BAR_H,
        "canvas_pct": 22.5,
        "rotation_order": [m["file"] for m in manifest_items],
        "avatars": manifest_items,
    }
    (POOL_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    _build_preview_sheet(manifest_items, POOL_DIR / "pool_preview_qa.png")
    print(f"[OK] 6-Avatar Expressive Pool ready -> {POOL_DIR}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
