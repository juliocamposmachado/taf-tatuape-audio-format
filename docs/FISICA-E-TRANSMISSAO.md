# Física e transmissão — do ar ao espaço profundo

Este documento explica, com seriedade, a física e a eletrônica que
sustentam o TAF: como o som vira número, por que a tabela de amostras
é redundante, o que o MIDI provou em 1983 e o que muda quando a
transmissão sai da Terra. É o resumo técnico do livro companheiro
[*A Composição do Som: Eletricidade e Ressonância*](https://juliocamposmachado.github.io/livro-composicao-do-som/).

## 1. O som é vibração

Som é uma onda de pressão se propagando no ar. Uma fonte vibrante —
uma corda, uma membrana, as cordas vocais — empurra e puxa as
moléculas do ar, e essa perturbação viaja a ~343 m/s (no ar, a 20 °C)
até o ouvido, onde faz o tímpano vibrar nas mesmas frequências.

Três grandezas descrevem a onda:

- **Frequência (Hz)**: oscilações por segundo → **tom**. A referência
  universal é Lá4 = 440 Hz. Dobrar a frequência sobe uma oitava.
- **Amplitude**: o deslocamento máximo da pressão → **volume**
  (percebido em escala logarítmica, o decibel).
- **Forma de onda**: o desenho de cada ciclo. Pelo teorema de
  Fourier, qualquer forma de onda periódica é uma soma de senoides
  (**harmônicos**) em múltiplos inteiros da fundamental. A receita de
  harmônicos é o **timbre** — a assinatura que distingue um piano de
  um violino na mesma nota.

É aqui que mora a ideia do TAF: se o som é *gerado* por causas
simples (uma frequência, uma receita de harmônicos, um envelope), ele
pode ser **descrito** por essas causas — não precisamos fotografar a
onda inteira.

## 2. Da vibração ao número: eletricidade e amostragem

Um microfone é um transdutor: a pressão do ar move uma membrana
ligada a uma bobina (ou a um capacitor), produzindo uma **tensão
elétrica** proporcional à pressão instantânea. Essa tensão contínua é
digitalizada por um conversor analógico-digital (ADC):

1. **Amostragem**: medir a tensão em instantes regulares. O teorema de
   Nyquist–Shannon exige amostrar a pelo menos o dobro da maior
   frequência de interesse: para os ~20 kHz do ouvido humano, o padrão
   é 44.100 amostras por segundo.
2. **Quantização**: arredondar cada medida para um número inteiro
   (16 bits = 65.536 níveis, no CD).

O resultado é o WAV: 44.100 números por segundo por canal — 1,4
milhões de bits por segundo em estéreo. Fiel, e gigantesco.

### 2.1 A redundância: os "zeros do binário"

Considere uma nota de piano de meio segundo. Na tabela de amostras,
são ~22.050 números. Mas a informação real ali é minúscula: "Lá4,
harmônicos de piano, ataque rápido, decaindo por meio segundo". A
tabela repete, número após número, o que uma instrução curta já diz.
Essa repetição é a **redundância** — os zeros do binário que o TAF
se propõe a remover.

Os codecs de onda atacam a redundância por outros caminhos:

- **FLAC** (sem perda): prediz cada amostra a partir das anteriores e
  guarda só o erro — ainda é a onda, comprimida.
- **MP3/AAC/Opus** (com perda): descartam o que o ouvido mal percebe
  (mascaramento psicoacústico) — a onda, menor e degradada.

O TAF troca de estratégia: em vez de comprimir a fotografia, guarda a
**receita**. Para sons que nascem de causas simples e conhecidas —
instrumentos sintetizáveis, voz modelável, sons instrucionais — a
receita é ordens de magnitude menor que a fotografia.

## 3. O precedente: MIDI (1983)

O MIDI provou o conceito há mais de 40 anos: uma música inteira como
instruções ("nota 60, força 80, 1 segundo") cabe em kilobytes e é
executada por um sintetizador. As limitações históricas — timbres
dependentes do aparelho, pouca nuance — são do *ecossistema* dos anos
80, não da ideia. O TAF atualiza a ideia: o timbre viaja **dentro**
do arquivo (harmônicos + envelope), o formato é legível e aberto, e a
Parte 2 estende as instruções à voz (fonemas, entonação, picos de
frequência).

## 4. Transmissão: banda, energia e distância

Transmitir áudio é mover bits por um canal com **largura de banda**
limitada. O tempo de transmissão de uma mensagem é, simplesmente:

```
tempo = tamanho (bits) ÷ taxa do enlace (bits/s)
```

E o tamanho é `bitrate × duração`. Logo, reduzir o bitrate reduz
proporcionalmente o tempo de transmissão — e, num transmissor, tempo
é **energia**: cada segundo transmitindo consome bateria e ocupa a
antena.

### 4.1 Na Terra

Numa conexão discada (56 kbps) ou num enlace rural fraco, um stream
MP3 de 64 kbps nem cabe; um stream TAF de ~2 kbps cabe com folga de
25×. É o caso de uso da Rádio Tatuapé FM: rádio inteira em banda
mínima.

### 4.2 Fora da Terra: o caso Terra–Marte

Comunicações de espaço profundo vivem no extremo: a distância
Terra–Marte varia de **55 a 401 milhões de km**, e os enlaces diretos
com sondas operam na casa de **poucos kbps** (relés orbitais chegam a
Mbps, mas a energia e as janelas de contato continuam preciosas).

**O peso de 1 minuto de áudio:**

| Formato | Bitrate | 1 minuto |
|---|---:|---:|
| MP3 música | 128 kbps | 960 KB |
| MP3 voz | 64 kbps | 480 KB |
| TAF voz (v1) | 8,5 kbps | 64 KB |
| TAF música (demo) | ~2 kbps | 15 KB |

**Tempo para enviar esse minuto:**

| Enlace | MP3 64 kbps | TAF voz | TAF música |
|---|---:|---:|---:|
| 2 kbps | 32,0 min | 4,2 min | 1,0 min |
| 10 kbps | 6,4 min | 0,8 min | 0,2 min |
| 100 kbps | 0,6 min | 0,1 min | ~0,0 min |

**O que não muda:** a latência da luz. A 55 milhões de km, o sinal
leva **3,1 minutos** só de ida; a 401 milhões, **22,3 minutos**. Nenhum
formato resolve isso — é física, o limite da velocidade da luz
(299.792 km/s).

**O que muda:** tudo o resto. Arquivo 8–30× menor significa
transmissão 8–30× mais curta: menos energia da bateria da sonda, mais
mensagens por janela de contato, menos ocupação da Deep Space
Network. E há um bônus estrutural: **instruções são robustas** — se um
trecho se perde no caminho, a frase ainda se reconstrói a partir dos
fonemas vizinhos; na onda comprimida, o buraco vira ruído ou silêncio.

**A ressalva honesta:** agências espaciais já usam codecs eficientes
(Opus e codecs próprios), e o TAF não substitui gravações arbitrárias.
O ganho do TAF está no áudio que **nasce de instruções**: avisos
gerados, comandos falados, música, mensagens de voz sintetizáveis —
exatamente o tráfego rotineiro de uma tripulação ou de uma sonda que
"fala" com a Terra. Nesse terreno, a física é clara: menos bits,
menos tempo, menos energia.

## 5. Resumo físico

1. O som é vibração descrita por frequência, amplitude e harmônicos.
2. A digitalização fotografa a onda 44.100 vezes por segundo — fiel e
   redundante.
3. O MP3 comprime a fotografia descartando o inaudível; o TAF guarda
   a receita e gera a onda na reprodução.
4. Em qualquer enlace — discado ou interplanetário — tempo de
   transmissão é tamanho ÷ taxa: instruções vencem a onda por ordens
   de magnitude, sem tocar na latência da luz.
