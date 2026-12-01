"""Mede o sinal labial (landmarks 203 pts do LivePortrait) do avatar do episodio.

Reusa o motor de `tools/audit_lip_signal.py` (mesmo modelo, mesma normalizacao) para
medir, em um clipe de avatar:
  - o LAG entre o envelope do audio e a abertura da boca (quadros; positivo = video atrasado);
  - a evolucao do lag ao longo do clipe (DRIFT);
  - a dinamica de articulacao (p95-p5 do ratio labial) e o over-opening.

Uso:
  python tools/short_top5/measure_lip.py --clip <mp4> --audio <wav> --start 0 --end 6
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.audit_lip_signal import (  # noqa: E402
    _FaceDetector, _audio_envelope, _lag, _lip_series, _landmark_session,
)

FFMPEG = r"D:\Utilitarios\ffmpeg\bin\ffmpeg.exe"
LP_DIR = Path(r"D:\Utilitarios\LivePortrait")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clip", required=True, type=Path)
    ap.add_argument("--audio", required=True, type=Path)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=0.0)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--label", default="")
    args = ap.parse_args()

    ckpt = LP_DIR / "pretrained_weights" / "liveportrait" / "landmark.onnx"
    if not ckpt.is_file():
        raise SystemExit(f"modelo de landmarks ausente: {ckpt}")
    session = _landmark_session(ckpt, args.device)
    detector = _FaceDetector(LP_DIR)

    res = _lip_series(session, detector, args.clip)
    series = np.asarray(res["series"], dtype=float)
    stats = res["stats"]
    n_frames = len(series)
    print(f"== {args.label or args.clip.name}")
    print(f"   frames={n_frames} stats={stats}")

    end = args.end if args.end > args.start else args.start + (n_frames / 30.0)
    env = _audio_envelope(FFMPEG, args.audio, args.start, end - args.start)
    lag = _lag(env, series)
    print(f"   LAG global: {lag}")

    # drift: lag em janelas de 2 s
    # drift: lag em janelas de 2 s
    fps = 30.0
    print("   lag por janela de 2 s:")
    n = len(series)
    w = int(2 * fps)
    for i in range(0, n - w + 1, w):
        seg_env = env[i:i + w] if i < len(env) else np.zeros(w)
        seg_ser = series[i:i + w]
        sl = _lag(seg_env, seg_ser, max_frames=12)
        if sl:
            print(f"      t={args.start + i / fps:6.2f}s  lag={sl.get('lag_frames')} "
                  f"({sl.get('lag_ms')} ms)  r={sl.get('corr')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
