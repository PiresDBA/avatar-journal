> [!WARNING]
> **DOCUMENTO HISTÓRICO (LEGADO V1/V2.3 — DESCONTINUADO):** Os comandos com `Wav2Lip`, `LivePortrait`, `VoiceCraft :8090` e `avatar_plan.json` 18s abaixo são legado histórico. O pipeline oficial vigente usa **MuseTalk 1.5 (V17C `D:\Utilitarios\gerador-avatar\generate_avatar.py`, zero Wav2Lip) + Pool `1080×432` + `voicestudio.exe` + `tools/editorial_chief.py` + HyperFrames `--strict`**, documentado em [../AGENTS.md](../AGENTS.md) e [ANIMATION_CONTRACT.md](ANIMATION_CONTRACT.md).

# HOWTO — operar e diagnosticar

## Pré-requisitos

| Recurso | Caminho / porta | Observação |
|---|---|---|
| Wav2Lip | `D:\Utilitarios\Wav2Lip` | `checkpoints/wav2lip_gan.pth`, `inference.py` |
| Python p/ Wav2Lip | `D:\Comfy\ComfyUI\venv\Scripts\python.exe` | torch 2.6 + CUDA |
| LivePortrait | `D:\Utilitarios\LivePortrait` | `pretrained_weights/` completo (human + insightface) |
| ffmpeg | no `PATH` | o Wav2Lip chama `ffmpeg` para muxar |
| VoiceStudio | `http://127.0.0.1:3900` | opcional; `/health` deve reportar `cuda` |
| VoiceCraft (ponte) | `http://127.0.0.1:8090` | opcional |

Os caminhos podem ser trocados por flag (`--wav2lip-dir`, `--liveportrait-dir`,
`--lp-python`, `--python`, `--ffmpeg`) ou por variável de ambiente
(`WAV2LIP_DIR`, `LIVEPORTRAIT_DIR`).

## Ordem de execução

### Modo rápido a partir do `pauta.json` (skill `jornalismo-ia-shorts-pro`)

```bash
# Simular todo o fluxo (valida pauta.json, fatia blocos <= 6s, faz lint de tags)
python tools/run_short.py \
    --pauta project/pauta.example.json --short short_01 \
    --project ./project --avatar-dir "D:/PROJETOS-IA/AVATAR" --dry-run

# Rodar ponta-a-ponta (voz -> slot -> Wav2Lip -> LivePortrait -> gates -> render -> auditoria)
python tools/run_short.py \
    --pauta output/YYYY-MM-DD/pauta.json --short short_01 \
    --project ./project --avatar-dir "D:/PROJETOS-IA/AVATAR" --voice Ale-empolgado --audit
```

### Passo a passo manual

```bash
# 0) plano: copie o exemplo e edite
mkdir -p project/artifacts
cp project/avatar_plan.example.json project/artifacts/avatar_plan.json

# 1) voz clonada (VoiceStudio direto; cai para Piper se falhar)
python tools/voice_craft_tts.py --project ./project --scene 1 --voice Ale-empolgado

# 2) montagem dos segmentos declarados no plano
python tools/avatar_slot.py --project ./project \
    --avatar-dir "D:/PROJETOS-IA/AVATAR" --plan project/artifacts/avatar_plan.json

# 3) movimento (Wav2Lip) — 1 processo por bloco
python tools/avatar_lipsync.py --project ./project --apply

# 4) pixels (LivePortrait + composite só-da-boca) — 1 processo por bloco
python tools/avatar_liveportrait.py --project ./project --apply     --driving-multiplier 0.7 --drive-shift-frames 5

# 5) gates + render
cd project/hyperframes
npx hyperframes lint --json
npx hyperframes validate --json
npx hyperframes inspect --json
npx hyperframes render --strict
```

Reexecutar só um bloco:

```bash
python tools/avatar_liveportrait.py --project ./project \
    --only seg_2_headline_split --force --apply
```

Simular sem rodar GPU:

```bash
python tools/avatar_liveportrait.py --project ./project --dry-run
python tools/avatar_lipsync.py --project ./project --dry-run
```

## Calibração (diagnóstico, não auto-tuner)

```bash
python tools/calibrate_lipsync.py --project ./project --dry-run   # mede e planeja
python tools/calibrate_lipsync.py --project ./project --only seg_4_data_split_point --force
```

Ele mede atraso por onsets de palavra e abertura vs. a fonte e imprime o que mudaria. **Não use
como piloto automático**: nos testes, os offsets variaram −120…+173 ms entre blocos vizinhos e as
correções saturaram. Os valores de produção são fixos: `--drive-shift-frames 5`
`--driving-multiplier 0.7`.

## Expressividade da voz (tags)

A narração vai para o motor de TTS **verbatim**: tudo entre `[...]` chega ao modelo. O que cada
motor realmente renderiza:

| Você quer | Tag / controle | Motor |
|---|---|---|
| pausa | `[pause]`, `[pause 500ms]`, `[pause 1.5s]` | todos |
| ênfase / ritmo | `[slow]…[/slow]`, `[fast]`, `[emphasis]`, `[spell]` | todos |
| risada / suspiro | `[laughter]`, `[sigh]` | motor padrão (VoiceStudio), CosyVoice 3 |
| **inspiração audível** | `[breath]` | **só CosyVoice 3** (opt-in) |
| sussurro | `--style whisper` | motor padrão |
| emoção | `[emotion:…]` (audiobook/stories) | só IndexTTS2 / CosyVoice 3 / VoxCPM2 |
| pausa entre parágrafos | `--paragraph-gap-ms 700` | todos |
| repetir a mesma take | `--seed 12345` | motor padrão e opt-in |
| manter silêncios (onde moram as respirações) | `--keep-silences` (`postprocess_output=false`) | motor padrão |

Tag fora do motor ativo **não é removida**: o modelo lê em voz alta. Valide sempre antes:

```bash
python tools/voice_craft_tts.py --text "[pause 400ms] Alerta dev: [laughter] duas viradas." --lint-tags
# JSON com tags, unsupported e warnings
```

Sem CosyVoice 3 instalado, o caminho para respiração natural é o "coaxar": referência de clipe
com respirações reais, frases curtas + `[pause 300ms]`, `--keep-silences` e
`--class-temperature 0.3–0.7` para variar takes; quando um take respirar bem, fixe `--seed`.

## Catálogo de erros e o que fazer

### “O rosto fica liso/plástico quando fala e nítido quando cala”

O bloco ainda está usando `assets/avatar/lipsync/…`. Rode
`avatar_liveportrait.py --force --apply` para aquele bloco e re-renderize.
Confirme no `index.html` que o `<video>` aponta para `assets/avatar/liveportrait/…`.

### “A boca continua mexendo depois que ele para de falar”

Wav2Lip não fecha a boca em silêncio. O bloco precisa terminar junto da última palavra e dar
lugar a um segmento `lip_sync: false` com o hold neutro (`seg_8_closed_hold`). Ajuste `end` do
bloco de fala para o fim real da locução (medido com `silencedetect` ou pelos timestamps das
palavras em `captions_words.json`).

### “A boca abre demais / caretas”

`--driving-multiplier 0.8~0.9`. Não mexa na voz nem no texto para “corrigir” isso — o áudio
está certo, o exagero vem da transferência de expressão. `--animation-region lip` (padrão) já é
a opção mais conservadora; `exp` piora.

### “O vídeo ficou com ghost / rosto duplicado”

Acontece ao fazer crossfade entre **takes diferentes**. Use dissolve curto (≤ 0,12 s) ou corte
seco. O hold final evita ghost porque o frame é realinhado por pad/crop ao mesmo take.

### “LivePortrait falhou com UnicodeEncodeError / charmap”

Ambiente sem UTF-8. O driver já exporta `PYTHONIOENCODING=utf-8` e `PYTHONUTF8=1`; se rodar
manualmente, exporte antes.

### “Not enough free VRAM”

Feche o que estiver ocupando GPU ou derrube o modelo do VoiceStudio
(`POST /system/flush-memory?unload_model=true`). O guard aborta o bloco e o plano mantém o
clipe anterior (fallback determinístico) — nunca gera vídeo quebrado.

### “Wav2Lip falhou com FileNotFoundError (WinError 2)”

Ele chama `ffmpeg` no momento de muxar. Garanta `D:\Utilitarios\ffmpeg\bin` no `PATH` do
processo filho (o driver já injeta a pasta do ffmpeg resolvido).

## Como comparar motores (A/B)

```bash
# driving alternativo: qualquer clipe com movimento labial sincronizado
python tools/avatar_liveportrait.py --project ./project \
    --only seg_2_headline_split --animation-region exp --driving-multiplier 0.85 \
    --force --out-dir project/hyperframes/assets/avatar/lp_ab
```

Extraia frames e compare lado a lado (mesmo instante, mesma ROI):

```bash
ffmpeg -ss 1.2 -i <clipe>.mp4 -frames:v 1 frame.png
```

## Checklist antes de publicar

- [ ] `avatar_plan.json` com todos os blocos de fala dentro de `speech_blocks`
- [ ] `index.html` apontando para `assets/avatar/liveportrait/…`
- [ ] último frame com boca fechada (QA em ~0,05 s antes do fim)
- [ ] gates 0/0/0 e `render --strict` completo
- [ ] `ffprobe`: 1080×1920, h264, AAC 48 kHz, duração exata
- [ ] `render_report.json` e `final_review.json` atualizados com o md5/tamanho novos
- [ ] nada gerado foi adicionado ao Git (`git status` limpo de mídia/relatórios)

## Publicação nas 4 redes (ordem, comandos e armadilhas)

Ordem obrigatória: **YouTube → Instagram → TikTok → X** (a ordem está no `AGENTS.md` § 5 e
existe porque o Short do YouTube vira o link usado nas outras três).

```powershell
# 1) YouTube (API v3; grava data/published_history.json)
$py = 'C:\Docling\venv\Scripts\python.exe'
& $py tools\youtube_publish.py --video output\<ep>\final_<ep>.mp4 `
    --title "<titulo>" --description-file output\<ep>\youtube_description.txt `
    --tags "<tags>" --privacy public --category-id 28 --record-history

# 2) Bundle social (legendas IG/TikTok/X + corte <=140 s para o X)
& $py tools\social_publish.py prepare --video output\<ep>\final_<ep>.mp4 `
    --title "<titulo>" --description-file output\<ep>\youtube_description.txt `
    --tags "<tags>" --youtube-url https://youtu.be/<YT_ID> --auto-trim-x `
    --out output\<ep>\social_bundle.json

# 3) Instagram: normaliza com ffmpeg (30 fps CFR, GOP 60, AAC 48k, +faststart)
& 'D:\Utilitarios\ffmpeg7\bin\ffmpeg.exe' -y -i output\<ep>\final_<ep>.mp4 -c:v h264_nvenc -rc vbr -cq 24 `
    -g 60 -c:a aac -ar 48000 -ac 2 -movflags +faststart output\<ep>\final_<ep>_ig_reel.mp4
# depois publique com URL HTTPS publica (litterbox, ou asset de release do GitHub no fallback)
& $py tools\social_publish.py publish-ig --video-url "<URL publica do _ig_reel.mp4>" `
    --bundle output\<ep>\social_bundle.json

# 4) TikTok e 5) X: BrowserOS neo (MCP 127.0.0.1:9210) — args sempre por arquivo
& $py qa\neo.py navigate "@qa/a1.json"     # {"action":"url","page":2,"url":"https://www.tiktok.com/tiktokstudio/upload"}
& $py qa\neo.py act "@qa/a2.json"          # upload do MP4, depois fill da descrição, depois click em Publicar
& $py qa\neo.py act "@qa/a3.json"          # X: file chooser -> texto -> Post

# 6) Registro + editorial
& $py tools\social_publish.py record --video-id <YT_ID> --platform tiktok --post-url "<url>"
& $py tools\editorial_chief.py transition --item-id <id> --to publicado --video-id <YT_ID> --reason "..."
& $py tools\editorial_chief.py insight --category distribution --summary "..." --action-rule "..."
```

O que já deu errado (e a correção):

| Sintoma | Causa | Correção |
|---|---|---|
| Instagram `400`/`500` ao buscar a URL do vídeo | `litterbox.catbox.moe` fora do ar | staging como asset de release pública (`gh release create temp-ig-stage ...`), publicar com `--video-url`, **apagar o release** depois |
| TikTok publica **sem legenda** | a descrição é Draft.js e `act kind="type"` não grava | usar `act kind="fill"` com o texto inteiro (≤ 2.200 ch) e conferir |
| TikTok aparece como “Somente eu” | estado inicial do Studio | aguardar o processamento e trocar para “Todos”; reabrir `/tiktokstudio/content` e confirmar |
| X recusa o vídeo | arquivo > 140 s | `social_publish.py prepare --auto-trim-x` e conferir `duration` do MP4 |
| X “parece” ter falhado | redirect para `x.com/i/premium_sign_up` | é promoção; confirmar pelo toast “Your post was sent.” e pelo `<video>` com `readyState === 4` |
| `neo.py` recusa `page` | `page` é `u32` | passar inteiro (`"page":2`), nunca `"2"` |
| `navigate` com `action:"load"` | enum não tem `load` | usar `"url"` |
| `evaluate_in_page` devolve `undefined` | código sem `return` | sempre `return <valor>;` |

No fim: `git status` limpo (mídia é ignorada), `graphify update .` e o grupo de abas do neo fechado.

## Custos e tempo (GTX 1060)

| Etapa | Tempo aproximado |
|---|---|
| Wav2Lip por bloco (2–3,5 s) | 1,5–3 min |
| LivePortrait por bloco (2–3,5 s) | 2,5–3,2 min |
| Render HyperFrames 18 s | 5–7 min |

Tudo local: custo monetário **US$ 0,00**.
