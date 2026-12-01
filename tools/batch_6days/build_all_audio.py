"""Synthesize PT-BR Shorts audio tracks via native VoiceStudio CLI/HTTP + phonetics + question pacing."""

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

from tools.batch_6days.specs import SHORTS_6DAYS  # noqa: E402
from tools.ptbr_phonetics import normalize_ptbr_for_tts  # noqa: E402
from tools.ptbr_question_prosody import apply_question_lift  # noqa: E402
from tools.voicestudio_tts import VoiceStudioTTS, flush_memory  # noqa: E402

OUT_ROOT = REPO_ROOT / "output" / "2026-11-26"
FFMPEG = r"D:\Utilitarios\ffmpeg\bin\ffmpeg.exe"
DEFAULT_VOICE = "Ale-empolgado-15s"
DEFAULT_ENGINE = "omnivoice"

NORMAL_GAP_S = 0.22
POST_QUESTION_SEGMENT_GAP_S = 0.72
PRE_QUESTION_CLAUSE_GAP_S = 0.38
POST_QUESTION_CLAUSE_GAP_S = 0.68
CLOSING_QUESTION_TAIL_S = 2.20
DEFAULT_TAIL_S = 1.20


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
    """Split segments containing '?' into clauses with explicit pre/post pauses.

    Returns tuples of `(clause_text, is_question, pause_before_s)`.
    """
    clean = text.strip()
    if "?" not in clean:
        return [(clean, False, 0.0)]

    raw_sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", clean) if s.strip()]
    if len(raw_sentences) <= 1:
        return [(clean, clean.endswith("?"), 0.0)]

    # Merge consecutive non-question sentences so only '?' boundaries trigger isolation.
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


def _synth_clause_wav(
    *,
    slug: str,
    label: str,
    clause_txt: str,
    is_question: bool,
    raw_wav: Path,
    clean_wav: Path,
    tts: VoiceStudioTTS,
    voice: str,
    engine: str,
    instruct: Optional[str],
    seed: Optional[int],
    force: bool,
    question_lift: bool,
    question_pitch: float,
    question_tempo: float,
) -> tuple[float, str]:
    tts_txt = normalize_ptbr_for_tts(clause_txt)
    if not force and clean_wav.is_file() and clean_wav.stat().st_size > 16000:
        dur = wav_duration(clean_wav)
        print(f"[{slug}] REUSE {label} ({dur}s)", flush=True)
        return dur, tts_txt

    print(f"[{slug}] TTS {label} (engine={engine}, q={is_question}): {tts_txt}", flush=True)
    payload = {
        "text": tts_txt,
        "output_path": str(raw_wav),
        "voice": voice,
        "engine": engine,
        "instruct": instruct,
        "language": "pt",
        "fallback_to_piper": False,
        "request_timeout": 600.0,
    }
    if seed is not None:
        payload["seed"] = seed
    res = tts.execute(payload)
    if not res.success:
        raise RuntimeError(f"TTS failed on {slug}/{label}: {res.error}")
    trim_and_resample(raw_wav, clean_wav)
    if is_question and question_lift:
        lifted = clean_wav.with_suffix(".lifted.wav")
        apply_question_lift(clean_wav, lifted, pitch_ratio=question_pitch, tempo_ratio=question_tempo)
        trim_and_resample(lifted, clean_wav)
        lifted.unlink(missing_ok=True)
    dur = wav_duration(clean_wav)
    print(f"  -> {dur}s ({res.data.get('transport_used')})", flush=True)
    return dur, tts_txt


def synthesize_segment(
    *,
    slug: str,
    seg_id: str,
    text: str,
    adir: Path,
    tts: VoiceStudioTTS,
    voice: str,
    engine: str,
    instruct: Optional[str],
    question_engine: str,
    question_instruct: Optional[str],
    seed: Optional[int],
    force: bool,
    question_lift: bool = False,
    question_pitch: float = 1.04,
    question_tempo: float = 0.96,
) -> tuple[Path, float, list[dict]]:
    clean_wav = adir / f"{seg_id}.wav"
    clauses = split_question_clauses(text)
    if not force and clean_wav.is_file() and clean_wav.stat().st_size > 16000:
        dur = wav_duration(clean_wav)
        print(f"[{slug}] REUSE {seg_id} ({dur}s)", flush=True)
        return clean_wav, dur, []

    if len(clauses) == 1:
        clause_txt, is_q, _ = clauses[0]
        eff_eng = question_engine if is_q else engine
        eff_inst = question_instruct if is_q else instruct
        dur, tts_txt = _synth_clause_wav(
            slug=slug,
            label=seg_id,
            clause_txt=clause_txt,
            is_question=is_q,
            raw_wav=adir / f"{seg_id}_raw.wav",
            clean_wav=clean_wav,
            tts=tts,
            voice=voice,
            engine=eff_eng,
            instruct=eff_inst,
            seed=seed,
            force=force,
            question_lift=question_lift,
            question_pitch=question_pitch,
            question_tempo=question_tempo,
        )
        return clean_wav, dur, [{
            "text": clause_txt,
            "tts_text": tts_txt,
            "is_question": is_q,
            "engine": eff_eng,
            "offset_start": 0.0,
            "offset_end": dur,
            "duration": dur,
        }]

    # Multi-clause segment (e.g. statement + standalone question with pause before/after)
    stitch_parts: list[Path] = []
    sub_timings: list[dict] = []
    rel_cursor = 0.0
    for c_idx, (clause_txt, is_q, pause_before) in enumerate(clauses, start=1):
        if pause_before > 0.0:
            pause_wav = adir / f"{seg_id}_pause_{c_idx:02d}.wav"
            make_silence(pause_before, pause_wav)
            stitch_parts.append(pause_wav)
            rel_cursor = round(rel_cursor + pause_before, 3)

        eff_eng = question_engine if is_q else engine
        eff_inst = question_instruct if is_q else instruct
        c_clean = adir / f"{seg_id}_c{c_idx:02d}.wav"
        c_dur, tts_txt = _synth_clause_wav(
            slug=slug,
            label=f"{seg_id}.c{c_idx}",
            clause_txt=clause_txt,
            is_question=is_q,
            raw_wav=adir / f"{seg_id}_c{c_idx:02d}_raw.wav",
            clean_wav=c_clean,
            tts=tts,
            voice=voice,
            engine=eff_eng,
            instruct=eff_inst,
            seed=seed,
            force=force,
            question_lift=question_lift,
            question_pitch=question_pitch,
            question_tempo=question_tempo,
        )
        stitch_parts.append(c_clean)
        sub_timings.append({
            "text": clause_txt,
            "tts_text": tts_txt,
            "is_question": is_q,
            "engine": eff_eng,
            "offset_start": round(rel_cursor, 3),
            "offset_end": round(rel_cursor + c_dur, 3),
            "duration": c_dur,
        })
        rel_cursor = round(rel_cursor + c_dur, 3)

    total_seg_dur = concat_wavs(stitch_parts, clean_wav)
    return clean_wav, total_seg_dur, sub_timings


def build_short_audio(
    spec: dict,
    tts: VoiceStudioTTS,
    *,
    voice: str = DEFAULT_VOICE,
    engine: str = DEFAULT_ENGINE,
    instruct: Optional[str] = None,
    question_engine: Optional[str] = None,
    question_instruct: Optional[str] = None,
    seed: Optional[int] = None,
    force: bool = False,
    question_lift: bool = False,
    question_pitch: float = 1.04,
    question_tempo: float = 0.96,
) -> dict:
    sdir = OUT_ROOT / spec["slug"]
    adir = sdir / "audio"
    adir.mkdir(parents=True, exist_ok=True)

    q_engine = question_engine or engine
    q_instruct = question_instruct if question_engine else (question_instruct or instruct)

    (sdir / "youtube_metadata.json").write_text(
        json.dumps(
            {
                "slug": spec["slug"],
                "day_key": spec["day_key"],
                "db_id": spec["db_id"],
                "program": spec["program"],
                "style": spec["style"],
                "youtube": spec["youtube"],
                "official_links": spec["official_links"],
            },
            indent=2,
            ensure_ascii=False,
        ) + "\n",
        encoding="utf-8",
    )

    concat_list: list[Path] = []
    segments: list[dict] = []
    cursor = 0.0

    for idx, (seg_id, text) in enumerate(spec["blocks"]):
        clean_wav, dur, sub_timings = synthesize_segment(
            slug=spec["slug"],
            seg_id=seg_id,
            text=text,
            adir=adir,
            tts=tts,
            voice=voice,
            engine=engine,
            instruct=instruct,
            question_engine=q_engine,
            question_instruct=q_instruct,
            seed=seed,
            force=force,
            question_lift=question_lift,
            question_pitch=question_pitch,
            question_tempo=question_tempo,
        )

        start = round(cursor, 3)
        end = round(cursor + dur, 3)
        abs_subs = [
            {
                **st,
                "start": round(start + st["offset_start"], 3),
                "end": round(start + st["offset_end"], 3),
            }
            for st in sub_timings
        ]
        segments.append({
            "id": seg_id,
            "start": start,
            "end": end,
            "duration": dur,
            "text": text,
            "sub_timings": abs_subs,
        })
        concat_list.append(clean_wav)
        cursor = end

        if idx < len(spec["blocks"]) - 1:
            gap = POST_QUESTION_SEGMENT_GAP_S if text.rstrip().endswith("?") else NORMAL_GAP_S
            gap_wav = adir / f"silence_gap_{idx + 1:02d}.wav"
            make_silence(gap, gap_wav)
            concat_list.append(gap_wav)
            cursor = round(cursor + gap, 3)

    last_text = spec["blocks"][-1][1]
    tail_hold = CLOSING_QUESTION_TAIL_S if last_text.rstrip().endswith("?") else DEFAULT_TAIL_S
    tail_wav = adir / "silence_tail.wav"
    make_silence(tail_hold, tail_wav)
    concat_list.append(tail_wav)
    total_dur = round(cursor + tail_hold, 3)

    raw_full = adir / "voiceover_raw_concat.wav"
    voiceover_full = adir / "voiceover_full.wav"
    concat_wavs(concat_list, raw_full)
    subprocess.run(
        [
            FFMPEG, "-y", "-v", "error", "-i", str(raw_full),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=7",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(voiceover_full),
        ],
        check=True,
    )

    hz1 = float(spec["style"]["hz1"])
    hz2 = float(spec["style"]["hz2"])
    final_mix = adir / "final_mix.wav"
    subprocess.run(
        [
            FFMPEG, "-y", "-v", "error",
            "-i", str(voiceover_full),
            "-f", "lavfi",
            "-i", f"aevalsrc=0.025*sin(2*PI*{hz1}*t)+0.012*sin(2*PI*{hz2}*t):s=48000:c=stereo:d={total_dur:.3f}",
            "-filter_complex",
            f"[1:a]lowpass=f=240,afade=t=in:st=0:d=0.6,afade=t=out:st={max(0.0, total_dur - 1.0):.3f}:d=1.0[bed];"
            "[0:a][bed]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[mix]",
            "-map", "[mix]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(final_mix),
        ],
        check=True,
    )

    timings = {
        "slug": spec["slug"],
        "total_duration": total_dur,
        "tail_hold": tail_hold,
        "voiceover_wav": str(voiceover_full),
        "final_mix_wav": str(final_mix),
        "segments": segments,
    }
    (adir / "timings.json").write_text(json.dumps(timings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return timings


def main() -> int:
    parser = argparse.ArgumentParser(description="Build PT-BR Shorts audio with phonetics and question pacing")
    parser.add_argument("targets", nargs="*", help="Slugs or day keys to build (default: all)")
    parser.add_argument("--force", action="store_true", help="Regenerate existing WAV files")
    parser.add_argument("--voice", default=DEFAULT_VOICE)
    parser.add_argument("--engine", default=DEFAULT_ENGINE)
    parser.add_argument("--instruct", default=None)
    parser.add_argument("--question-engine", default=None)
    parser.add_argument("--question-instruct", default=None)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--question-lift", action="store_true", help="Enable optional gentle terminal lift on questions")
    parser.add_argument("--no-question-lift", action="store_true", help="Keep natural voice without terminal lift (default)")
    parser.add_argument("--question-pitch", type=float, default=1.04)
    parser.add_argument("--question-tempo", type=float, default=0.96)
    args = parser.parse_args()

    os.environ["PATH"] = r"D:\Utilitarios\ffmpeg\bin;" + os.environ.get("PATH", "")
    tts = VoiceStudioTTS()
    only = {a.strip() for a in args.targets if a.strip()}
    summary = []
    use_q_lift = bool(args.question_lift and not args.no_question_lift)
    try:
        for spec in SHORTS_6DAYS:
            if only and spec["slug"] not in only and spec["day_key"] not in only:
                continue
            t = build_short_audio(
                spec,
                tts,
                voice=args.voice,
                engine=args.engine,
                instruct=args.instruct,
                question_engine=args.question_engine,
                question_instruct=args.question_instruct,
                seed=args.seed,
                force=args.force,
                question_lift=use_q_lift,
                question_pitch=args.question_pitch,
                question_tempo=args.question_tempo,
            )
            summary.append({"slug": spec["slug"], "duration": t["total_duration"]})
    finally:
        fl = flush_memory()
        print("VoiceStudio VRAM flush:", fl, flush=True)

    print("AUDIO BATCH SUMMARY:", json.dumps(summary, indent=2, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
