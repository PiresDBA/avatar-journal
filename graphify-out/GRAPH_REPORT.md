# Graph Report - avatar-journal  (2026-12-01)

## Corpus Check
- 171 files · ~205,701 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 2, .db 1)

## Summary
- 1757 nodes · 3620 edges · 135 communities (110 shown, 25 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 93 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e5084c77`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- voicestudio_tts.py
- calibrate_lipsync.py
- BaseTool
- avatar_lipsync.py
- Auditoria de sincronia e nitidez
- numpy
- pathlib
- pauta_to_plan.py
- HOWTO — operar e diagnosticar
- jornalismo-ia-shorts-pro (Unificada ao `avatar-journal`)
- Arquitetura e decisões
- editorial_memory.py
- avatar_slot.py
- DESIGN.md — Boletim IA Dev (Protótipo 18s · 9:16)
- base_tool.py
- EditorialMemoryStore
- howto_magi2/build_audio.py
- avatar-journal
- build_short_06_world_models.py
- Manual — boletim com avatar falante (PT-BR)
- Guardrails de Produção — `avatar-journal` (Windows · GTX 1060 6 GB)
- render.mjs
- Catálogo de erros e o que fazer
- os
- build_short_02_visual_reasoning.py
- build_short_03_batalha_local.py
- build_short_04_anthropic_scion.py
- build_short_05_lado_b_mcp.py
- fact_checker.py
- short_top5/build_hyperframes.py
- _cache_execute
- .run_command
- P
- json
- character.js
- animation-map.mjs
- contrast-report.mjs
- HyperFrames
- catalog.md
- creator_radar.py
- semantic_dedup.py
- TH
- discover.py
- house-style.md
- P
- P
- Per-Composition Process
- html
- lib.js
- shutil
- Visual Style Library
- Visual Techniques Reference
- Captions
- CSS Patterns for Marker Highlighting
- Scene Transitions
- Engine reference (`scene.js`)
- Website to HyperFrames
- Transcript Guide
- rigtest.js
- Kit prompts for Flow
- The 6 Sections
- hyperframes/SKILL.md
- create
- Mode 2: making a film
- os
- Per-Beat Direction
- subprocess
- Audio-Reactive Animation
- Typography
- compile
- Stick Film
- Read and summarize
- House Style
- Text-to-Speech
- Pose library
- setup.sh
- Step 3: Write the Narration Script
- Step 4: Write the Storyboard
- What You Don't Do Without Being Told
- create
- Step 5: Generate VO + Map Timing
- Step 7: Validate & Deliver
- Contrato Obrigatório de Animação, Design e Recursos Locais (`avatar-journal`)
- AI Editorial Chief (`Editor-Chefe`) — Protocolo Cognitivo e Operacional
- Composition Patterns
- Transition Catalog
- Dissolve
- Distortion
- Linear / Push
- stick-film: a Claude Code skill
- Sound
- Troubleshooting
- Writing narration for the ear
- howto_browseros/build_audio.py
- Light
- Radial / Shape
- gait.js
- interface
- howto_magi2/build_hyperframes.py
- Blur
- Scale / Zoom
- interface
- json
- DependencyError
- the-idea/beats.md
- the-idea/README.md
- film/beats.md
- Cover
- fetch_source_media_01_05.py
- Mechanical
- Other
- post_avatar.py
- howto_browseros/build_hyperframes.py
- Any
- measure.py
- sys
- short_top5/build_audio.py
- build_all_audio.py
- _load_dotenv

## God Nodes (most connected - your core abstractions)
1. `EditorialMemoryStore` - 41 edges
2. `P` - 34 edges
3. `stand()` - 25 edges
4. `main()` - 22 edges
5. `tt()` - 22 edges
6. `VoiceStudioTTS` - 21 edges
7. `slugify()` - 18 edges
8. `spec_filter()` - 17 edges
9. `BaseTool` - 16 edges
10. `flush_memory()` - 16 edges

## Surprising Connections (you probably didn't know these)
- `4. Direção de Avatar V17C ("Notícia Protagonista — Padrão `short_github_10_v2`") & Áudio PT-BR` --references--> `normalize_ptbr_for_tts()`  [INFERRED]
  AGENTS.md → tools/ptbr_phonetics.py
- `3. Regras Invioláveis de Tipografia, Cor e Contraste (Design System)` --references--> `normalize_ptbr_for_tts()`  [INFERRED]
  docs/ANIMATION_CONTRACT.md → tools/ptbr_phonetics.py
- `Calibração obrigatória (o que a auditoria mostrou)` --references--> `composite_mouth()`  [INFERRED]
  docs/ARCHITECTURE.md → tools/avatar_liveportrait.py
- `1. Choose the art style and the character` --references--> `drawHeadAcc()`  [INFERRED]
  .agents/skills/stick-film/reference/kit.md → .agents/skills/stick-film/engine/character.js
- `1. Choose the art style and the character` --references--> `drawTie()`  [INFERRED]
  .agents/skills/stick-film/reference/kit.md → .agents/skills/stick-film/engine/character.js

## Import Cycles
- None detected.

## Communities (135 total, 25 thin omitted)

### Community 0 - "voicestudio_tts.py"
Cohesion: 0.14
Nodes (14): ToolResult, analyze_expression(), append_decision(), _cli(), _find_ffprobe(), find_voicestudio_cli(), health_check(), _normalize_engine() (+6 more)

### Community 1 - "calibrate_lipsync.py"
Cohesion: 0.12
Nodes (16): _audio_envelope(), audit(), _FaceDetector, _lag(), _landmark_session(), _landmarks(), _lip_series(), main() (+8 more)

### Community 3 - "avatar_lipsync.py"
Cohesion: 0.14
Nodes (18): build_parser(), conform_clip(), _find_ffmpeg(), _find_python(), lip_sync_project(), main(), _overlaps(), prepare_block() (+10 more)

### Community 4 - "Auditoria de sincronia e nitidez"
Cohesion: 0.22
Nodes (9): Auditoria de sincronia e nitidez, Cinco regras de aceitação, Método, O que ainda pode ser melhorado, O que continua fora de alcance, O que substitui, Por que o shift por quadros é o elo fraco, Protocolo de sincronia (o orçamento de erro) (+1 more)

### Community 5 - "numpy"
Cohesion: 0.06
Nodes (59): add(), bass(), bell(), env_ar(), f_boing(), f_breath(), f_clink(), f_cloth() (+51 more)

### Community 6 - "pathlib"
Cohesion: 0.16
Nodes (5): _print(), build_creative_brief(), _query_opus5_references(), _build_short_entry(), export_pauta_json()

### Community 7 - "pauta_to_plan.py"
Cohesion: 0.06
Nodes (21): _blender_main(), floor(), lights(), make_mats(), mat(), setup_hdri(), setup_scene(), build_all6_qa() (+13 more)

### Community 8 - "HOWTO — operar e diagnosticar"
Cohesion: 0.18
Nodes (11): Calibração (diagnóstico, não auto-tuner), Checklist antes de publicar, Como comparar motores (A/B), Custos e tempo (GTX 1060), Expressividade da voz (tags), HOWTO — operar e diagnosticar, Modo rápido a partir do `pauta.json` (skill `jornalismo-ia-shorts-pro`), Ordem de execução (+3 more)

### Community 9 - "jornalismo-ia-shorts-pro (Unificada ao `avatar-journal`)"
Cohesion: 0.17
Nodes (11): Camada de produção local (`avatar-journal` — fora do Git), Camada editorial (saída da Fase 1 — fora do Git), Caminho A — Padrão Local (`avatar-journal`, US$ 0,00, GTX 1060), Caminho B — Híbrido (Blender 4.x no topo + `avatar-journal` embaixo), Caminho C — Alternativos (Reallusion iClone/AccuLips e Remotion/OpenMontage), Checklist Final Antes de Publicar, Estrutura de Pastas Determinística, Fase 1: Pesquisa, Tabela Mestra e Contrato `pauta.json` (+3 more)

### Community 10 - "Arquitetura e decisões"
Cohesion: 0.17
Nodes (12): 1. Objetivo, 2. Cadeia de execução, 3. Por que dois estágios, 4. Encerramento, 5. Orçamento de VRAM (GTX 1060, 6144 MB), 6. Gates de qualidade (não-regressão), 7. Decisões registradas, 8. Estrutura dos artefatos (+4 more)

### Community 11 - "editorial_memory.py"
Cohesion: 0.07
Nodes (25): check_candidate(), cmd_check(), cmd_list(), cmd_record(), cmd_suggest_styles(), _extract_candidates_from_pauta(), _list_lemo_styles(), load_history() (+17 more)

### Community 12 - "avatar_slot.py"
Cohesion: 0.17
Nodes (10): _clear_single_slot_assets(), configure_avatar_dir(), configure_avatar_slot(), _encode_clip_variant(), _find_ffmpeg(), _format_num(), main(), _replace_media_slot() (+2 more)

### Community 13 - "DESIGN.md — Boletim IA Dev (Protótipo 18s · 9:16)"
Cohesion: 0.33
Nodes (5): DESIGN.md — Boletim IA Dev (Protótipo 18s · 9:16), Direção de Arte (Atelier), Mapeamento das Cenas e Receitas Opus 5.5, Tipografia (Compatível com Compilador Determinístico HyperFrames), Zonas Seguras 9:16 — Diretor de Layout Dinâmico (1080x1920)

### Community 14 - "base_tool.py"
Cohesion: 0.17
Nodes (9): Determinism, ExecutionMode, ResourceProfile, ResumeSupport, RetryPolicy, ToolRuntime, ToolStability, ToolStatus (+1 more)

### Community 15 - "EditorialMemoryStore"
Cohesion: 0.20
Nodes (5): main(), EditorialMemoryStore, _json_loads(), _utc_now(), main()

### Community 16 - "howto_magi2/build_audio.py"
Cohesion: 0.19
Nodes (12): concat_wavs(), main(), make_silence(), split_question_clauses(), synth_tts(), trim_and_resample(), wav_duration(), main() (+4 more)

### Community 18 - "avatar-journal"
Cohesion: 0.20
Nodes (10): Auditar (sincronia + nitidez, com números), avatar-journal, Como funciona (7 etapas), Estrutura, Licença, Limites conhecidos, O problema que este repositório resolve, O que **não** é versionado (e por quê) (+2 more)

### Community 19 - "build_short_06_world_models.py"
Cohesion: 0.29
Nodes (9): build_ov_01(), build_ov_02(), build_ov_03(), build_ov_04(), build_root_index(), format_caption_html(), link_or_copy(), main() (+1 more)

### Community 20 - "Manual — boletim com avatar falante (PT-BR)"
Cohesion: 0.22
Nodes (9): 1. O que é, 2. Por que a primeira versão ficou ruim (e o que mudou), 3. Como o vídeo é montado, passo a passo, 4.1 Deixar a fala mais natural (pausas, risada, suspiro), 4. O que você pode ajustar, 5. Problemas comuns, 6. Publicação nas quatro redes (o que já foi feito), 7. Números da entrega (+1 more)

### Community 24 - "Guardrails de Produção — `avatar-journal` (Windows · GTX 1060 6 GB)"
Cohesion: 0.33
Nodes (6): 1. Ambiente GPU & Segurança de Processos, 2. Contrato Obrigatório de Animação e Design (`docs/ANIMATION_CONTRACT.md`), 3. Higiene do HyperFrames (`--strict`), 4. Direção de Avatar V17C ("Notícia Protagonista — Padrão `short_github_10_v2`") & Áudio PT-BR, 5. Inteligência Editorial (`Editor-Chefe`), Memória Anti-Repetição, Briefing Visual & Acabamento 3D Fino, Guardrails de Produção — `avatar-journal` (Windows · GTX 1060 6 GB)

### Community 25 - "render.mjs"
Cohesion: 0.10
Nodes (32): compileFilm(), ENGINE_DIR, ENGINE_FILES, findHome(), loadEngine(), loadFilmData(), readJSON(), resolveCharacter() (+24 more)

### Community 26 - "Catálogo de erros e o que fazer"
Cohesion: 0.25
Nodes (8): “A boca abre demais / caretas”, “A boca continua mexendo depois que ele para de falar”, Catálogo de erros e o que fazer, “LivePortrait falhou com UnicodeEncodeError / charmap”, “Not enough free VRAM”, “O rosto fica liso/plástico quando fala e nítido quando cala”, “O vídeo ficou com ghost / rosto duplicado”, “Wav2Lip falhou com FileNotFoundError (WinError 2)”

### Community 27 - "os"
Cohesion: 0.29
Nodes (9): build_ov_01(), build_ov_02(), build_ov_03(), build_ov_04(), build_root_index(), format_caption_html(), link_or_copy(), main() (+1 more)

### Community 28 - "build_short_02_visual_reasoning.py"
Cohesion: 0.23
Nodes (9): build_ov_01(), build_ov_02(), build_ov_03(), build_ov_04(), build_root_index(), format_caption_html(), link_or_copy(), main() (+1 more)

### Community 29 - "build_short_03_batalha_local.py"
Cohesion: 0.29
Nodes (9): build_ov_01(), build_ov_02(), build_ov_03(), build_ov_04(), build_root_index(), format_caption_html(), link_or_copy(), main() (+1 more)

### Community 30 - "build_short_04_anthropic_scion.py"
Cohesion: 0.29
Nodes (9): build_ov_01(), build_ov_02(), build_ov_03(), build_ov_04(), build_root_index(), format_caption_html(), link_or_copy(), main() (+1 more)

### Community 31 - "build_short_05_lado_b_mcp.py"
Cohesion: 0.29
Nodes (9): build_ov_01(), build_ov_02(), build_ov_03(), build_ov_04(), build_root_index(), format_caption_html(), link_or_copy(), main() (+1 more)

### Community 32 - "fact_checker.py"
Cohesion: 0.21
Nodes (5): load_project_env(), token_status(), _check_url_live(), _inspect_github_repo(), verify_item()

### Community 33 - "short_top5/build_hyperframes.py"
Cohesion: 0.26
Nodes (11): _beats(), _copy_if_exists(), _definicao_comp(), _fechamento_comp(), _item_comp(), _label_of(), main(), _root_html() (+3 more)

### Community 34 - "_cache_execute"
Cohesion: 0.32
Nodes (3): _cache_execute(), _instrument_execute(), wrapper()

### Community 36 - "P"
Cohesion: 0.10
Nodes (3): P, raise(), stand()

### Community 37 - "json"
Cohesion: 0.10
Nodes (8): rpc(), call(), _parse_sse(), _post(), render(), session(), load_videos(), main()

### Community 38 - "character.js"
Cohesion: 0.11
Nodes (25): arcPts(), draw(), bend(), limb(), limbPts(), tube(), drawCape(), drawFace() (+17 more)

### Community 39 - "animation-map.mjs"
Cohesion: 0.09
Nodes (14): args, buildElementLifecycles(), captureSnapshots(), COMP_DIR, findLastBbox(), FPS, FRAMES, HEIGHT (+6 more)

### Community 40 - "contrast-report.mjs"
Cohesion: 0.10
Nodes (15): annotateFrame(), args, buildOverlaySVG(), COMP_DIR, compositeOver(), FPS, HEIGHT, isLargeText() (+7 more)

### Community 41 - "HyperFrames"
Cohesion: 0.08
Nodes (25): All Clips, Animation Guardrails, Animation Map, Approach, Composition Clips, Composition Structure, Contrast, Data Attributes (+17 more)

### Community 42 - "catalog.md"
Cohesion: 0.18
Nodes (6): 3D, 3D Card Flip, Destruction, Page Burn, Grid, Grid Dissolve

### Community 43 - "creator_radar.py"
Cohesion: 0.22
Nodes (10): _clean_text(), detect_topic_clusters(), _extract_ai_tags(), fetch_creator_radar_items(), load_radar_config(), _parse_generic_rss(), _parse_html_guides(), _parse_iso_or_rfc_date() (+2 more)

### Community 44 - "semantic_dedup.py"
Cohesion: 0.16
Nodes (6): _build_doc_text(), _extract_tokens(), _load_dense_encoder(), _normalize_text(), SemanticDeduplicator, _TransformersCPUEncoder

### Community 45 - "TH"
Cohesion: 0.18
Nodes (6): create(), build(), grain(), mottle(), TH, vignette()

### Community 46 - "discover.py"
Cohesion: 0.17
Nodes (10): discover_candidates(), _fetch_arxiv(), _fetch_github(), _fetch_hackernews(), _fetch_huggingface(), _github_headers(), slugify(), EditorialProgram (+2 more)

### Community 47 - "house-style.md"
Cohesion: 0.11
Nodes (9): Bold / Energetic, Clean / Corporate, Dark / Premium, Jewel / Rich, Monochrome, Nature / Earth, Neon / Electric, Pastel / Soft (+1 more)

### Community 49 - "P"
Cohesion: 0.22
Nodes (5): buildTree(), grow(), P, layer(), rect()

### Community 50 - "Per-Composition Process"
Cohesion: 0.13
Nodes (15): 1. Read the beat's storyboard section, 2. Build the static end-state first, 3. Verify the static layout, 4. Add entrance animations, 5. Add mid-scene activity, 6. Add exit / transition, 7. Asset cross-reference, 8. Self-review (+7 more)

### Community 52 - "html"
Cohesion: 0.36
Nodes (7): build_root_index_html(), build_short_project(), build_subcomposition_html(), format_caption_html(), link_or_copy(), main(), split_caption_cues()

### Community 53 - "lib.js"
Cohesion: 0.20
Nodes (8): hex(), kf(), kfo(), mix(), rgba(), rnd(), srnd(), vnoise()

### Community 54 - "shutil"
Cohesion: 0.16
Nodes (7): main(), run_liveportrait(), _build_commands(), build_parser(), main(), _resolve_npx(), _step_slice()

### Community 55 - "Visual Style Library"
Cohesion: 0.15
Nodes (12): 1. Swiss Pulse — Josef Müller-Brockmann, 2. Velvet Standard — Massimo Vignelli, 3. Deconstructed — Neville Brody, 4. Maximalist Type — Paula Scher, 5. Data Drift — Refik Anadol, 6. Soft Signal — Stefan Sagmeister, 7. Folk Frequency — Eduardo Terrazas, 8. Shadow Cut — Hans Hillmann (+4 more)

### Community 56 - "Visual Techniques Reference"
Cohesion: 0.15
Nodes (13): 10. Velocity-Matched Transitions, 11. Audio-Reactive Animation, 1. SVG Path Drawing, 2. Canvas 2D Procedural Art, 3. CSS 3D Transforms, 4. Per-Word Kinetic Typography, 5. Lottie Animation, 6. Video Compositing (+5 more)

### Community 57 - "Captions"
Cohesion: 0.17
Nodes (12): Caption Exit Guarantee, Captions, Constraints, Further References, Language Rule (Non-Negotiable), Per-Word Styling, Positioning, Script-to-Style Mapping (+4 more)

### Community 58 - "CSS Patterns for Marker Highlighting"
Cohesion: 0.17
Nodes (12): 1. Highlight Mode, 2. Circle Mode, 3. Burst Mode, 4. Scribble Mode, 5. Sketchout Mode, Combining Modes in Captions, CSS Patterns for Marker Highlighting, Multi-line Highlight (+4 more)

### Community 59 - "Scene Transitions"
Cohesion: 0.17
Nodes (12): Animation Rules for Multi-Scene Compositions, Blur Intensity by Energy, CSS vs Shader, Energy → Primary Transition, Implementation, Mood → Transition Type, Narrative Position, Presets (+4 more)

### Community 60 - "Engine reference (`scene.js`)"
Cohesion: 0.17
Nodes (11): Actors, character.json, Custom drawing: `E.layer`, Effects: `E.fx(type, t, opts)`, Engine reference (`scene.js`), Extending the engine, film.json, look: premium polish (all optional, off by default) (+3 more)

### Community 61 - "Website to HyperFrames"
Cohesion: 0.17
Nodes (12): Format, Quick Reference, Reference Files, Step 1: Capture & Understand, Step 2: Write DESIGN.md, Step 3: Write SCRIPT, Step 4: Write STORYBOARD, Step 5: Generate VO + Map Timing (+4 more)

### Community 62 - "Transcript Guide"
Cohesion: 0.18
Nodes (11): Automatic retry rules, Cleaning a transcript, How Transcripts Are Generated, If No Transcript Exists, Supported Input Formats, Transcript Guide, Transcript Quality Check (Mandatory), Using External Transcription APIs (+3 more)

### Community 63 - "rigtest.js"
Cohesion: 0.40
Nodes (10): figure(), fitImage(), grid(), groundLine(), hasAcc(), label(), restCape(), restTails() (+2 more)

### Community 64 - "Kit prompts for Flow"
Cohesion: 0.18
Nodes (10): 1. Master sheet (16:9, variants 4), 2. Expressions (16:9, master as reference, variants 2), 3. Feelings pose sheet (16:9, master as reference, variants 2), 4. Actions pose sheet (16:9, master as reference, variants 2), 5. Props (16:9, master as reference, variants 2), 6. Sets (16:9, no reference, variants 1), Character line, Kit prompts for Flow (+2 more)

### Community 65 - "The 6 Sections"
Cohesion: 0.18
Nodes (10): `## Colors`, `## Components`, `## Do's and Don'ts`, `## Elevation`, Example, `## Overview`, Rules, Step 2: Write DESIGN.md (+2 more)

### Community 66 - "hyperframes/SKILL.md"
Cohesion: 0.16
Nodes (9): Avoid Web Patterns, Data in Motion, Numbers Need Visual Weight, Visual Continuity, Audio-Reactive Captions (Mandatory for Music), Available Tools, Combining Techniques, Dynamic Caption Techniques (+1 more)

### Community 67 - "create"
Cohesion: 0.29
Nodes (6): create(), armIK(), blendPose(), legIK(), plant(), reach()

### Community 68 - "Mode 2: making a film"
Cohesion: 0.20
Nodes (9): 1. Idea ✋, 2. Script ✋, 3. Voice, which becomes the clock ✋, 4. Beat sheet ✋, 5. Build and review, 6. Sound ✋, 7. Deliver, Mode 2: making a film (+1 more)

### Community 69 - "os"
Cohesion: 0.19
Nodes (17): budget(), ffmpeg(), home(), kokoro_dir(), load_json(), save_json(), script(), sentences() (+9 more)

### Community 70 - "Per-Beat Direction"
Cohesion: 0.20
Nodes (10): Animation choreography, Assets, Concept, Depth layers, Mood direction, Per-Beat Direction, SFX cues, Transition (+2 more)

### Community 71 - "subprocess"
Cohesion: 0.24
Nodes (5): run(), run(), build_combined_avatar_qa(), main(), make_per_short_audit_grid()

### Community 72 - "Audio-Reactive Animation"
Cohesion: 0.22
Nodes (8): Audio Data Format, Audio-Reactive Animation, Constraints, Content, Not Medium, Guidelines, Mapping Audio to Visuals, Sampling Pattern, textShadow Gotcha

### Community 73 - "Typography"
Cohesion: 0.20
Nodes (9): Banned, Dark Backgrounds, Finding Fonts, Guardrails, OpenType Features for Data, Selection Thinking, Similar-Font Pairing, Typography (+1 more)

### Community 74 - "compile"
Cohesion: 0.25
Nodes (3): compile(), camAt(), frame()

### Community 75 - "Stick Film"
Cohesion: 0.22
Nodes (8): Commands, Ground rules (both modes), Mode 1: Character kit (once per character). Full steps: `reference/kit.md`, Mode 2: Film. Full steps: `reference/film.md`, Reference, Step 0: setup (first run on a machine), Stick Film, Which mode

### Community 76 - "Read and summarize"
Cohesion: 0.22
Nodes (8): For rich captures (30+ images), Gate, Must read (do not skip), On-demand (read when building scenes), Read and summarize, Read if they exist, Run the capture, Step 1: Capture & Understand

### Community 77 - "House Style"
Cohesion: 0.25
Nodes (8): Background Layer, Before Writing HTML, Color, House Style, Lazy Defaults to Question, Motion, Palettes, Typography

### Community 78 - "Text-to-Speech"
Cohesion: 0.25
Nodes (7): Multilingual Phonemization, Requirements, Speed Tuning, Text-to-Speech, TTS + Captions Workflow, Usage, Voice Selection

### Community 79 - "Pose library"
Cohesion: 0.25
Nodes (7): Actions (kit sheet 4), Custom poses, Expressions, Extras, Feelings (kit sheet 3), Pose library, Self-test after changing poses

### Community 80 - "setup.sh"
Cohesion: 0.43
Nodes (7): deps_ok(), fail(), have_k(), pass(), pw_found(), setup.sh script, STICKFILM_HOME

### Community 81 - "Step 3: Write the Narration Script"
Cohesion: 0.25
Nodes (7): Example, Number Pronunciation, Pacing, Step 3: Write the Narration Script, Structure, The Opening Line, Tone

### Community 82 - "Step 4: Write the Storyboard"
Cohesion: 0.25
Nodes (8): Asset Audit, BEAT 1 — COLD OPEN (0:00–0:05), BEAT 5 — THE THESIS (0:20–0:24), BEAT 7 — THE CONTRAST (0:38–0:44), Example: Beat-by-Beat Format, Global Direction, Production Architecture, Step 4: Write the Storyboard

### Community 83 - "What You Don't Do Without Being Told"
Cohesion: 0.18
Nodes (10): Asymmetry, Choreography is hierarchy, Easing is emotion, not technique, Guardrails, Motion Principles, Scene structure: build / breathe / resolve, Speed communicates weight, Transitions are meaning (+2 more)

### Community 84 - "create"
Cohesion: 0.48
Nodes (6): create(), D(), drawActor(), render(), renderOne(), drawText()

### Community 86 - "Step 5: Generate VO + Map Timing"
Cohesion: 0.29
Nodes (6): Audition voices, Generate full narration, Map timestamps to beats, Step 5: Generate VO + Map Timing, Transcribe for word-level timestamps, Update index.html

### Community 87 - "Step 7: Validate & Deliver"
Cohesion: 0.29
Nodes (6): Handoff URL, Lint + Validate, Preview, Render (on-demand only), Step 7: Validate & Deliver, Visual Verification (snapshot)

### Community 88 - "Contrato Obrigatório de Animação, Design e Recursos Locais (`avatar-journal`)"
Cohesion: 0.29
Nodes (7): 0. Gate Editorial Anti-Repetição & Inteligência Editorial (`Editor-Chefe`), 1. Passo 0 Obrigatório — Consultar o Tesouro Local Antes de Criar, 2. Matriz de Escolha do Motor de Animação, 3. Regras Invioláveis de Tipografia, Cor e Contraste (Design System), 4. Integração no Fluxo do `avatar-journal` & Graphify, Contrato Obrigatório de Animação, Design e Recursos Locais (`avatar-journal`), Inventário Oficial de Recursos Locais (100% no disco, US\$ 0,00)

### Community 89 - "AI Editorial Chief (`Editor-Chefe`) — Protocolo Cognitivo e Operacional"
Cohesion: 0.33
Nodes (5): 1. Principio Fundamental: Pensar Antes de Executar (Partes 1 e 2), 2. Programacao Editorial Semanal (Parte 4), 3. Fluxo CLI Deterministico (`C:\Docling\venv\Scripts\python.exe`), 4. Regras de Integridade Editorial (Partes 5, 6, 8, 9 e 11), AI Editorial Chief (`Editor-Chefe`) — Protocolo Cognitivo e Operacional

### Community 90 - "Composition Patterns"
Cohesion: 0.33
Nodes (5): Composition Patterns, Picture-in-Picture (Video in a Frame), Slide Show with Section Headers, Title Card with Fade, Top-Level Composition Example

### Community 91 - "Transition Catalog"
Cohesion: 0.33
Nodes (6): CSS Transitions, Hard Rules (CSS), Scene Template, Shader Transitions, Shader Transitions, Transition Catalog

### Community 92 - "Dissolve"
Cohesion: 0.33
Nodes (5): Blur Crossfade, Color Dip, Crossfade, Dissolve, Focus Pull

### Community 93 - "Distortion"
Cohesion: 0.33
Nodes (5): Chromatic Aberration, Distortion, Glitch, Ripple, VHS Tape

### Community 94 - "Linear / Push"
Cohesion: 0.33
Nodes (5): Elastic Push, Linear / Push, Push Slide, Squeeze, Vertical Push

### Community 95 - "stick-film: a Claude Code skill"
Cohesion: 0.33
Nodes (5): Install, Licences, stick-film: a Claude Code skill, Use, What's inside

### Community 96 - "Sound"
Cohesion: 0.33
Nodes (5): Mixing, Mood presets (`E.mood(t, name)`), Sound, Sound events (`E.sfx(type, t, { gain, pan, dur })`), Voices (Kokoro)

### Community 97 - "Troubleshooting"
Cohesion: 0.33
Nodes (5): Audio, Engine and rendering, flow-mcp, Story and look (seen in real films), Troubleshooting

### Community 98 - "Writing narration for the ear"
Cohesion: 0.33
Nodes (5): Presenting options, Robotic vs natural, Rules, Shapes that work for short films, Writing narration for the ear

### Community 99 - "howto_browseros/build_audio.py"
Cohesion: 0.22
Nodes (10): concat_wavs(), main(), make_silence(), split_question_clauses(), _synth_clause(), trim_and_resample(), wav_duration(), apply_question_lift() (+2 more)

### Community 100 - "Light"
Cohesion: 0.40
Nodes (4): Film Burn, Light, Light Leak, Overexposure Burn

### Community 101 - "Radial / Shape"
Cohesion: 0.40
Nodes (4): Circle Iris, Diagonal Split, Diamond Iris, Radial / Shape

### Community 103 - "interface"
Cohesion: 0.50
Nodes (3): interface, display_name, short_description

### Community 104 - "howto_magi2/build_hyperframes.py"
Cohesion: 0.33
Nodes (12): _build_root_html(), _clean_caption(), _comp_ov01(), _comp_ov02(), _comp_ov03(), _comp_ov04(), _comp_ov05(), _comp_ov06() (+4 more)

### Community 105 - "Blur"
Cohesion: 0.50
Nodes (3): Blur, Blur Through, Directional Blur

### Community 106 - "Scale / Zoom"
Cohesion: 0.50
Nodes (3): Scale / Zoom, Zoom Out, Zoom Through

### Community 107 - "interface"
Cohesion: 0.50
Nodes (3): interface, display_name, short_description

### Community 109 - "json"
Cohesion: 0.23
Nodes (11): build_platform_caption(), cmd_prepare(), cmd_publish_ig(), cmd_record(), cmd_status(), load_config(), _load_dotenv(), main() (+3 more)

### Community 118 - "Cover"
Cohesion: 0.40
Nodes (4): Cover, Horizontal Blinds, Staggered Color Blocks, Vertical Blinds

### Community 119 - "fetch_source_media_01_05.py"
Cohesion: 0.09
Nodes (23): main(), download_first(), fetch_short_01(), fetch_short_02(), fetch_short_03(), fetch_short_04(), fetch_short_05(), fetch_text() (+15 more)

### Community 121 - "Mechanical"
Cohesion: 0.50
Nodes (3): Clock Wipe, Mechanical, Shutter

### Community 122 - "Other"
Cohesion: 0.50
Nodes (3): Gravity Drop, Morph Circle, Other

### Community 123 - "post_avatar.py"
Cohesion: 0.26
Nodes (6): _calm_tail(), _dur(), _face_center(), main(), _run(), _use_band()

### Community 124 - "howto_browseros/build_hyperframes.py"
Cohesion: 0.28
Nodes (11): build_ov_01(), build_ov_02(), build_ov_03(), build_ov_04(), build_ov_05(), build_ov_06(), build_root_index(), format_caption_html() (+3 more)

### Community 126 - "Any"
Cohesion: 0.18
Nodes (4): wrapper(), _fingerprint_value(), _is_cacheable(), _result_from_cache()

### Community 127 - "measure.py"
Cohesion: 0.43
Nodes (3): hexc(), main(), runs()

### Community 128 - "sys"
Cohesion: 0.14
Nodes (6): main(), main(), rate(), words(), main(), main()

### Community 129 - "short_top5/build_audio.py"
Cohesion: 0.31
Nodes (9): concat_wavs(), _loudnorm_two_pass(), main(), make_silence(), measure_lufs(), _run(), synth_tts(), trim_lead_and_fade() (+1 more)

### Community 130 - "build_all_audio.py"
Cohesion: 0.38
Nodes (10): build_short_audio(), concat_wavs(), main(), make_silence(), split_question_clauses(), _synth_clause_wav(), synthesize_segment(), trim_and_resample() (+2 more)

## Knowledge Gaps
- **1 isolated node(s):** `STICKFILM_HOME`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 774 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `BaseTool` connect `BaseTool` to `voicestudio_tts.py`, `_cache_execute`, `.run_command`, `build_all_audio.py`, `base_tool.py`, `Any`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **What connects `STICKFILM_HOME` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `voicestudio_tts.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14112903225806453 - nodes in this community are weakly interconnected._
- **Why does `HOWTO — operar e diagnosticar` connect `HOWTO — operar e diagnosticar` to `Catálogo de erros e o que fazer`, `README.md`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Should `calibrate_lipsync.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12380952380952381 - nodes in this community are weakly interconnected._
- **Why does `EditorialMemoryStore` connect `EditorialMemoryStore` to `fact_checker.py`, `pathlib`, `editorial_memory.py`, `creator_radar.py`, `semantic_dedup.py`, `discover.py`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Should `avatar_lipsync.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13825757575757575 - nodes in this community are weakly interconnected._