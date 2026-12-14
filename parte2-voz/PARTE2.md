# TAF Parte 2 — voz falada por instruções + binário limpo

Protótipo funcional da Parte 2 do TAF (Tatuape Audio Format), construído em
2026-12-14 a pedido de Julio Cesar Campos Machado: *"a gente fez com a parte
de instrumento... fazer com a parte da fala também... começar a parte que faz
a compressão da fala também, a limpeza do binário"*.

A Parte 1 guardava a **partitura da música** (nota, tempo, timbre). A Parte 2
guarda a **partitura da fala**: em vez de 16.000 amostras por segundo, guarda
segmentos curtos com o tom da voz (F0), os formantes (a "forma da boca" que
define vogais e timbre), a energia e o tipo de cada trecho (vozeado,
fricativo, misto, silêncio). O tocador reconstrói a fala por síntese
fonte-filtro clássica. Tudo medido de verdade neste documento — nenhum
número inventado.

## Como funciona

### 1) Análise (`voz.py analisar`)

- Áudio de trabalho: **16 kHz mono** (padrão de fala).
- Quadros de **25 ms** a cada **10 ms** (tick).
- **F0 (tom da voz)**: autocorrelação normalizada (60–400 Hz) com
  interpolação parabólica, guarda contra erro de oitava e suavização por
  mediana móvel robusta (corrige saltos de oitava).
- **Tipo do quadro**: silêncio (limiar adaptativo de energia), vozeado
  (autocorrelação > 0,42), misto (0,22–0,42: fricativas vozeadas como
  /z/, /v/, /ʒ/) ou fricativo.
- **Formantes F1–F4**: picos do envelope espectral LPC (ordem 16,
  Levinson-Durbin implementado em numpy), rastreados ao longo do tempo por
  programação dinâmica (Viterbi) com custos de transição em escala mel.
- **Polos do trato vocal**: raízes do polinômio LPC de cada quadro — os
  pares complexos são os formantes e os polos complementares que desenham
  os vales do envelope; os polos reais (0 Hz e Nyquist) guardam a
  inclinação espectral. Medição importante do protótipo: **só os 4
  formantes não bastam** para inteligibilidade (WER 1,0 nos testes); os
  polos complementares são o que torna a fala reconhecível.
- **Segmentação** (a partitura): quadros vizinhos parecidos (mesma classe,
  F0 a menos de 0,07 oitava, formantes a menos de 55 mel, energia a menos
  de 9 dB) viram um segmento de no máximo 2 ticks (20 ms). Cada segmento
  guarda: duração, classe, F0 (mediana), F1–F4 rastreados (mediana, para
  leitura humana no JSON), energia em dB e a lista de polos (mediana dos
  quadros; polos reais entram se presentes em pelo menos metade deles).

### 2) Síntese (`voz.py sintetizar`)

Modelo fonte-filtro clássico, parâmetros constantes por segmento:

1. **Excitação**: trem de impulsos na F0 guardada (trechos vozeados) ou
   ruído branco (fricativos); trechos mistos somam os dois (55% pulsos).
2. **Trato vocal**: filtro só-polos montado dos polos do segmento
   (forma direta, estado contínuo entre ticks).
3. **De-ênfase** `1/(1 − 0,97z⁻¹)`: devolve a inclinação espectral da
   fonte glotal + radiação labial.
4. **Ganho por tick**: o RMS de saída de cada tick segue a energia (dB)
   guardada, com suavização por mediana de 3 ticks e limitador de joelho
   suave nos picos.

### 3) Binário limpo `TAF2` (`voz.py empacotar` / `desempacotar`)

Cabeçalho mínimo + segmentos com quantização perceptual e delta-coding:

| Campo | Codificação |
|---|---|
| Magic | `TAF2` (4 bytes) |
| Versão, sr_code, tick_ms, flags | 1 byte cada (2, 0=16 kHz, 10, 0) |
| Nº de segmentos | varint |
| Título | 1 byte de tamanho + UTF-8 |
| Por segmento: duração | varint (ticks de 10 ms) |
| Classe + nº de polos | 1 byte: classe nos 2 bits baixos (0 silêncio, 1 vozeado, 2 fricativo, 3 misto), nº de polos nos bits altos |
| F0 (vozeado/misto) | delta zigzag-varint, quantizado em **5 cents** (log, ref. 55 Hz) |
| Energia | delta zigzag-varint, passos de **0,5 dB** (clamp −60…0 dBFS) |
| Cada polo: frequência | delta zigzag-varint por índice, quantizado em **6 mel** |
| Cada polo: largura de banda | delta zigzag-varint por índice, escala log (**16 passos/oitava** a partir de 40 Hz) |

Exemplo real (início de `demo.taf2`, hex):

```
54 41 46 32 02 00 0a 00 83 02 22 52 c3 a1 64 69 6f 20 ...
"TAF2"      v2 sr tick fl  259 seg.  título (34 bytes): "Rádio Tatuapé FM — demo de voz"
```

O segmento 15 do demo, depois de desempacotar: vozeado, 2 ticks (20 ms),
F0 = 156,9 Hz, −12,0 dB, polos em 0 / 783 / 1522 / 2458 / 3250 / 4823 /
5283 / 6470 / 7984 Hz — os três primeiros pares complexos (783, 1522,
2458 Hz) são F1–F3 da vogal daquele instante.

## Resultados medidos

Materiais: **demo** = frase gerada com Piper TTS local (voz pt-BR
`pt_BR-faber-medium`): *"Rádio Tatuapé FM, a rádio que toca sozinha, direto
de São Paulo para o mundo inteiro"* (5,22 s). **Real** = nota de voz real
do Julio (4,43 s), transcrita pelo Whisper como *"não está tocando nada,
põe um som ambiente para a gente ouvir"*.

### Tamanhos (mesma fala, medido)

| Formato | Demo (5,22 s) | Real (4,43 s) |
|---|---:|---:|
| WAV 16 kHz 16-bit | 167.262 B (256 kbps) | 141.950 B (256 kbps) |
| JSON ingênuo da partitura | 66.293 B (101,5 kbps) | 54.105 B (97,6 kbps) |
| **TAF2 binário** | **5.536 B (8,48 kbps)** | **4.674 B (8,43 kbps)** |
| TAF2 + zlib | 4.324 B (6,62 kbps) | 3.573 B (6,45 kbps) |
| MP3 32k | 21.537 B (33,0 kbps) | 18.369 B (33,1 kbps) |
| MP3 64k | 42.957 B (65,8 kbps) | 36.621 B (66,1 kbps) |
| Opus 8k | 5.555 B (8,51 kbps) | 4.504 B (8,13 kbps) |
| Opus 16k | 10.599 B (16,2 kbps) | 8.631 B (15,6 kbps) |
| Opus 32k | 20.332 B (31,1 kbps) | 16.068 B (29,0 kbps) |

O TAF2 fica **30× menor que o WAV** e **12× menor que o próprio JSON**,
no mesmo patamar de tamanho do Opus 8k — mas com uma diferença de natureza:
o TAF2 guarda *instruções* (tom, formantes, energia), que podem ser
editadas, transpostas e re-sintetizadas com outra voz; o Opus guarda a onda
comprimida.

### Inteligibilidade (WER — Whisper small local, pt, beam 5; menor = melhor)

| Áudio | Demo | Real |
|---|---:|---:|
| Original | 0,000 | 0,000 (referência) |
| **TAF2 reconstruído (do binário)** | **0,188** | **0,750** |
| TAF2 reconstruído (da partitura JSON) | 0,125 | 0,667 |
| Teto LPC quadro a quadro (referência) | 0,125 | 0,500 |
| MP3 32k | 0,188 | 0,000 |
| Opus 8k | 0,062 | 0,500 |
| Opus 16k | 0,000 | 0,000 |

Transcrição da reconstrução do demo a partir do binário: *"ajuda a topete
fm a rádio que toca sozinha direto de são paulo para o mundo inteiro"* — a
frase é reconhecível, com tropeço no nome "Tatuapé FM". A nota de voz real
(noisy, gravada no celular) sai parcial: *"vem tocando para consumir e ter
pra gente ouvir"* — o esqueleto da frase aparece, mas consoantes e nasais
se perdem. **Não afirmamos qualidade que não medimos**: o timbre é robótico
(buzz de vocoder clássico), e o WER acima é a medida honesta.

## Limitações honestas

- **Timbre robótico**: excitação por impulsos puros gera o "buzz" típico de
  vocoder LPC dos anos 80. Falta jitter/shimmer naturais e fase glotal
  realista.
- **Consoantes e nasais fracas**: o modelo só-polos não tem zeros
  (antirressonâncias), que são essenciais para nasais (/m/, /n/, vogais
  nasais do português) e para oclusivas. É a maior perda na voz real.
- **Coarticulação e prosódia fina**: parâmetros constantes por segmento de
  20 ms suavizam transições rápidas; a entonação dentro do segmento é
  plana (F0 mediana).
- **Fricativas**: ruído branco filtrado pelos polos aproxima /s/, /ʃ/, mas
  sem o detalhe espectral acima de 6 kHz.
- **Voz real ruidosa**: a análise LPC de gravação de celular com ruído de
  fundo gera polos espúrios; a demo limpa de TTS sai muito melhor.
- **Um falante, sem identidade**: a partitura guarda o trato vocal medido,
  mas a reconstrução não preserva a identidade do falante como um codec
  neural faria.

## Próximos passos sugeridos

1. **Zeros nasais**: acrescentar 1–2 antirressonâncias por segmento quando
   detectadas (polos-zero via LPC com zeros ou análise de resíduo).
2. **Excitação mais natural**: pulso glotal LF + jitter/shimmer leves +
   mistura de aspiração nos vozeados.
3. **F0 por tick dentro do segmento** (2 valores: início/fim) para
   prosódia mais viva, com custo pequeno de bits.
4. **Unificar com a Parte 1**: um contêiner `tatuape/2` com trilhas de
   notas (instrumentos) e de voz no mesmo arquivo — a especificação já
   prevê o byte de flags para isso.
5. **Teste de escuta com o Julio** e, depois da aprovação dele, publicar no
   site/repo (README da Parte 2 + página de demo).

## Arquivos desta pasta

- `voz.py` — análise, síntese, empacotador/desempacotador e CLI
  (`analisar`, `sintetizar`, `empacotar`, `desempacotar`, `info`). Só
  numpy/scipy.
- `demo-original-16k.wav` / `real-original-16k.wav` — falas de entrada.
- `demo.taf2.json` / `real.taf2.json` — partituras legíveis.
- `demo.taf2` / `real.taf2` — binários limpos.
- `demo-reconstruida*.wav` / `real-reconstruida*.wav` — reconstruções da
  partitura e do binário.
- `demo-voz.html` — página de demonstração com players e tabelas.
- `diag-final.png` — espectrogramas e formas de onda (original ×
  reconstruída).
- `pt_BR-faber-medium.onnx` + `.venv/` — voz Piper e ambiente do Whisper
  usados para gerar/medir a demo (reprodução local).

Como ouvir: abra `demo-voz.html` no navegador, ou rode
`python3 voz.py info demo.taf2` e ouça `demo-reconstruida-binario.wav`.
