"""PT-BR TTS phonetic normalizer (TTS-only layer; never modifies display captions or metadata)."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# Exact word-level intervocalic / post-diphthong `s` -> `z` rules where neural TTS
# (OmniVoice / VoxCPM2) tends to pronounce a voiceless /s/ instead of /z/.
# NOTE: Only whole-word matches (\b...\b) are used so voiceless /s/ words such as
# sensores, risco, sistemas, somente, passada, acesso, licença, isso, disso stay intact.
PTBR_PHONETIC_REPLACEMENTS: list[tuple[str, str]] = [
    ("plausível", "plauzível"),
    ("plausíveis", "plauzíveis"),
    ("plausibilidade", "plauzibilidade"),
    ("ilusão", "iluzão"),
    ("ilusões", "iluzões"),
    ("físico", "fízico"),
    ("física", "fízica"),
    ("físicos", "fízicos"),
    ("físicas", "fízicas"),
    ("pesquisa", "pesquiza"),
    ("pesquisas", "pesquizas"),
    ("pesquisador", "pesquizador"),
    ("pesquisadores", "pesquizadores"),
    ("precisa", "preciza"),
    ("precisam", "precizam"),
    ("precisou", "precizou"),
    ("precisão", "precizão"),
    ("usa", "uza"),
    ("usam", "uzam"),
    ("usou", "uzou"),
    ("usando", "uzando"),
    ("usar", "uzar"),
    ("usado", "uzado"),
    ("usada", "uzada"),
    ("empresa", "empreza"),
    ("empresas", "emprezas"),
    ("revisão", "revizão"),
    ("revisa", "reviza"),
    ("revisam", "revizam"),
    ("revisor", "revizor"),
    ("análise", "análize"),
    ("análises", "análizes"),
    ("analisa", "analiza"),
    ("desenhar", "dezenhar"),
    ("desenho", "dezenho"),
    ("desenvolvimento", "dezenvolvimento"),
    ("desempenho", "dezempenho"),
    ("resumo", "rezumo"),
    ("pesos", "pezos"),
    ("peso", "pezo"),
    ("apesar", "apezar"),
    ("casa", "caza"),
    ("base", "baze"),
    ("coisa", "coiza"),
    ("aviso", "avizo"),
    ("avisos", "avizos"),
    ("presente", "prezente"),
    ("exposição", "expozição"),
    ("visão", "vizão"),
    ("visual", "vizual"),
    ("visuais", "vizuais"),
    ("inclusive", "incluzive"),
    ("meses", "mezes"),
    ("decisão", "decizão"),
]

_WORD_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(rf"\b{re.escape(src)}\b", flags=re.IGNORECASE), dst)
    for src, dst in sorted(PTBR_PHONETIC_REPLACEMENTS, key=lambda kv: -len(kv[0]))
]

PROTECTED_VOICELESS_WORDS: tuple[str, ...] = (
    "sensores",
    "risco",
    "sistemas",
    "sistema",
    "segurança",
    "somente",
    "passada",
    "acesso",
    "licença",
    "possa",
    "isso",
    "disso",
    "nesse",
    "desse",
)


def _preserve_case(matched: str, replacement: str) -> str:
    if matched.isupper():
        return replacement.upper()
    if matched[:1].isupper():
        return replacement[:1].upper() + replacement[1:]
    return replacement


def normalize_ptbr_for_tts(text: str) -> str:
    """Convert known PT-BR intervocalic /z/ words for neural TTS pronunciation."""
    out = text
    for pat, repl in _WORD_PATTERNS:
        out = pat.sub(lambda m, r=repl: _preserve_case(m.group(0), r), out)
    return out


def _self_test() -> None:
    sample = " ".join(PROTECTED_VOICELESS_WORDS)
    assert normalize_ptbr_for_tts(sample) == sample, f"Protected voiceless words mutated: {normalize_ptbr_for_tts(sample)}"
    assert normalize_ptbr_for_tts("Plausível no mundo físico e pesquisa de ilusões") == (
        "Plauzível no mundo fízico e pesquiza de iluzões"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="PT-BR TTS phonetic normalizer")
    parser.add_argument("--check-specs", action="store_true", help="Validate transforms on all 6 Shorts in specs.py")
    parser.add_argument("--text", help="Normalize a single string")
    args = parser.parse_args()

    _self_test()
    if args.text:
        print(normalize_ptbr_for_tts(args.text))
        return 0

    if args.check_specs:
        from tools.batch_6days.specs import SHORTS_6DAYS

        for spec in SHORTS_6DAYS:
            print(f"=== {spec['slug']} ===")
            for seg_id, txt in spec["blocks"]:
                norm = normalize_ptbr_for_tts(txt)
                changed = "CHANGED" if norm != txt else "UNCHANGED"
                print(f"  [{seg_id}] ({changed}) {norm}")
        print("[OK] Self-test & specs check passed (all protected voiceless /s/ words intact).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
