"""Locucao PT-BR V2 do episodio `short_top5_semana` — UM TAKE CONTINUO.

Corrige o feedback do usuario (fala interrompida bruscamente):
  - o episodio e sintetizado como um unico fluxo: cada frase vira um bloco de audio e as pausas
    entre frases/blocos sao DESENHADAS (nunca ha corte no meio da frase);
  - loudness normalizado uma unica vez, no master final (normalizar por bloco gerava saltos de volume);
  - cada frase recebe fade-out curto (40 ms) para nao estalar na juncao;
  - trim apenas do silencio de PIZAGEM inicial (nada de cortar o final das consoantes);
  - respiro final de 2,20 s depois da pergunta de CTA; 0,40 s antes da pergunta.
  - `tools/ptbr_phonetics.normalize_ptbr_for_tts` aplicado SOMENTE no texto enviado ao TTS.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import wave
from pathlib import Path

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.ptbr_phonetics import normalize_ptbr_for_tts  # noqa: E402
from tools.voicestudio_tts import VoiceStudioTTS, flush_memory  # noqa: E402
from tools.short_top5.episode import (  # noqa: E402
    BLOCK_PAUSE_S, BLOCKS, FINAL_BREATH_S, PRE_QUESTION_PAUSE_S, SENTENCE_PAUSE_S,
)

OUT_DIR = REPO_ROOT / "output" / "2026-11-29" / "short_top5_semana"
AUDIO_DIR = OUT_DIR / "audio"
FFMPEG = r"D:\Utilitarios\ffmpeg\bin\ffmpeg.exe"

DEFAULT_VOICE = "Ale-empolgado-15s"
DEFAULT_ENGINE = "omnivoice"

FADE_S = 0.04


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return round(w.getnframes() / float(w.getframerate()), 3)


def _run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def trim_lead_and_fade(src: Path, dst: Path) -> float:
    """Corta o silencio INICIAL e aplica fade curto no fim da fala.

    Atencao: `afade=t=out:st=0` zera o audio DEPOIS da janela de fade (a curva de fade-out
    decresce ate 0 e dai em diante permanece em 0) -> arquivo inteiro muda de nivel.
    Por isso o fade-out e ancorado no fim real do sinal.
    """
    tmp = dst.with_name(dst.stem + ".trim.wav")
    _run([
        FFMPEG, "-y", "-v", "error", "-i", str(src),
        "-af", "silenceremove=start_periods=1:start_silence=0.03:start_threshold=-50dB,aresample=48000",
        "-ac", "2", "-c:a", "pcm_s16le", str(tmp),
    ])
    dur = wav_duration(tmp)
    st_out = max(0.0, dur - FADE_S)
    _run([
        FFMPEG, "-y", "-v", "error", "-i", str(tmp),
        "-af",
        f"afade=t=in:st=0:d=0.012,afade=t=out:st={st_out:.3f}:d={FADE_S:.3f}",
        "-ac", "2", "-c:a", "pcm_s16le", str(dst),
    ])
    tmp.unlink(missing_ok=True)
    return wav_duration(dst)


def make_silence(dur: float, dst: Path) -> None:
    _run([
        FFMPEG, "-y", "-v", "error",
        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
        "-t", f"{dur:.3f}", "-c:a", "pcm_s16le", str(dst),
    ])


def concat_wavs(parts: list[Path], dst: Path) -> float:
    txt = dst.with_suffix(".concat.txt")
    txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in parts) + "\n", encoding="utf-8")
    _run([FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(txt), "-c:a", "copy", str(dst)])
    return wav_duration(dst)


def synth_tts(tts: VoiceStudioTTS, text: str, raw_wav: Path, voice: str, engine: str) -> None:
    """Sintetiza uma frase (cache por hash do texto normalizado)."""
    norm = normalize_ptbr_for_tts(text)
    key = hashlib.sha1(f"{voice}|{engine}|{norm}".encode("utf-8")).hexdigest()[:16]
    cache_path = raw_wav.with_suffix(f".{key}.cache")
    if cache_path.is_file() and cache_path.stat().st_size > 1000:
        shutil.copy2(cache_path, raw_wav)
        print(f"      [cache] {raw_wav.name}", flush=True)
        return
    res = tts.execute({
        "text": norm,
        "output_path": str(raw_wav),
        "voice": voice,
        "engine": engine,
        "instruct": None,
        "language": "pt",
        "fallback_to_piper": False,
        "request_timeout": 600.0,
    })
    if not res.success:
        raise RuntimeError(f"TTS failed on {raw_wav.name}: {res.error}")
    if raw_wav.is_file():
        shutil.copy2(raw_wav, cache_path)


def _loudnorm_two_pass(src: Path, dst: Path, target_i: float = -14.0) -> dict:
    """Normaliza o master para -14 LUFS em duas passadas (mede e aplica linear)."""
    probe = subprocess.run(
        [FFMPEG, "-hide_banner", "-nostats", "-i", str(src),
         "-af", f"loudnorm=I={target_i}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    stats: dict = {}
    blob = probe.stderr[probe.stderr.rfind("{"):] if "{" in probe.stderr else ""
    try:
        start = blob.find("{")
        end = blob.rfind("}") + 1
        stats = json.loads(blob[start:end]) if start >= 0 and end > start else {}
    except Exception:
        stats = {}
    if not stats:
        # fallback: ganho fixo conservador
        _run([FFMPEG, "-y", "-v", "error", "-i", str(src),
              "-af", f"volume=6dB,alimiter=limit=0.95,aresample=48000",
              "-ac", "2", "-c:a", "pcm_s16le", str(dst)])
        return {"mode": "fallback"}
    args = [
        f"measured_I={stats['input_i']}",
        f"measured_TP={stats['input_tp']}",
        f"measured_LRA={stats['input_lra']}",
        f"measured_thresh={stats['input_thresh']}",
        f"offset={stats.get('target_offset', 0)}",
    ]
    filt = ",".join([
        ":".join([f"loudnorm=I={target_i}:TP=-1.5:LRA=11:linear=true", *args]),
        "aresample=48000",
    ])
    _run([FFMPEG, "-y", "-v", "error", "-i", str(src), "-af", filt, "-ac", "2", "-c:a", "pcm_s16le", str(dst)])
    # correcao fina: mede o resultado e aplica ganho residual se ficar fora de +-0,5 LUFS
    got = measure_lufs(dst)
    if got is not None and abs(got - target_i) > 0.5:
        gain = target_i - got
        _run([FFMPEG, "-y", "-v", "error", "-i", str(dst), "-af", f"volume={gain:.2f}dB", "-ac", "2",
              "-c:a", "pcm_s16le", str(dst.with_suffix(".adj.wav"))])
        dst.with_suffix(".adj.wav").replace(dst)
        got = measure_lufs(dst)
    print(f"[LOUDNORM] master = {got:.1f} LUFS", flush=True)
    return {k: stats.get(k) for k in ("input_i", "input_tp", "input_lra", "input_thresh")}


def measure_lufs(path: Path) -> float | None:
    proc = subprocess.run(
        [FFMPEG, "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    for line in proc.stderr.splitlines():
        line = line.strip()
        if line.startswith("I:"):
            try:
                return float(line.split(":")[1].strip().split()[0])
            except Exception:
                return None
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default=DEFAULT_VOICE)
    ap.add_argument("--engine", default=DEFAULT_ENGINE)
    args = ap.parse_args()

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    tts = VoiceStudioTTS()

    parts: list[Path] = []
    manifest_segs: list[dict] = []
    cursor = 0.0
    last_block_id = BLOCKS[-1]["id"]

    for b_idx, block in enumerate(BLOCKS):
        seg_id = block["id"]
        seg_start = round(cursor, 3)
        seg_parts: list[Path] = []
        sentences = block["sentences"]
        sent_times: list[dict] = []
        for s_idx, sentence in enumerate(sentences):
            raw_wav = AUDIO_DIR / f"{seg_id}_s{s_idx}.raw.wav"
            cl_wav = AUDIO_DIR / f"{seg_id}_s{s_idx}.wav"
            synth_tts(tts, sentence, raw_wav, args.voice, args.engine)
            dur = trim_lead_and_fade(raw_wav, cl_wav)
            seg_parts.append(cl_wav)
            s_start = round(cursor, 3)

            # pausa depois da frase: desenhada; antes da CTA, respiro maior
            pause = SENTENCE_PAUSE_S.get(sentence, 0.26)
            if sentence.endswith("?"):
                pause = PRE_QUESTION_PAUSE_S
            if b_idx == len(BLOCKS) - 1 and s_idx == len(sentences) - 1:
                pause = FINAL_BREATH_S
            if s_idx < len(sentences) - 1:
                g_wav = AUDIO_DIR / f"{seg_id}_p{s_idx}.wav"
                make_silence(pause, g_wav)
                seg_parts.append(g_wav)
            cursor = round(cursor + dur + (pause if s_idx < len(sentences) - 1 else 0.0), 3)
            s_end = round(s_start + dur, 3)
            sent_times.append({"text": sentence, "start": s_start, "end": s_end, "dur": round(dur, 3)})

        # respiro final pos-CTA: 2,20 s antes do corte (avatar calmo em tela)
        if b_idx == len(BLOCKS) - 1:
            g_wav = AUDIO_DIR / f"{seg_id}_breath.wav"
            make_silence(FINAL_BREATH_S, g_wav)
            seg_parts.append(g_wav)
            cursor = round(cursor + FINAL_BREATH_S, 3)

        # pausa entre blocos (grade de cena), nunca cortando frase
        if b_idx < len(BLOCKS) - 1:
            g_wav = AUDIO_DIR / f"{seg_id}_blockgap.wav"
            make_silence(BLOCK_PAUSE_S, g_wav)
            seg_parts.append(g_wav)
            cursor = round(cursor + BLOCK_PAUSE_S, 3)

        seg_end = round(cursor, 3)
        manifest_segs.append({
            "id": seg_id,
            "start": seg_start,
            "end": seg_end,
            "duration": round(seg_end - seg_start, 3),
            "text": " ".join(sentences),
            "caption": block.get("caption", ""),
            "avatar": bool(block.get("avatar")),
            "mech": block.get("mech"),
            "sentences": sent_times,
        })
        parts.extend(seg_parts)
        print(f"[{seg_id}] {seg_start:.3f} -> {seg_end:.3f} ({seg_end - seg_start:.2f}s)", flush=True)

    # master unico: normaliza o volume UMA vez, no final (loudnorm em DUAS passadas:
    # a passada unica subestima o loudness em material de longa duracao e derruba o audio)
    raw_master = AUDIO_DIR / "_raw_master.wav"
    total_raw = concat_wavs(parts, raw_master)
    final_wav = AUDIO_DIR / "final_top5.wav"
    measured = _loudnorm_two_pass(raw_master, final_wav)
    total_dur = wav_duration(final_wav)
    print(f"[LOUDNORM] medido={measured}", flush=True)
    raw_master.unlink(missing_ok=True)
    flush_memory()

    manifest = {
        "voice": args.voice,
        "engine": args.engine,
        "total_duration": total_dur,
        "final_wav": str(final_wav),
        "segments": manifest_segs,
    }
    (AUDIO_DIR / "audio_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"[OK] final_top5.wav dur={total_dur:.3f}s (bruto {total_raw:.3f}s) -> {AUDIO_DIR / 'audio_manifest.json'}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
