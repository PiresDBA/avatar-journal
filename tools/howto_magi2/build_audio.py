"""Build natural PT-BR audio track for How-To MAGI-2 (Sand.ai) (~160-170s, 2.20s closing breathing tail)."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import wave
from pathlib import Path
from typing import Optional

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.ptbr_phonetics import normalize_ptbr_for_tts  # noqa: E402
from tools.voicestudio_tts import VoiceStudioTTS, flush_memory  # noqa: E402

OUT_DIR = REPO_ROOT / "output" / "2026-11-28" / "howto_02_magi2"
AUDIO_DIR = OUT_DIR / "audio"
FFMPEG = r"D:\Utilitarios\ffmpeg\bin\ffmpeg.exe"

DEFAULT_VOICE = "Ale-empolgado-15s"
DEFAULT_ENGINE = "omnivoice"

NORMAL_GAP_S = 0.24
POST_QUESTION_SEGMENT_GAP_S = 0.72
PRE_QUESTION_CLAUSE_GAP_S = 0.38
POST_QUESTION_CLAUSE_GAP_S = 0.68
CLOSING_QUESTION_TAIL_S = 2.20
DEFAULT_TAIL_S = 1.20

BLOCKS: list[tuple[str, str]] = [
    (
        "seg_01_abertura",
        "Fazer vídeo cinematográfico com I Á em mil e oitenta pê e áudio junto sem pagar mensalidade cara? "
        "O Mági Dois da Sénd êi ái chegou custando até seis vezes menos por segundo!",
    ),
    (
        "seg_02_arquitetura",
        "Diferente de modelos que exigem assinatura mensal fechada, o Mági Dois nasceu com arquitetura Míxtiur óf Éxperts com 480 bilhões de parâmetros, "
        "ativando só vinte e oito bilhões por geração. Ele foi treinado em quatro trilhões de tôukens para gerar vídeo em mil e oitenta pê a vinte e cinco quadros por segundo "
        "já com áudio sincronizado: diálogo, efeitos sonoros e trilha ambiente num único passo.",
    ),
    (
        "seg_03_passo1_2_fluxo",
        "Passo um: você acessa pela uéb ou Á Pê Í sem mensalidade fixa, usando recarga pré-paga a partir de cinco dólares, "
        "cobrando cerca de oito centavos de dólar por segundo — perto de cinco reais por uma cena de dez segundos. "
        "Passo dois: escolha entre Texto para Vídeo, Imagem para Vídeo com quadro inicial e final, ou o modo Ômni Réferênce.",
    ),
    (
        "seg_04_passo3_omni_audio",
        "Passo três: no Ômni Réferênce você sobe até vinte arquivos juntos — rosto do personagem, produto, cenário e até áudio de referência — "
        "mantendo consistência de cinema em clipes de quatro a trinta segundos. Na hora do prómpt, sempre descreva quatro camadas: "
        "lente e movimento de câmera, ação do sujeito, iluminação e o som exato que deve tocar na cena.",
    ),
    (
        "seg_05_comparacao_honesta",
        "Agora a comparação honesta: em testes às cegas contra modelos de ponta como o Sídênce dois ponto cinco, "
        "o Mági Dois entregou cenas competitivas custando até seis vezes menos por segundo. "
        "E o código aberto? A Sénd êi ái liberou o Mági Dois Prevíu com licença Apáche dois ponto zero no Râguim Fêice, "
        "mas ele tem cento e quatorze bilhões de parâmetros e trezentos e sete gigabytes, exigindo oito Gê Pê Ús Róper — "
        "por isso, para a maioria das pessoas, rodar na nuvem pagando por segundo é o caminho prático.",
    ),
    (
        "seg_06_calculadora_uso",
        "Na prática, quanto custa? Um têique curto de quatro segundos sai por trinta e dois centavos de dólar; "
        "dez segundos saem por oitenta centavos; e um clipe inteiro de trinta segundos fica em dois dólares e quarenta, "
        "sem desperdiçar créditos todo mês se você não usar.",
    ),
    (
        "seg_07_fechamento",
        "Os links oficiais da Sénd êi ái, do Râguim Fêice e do repositório aberto estão na descrição. "
        "E você, qual cena de cinema criaria primeiro pagando só pelos segundos usados?",
    ),
]


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return round(w.getnframes() / float(w.getframerate()), 3)


def trim_and_resample(src: Path, dst: Path) -> float:
    subprocess.run(
        [
            FFMPEG, "-y", "-v", "error", "-i", str(src),
            "-af",
            "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB,"
            "areverse,silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB,areverse,"
            "aresample=48000",
            "-ac", "2", "-c:a", "pcm_s16le", str(dst),
        ],
        check=True,
    )
    return wav_duration(dst)


def make_silence(dur: float, dst: Path) -> None:
    subprocess.run(
        [
            FFMPEG, "-y", "-v", "error",
            "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
            "-t", f"{dur:.3f}", "-c:a", "pcm_s16le", str(dst),
        ],
        check=True,
    )


def concat_wavs(parts: list[Path], dst: Path) -> float:
    txt = dst.with_suffix(".concat.txt")
    txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in parts) + "\n", encoding="utf-8")
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(txt), "-c", "copy", str(dst)],
        check=True,
    )
    return wav_duration(dst)


def split_question_clauses(text: str) -> list[tuple[str, bool, float]]:
    clean = text.strip()
    if "?" not in clean:
        return [(clean, False, 0.0)]
    raw_sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", clean) if s.strip()]
    if len(raw_sentences) <= 1:
        return [(clean, clean.endswith("?"), 0.0)]
    grouped: list[tuple[str, bool]] = []
    buf: list[str] = []
    for sent in raw_sentences:
        if sent.endswith("?"):
            if buf:
                grouped.append((" ".join(buf), False))
                buf = []
            grouped.append((sent, True))
        else:
            buf.append(sent)
    if buf:
        grouped.append((" ".join(buf), False))

    clauses: list[tuple[str, bool, float]] = []
    for idx, (clause_text, is_q) in enumerate(grouped):
        gap = 0.0
        if idx > 0:
            prev_q = grouped[idx - 1][1]
            gap = POST_QUESTION_CLAUSE_GAP_S if prev_q else (PRE_QUESTION_CLAUSE_GAP_S if is_q else 0.16)
        clauses.append((clause_text, is_q, gap))
    return clauses


def synth_tts(tts: VoiceStudioTTS, text: str, raw_wav: Path, voice: str, engine: str) -> None:
    res = tts.execute({
        "text": normalize_ptbr_for_tts(text),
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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default=DEFAULT_VOICE)
    ap.add_argument("--engine", default=DEFAULT_ENGINE)
    args = ap.parse_args()

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    tts = VoiceStudioTTS()

    manifest_segs: list[dict] = []
    concat_parts: list[Path] = []
    cursor = 0.0

    for idx, (seg_id, raw_text) in enumerate(BLOCKS):
        is_last = idx == len(BLOCKS) - 1
        clauses = split_question_clauses(raw_text)
        seg_wav = AUDIO_DIR / f"{seg_id}.wav"

        if len(clauses) == 1:
            clause_text, is_q, _ = clauses[0]
            raw_wav = AUDIO_DIR / f"{seg_id}.raw.wav"
            synth_tts(tts, clause_text, raw_wav, args.voice, args.engine)
            dur = trim_and_resample(raw_wav, seg_wav)
        else:
            seg_parts: list[Path] = []
            for c_idx, (clause_text, is_q, gap_before) in enumerate(clauses):
                if gap_before > 0:
                    g_wav = AUDIO_DIR / f"{seg_id}_gap_{c_idx}.wav"
                    make_silence(gap_before, g_wav)
                    seg_parts.append(g_wav)
                c_raw = AUDIO_DIR / f"{seg_id}_c{c_idx}.raw.wav"
                c_wav = AUDIO_DIR / f"{seg_id}_c{c_idx}.wav"
                synth_tts(tts, clause_text, c_raw, args.voice, args.engine)
                trim_and_resample(c_raw, c_wav)
                seg_parts.append(c_wav)
            dur = concat_wavs(seg_parts, seg_wav)

        has_q = "?" in raw_text
        gap_after = (CLOSING_QUESTION_TAIL_S if has_q else DEFAULT_TAIL_S) if is_last else (
            POST_QUESTION_SEGMENT_GAP_S if has_q else NORMAL_GAP_S
        )

        start_s = round(cursor, 3)
        end_s = round(start_s + dur, 3)
        manifest_segs.append({
            "id": seg_id,
            "start": start_s,
            "end": end_s,
            "duration": dur,
            "gap_after": gap_after,
            "has_question": has_q,
            "wav": str(seg_wav),
            "text": raw_text,
        })
        concat_parts.append(seg_wav)
        gap_wav = AUDIO_DIR / f"{seg_id}_gap_after.wav"
        make_silence(gap_after, gap_wav)
        concat_parts.append(gap_wav)
        cursor = round(end_s + gap_after, 3)
        print(f"[{seg_id}] {start_s:.3f} -> {end_s:.3f} (dur={dur:.3f}s, gap_after={gap_after:.2f}s)", flush=True)

    final_wav = AUDIO_DIR / "final_magi2.wav"
    total_dur = concat_wavs(concat_parts, final_wav)
    flush_memory()

    manifest = {
        "voice": args.voice,
        "engine": args.engine,
        "total_duration": total_dur,
        "final_wav": str(final_wav),
        "segments": manifest_segs,
    }
    manifest_path = AUDIO_DIR / "audio_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] final_magi2.wav dur={total_dur:.3f}s -> {manifest_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
