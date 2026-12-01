"""Dados do episodio `short_top5_semana` — Top 5 da Semana (23–29/11/2026) — V2.

V2 corrige o feedback do usuario:
  - ABERTURA DEFINE "PESO ABERTO" antes de qualquer nome proprio (publico novo nao sabe o que e);
  - narração continua (um unico take, pausas desenhadas, loudness GLOBAL, sem corte no meio da frase);
  - visual com ANIMAÇÃO LITERAL do mecanismo de cada item (nao só a pagina oficial): MoE, quantização,
    anatomia do GGUF com o payload escondido, Pixel as Code, decomposição em camadas;
  - numeros sempre rotulados e comparados (ficha tecnica + barras), nada de contador solto;
  - duracao folgada: ate 175 s (< 3 min), conforme liberado.

Formato oficial: Short Estendido / Radar (65–175 s)
  GANCHO+DEFINICAO -> NUCLEO CRONOMETRADO (5 itens) -> FECHAMENTO (avatar + CTA + respiro de 2,20 s)
"""

from __future__ import annotations

EPISODE_KEY = "short_top5_semana"
EPISODE_TITLE = "Top 5 da Semana: 4 Pesos Abertos + 1 Alerta de Malware"
VISUAL_FAMILY = "led-press-ticker"
WEEK_LABEL = "23 — 29 NOV 2026"

# --------------------------------------------------------------------------- #
# Narração: cada bloco tem frases; a pausa entre elas é desenhada (sem corte seco)
# --------------------------------------------------------------------------- #
BLOCKS: list[dict] = [
    {
        "id": "seg_01_definicao",
        "sentences": [
            "Peso aberto é um modelo de inteligência artificial com os pesos do treinamento expostos para download.",
            "Você baixa o arquivo, roda na sua própria máquina e não paga por token.",
            "É o oposto do modelo fechado, que só responde por API.",
            "Essa semana teve quatro pesos abertos novos — e, no mesmo canal de download, apareceu malware.",
        ],
        "caption": "Peso aberto = pesos do treinamento expostos: você baixa, roda na sua máquina e não paga por token.",
        "labels": ["PESO ABERTO É O MODELO", "BAIXA E RODA LOCAL", "O OPOSTO: SÓ API", "4 NOVOS + 1 ALERTA"],
        "scenes": ["d0", "d1", "d2", "d3|d3"],
        "avatar": True,
        "mech": "definicao",
    },
    {
        "id": "seg_02_ming",
        "sentences": [
            "No topo da lista, o Ant Group com o Ming Image zero ponto dois Design.",
            "São seis bilhões de parâmetros, licença MIT.",
            "Segundo a avaliação do próprio time, ele já lidera o ranking aberto de texto para imagem.",
            "E o truque dele é separar o design em camadas — personagem, fundo, tipografia — que você edita em vez de refazer do zero.",
        ],
        "caption": "Ant Group · Ming-Image-0.2-Design — 6B, MIT, líder em texto-para-imagem; decompõe o design em camadas editáveis",
        "labels": ["TOP 1: ANT GROUP", "6 B, LICENÇA MIT", "LÍDER EM TEXTO→IMAGEM", "O DESIGN EM CAMADAS|CAMADA EDITÁVEL"],
        "scenes": ["c0", "c1", "c2", "c3|c3"],
        "avatar": False,
        "mech": "camadas",
    },
    {
        "id": "seg_03_ernie",
        "sentences": [
            "Depois, o Baidu com o Ernie cinco ponto cinco Flash Preview.",
            "Apache dois ponto zero, duzentos e oitenta bilhões de parâmetros.",
            "Mas aqui está o truque: ele é um modelo de especialistas.",
            "A cada palavra que você escreve, acordam só catorze dos duzentos e oitenta bilhões — e ainda sobra um milhão de tokens de memória.",
        ],
        "caption": "Baidu · ERNIE-5.5-Flash-Preview — Apache 2.0 · MoE 280B, só 14B ativos por token · 1M de contexto",
        "labels": ["TOP 2: BAIDU", "280 B, APACHE 2.0", "MODELO DE ESPECIALISTAS", "14 DE 280 ACORDAM|1 M DE MEMÓRIA"],
        "scenes": ["m0", "m1", "m2", "m3|m3"],
        "avatar": False,
        "mech": "moe",
    },
    {
        "id": "seg_04_wemm",
        "sentences": [
            "Em seguida, a Tencent.",
            "O Wem Écom entende imagem, texto e vídeo para e-commerce, com trinta e cinco bilhões de parâmetros em Apache dois pontozero.",
            "E vem quantizado: o arquivo sai bem menor e roda direto no seu notebook, no Lâma Point C — sem servidor e sem assinatura.",
        ],
        "caption": "Tencent/WeChat · WeMM-Ecom-35B-A3B (GGUF) — multimodal, Apache 2.0, quantizado para rodar local",
        "labels": ["TOP 3: TENCENT", "IMAGEM, TEXTO E VÍDEO", "FP32 → Q4_K_M|RODA NO NOTEBOOK"],
        "scenes": ["q0", "q1", "q2|q3"],
        "avatar": False,
        "mech": "quantizacao",
    },
    {
        "id": "seg_05_nemotron",
        "sentences": [
            "E a Nvidia, com o Nemotron Labs Image: trinta e três bilhões de parâmetros, abertos no dia vinte e seis de novembro.",
            "A ideia dele é legal: em vez de só entregar a imagem pronta, expõe cada parte como código.",
            "Você pega o resultado, muda uma peça e continua.",
        ],
        "caption": "NVIDIA · Nemotron-Labs-Image-30B-A3B — 33B abertos · \"Pixel as Code\": cada parte da imagem vira código editável",
        "labels": ["TOP 4: NVIDIA", "PIXEL COMO CÓDIGO", "VOCÊ EDITA E CONTINUA"],
        "scenes": ["p0|p0", "p1|p2", "p2"],
        "avatar": False,
        "mech": "pixelcode",
    },
    {
        "id": "seg_06_alerta",
        "sentences": [
            "Agora, o item que exige atenção.",
            "Uma varredura em três vírgula dois milhões de repositórios públicos no Hugging Face encontrou cinco modelos maliciosos.",
            "E não é modelo ruim: é um arquivo com um programa de acesso remoto escondido.",
            "A técnica é cruel — o malware fica colado depois do último tensor, num trecho que o carregador nunca lê.",
            "E o chat template é armado para o próprio modelo pedir, em toda resposta, que você rode um comando no PowerShell.",
            "A boa notícia: o Gê Gê U Êfe Rádar detecta o template envenenado, acha os bytes escondidos e reconstrói o arquivo limpo, sem executar nada.",
        ],
        "caption": "ALERTA — varredura de 3,27M repositórios: 5 GGUF maliciosos, 2.428 downloads; RAT escondido após o último tensor",
        "labels": [
            "ALERTA DE SEGURANÇA",
            "VARREDURA EM 3,27 M REPOS|5 MALICIOSOS ACHADOS",
            "É UM RAT ESCONDIDO",
            "DEPOIS DO ÚLTIMO TENSOR|O CARREGADOR NEM LÊ",
            "O MODELO PEDE O COMANDO|O TEMPLATE É A ARMA",
            "GGUF-RADAR REFORMA|DETECTA E RECONSTRÓI",
        ],
        "scenes": ["g0", "g1|g1", "g2", "g2|g3", "g3|g3", "g4|g5"],
        "avatar": False,
        "mech": "gguf",
    },
    {
        "id": "seg_07_fechamento",
        "sentences": [
            "Os links de tudo isso estão na descrição, inclusive o Gê Gê U Êfe Rádar.",
            "E você: qual desses pesos abertos você vai testar primeiro no seu computador?",
        ],
        "caption": "Todos os links oficiais estão na descrição. E você, qual peso aberto vai testar primeiro?",
        "labels": ["LINKS NA DESCRIÇÃO", "QUAL VOCÊ TESTA?"],
        "avatar": True,
        "mech": None,
    },
]

# --------------------------------------------------------------------------- #
# Itens do Top 5 (dados verificados + recorte oficial + logo oficial + numeros)
# --------------------------------------------------------------------------- #
ITEMS: list[dict] = [
    {
        "pos": "01",
        "key": "ming",
        "name": "Ming-Image-0.2-Design",
        "org": "Ant Group",
        "license": "MIT",
        "logo": "logo_antgroup.png",
        "card": "card_ming.png",
        "hdr": "hdr_ming.png",
        "url": "huggingface.co/inclusionAI/Ming-Image-0.2-Design",
        "stat": {"label": "DOWNLOADS EM 30 DIAS", "value": 923},
        "specs": [("PARÂMETROS", "6 B"), ("LICENÇA", "MIT"), ("TIPO", "TEXTO→IMAGEM")],
        "accent": "#38BDF8",
        "mech": "camadas",
        "lede": "SEIS BILHÕES DE PARÂMETROS, LICENÇA MIT",
        "mech_title": "O DESIGN VIRA CAMADAS QUE VOCÊ EDITA",
        "note": "avaliação do time: líder entre os modelos abertos de texto para imagem",
        "hl_box": (8, 12, 380, 28),
    },
    {
        "pos": "02",
        "key": "ernie",
        "name": "ERNIE-5.5-Flash-Preview",
        "org": "Baidu",
        "license": "APACHE 2.0",
        "logo": "logo_baidu.png",
        "card": "card_ernie.png",
        "hdr": "hdr_ernie.png",
        "url": "huggingface.co/baidu/ERNIE-5.5-Flash-Preview",
        "stat": {"label": "DOWNLOADS EM 30 DIAS", "value": 4711},
        "specs": [("TOTAL", "280 B"), ("ATIVOS POR TOKEN", "14 B"), ("CONTEXTO", "1 M TOKENS")],
        "accent": "#C084FC",
        "mech": "moe",
        "lede": "ESPECIALISTAS: SÓ 14 B ATIVOS POR TOKEN",
        "mech_title": "CADA PALAVRA ACORDA 14 DOS 280 BILHÕES",
        "note": "MoE: um terço do tamanho ativo, na mesma qualidade",
        "hl_box": (8, 12, 430, 28),
    },
    {
        "pos": "03",
        "key": "wemm",
        "name": "WeMM-Ecom-35B-A3B (GGUF)",
        "org": "Tencent / WeChat",
        "license": "APACHE 2.0",
        "logo": "logo_tencent.png",
        "card": "card_wemm.png",
        "hdr": "hdr_wemm.png",
        "url": "huggingface.co/tencent/WeMM-Ecom-35B-A3B-GGUF",
        "stat": {"label": "DOWNLOADS EM 30 DIAS", "value": 17317},
        "specs": [("PARÂMETROS", "35 B MOE"), ("FORMATO", "Q4_K_M"), ("RODADA", "LOCAL")],
        "accent": "#34D399",
        "mech": "quantizacao",
        "lede": "IMAGEM, TEXTO E VÍDEO PARA E-COMMERCE",
        "mech_title": "QUANTIZADO PARA RODAR NO SEU NOTEBOOK",
        "note": "GGUF quantizado: mesmo modelo, arquivo 4x menor, sem servidor",
        "hl_box": (8, 12, 470, 28),
    },
    {
        "pos": "04",
        "key": "nemotron",
        "name": "Nemotron-Labs-Image-30B-A3B",
        "org": "NVIDIA",
        "license": "NVIDIA LICENSE",
        "logo": "logo_nvidia.png",
        "card": "card_nemotron.png",
        "hdr": "hdr_nemotron.png",
        "url": "huggingface.co/nvidia/Nemotron-Labs-Image-30B-A3B",
        "stat": {"label": "DOWNLOADS EM 30 DIAS", "value": 2331},
        "specs": [("PARÂMETROS", "33 B"), ("ABERTO EM", "26/11"), ("MODO", "PIXEL AS CODE")],
        "accent": "#A3E635",
        "mech": "pixelcode",
        "lede": "CADA PARTE DA IMAGEM VIRA CÓDIGO",
        "mech_title": "A IMAGEM VIRA CÓDIGO EDITÁVEL",
        "note": "\"Pixel as Code\": você muda uma peça e continua",
        "hl_box": (8, 12, 470, 28),
    },
    {
        "pos": "05",
        "key": "radar",
        "name": "GGUF maliciosos no Hugging Face",
        "org": "Malspark (scan) · Root0ne/gguf-radar",
        "license": "ALERTA",
        "logo": "logo_github.png",
        "card": "card_radar.png",
        "hdr": "hdr_radar.png",
        "url": "github.com/Root0ne/gguf-radar",
        "stat": {"label": "DOWNLOADS DOS 5 MALICIOSOS", "value": 2428},
        "specs": [("REPOS VARRIDOS", "3,27 M"), ("MODELOS MALICIOSOS", "5"), ("FERRAMENTA", "gguf-radar · MIT")],
        "accent": "#F59E0B",
        "mech": "gguf",
        "lede": "UM PROGRAMA DE ACESSO REMOTO ESCONDIDO NO ARQUIVO",
        "mech_title": "ANATOMIA DE UM GGUF INFECTADO",
        "note": "o malware fica depois do último tensor — trecho que o carregador nunca lê",
        "hl_box": (8, 14, 300, 26),
        "alert": True,
    },
]

# Links oficiais que entram na descricao do YouTube
OFFICIAL_LINKS: list[str] = [
    "https://huggingface.co/inclusionAI/Ming-Image-0.2-Design",
    "https://huggingface.co/baidu/ERNIE-5.5-Flash-Preview",
    "https://huggingface.co/tencent/WeMM-Ecom-35B-A3B-GGUF",
    "https://huggingface.co/nvidia/Nemotron-Labs-Image-30B-A3B",
    "https://malspark.com/blog/malicious-gguf-models-hugging-face/",
    "https://github.com/Root0ne/gguf-radar",
]

CTA_QUESTION = "Qual desses pesos abertos você vai testar primeiro?"

# Pausas desenhadas (s) depois de cada frase do ultimo bloco, e depois de cada bloco
SENTENCE_PAUSE_S = {
    "Peso aberto é um modelo de inteligência artificial com os pesos do treinamento expostos para download.": 0.26,
    "Você baixa o arquivo, roda na sua própria máquina e não paga por token.": 0.26,
    "É o oposto do modelo fechado, que só responde por API.": 0.30,
}
BLOCK_PAUSE_S = 0.34   # entre blocos (grade de cena), sem cortar frase
FINAL_BREATH_S = 2.20  # respiro pos-CTA
PRE_QUESTION_PAUSE_S = 0.40
