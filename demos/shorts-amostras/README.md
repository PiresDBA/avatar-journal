# Folha de amostras — 39 estilos

Página local com **todos** os estilos de animação disponíveis, cada um com uma mini animação de 5 s
na mesma cena (chaleira servindo chá), para comparar lado a lado antes de escolher a identidade da série.

## Abrir

Duplo clique em `index.html` (funciona offline, sem servidor).

Se o navegador bloquear o vídeo por causa do `file://`, rode um servidor local:

    cd D:\Utilitarios\avatar-journal\demos\shorts-amostras
    npx serve .        # ou: python -m http.server 8137

## O que tem na página

- **39 cartões**, um por estilo, com o nome e a família embaixo.
- Três vistas: **9:16 corte** (preenche a tela, como um Short), **9:16 inteiro** (arte completa sobre
  fundo desfocado) e **4:5 arte** (enquadramento original do sampler).
- Filtro por família (10), busca por nome, contador de resultados.
- Só toca os vídeos que estão perto da tela; clique em qualquer cartão para abrir grande,
  com a descrição do estilo e o comando de render final.
- A seção **Seis candidatos para a história animada** traz uma recomendação curta por estilo.

## Regerar

    node build.mjs

O gerador lê `D:\Utilitarios\skills\animation-styles\src\catalog.ts`, procura
`media/<nn>_<slug>.mp4` e `media/posters/<nn>_<slug>.jpg` e escreve `index.html`.
Estilo novo = novo vídeo + pôster + `node build.mjs` (sem editar HTML à mão).

## Limite honesto

Os 39 previews são o *sampler* da skill: a mesma cena em 1080×1350 (4:5), 5 s, sem áudio.
Servem para julgar o traço, não o formato final. O enquadramento 9:16 definitivo será
recomposto estilo por estilo (arte nativa 1080×1920), porque cortar o 4:5 come a cena
e colocar tarja preta não é Short.
