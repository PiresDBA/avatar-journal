# Biblioteca visual — todos os estilos da casa

Página única (só `file://`, sem build de framework) que reúne **tudo** que existe hoje para escolher o visual da série:

| Aba | O que é | Quantos |
|---|---|---|
| **Opus 5.5** | Referências de terceiros (posts no X) que vinham com o prompt que gerou o vídeo — canvas, SVG, Three.js, GSAP, shader, CSS, partículas. | **703** |
| **Remotion** | Nossos 39 estilos renderizados na mesma cena de teste (chaleira, 5 s, 4:5, silencioso). | **39** |
| **Renders locais** | Nossos vídeos finalizados (27 shorts) + as cenas 3D feitas no Blender (42). | **69** |

Total: **811 peças**, com busca, filtro por categoria, por técnica e por família de estilo, e mosaico com o enquadramento real de cada peça (não força tudo em 9:16).

## O que é nosso e o que não é

A página é explícita no topo e não mistura as coisas:

- **703 referências Opus** são de terceiros. O valor está no *prompt* — cada cartão abre com o texto inteiro, o vídeo (quando existe) e o link do post original. Elas **não** são renders nossos e não foram feitas em Blender/Remotion.
- **418** dessas 703 têm preview em vídeo baixado e recodificado aqui (6 s, 404 px, sem áudio). As outras 285 não têm vídeo hospedado (a página do Skillry responde 404 e o bucket `_prompts/` só publica o poster): mostram o poster estático ou uma hachura "sem preview local".
- **39 estilos Remotion** são nossos, renderizados na mesma cena de teste. Servem para julgar linha, textura e técnica — o enquadramento final da série é 1080×1920.
- **69 renders locais** são nossos: 27 shorts finalizados e 42 cenas Blender, cada um no seu enquadramento.

## Como usar

Duplo clique em `index.html`. Se o navegador reclamar do `file://`, sirva a pasta:

```bash
npx --yes serve -l 8145 .
```

- Clique num cartão: abre o vídeo grande, o prompt inteiro, os botões *copiar prompt*, *post no X* / *abrir no Skillry* e, nos estilos Remotion, o comando de render (`npm run render -- 07 --final`).
- Busca livre filtra por slug, autor, categoria, nome do estilo, família, texto do prompt, data e pasta.
- Atalhos: `#opus`, `#styles`, `#local` abrem cada aba; `#card=<slug>` abre um cartão direto (útil para mandar uma referência para alguém).

## Estrutura

```
biblioteca-visual/
  index.html        # gerado por build.mjs (não editar à mão)
  app.js            # render, filtros, busca, modal, autoplay sob demanda
  build.mjs         # lê videos.json + catalog.ts + local.json e escreve index.html
  opus-fetch.mjs    # baixa os 418 vídeos Opus, corta 6 s, 404 px, gera poster
  opus-posters.mjs  # baixa os posters das 285 referências sem vídeo
  local-fetch.mjs   # corta previews dos shorts e das cenas Blender -> local.json
  local.json        # manifesto dos renders locais
  media/opus/       # 418 previews + 642 posters
  media/styles/     # 39 estilos + posters
  media/local/      # 69 previews + posters
```

## Regerar

```bash
node opus-fetch.mjs     # resumível: pula o que já existe
node opus-posters.mjs
node local-fetch.mjs
node build.mjs
```

Os scripts são idempotentes e resumíveis. `opus-fetch.mjs` aceita `OPUS_MAX` para limitar quantos baixa numa rodada.

## Peso

71,6 MB em disco (1.324 arquivos). `media/` fica fora do git — o `.gitignore` do repositório ignora `*.mp4`, `*.jpg` e `*.webp` —, então o repositório guarda só o código, o `local.json` e o `index.html` de ~660 KB (o JSON com os 703 prompts vai embutido). Sem a pasta `media/`, a página abre e lista tudo, mas os cartões ficam sem preview.

## Fonte

`D:/Utilitarios/opus5-reference/videos.json` (+ `prompts/*.md`), `D:/Utilitarios/skills/animation-styles/src/catalog.ts` e `D:/Utilitarios/avatar-journal/output/**`.