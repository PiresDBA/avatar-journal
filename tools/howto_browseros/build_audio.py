"""Build natural PT-BR audio track for How-To BrowserOS neo (no harsh pitch-shift, 2.20s closing breathing tail)."""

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
from tools.ptbr_question_prosody import apply_question_lift  # noqa: E402
from tools.voicestudio_tts import VoiceStudioTTS, flush_memory  # noqa: E402

OUT_DIR = REPO_ROOT / "output" / "2026-11-27" / "howto_01_browseros_neo"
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
        "Cansou de agente de I Á travando em loguím ou abrindo navegador fantasma? O Bráuzer Ó Ésse Néo resolve isso rodando direto no seu computador!",
    ),
    (
        "seg_02_passo1_install",
        "O Bráuzer Ó Ésse Néo já passa de quatorze mil e quinhentas estrelas no Guíti Râbi, escrito em Râst sobre o Crômium com licença aberta Á Gê Pê Éle três ponto zero. "
        "Passo um: você baixa o instalador pronto para Uíndous, Méc ou Línux, ou roda o comando bríu instól césk bráuzer ó ésse traço néo no terminal.",
    ),
    (
        "seg_03_passo2_3_mcp",
        "Passo dois: com um clique você importa seus loguíns, favoritos e extensões do Crôme, sem começar do zero. "
        "Passo três: ele encontra sozinho o Cláude Côude, Côdex, Cúrsor, Vê Ésse Côude e Antigráviti na sua máquina e conecta via protocolo Ême Cê Pê local em cento e vinte e sete ponto zero ponto zero ponto um.",
    ),
    (
        "seg_04_passo4_demo",
        "Passo quatro: você manda a tarefa para o agente e acompanha tudo ao vivo. Cada agente ganha o próprio grupo de abas sem mexer nas suas. "
        "Em vez de mandar prints pesados, ele lê a página como texto curto, te chama no hénd óf se travar em algum loguím, e mantém sessões e histórico locais no seu Pê Cê.",
    ),
    (
        "seg_05_benchmarks",
        "Nos números aproximados divulgados pelo projeto, embora o relatório completo ainda não tenha saído, o Néo rodou cerca de sessenta e três por cento mais rápido "
        "e gastou quarenta por cento menos tôukens que navegadores embutidos, fechando noventa e seis por cento das tarefas contra oitenta e quatro do Crôme Dév Tuls Ême Cê Pê.",
    ),
    (
        "seg_06_fechamento",
        "Os links do Guíti Râbi, instaladores e guia Ême Cê Pê estão na descrição. E você, qual tarefa chata do navegador colocaria um agente para fazer primeiro?",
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
    result: list[tuple[str, bool, float]] = []
    prev_was_q = False
    for idx, (clause, is_q) in enumerate(grouped):
        pause_before = 0.0
        if idx > 0:
            if is_q:
                pause_before = PRE_QUESTION_CLAUSE_GAP_S
            elif prev_was_q:
                pause_before = POST_QUESTION_CLAUSE_GAP_S
            else:
                pause_before = NORMAL_GAP_S
        result.append((clause, is_q, pause_before))
        prev_was_q = is_q
    return result


def _synth_clause(
    *,
    label: str,
    clause_txt: str,
    is_question: bool,
    raw_wav: Path,
    clean_wav: Path,
    tts: VoiceStudioTTS,
    voice: str,
    engine: str,
    seed: Optional[int],
    force: bool,
    question_lift: bool,
    question_pitch: float,
    question_tempo: float,
) -> tuple[float, str]:
    tts_txt = normalize_ptbr_for_tts(clause_txt)
    if not force and clean_wav.is_file() and clean_wav.stat().st_size > 16000:
        dur = wav_duration(clean_wav)
        print(f"[REUSE] {label} ({dur}s)", flush=True)
        return dur, tts_txt

    print(f"[TTS] {label} (engine={engine}, q={is_question}): {tts_txt}", flush=True)
    payload = {
        "text": tts_txt,
        "output_path": str(raw_wav),
        "voice": voice,
        "engine": engine,
        "instruct": None,
        "language": "pt",
        "fallback_to_piper": False,
        "request_timeout": 600.0,
    }
    if seed is not None:
        payload["seed"] = seed
    res = tts.execute(payload)
    if not res.success:
        raise RuntimeError(f"TTS failed on {label}: {res.error}")
    trim_and_resample(raw_wav, clean_wav)
    if is_question and question_lift:
        lifted = clean_wav.with_suffix(".lifted.wav")
        apply_question_lift(clean_wav, lifted, pitch_ratio=question_pitch, tempo_ratio=question_tempo)
        trim_and_resample(lifted, clean_wav)
        lifted.unlink(missing_ok=True)
    dur = wav_duration(clean_wav)
    print(f"  -> {dur}s ({res.data.get('transport_used')})", flush=True)
    return dur, tts_txt


def main() -> int:
    ap = argparse.ArgumentParser(description="Build How-To BrowserOS neo audio track")
    ap.add_argument("--force", action="store_true", help="Regenerate all WAVs")
    ap.add_argument("--only", nargs="*", default=[], help="Only re-roll listed segment IDs (re-mixes full track)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--question-lift", action="store_true", help="Opt-in subtle pitch/tempo lift")
    ap.add_argument("--question-pitch", type=float, default=1.04)
    ap.add_argument("--question-tempo", type=float, default=0.96)
    args = ap.parse_args()

    os.environ["PATH"] = r"D:\Utilitarios\ffmpeg\bin;" + os.environ.get("PATH", "")
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    only_set = {x.strip() for x in args.only if x.strip()}
    tts = VoiceStudioTTS()

    concat_list: list[Path] = []
    segments: list[dict] = []
    cursor = 0.0
    try:
        for idx, (seg_id, text) in enumerate(BLOCKS):
            seg_force = bool(args.force or (only_set and seg_id in only_set))
            clean_wav = AUDIO_DIR / f"{seg_id}.wav"
            clauses = split_question_clauses(text)

            if len(clauses) == 1:
                c_txt, is_q, _ = clauses[0]
                dur, tts_txt = _synth_clause(
                    label=seg_id,
                    clause_txt=c_txt,
                    is_question=is_q,
                    raw_wav=AUDIO_DIR / f"{seg_id}_raw.wav",
                    clean_wav=clean_wav,
                    tts=tts,
                    voice=DEFAULT_VOICE,
                    engine=DEFAULT_ENGINE,
                    seed=args.seed,
                    force=seg_force,
                    question_lift=args.question_lift,
                    question_pitch=args.question_pitch,
                    question_tempo=args.question_tempo,
                )
                sub_timings = [{
                    "text": c_txt, "tts_text": tts_txt, "is_question": is_q,
                    "offset_start": 0.0, "offset_end": dur, "duration": dur,
                }]
            else:
                stitch_parts: list[Path] = []
                sub_timings = []
                rel = 0.0
                for c_idx, (c_txt, is_q, pause_before) in enumerate(clauses, start=1):
                    if pause_before > 0.0:
                        pw = AUDIO_DIR / f"{seg_id}_pause_{c_idx:02d}.wav"
                        make_silence(pause_before, pw)
                        stitch_parts.append(pw)
                        rel = round(rel + pause_before, 3)
                    c_wav = AUDIO_DIR / f"{seg_id}_c{c_idx:02d}.wav"
                    c_dur, tts_txt = _synth_clause(
                        label=f"{seg_id}.c{c_idx}",
                        clause_txt=c_txt,
                        is_question=is_q,
                        raw_wav=AUDIO_DIR / f"{seg_id}_c{c_idx:02d}_raw.wav",
                        clean_wav=c_wav,
                        tts=tts,
                        voice=DEFAULT_VOICE,
                        engine=DEFAULT_ENGINE,
                        seed=args.seed,
                        force=seg_force,
                        question_lift=args.question_lift,
                        question_pitch=args.question_pitch,
                        question_tempo=args.question_tempo,
                    )
                    stitch_parts.append(c_wav)
                    sub_timings.append({
                        "text": c_txt, "tts_text": tts_txt, "is_question": is_q,
                        "offset_start": round(rel, 3), "offset_end": round(rel + c_dur, 3), "duration": c_dur,
                    })
                    rel = round(rel + c_dur, 3)
                dur = concat_wavs(stitch_parts, clean_wav)

            start = round(cursor, 3)
            end = round(cursor + dur, 3)
            segments.append({
                "id": seg_id,
                "start": start,
                "end": end,
                "duration": dur,
                "text": text,
                "sub_timings": [
                    {**st, "start": round(start + st["offset_start"], 3), "end": round(start + st["offset_end"], 3)}
                    for st in sub_timings
                ],
            })
            concat_list.append(clean_wav)
            cursor = end

            if idx < len(BLOCKS) - 1:
                gap = POST_QUESTION_SEGMENT_GAP_S if text.rstrip().endswith("?") else NORMAL_GAP_S
                gw = AUDIO_DIR / f"silence_gap_{idx + 1:02d}.wav"
                make_silence(gap, gw)
                concat_list.append(gw)
                cursor = round(cursor + gap, 3)

        last_text = BLOCKS[-1][1]
        tail_hold = CLOSING_QUESTION_TAIL_S if last_text.rstrip().endswith("?") else DEFAULT_TAIL_S
        tw = AUDIO_DIR / "silence_tail.wav"
        make_silence(tail_hold, tw)
        concat_list.append(tw)
        total_dur = round(cursor + tail_hold, 3)

        raw_full = AUDIO_DIR / "voiceover_raw_concat.wav"
        vo_full = AUDIO_DIR / "voiceover_full.wav"
        concat_wavs(concat_list, raw_full)
        subprocess.run(
            [
                FFMPEG, "-y", "-v", "error", "-i", str(raw_full),
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=7",
                "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(vo_full),
            ],
            check=True,
        )

        final_mix = AUDIO_DIR / "final_mix.wav"
        subprocess.run(
            [
                FFMPEG, "-y", "-v", "error",
                "-i", str(vo_full),
                "-f", "lavfi",
                "-i", f"aevalsrc=0.022*sin(2*PI*55.0*t)+0.011*sin(2*PI*110.0*t):s=48000:c=stereo:d={total_dur:.3f}",
                "-filter_complex",
                f"[1:a]lowpass=f=240,afade=t=in:st=0:d=0.6,afade=t=out:st={max(0.0, total_dur - 1.2):.3f}:d=1.2[bed];"
                "[0:a][bed]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[mix]",
                "-map", "[mix]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(final_mix),
            ],
            check=True,
        )

        timings = {
            "slug": "howto_01_browseros_neo",
            "total_duration": total_dur,
            "tail_hold": tail_hold,
            "voiceover_wav": str(vo_full),
            "final_mix_wav": str(final_mix),
            "segments": segments,
        }
        (AUDIO_DIR / "timings.json").write_text(json.dumps(timings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[OK] final_mix.wav ({total_dur:.3f}s, tail_hold={tail_hold}s) -> {final_mix}", flush=True)
    finally:
        print("VoiceStudio VRAM flush:", flush_memory(), flush=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
