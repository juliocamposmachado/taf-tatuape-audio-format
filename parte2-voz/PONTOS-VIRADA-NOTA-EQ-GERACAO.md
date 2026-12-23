# TAF por pontos de virada — nota do equalizador na geração (rodada 1)

Registro de transparência, 2026-12-23 (America/Sao_Paulo).

O Julio ouviu a frase 1 na apresentação equalizada e
reprovou: "não ficou equalizado não, está ainda está
estourando, tem os pontos vermelho ali, a mesma coisa que
eu ouço, além de estar vermelho é onde fica totalmente
robótico ali, como que a gente pode arrumar aquela parte".
Ele já tinha aprovado o caminho: equalizador automático
na geração, em vez de corrigir amostra por amostra
("tirou os picos e apareceram outros picos").

## O que causava o vermelho robótico (medição, frase 1 A)

Nos instantes vermelhos marcados na página dele
(0,6 / 1,6 / 2,1 / 3,8 / 4,3 s):

1. Crista (pico − RMS em janela de 100 ms) de 15,4 / 16,1 /
   16,7 / 14,9 / 17,4 dB, contra 12,7 / 14,1 / 13,9 / 13,5 /
   6,1 dB da voz de origem nos mesmos instantes.
2. O salto da onda nas fronteiras de tick (10 ms) era
   **3,49×** o salto dentro do tick. Na voz de origem é
   0,98×. Degrau de ganho/filtro a cada 10 ms: assinatura
   robótica, exatamente onde ele apontou.
3. A reconstrução também gerava subgrave/DC e brilho
   áspero entre 6–8 kHz (notas anteriores).

## Equalizador na geração (tocador novo, `voz_eq.py`)

Automático, igual para todos os códigos, sem mutar pedaço
nenhum da frase:

1. **Teto de força por sílaba** nos parâmetros do Julio:
   tônica no máximo +2 dB sobre a vizinhança (mediana
   móvel de 410 ms), joelho suave de 0,30× acima do teto.
2. **Caminho entre pontos suavizado**: polos interpolados
   a cada 2,5 ms, trajetórias de formante suavizadas, piso
   suave de largura de banda de 90 Hz (menos ressonância
   metálica), polo real em 0 Hz fora (gerava o subgrave).
3. **Fonte glotal moldada** (abertura de 45% do período +
   derivada), mistura voz/ar com transição de ~2 ms.
4. **Sem subgrave na origem**: de-ênfase gentil (0,80) +
   passa-alta de 90 Hz dentro da geração.
5. **Agudo sob controle na origem**: −3 dB acima de 4 kHz
   e −9 dB extras acima de 6 kHz.
6. **Ganho sem degrau**: interpolado em log, amostra a
   amostra.

A frase 1 (A–D) foi regerada por este tocador, no mesmo
nível médio de conversa da versão que ele ouviu
(RMS −34,2 dBFS), mesma ordem embaralhada e mesma chave
selada, que não foi aberta. Frases 2 e 3 ainda estão na
apresentação anterior; aplicar o mesmo processo nelas é
o passo seguinte, com o sim dele sobre esta amostra.

## Medido depois (frase 1, mesmo nível médio)

| código | vermelho antes → depois | fronteira de tick antes → depois | pico antes → depois |
|---|---|---|---|
| A | 5,8% → **2,1%** | 3,49× → **0,94×** | −16,3 → −17,1 dBFS |
| B | 6,2% → **1,4%** | 3,91× → **0,96×** | −15,6 → −17,3 dBFS |
| C | 6,2% → **1,4%** | 3,91× → **0,96×** | −15,6 → −17,3 dBFS |
| D | 8,7% → **2,3%** | 3,40× → **0,97×** | −15,6 → −17,1 dBFS |

Voz de origem no mesmo nível: vermelho 2,5%, fronteira
0,98×, pico −18,0 dBFS. Energia abaixo de 60 Hz depois:
0,002–0,009% do total; entre 6–8 kHz: 0,002–0,006%.
Crista nos instantes vermelhos do A depois: 16,4 / 9,2 /
16,8 / 12,7 / 7,8 dB (0,6 s e 2,1 s são transições de
consoante, onde a crista é naturalmente alta também na
origem). Página do espectrograma atualizada na mesma
escala de cores (−75 a −15 dB), para comparar honesto.

Isto é mudança de **tocador/geração**, não de método de
seleção de pontos: nenhum parâmetro do método mudou, o
arquivo `PONTOS-VIRADA-PARAMETROS.json` segue intacto,
SHA-256
`33943bf4ad0bb9a4149104087da0c74beb7670ec35ea84a9e8f3d9ed666aa44f`,
commit `d922a58`. A escuta da frase 1 recomeça do zero
nesta versão; notas anteriores ficam registradas como
escuta das apresentações anteriores.

TAF criado por Julio Cesar Campos Machado com Muse.
