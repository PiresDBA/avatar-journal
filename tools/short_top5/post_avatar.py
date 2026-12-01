"""Pos-processamento do avatar V17C (V2) do episodio `short_top5_semana`.

Corrige o feedback do usuario:
  - "imagem achatada": a V1 escalava a faixa 1080x432 para 768x432 (0,71x na horizontal) e
    deformava o rosto. Aqui NAO existe escala: recorta-se 768x432 no rosto (crop puro) e
    preenche-se as laterais com a MESMA regiao desfocada (zoom + blur), como pede o contrato;
  - "avatar sem sincronia": a cauda final (2,20 s de respiro sem audio) era animada pelo
    MuseTalk (boca mexendo no silencio). Aqui a cauda e um QUADRO CALMO com Ken Burns
    lento -- boca parada no respiro;
  - o hold bar (z-index 28) continua saindo do ultimo quadro calmo.

Entrada: `avatar_out/v2/avatar_seg_01.mp4` e `avatar_out/v2/avatar_seg_02.mp4`.
Saida: `avatar_out/avatar_seg_01_centered.mp4`, `avatar_out/avatar_seg_02_calm_centered.mp4`,
`avatar_out/avatar_hold_bar_centered.mp4`.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.short_top5.episode import FINAL_BREATH_S  # noqa: E402

BASE_DIR = REPO_ROOT / "output" / "2026-11-29" / "short_top5_semana"
AV_DIR = BASE_DIR / "avatar_out"
SRC_DIR = AV_DIR / "v2"
FFMPEG = r"D:\Utilitarios\ffmpeg7\bin\ffmpeg.exe"
FFPROBE = r"D:\Utilitarios\ffmpeg\bin\ffprobe.exe"

CORE_W = 768
BAR_W = 1080
BAR_H = 432
TAIL_S = 2.20
SLOW = 1.04


def _run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def _dur(path: Path) -> float:
    out = subprocess.run(
        [FFPROBE, "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def _face_center(src: Path) -> int:
    """Centro horizontal do rosto (primeiro frame) -> diagnostico."""
    try:
        import cv2
    except Exception:
        return BAR_W // 2
    png = Path(r"C:\Users\Pires\AppData\Local\Temp\_face_probe.png")
    _run([FFMPEG, "-y", "-v", "error", "-ss", "0.6", "-i", str(src), "-frames:v", "1", str(png)])
    img = cv2.imread(str(png), cv2.IMREAD_GRAYSCALE)
    if img is None:
        return BAR_W // 2
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    faces = cas.detectMultiScale(img, 1.1, 4)
    if len(faces):
        x, y, w, h = max(faces, key=lambda b: b[2] * b[3])
        return int(x + w / 2)
    return BAR_W // 2


def _use_band(src: Path, dst: Path) -> None:
    """USA A FAIXA DO POOL COMO ESTA (sem crop, sem escala) e mata a tarja preta.

    O pool ja nasce no layout oficial: nucleo 16:9 de 768x432 (fonte 1280x720 reduzida
    proporcionalmente) em x=156, com as laterais desfocadas. Qualquer crop/scale aqui
    DEFORMA o rosto e traz a faixa preta da borda do clipe para dentro do nucleo
    (bug da V2: metade preta a direita e rosto fora do centro).

    A fonte do pool tem ~180 px de parede preta na direita (so a cena original ocupa
    1100/1280), o que deixava uma tarja morta no rodape do Short. Aqui a cauda e
    preenchida com a continuacao espelhada + desfocada do proprio conteudo (mesma
    tecnica de borda do build_avatar_pool), com costura em feather.
    """
    try:
        import cv2
        import numpy as np
    except Exception:
        _run([FFMPEG, "-y", "-v", "error", "-i", str(src), "-c:v", "libx264",
              "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-an", str(dst)])
        return

    cap = cv2.VideoCapture(str(src))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    writer = None
    tail = 264           # cauda a preencher (816..1080)
    live_end = 816       # fim do conteudo real do clipe-fonte dentro da faixa
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            h, w = frame.shape[:2]
            if w != BAR_W:
                frame = cv2.resize(frame, (BAR_W, h), interpolation=cv2.INTER_AREA)
                h = BAR_W and frame.shape[0]
            core = frame[:, :live_end]
            # continuacao: faixa larga do conteudo, espelhada e MUITO desfocada
            # (sigma alto => gradiente suave, sem repetir objeto reconhecivel)
            strip = frame[:, max(0, live_end - 460):live_end]
            mirror = cv2.flip(strip, 1)
            small = cv2.resize(mirror, (max(2, mirror.shape[1] // 12), mirror.shape[0]),
                               interpolation=cv2.INTER_AREA)
            small = cv2.GaussianBlur(small, (0, 0), 3.2)
            mirror = cv2.resize(small, (mirror.shape[1], mirror.shape[0]), interpolation=cv2.INTER_LINEAR)
            mirror = (mirror.astype(np.float32) * 0.72).clip(0, 255).astype(np.uint8)
            fill = np.tile(mirror[:, :1, :], (1, tail, 1))
            fade = np.linspace(0.0, 1.0, tail, dtype=np.float32)[None, :, None]
            out = frame.astype(np.float32)
            out[:, live_end:live_end + tail] = (
                out[:, live_end:live_end + tail] * (1.0 - fade)
                + fill.astype(np.float32) * fade
            )
            out = out.clip(0, 255).astype(np.uint8)
            if writer is None:
                fourcc = cv2.VideoWriter_fourcc(*"mp4v")
                tmp = dst.with_suffix(".tmp.mp4")
                writer = cv2.VideoWriter(str(tmp), fourcc, fps, (BAR_W, out.shape[0]))
            writer.write(out)
    finally:
        cap.release()
        if writer is not None:
            writer.release()
    if writer is None:
        raise SystemExit(f"Faixa sem frames: {src}")
    tmp = dst.with_suffix(".tmp.mp4")
    _run([FFMPEG, "-y", "-v", "error", "-i", str(tmp), "-c:v", "libx264", "-preset", "medium",
          "-crf", "17", "-pix_fmt", "yuv420p", "-an", str(dst)])
    tmp.unlink(missing_ok=True)


def _calm_tail(src: Path, dst: Path, speech_end_s: float, tail_s: float) -> None:
    """Ultimo quadro da fala + Ken Burns lento: respiro calmo, sem boca mexendo."""
    still = dst.with_name("_calm_still.png")
    _run([FFMPEG, "-y", "-v", "error", "-ss", f"{max(0.0, speech_end_s - 0.12):.3f}",
          "-i", str(src), "-frames:v", "1", str(still)])
    zoom_in = BAR_W / CORE_W
    _run([
        FFMPEG, "-y", "-v", "error", "-loop", "1", "-i", str(still), "-t", f"{tail_s:.3f}",
        "-vf",
        (f"scale={int(BAR_W * zoom_in)}:{int(BAR_H * zoom_in)},"
         f"zoompan=z='min(zoom+0.0009,{SLOW})':d={int(tail_s * 30)}:"
         f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={BAR_W}x{BAR_H}:fps=30,"
         f"setsar=1"),
        "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", str(dst),
    ])
    still.unlink(missing_ok=True)


def main() -> int:
    AV_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((BASE_DIR / "audio" / "audio_manifest.json").read_text(encoding="utf-8"))
    segs = manifest["segments"]
    total = float(manifest["total_duration"])

    seg1 = SRC_DIR / "avatar_seg_01.mp4"
    seg2 = SRC_DIR / "avatar_seg_02.mp4"
    for f in (seg1, seg2):
        if not f.is_file():
            raise SystemExit(f"Faltando {f} — rode o generate_avatar.py antes.")

    # 1) abertura: faixa do pool como esta (nucleo 768 nativo, sem crop, sem escala)
    cx1 = _face_center(seg1)
    _use_band(seg1, AV_DIR / "avatar_seg_01_centered.mp4")
    print(f"[OK] abertura nativa (rosto detectado em x={cx1}; nucleo 768 do pool preservado)")

    # 2) fechamento: fala + cauda calma (respiro de 2,20 s sem audio)
    speech_end = (segs[6]["end"] - segs[6]["start"]) - FINAL_BREATH_S   # fim da fala dentro do segmento
    head = AV_DIR / "_seg2_head.mp4"
    _run([FFMPEG, "-y", "-v", "error", "-i", str(seg2), "-t", f"{speech_end:.3f}",
          "-vf", "fps=30", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
          "-pix_fmt", "yuv420p", str(head)])
    tail = AV_DIR / "_seg2_tail.mp4"
    _calm_tail(seg2, tail, speech_end, TAIL_S)
    calm = AV_DIR / "avatar_seg_02_calm.mp4"
    _run([FFMPEG, "-y", "-v", "error", "-i", str(head), "-i", str(tail),
          "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]", "-map", "[v]",
          "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", str(calm)])
    head.unlink(missing_ok=True)
    tail.unlink(missing_ok=True)
    cx2 = _face_center(calm)
    _use_band(calm, AV_DIR / "avatar_seg_02_calm_centered.mp4")
    print(f"[OK] fechamento calmo ({speech_end:.2f}s de fala + {TAIL_S:.2f}s parado) — rosto em x={cx2}")

    # 3) hold bar: ultimo quadro calmo (1,0 s) para o av-hold
    last = AV_DIR / "calm_hold.png"
    _run([FFMPEG, "-y", "-v", "error", "-sseof", "-0.2", "-i", str(calm), "-frames:v", "1", str(last)])
    hold = AV_DIR / "avatar_hold_bar.mp4"
    _run([FFMPEG, "-y", "-v", "error", "-loop", "1", "-i", str(last), "-t", "1.0",
          "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
          "-pix_fmt", "yuv420p", str(hold)])
    _use_band(hold, AV_DIR / "avatar_hold_bar_centered.mp4")
    print("[OK] hold bar")

    for f in ("avatar_seg_01_centered.mp4", "avatar_seg_02_calm_centered.mp4", "avatar_hold_bar_centered.mp4"):
        print(f"   {f}: {_dur(AV_DIR / f):.3f}s")
    print(f"   avatar 1: 0-{segs[0]['end']:.3f}s | avatar 2: {segs[6]['start']:.3f}-{total:.3f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
