# Biblioteca visual — todos os estilos da casa

Página única (só `file://`, sem build de framework) que reúne **tudo** que existe hoje para escolher o visual da série:

| Aba | O que é | Quantos |
|---|---|---|
| **Opus 5.5** | Referências de terceiros (posts no X) que vinham com o prompt que gerou o vídeo — canvas, SVG, Three.js, GSAP, shader, CSS, partículas. | **703** |
| **Lemo-Opuscar** | Biblioteca aberta de terceiros: 99 estilos de filme feito em código, em 15 famílias (edição, pintura, esboço, gravura, 3D, jogos, dados…), cada um com ficha, filme de demonstração e link do original. | **99** |
| **Remotion** | Nossos 39 estilos renderizados na mesma cena de teste (chaleira, 5 s, 4:5, silencioso). | **39** |
| **Boneco palito** | Nosso motor `stick-film`: 4 filmes narrados em PT-BR, a folha dos 4 estilos que o motor desenha, uma cena 2D em cenário 3D e o personagem do kit. | **7** |
| **Renders locais** | Nossos vídeos finalizados (27 shorts) + as cenas 3D feitas no Blender (42). | **69** |
| **Skills** | Inventário das ferramentas de produção que já estão em `D:/Utilitarios/skills`: o que cada uma entrega, formato, som, custo e o que falta para rodar. Não é prateleira de vídeos. | **22** |

Total: **917 peças** + **22 skills**, com busca, filtro por categoria, por técnica, por família de estilo e por papel da skill, e mosaico com o enquadramento real de cada peça (não força tudo em 9:16).

## O que é nosso e o que não é

A página é explícita no topo e não mistura as coisas:

- **703 referências Opus** são de terceiros. O valor está no *prompt* — cada cartão abre com o texto inteiro, o vídeo (quando existe) e o link do post original. Elas **não** são renders nossos e não foram feitas em Blender/Remotion.
- **418** dessas 703 têm preview em vídeo baixado e recodificado aqui (6 s, 404 px, sem áudio). As outras 285 não têm vídeo hospedado (a página do Skillry responde 404 e o bucket `_prompts/` só publica o poster): mostram o poster estático ou uma hachura "sem preview local".
- **99 estilos Lemo-Opuscar** também são de terceiros (repositório aberto `lemomo-ai/lemo-opuscar`). Não renderizamos nenhum deles: o cartão mostra o poster do próprio repositório, a ficha traduzida (categoria, linha visual, usos, duração do filme de demonstração, nome em chinês) e o link para `styles/<slug>`. **98** dos 99 têm poster — `living-screencast` não tem imagem publicada.
- **39 estilos Remotion** são nossos, renderizados na mesma cena de teste. Servem para julgar linha, textura e técnica — o enquadramento final da série é 1080×1920.
- **7 peças de boneco palito** são nossas: 4 filmes (30 s, 7 s, 10 s e 120 s, narração PT-BR, trilha e sonoplastia) renderizados pelo motor `stick-film` em 1920×1080, mais a folha dos 4 estilos do motor (linha, silhueta, esboço, chapado), uma composição de quadros mostrando o palito 2D dentro de cenário com profundidade 3D, e a imagem-mestra do personagem.
- **69 renders locais** são nossos: 27 shorts finalizados e 42 cenas Blender, cada um no seu enquadramento.
- **22 skills** não são vídeos: é o inventário das ferramentas que já existem na máquina. Só **3** têm amostra visual (quadros de referência do `cartoon-3d-short`, a folha de looks do `crayon-storybook` e uma thumb do `animation-styles`); as outras 19 mostram o motor no lugar da imagem (p5.js, HyperFrames, Blender, HeyGen, Playwright…). Cada ficha diz o formato, se tem som, se roda local ou cobra API/GPU e o que falta para rodar — inclusive as que **contradizem** a decisão de série (`avatar-video`, `create-video`, `faceswap` são avatar falante) e as que estão **fora do escopo** (`satori`, `figma-implement-motion`, `framer-motion`, `flutter`, `create-pet`).

## Como usar

Duplo clique em `index.html`. Se o navegador reclamar do `file://`, sirva a pasta:

```bash
npx --yes serve -l 8145 .
```

- Clique num cartão: abre o vídeo grande, o prompt/ficha inteiro, os botões *copiar prompt* / *copiar ficha* e o link da fonte (*post no X*, *abrir no Skillry*, *estilo no GitHub*).
- Nos filmes de boneco palito o modal toca o **filme inteiro, com som** (`media/stick/full/`); nos cartões de estilo/cena/personagem mostra a imagem grande.
- Busca livre filtra por slug, autor, categoria, nome do estilo, família, texto do prompt, data e pasta. Na aba Lemo a busca também acha pelo nome em chinês e pela linha visual.
- Atalhos: `#opus`, `#lemo`, `#styles`, `#stick`, `#skills`, `#local` abrem cada aba; `#card=<slug>` abre um cartão direto (útil para mandar uma referência para alguém).
- Na aba Skills o cartão abre a ficha longa (para que serve, o que precisa, onde está) com os botões *copiar ficha* e *abrir SKILL.md* (link `file://` para o arquivo real no disco).

## Estrutura

```
biblioteca-visual/
  index.html        # gerado por build.mjs (não editar à mão)
  app.js            # render, filtros, busca, modal, autoplay sob demanda
  build.mjs         # lê videos.json + lemo-catalog.json + catalog.ts + stick.json + local.json e escreve index.html
  opus-fetch.mjs    # baixa os 418 vídeos Opus, corta 6 s, 404 px, gera poster
  opus-posters.mjs  # baixa os posters das 285 referências sem vídeo
  lemo-catalog.json # cópia de styleboard/catalog.json da Lemo-Opuscar (99 fichas)
  stick-build.mjs   # corta previews dos filmes de palito, gera posters e escreve stick.json
  stick.json        # manifesto dos filmes/estilos/cenas/personagem de palito
  local-fetch.mjs   # corta previews dos shorts e das cenas Blender -> local.json
  local.json        # manifesto dos renders locais
  skills-build.mjs  # gera as 3 amostras da aba Skills a partir das fontes no disco
  skills.json       # manifesto das 22 skills (papel, formato, som, custo, o que precisa)
  media/opus/       # 418 previews + 642 posters
  media/lemo/posters/ # 98 posters da Lemo-Opuscar
  media/styles/     # 39 estilos + posters
  media/stick/      # previews 6 s, posters e full/ (filmes inteiros com som)
  media/local/      # 69 previews + posters
  media/skills/     # 3 amostras (cartoon 3D, giz de cera, um estilo Remotion)
```

## Regerar

```bash
node opus-fetch.mjs     # resumível: pula o que já existe
node opus-posters.mjs
node stick-build.mjs    # precisa dos renders em C:/Users/Pires/StickFilms/films/<slug>/out/
node local-fetch.mjs
node skills-build.mjs   # precisa das fontes em D:/Utilitarios/skills e dos renders em media/styles/
node build.mjs
```

Os scripts são idempotentes e resumíveis. `opus-fetch.mjs` aceita `OPUS_MAX` para limitar quantos baixa numa rodada. Os posters da Lemo foram baixados uma vez do `raw.githubusercontent.com` (o repositório não versiona os `.mp4`, então não há filme de demonstração para baixar).

## Peso

105,2 MB em disco (1.449 arquivos). `media/` fica fora do git — o `.gitignore` do repositório ignora `*.mp4`, `*.jpg` e `*.webp` —, então o repositório guarda só o código, os manifestos e o `index.html` de ~726 KB (o JSON com os 703 prompts e as 99 fichas Lemo vai embutido). Sem a pasta `media/`, a página abre e lista tudo, mas os cartões ficam sem preview.

## Fonte

`D:/Utilitarios/opus5-reference/videos.json` (+ `prompts/*.md`), `C:/Users/Pires/lemo-opuscar` (clone raso de `github.com/lemomo-ai/lemo-opuscar`; de lá vêm `styleboard/catalog.json` e `docs/readme/cards/`) e o skill `D:/Utilitarios/skills/lemo-opuscar`, `D:/Utilitarios/skills/animation-styles/src/catalog.ts`, `D:/Utilitarios/skills/stick-film` e os renders em `C:/Users/Pires/StickFilms/`, `D:/Utilitarios/skills/<nome>/SKILL.md` (as 22 skills, lidas uma a uma) e `D:/Utilitarios/avatar-journal/output/**`.
