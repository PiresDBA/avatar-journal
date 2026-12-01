# NIA — a cadela-núcleo

Mascote oficial do NÚCLEO. Cachorro-robô de estimação que mora na mesa do estúdio.

## O nome

**NIA = Núcleo de Inteligência Artificial.** É a sigla do canal, e é um nome de bicho. Três letras,
uma sílaba, fácil de falar, de legendar e de virar handle.

Alternativas descartadas: **NUK** (Núcleo + K9, late bem, mas não diz IA), **BIT** (nome de cachorro e
de informação, mas não tem canal) e **KÉO** (kernel, mas não é nome de cachorro).

## O que está aqui

- `index.html` — folha de modelo: 6 poses, paleta, personalidade, regras de animação.
- O personagem é desenhado em SVG inline por uma função `dog({eyes, mouth, pose, battery, ear, tail})`,
  então qualquer pose nova é uma chamada de função, não um desenho novo.

## Regras travadas

- Não fala. Bipa, grunhe, faz servo. A narração é do narrador; a piada é do corpo.
- Bateria no peito é o relógio da história (3 barras → 1 barra).
- Antecipação de 3 frames, squash de 20%, pausa de 4 frames na piada, um som por ação.
- Um bip de assinatura no fim (mi-lá-sol).

## Próximo passo

Teste de 8 s do plano 1 do Episódio 01: o botão de like cai, ela é esmagada, o loop fecha.