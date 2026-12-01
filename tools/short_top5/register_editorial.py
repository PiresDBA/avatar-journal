"""Registra o episodio `short_top5_semana` na memoria editorial (Editor-Chefe).

Cria o item principal do episodio + os 5 itens de topico e aplica o ciclo de vida
(pesquisado -> selecionado -> aprovado -> roteirizado -> produzido) com auditoria
imutavel em `state_transitions`.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.editorial.memory_store import EditorialMemoryStore  # noqa: E402
from tools.short_top5.episode import ITEMS, OFFICIAL_LINKS  # noqa: E402

EPISODE_TITLE = "Top 5 da Semana: 4 Pesos Abertos + 1 Alerta de Malware"
EPISODE_SLUG = "top-5-semana-pesos-abertos-alerta-gguf"

VISUAL_BRIEF = {
    "family": "led-press-ticker",
    "metafora": "placar de LED / grafica de jornal — ranking de placar com tipografia condensada, relogio do nucleo e barra de 5 segmentos",
    "motores": ["hyperframes-html", "gsap", "dom+css-3d-transform", "avatar-v17c-musetalk"],
    "referencias_opus5": [],
    "referencias_lemo_opuscar": ["dark-keynote", "news-package"],
    "referencias_openmontage": [],
    "ativos_reais": [
        "recorte oficial HF (inclusionAI/Ming-Image-0.2-Design)",
        "recorte oficial HF (baidu/ERNIE-5.5-Flash-Preview)",
        "recorte oficial HF (tencent/WeMM-Ecom-35B-A3B-GGUF)",
        "recorte oficial HF (nvidia/Nemotron-Labs-Image-30B-A3B)",
        "recorte oficial GitHub (Root0ne/gguf-radar)",
        "logos oficiais (Ant Group, Baidu/ERNIE, Tencent, NVIDIA, GitHub)",
    ],
    "audio": "VoiceStudio OmniVoice (voz clonada Ale-empolgado-15s), sem pitch-shift agressivo, respiro pos-CTA de 2,20 s",
    "avatar": "V17C MuseTalk 1.5, pool expressivo avatar_04, faixa 1080x432 (768x432 centralizado), so na abertura (0-5,86 s) e no fechamento (78,13-87,62 s)",
    "contraste": "WCAG AAA (>= 7:1) validado no hyperframes check",
}

FACTS_MAIN = [
    {"id": "f1", "text": "Ming-Image-0.2-Design (inclusionAI/Ant Group): 6B, licenca MIT, criado em 25/11/2026, leader em text-to-image open-weight (avaliacao do time)",
     "source": "https://huggingface.co/api/models/inclusionAI/Ming-Image-0.2-Design"},
    {"id": "f2", "text": "ERNIE-5.5-Flash-Preview (Baidu): Apache 2.0, MoE 280B (14B ativos/token), contexto de 1M, 4.711 downloads/30d, criado em 23/11/2026",
     "source": "https://huggingface.co/api/models/baidu/ERNIE-5.5-Flash-Preview"},
    {"id": "f3", "text": "WeMM-Ecom-35B-A3B-GGUF (Tencent/WeChat Vision): Apache 2.0, 35B MoE qwen35moe, Q4_K_M + projetor F16 multimodal, 17.317 downloads/30d",
     "source": "https://huggingface.co/api/models/tencent/WeMM-Ecom-35B-A3B-GGUF"},
    {"id": "f4", "text": "Nemotron-Labs-Image-30B-A3B (NVIDIA): 33B params, pesos abertos em 26/11/2026, framework agentic Pixel as Code, 2.331 downloads/30d",
     "source": "https://huggingface.co/api/models/nvidia/Nemotron-Labs-Image-30B-A3B"},
    {"id": "f5", "text": "Varredura Malspark (27/11/2026): 3.273.389 repositórios publicos, 5 GGUF maliciosos ainda online, 2.428 downloads; RAT Windows 'ollie' apos o ultimo tensor + chat template envenenado (campanhas Mir2k e timdedid); gguf-radar (Root0ne) detecta e reconstroi o GGUF limpo sem executar",
     "source": OFFICIAL_LINKS[4]},
]


def main() -> int:
    store = EditorialMemoryStore()

    item = store.upsert_item(
        slug=EPISODE_SLUG,
        title=EPISODE_TITLE,
        summary=(
            "Weekly roundup (23-29/11/2026): quatro pesos abertos Lanados (Ming-Image-0.2-Design, "
            "ERNIE-5.5-Flash-Preview, WeMM-Ecom-35B-A3B GGUF, Nemotron-Labs-Image-30B-A3B) "
            "e um alerta de malware em modelos GGUF locais (2.428 downloads em 5 repos maliciosos). "
            "Formato Short Estendido 87,62 s."
        ),
        program="domingo",
        category="Radar Semanal / Top 5",
        primary_source="huggingface+github+malspark",
        source_url=OFFICIAL_LINKS[0],
        entities=[
            "inclusionAI/Ming-Image-0.2-Design", "baidu/ERNIE-5.5-Flash-Preview",
            "tencent/WeMM-Ecom-35B-A3B", "nvidia/Nemotron-Labs-Image-30B-A3B",
            "Root0ne/gguf-radar",
        ],
        keywords=["top-5", "pesos-abertos", "open-weight", "gguf", "malware", "ragar-semanal"],
        facts=FACTS_MAIN,
        verification={
            "method": "HTTP_check_primary_sources",
            "checked_at": "2026-11-29",
            "sources": OFFICIAL_LINKS,
            "single_source_items": ["f5 (malspark + indicador do proprio autor)"],
            "notes": "Numeros lidos da API oficial do Hugging Face em 29/11/2026; contagens de download sao de 30 dias.",
        },
        maturity="verified_primary",
        novelty_score=0.62,
        visual_brief=VISUAL_BRIEF,
        initial_state="pesquisado",
        actor="editor-chefe",
        reason="Pesquisa da semana (radar de criadores + Fontes primarias)",
    )
    iid = item["id"]
    print(f"[item] #{iid} {EPISODE_TITLE}")

    for to_state, reason in [
        ("selecionado", "Top 5 com 4 pesos abertos + 1 alerta verificados na fonte primaria"),
        ("aprovado", "Aprovado pelo usuario: instrucao 'produzir o short_top5_semana de ponta a ponta' (29/11/2026)"),
        ("roteirizado", "Roteiro em 7 blocos (gancho + 5 itens + CTA), 87,62 s, audio locucado"),
    ]:
        store.transition(iid, to_state, reason=reason, actor="assistant")
        print(f"[state] {iid} -> {to_state}")

    # itens de topico (registrados como entities do episodio)
    for spec in ITEMS:
        titem = store.upsert_item(
            slug=f"top5-2026-11-{spec['key']}",
            title=f"{spec['name']} ({spec['org']})",
            summary=f"Top 5 da semana 23-29/11/2026 — {spec['tag']}",
            program="domingo",
            category="Top 5 da Semana",
            primary_source="huggingface" if spec["key"] != "radar" else "github+malspark",
            source_url=spec["url"],
            entities=[spec["name"], spec["org"]],
            keywords=[spec["key"], spec["license"].lower()],
            maturity="verified_primary",
            novelty_score=0.55,
            initial_state="selecionado",
            actor="editor-chefe",
            reason="Item do Top 5 da semana (verificado em 29/11/2026)",
        )
        print(f"[topic] #{titem['id']} {spec['name']}")

    print(f"[OK] episode #{iid} registrado com {len(ITEMS)} itens de topico")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
