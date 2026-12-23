# TAF por pontos de virada — nota de equalização da saída (rodada 1)

Registro de transparência, 2026-12-23 (America/Sao_Paulo).

O Julio abriu a página do espectrograma da frase 1 (áudios
A–D, apresentação corrigida) e relatou: "onde está tudo
vermelho, é tudo estouro... A parte vermelha está sendo o
problema. Tem que equalizar aquela parte para não estourar...
Tenta reduzir ou mutar esses pedaços vermelhos... mutar eu
acho que não dá porque faz parte da engenharia da frase. Mas
tem que equalizar a saída desse canal."

## Onde estava o vermelho (medição)

1. No gráfico de picos da página, barra vermelha significa
   pico de 10 ms acima de −20 dBFS. Nos 4 códigos da frase 1,
   13% a 16% do tempo estava vermelho — vogais fortes, com
   pico máximo entre −14,6 e −15,7 dBFS, longe do teto
   digital (0 dBFS). Não era clipping.
2. No espectrograma em si (escala fixa −75 a −15 dB), pixel
   vermelho era quase zero; o amarelo forte morava no fundo,
   abaixo de 300 Hz.
3. O achado principal: **35% a 52% da energia dos 12 áudios
   reconstruídos estava abaixo de 60 Hz** (frase 1: 35% a
   49%), com deslocamento DC médio de 0,006 a 0,010 e picos
   de subgrave abaixo de 80 Hz chegando a −13,7 dBFS. Na voz
   de origem, a energia abaixo de 60 Hz é 0,00% e o DC é
   praticamente zero. É subgrave gerado na reconstrução —
   inaudível como nota, mas empurra o alto-falante e faz a
   caixa estourar nas sílabas fortes. No agudo extremo
   (6.000–8.000 Hz) não havia vermelho: máximo entre −37 e
   −42 dB por célula, depois da apresentação corrigida.

## Equalização aplicada (igual nos 12, sem mutar nada)

- Filtro passa-alta em 70 Hz (Butterworth, fase zero),
  removendo o subgrave/DC da reconstrução sem tocar na voz
  (fundamental em torno de 160 Hz).
- Compressor suave só nos picos: limiar −26 dBFS, razão 4:1,
  joelho suave de 6 dB, ataque 3 ms, liberação 120 ms.
  Redução máxima medida: 4,0 a 6,7 dB, só nos instantes de
  pico. Nenhum pedaço da frase foi mutado nem achatado.
- Ganho fixo de compensação de +1 dB, igual para todos.

## Medido depois

- Energia abaixo de 60 Hz: de 35–52% para **0,08–0,65%**
  do total nos 12. DC médio praticamente zero.
- Tempo em vermelho no gráfico de picos (acima de −20 dBFS):
  frase 1 de 13–16% para **6–9%**; nos 12, de 11–18% para
  5–9%. O vermelho que resta é vogal forte natural, como na
  voz de origem normalizada (10% do tempo acima de −20 dBFS
  no mesmo nível médio).
- WAV: média entre −33,7 e −34,5 dBFS; picos entre −14,8 e
  −16,7 dBFS. A média desceu porque quase metade da energia
  era subgrave inaudível; a voz em si não foi abaixada na
  mesma proporção.

Isto é ajuste de **apresentação de escuta**, não de método.
Nenhum parâmetro do método mudou: o arquivo
`PONTOS-VIRADA-PARAMETROS.json` segue intacto, SHA-256
`33943bf4ad0bb9a4149104087da0c74beb7670ec35ea84a9e8f3d9ed666aa44f`,
commit `d922a58`. Mesmas frases, mesma voz, mesmo tocador,
mesma ordem embaralhada e mesma chave selada, que só abre
depois das notas.

Registro para a próxima rodada: o subgrave/DC é assinatura
da reconstrução atual e deve ser corrigido no tocador (não
só na apresentação) — a partitura não deve gerar energia
abaixo da voz.

TAF criado por Julio Cesar Campos Machado com Muse.
