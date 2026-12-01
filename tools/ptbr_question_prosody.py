"""Formant-preserving acoustic question-contour lift for PT-BR TTS WAVs."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

import numpy as np
import soundfile as sf

FFMPEG = r"D:\Utilitarios\ffmpeg\bin\ffmpeg.exe"


def _find_speech_end(mono: np.ndarray, sr: int, db_thresh: float = -38.0) -> float:
    win = max(1, int(0.020 * sr))
    step = max(1, int(0.005 * sr))
    peak = float(np.max(np.abs(mono))) if mono.size else 0.0
    if peak < 1e-6:
        return len(mono) / float(sr)
    thresh = peak * (10.0 ** (db_thresh / 20.0))
    last_idx = len(mono)
    for start in range(len(mono) - win, -1, -step):
        rms = float(np.sqrt(np.mean(mono[start : start + win] ** 2)))
        if rms >= thresh:
            last_idx = min(len(mono), start + win)
            break
    return last_idx / float(sr)


def _find_clean_cut_time(mono: np.ndarray, sr: int, speech_end: float) -> float:
    lo_t = max(0.12, speech_end - 0.62)
    hi_t = max(lo_t + 0.05, speech_end - 0.28)
    win = max(1, int(0.025 * sr))
    step = max(1, int(0.004 * sr))
    lo_i = max(0, int(lo_t * sr))
    hi_i = min(len(mono) - win, int(hi_t * sr))
    if hi_i <= lo_i:
        return round((lo_t + hi_t) * 0.5, 4)

    best_idx = lo_i
    best_rms = float("inf")
    for idx in range(lo_i, hi_i + 1, step):
        rms = float(np.sqrt(np.mean(mono[idx : idx + win] ** 2)))
        if rms < best_rms:
            best_rms = rms
            best_idx = idx + win // 2
    return round(best_idx / float(sr), 4)


def apply_question_lift(
    src_wav: Path,
    dst_wav: Path,
    *,
    pitch_ratio: float = 1.04,
    tempo_ratio: float = 0.96,
    ffmpeg_exe: str = FFMPEG,
    cut_override: Optional[float] = None,
) -> dict:
    """Apply formant-preserving terminal pitch rise + gentle stretch to a question WAV."""
    data, sr = sf.read(str(src_wav), always_2d=True, dtype="float32")
    mono = np.mean(data, axis=1)
    speech_end = _find_speech_end(mono, sr)
    t_cut = float(cut_override) if cut_override is not None else _find_clean_cut_time(mono, sr, speech_end)

    fade_s = 0.015
    head_end_i = min(len(data), max(1, int((t_cut + fade_s) * sr)))
    tail_start_i = max(0, min(len(data) - 1, int(t_cut * sr)))
    tail_end_i = min(len(data), max(tail_start_i + int(0.08 * sr), int((speech_end + 0.05) * sr)))

    tmp_dir = Path(tempfile.mkdtemp(prefix="qlift_"))
    try:
        head_p = tmp_dir / "head.wav"
        tail_p = tmp_dir / "tail.wav"
        tail_lifted_p = tmp_dir / "tail_lifted.wav"
        sf.write(str(head_p), data[:head_end_i], sr, subtype="PCM_16")
        sf.write(str(tail_p), data[tail_start_i:tail_end_i], sr, subtype="PCM_16")

        subprocess.run(
            [
                ffmpeg_exe, "-y", "-v", "error", "-i", str(tail_p),
                "-af",
                f"rubberband=pitch={pitch_ratio:.3f}:tempo={tempo_ratio:.3f}"
                ":formant=preserved:pitchq=quality:transients=smooth",
                "-c:a", "pcm_s16le", str(tail_lifted_p),
            ],
            check=True,
        )

        dst_wav.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                ffmpeg_exe, "-y", "-v", "error",
                "-i", str(head_p), "-i", str(tail_lifted_p),
                "-filter_complex",
                f"[0:a][1:a]acrossfade=d={fade_s:.3f}:c1=tri:c2=tri,aresample=48000",
                "-ac", "2", "-c:a", "pcm_s16le", str(dst_wav),
            ],
            check=True,
        )
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    return {
        "src": str(src_wav),
        "dst": str(dst_wav),
        "speech_end": round(speech_end, 3),
        "t_cut": round(t_cut, 3),
        "pitch_ratio": pitch_ratio,
        "tempo_ratio": tempo_ratio,
    }
