# TAF por pontos de virada — nota do clique/palma (rodada 1)

Registro de transparência, 2026-12-23 (America/Sao_Paulo), noite.

O Julio, na página do espectrograma com EQ em loop,
perguntou: "o que é essa faixa que tá estourando, parece
um clique, uma palma, o que é isso que tá sujando o
arquivo, é pausa, é troca, o que tá acontecendo".

## O que era (medição, frase 1)

Não era pausa nem consoante natural. Eram **rajadas de
oscilação no topo da banda (8 kHz = Nyquist)** nas trocas
de som, batendo no limitador:

| código | rajadas antes | salto máx. de amostra antes → depois |
|---|---|---|
| A | 1,162–1,176 s · 3,571–3,583 s · 4,657–4,676 s | 0,279 → **0,084** |
| B | 3,571–3,583 s | 0,273 → **0,057** |
| C | 3,571–3,583 s | 0,273 → **0,057** |
| D | 1,161 s · 1,345 s · 1,884 s · 3,383 s · 4,683 s | 0,278 → **0,093** |

Voz de origem no mesmo nível: salto máximo 0,077, nenhuma
rajada. Nas rajadas a onda alternava o sinal a cada
amostra e encostava no teto do limitador 54–202 vezes por
arquivo — o clique/palma que ele ouviu e os picos
vermelhos que ele viu. Os instantes são trocas de som da
frase (saída do "FM", entrada de sílaba forte depois de
fricativa), onde a partitura traz **polos em 8.000 Hz**:
par complexo no Nyquist oscila alternando o sinal.

## Correção na geração (`voz_eq.py`)

Polo acima de **6.800 Hz fora do tocador** (mesmo
tratamento do polo em 0 Hz, que gerava o subgrave), sem
mutar pedaço nenhum da frase, igual para todos os
códigos. Testadas também as variantes teto de frequência
com banda larga (pior: rajada continuou) e cortes em
7.200/6.400/6.000 Hz (6.800 foi o melhor equilíbrio).

Depois, mesmo nível médio (RMS −34,2 dBFS): rajadas com
salto acima de 0,15 = **zero** nos 4 códigos; energia
entre 6–8 kHz de 0,48–2,63% para 0,002%; vermelho no
gráfico de picos A 2,13→1,55%, B/C 1,36→0,78%,
D 2,33→4,65% (pico do D caiu para −19,0 dBFS; o
vermelho restante é vogal forte sustentada, sem clique).
Frase 1 (A–D) regerada, mesma ordem embaralhada, chave
selada intacta e não aberta, página do espectrograma
atualizada na mesma escala de cores. Medições completas
em `medicoes-clique.json` (pasta local da rodada).

Isto é mudança de **tocador/geração**, não de método de
seleção de pontos: nenhum parâmetro do método mudou, o
arquivo `PONTOS-VIRADA-PARAMETROS.json` segue intacto,
SHA-256
`33943bf4ad0bb9a4149104087da0c74beb7670ec35ea84a9e8f3d9ed666aa44f`,
commit `d922a58`. A escuta da frase 1 recomeça do zero
nesta versão.

TAF criado por Julio Cesar Campos Machado com Muse.
