# TAF Parte 2 — voz falada por instruções

A Parte 1 guarda a **partitura da música**. A Parte 2 guarda a
**partitura da fala**: em vez de 16.000 amostras por segundo, guarda
segmentos curtos com o tom da voz (F0), os formantes — os **picos de
frequência** que o ouvido usa para reconhecer cada fonema —, a energia
e o tipo de cada trecho. O reconstrutor sintetiza a fala por
fonte-filtro.

Este documento registra o método da v1 (medida e funcional), o desenho
da v2 (em desenvolvimento) e o estado honesto de cada uma. O relatório
original da v1, com todos os detalhes, é
[`parte2-voz/PARTE2.md`](../parte2-voz/PARTE2.md).

## 1. Por que a voz é o problema difícil

Uma nota de piano é quase estacionária: uma instrução descreve meio
segundo de som. A fala muda a cada 10–20 ms: a boca muda de forma, o
tom sobe e desce (entonação), consoantes explodem e somem. E o ouvido
reconhece cada fonema pelos **picos de frequência** do espectro (os
formantes: é o que faz um "a" soar "a" e um "i" soar "i"). Guardar a
fala como instruções exige capturar, a cada instante: **qual fonema,
com que melodia, com que assinatura espectral** — sem inflar o
arquivo, porque a alma do TAF é tirar os zeros do binário, nunca
engordá-lo.

## 2. v1 — análise LPC + polos do trato vocal (medida)

### 2.1 Análise (`voz.py analisar`)

- Áudio de trabalho: 16 kHz mono; quadros de 25 ms a cada 10 ms.
- **F0**: autocorrelação normalizada (60–400 Hz) com interpolação
  parabólica, guarda contra erro de oitava e suavização por mediana.
- **Classe do quadro**: silêncio / vozeado / misto / fricativo, por
  energia e força da autocorrelação.
- **Formantes F1–F4**: picos do envelope LPC (ordem 16), rastreados
  por programação dinâmica (Viterbi) em escala mel.
- **Polos do trato vocal**: raízes do polinômio LPC. Medição decisiva
  do protótipo: **só os 4 formantes não dão inteligibilidade** (WER
  1,0); os polos complementares (vales do envelope) e os polos reais
  (inclinação espectral) são o que torna a fala reconhecível.
- **Segmentação**: quadros vizinhos parecidos viram um segmento de até
  20 ms com F0, formantes, energia e polos medianos.

### 2.2 Síntese (`voz.py sintetizar`)

Fonte-filtro clássico: trem de impulsos na F0 (vozeado) ou ruído
branco (fricativo) → filtro só-polos dos polos do segmento →
de-ênfase → ganho por tick seguindo a energia guardada.

### 2.3 Binário limpo `TAF2`

Cabeçalho mínimo + segmentos com quantização perceptual (F0 em 5
cents, polos em 6 mel, energia em 0,5 dB) e delta-coding. Especificação
em [ESPECIFICACAO.md](ESPECIFICACAO.md#2-parte-2--binário-taf2-voz).

### 2.4 Resultados da v1 (medidos)

| Material | Tamanho | WER (Whisper) |
|---|---:|---:|
| Demo (frase TTS limpa, 5,22 s) | 5.536 B (**8,48 kbps**) | **0,188** |
| Voz real (nota de voz, 4,43 s) | 4.674 B (**8,43 kbps**) | **0,750** |

A demo reconstruída é reconhecível ("…a rádio que toca sozinha, direto
de São Paulo para o mundo inteiro", com tropeço em "Tatuapé FM"). A
voz real sai parcial: o esqueleto da frase aparece, mas consoantes e
nasais se perdem. O timbre é robótico (buzz de vocoder clássico).

**Limitações da v1, honestas:** excitação por impulsos puros (buzz);
modelo só-polos sem zeros → nasais fracas (/m/, /n/, vogais nasais do
português); F0 plana dentro do segmento (prosódia achatada);
fricativas sem detalhe acima de 6 kHz; gravações ruidosas geram polos
espúrios.

## 3. v2 — fonética + entonação + picos de frequência (em desenvolvimento)

### 3.1 O desenho

A v2 muda o centro da representação, a partir de duas observações do
autor ao ouvir a v1: a reconstrução precisa seguir **a entonação de
cada frase** e **os picos de frequência de cada fonema** — "é pelo
pico de expressão fonética que a gente ouve". E com uma restrição
dura: **o arquivo não pode inflar** — tem que continuar muito abaixo
de um MP3 de voz (meta ≤ ~10 kbps).

As instruções da v2 guardam, por fonema:

- a **sequência de fonemas** (transcrição fonêmica pt-BR);
- **durações** de cada fonema;
- a **curva de entonação** (F0 ao longo da frase, quantizada);
- **energia** por trecho;
- os **picos espectrais dominantes** de cada fonema (formantes e
  assinatura de frequência, esparsos — só os dominantes, não o
  espectro inteiro).

A ressíntese é guiada por esses picos para moldar o timbre de cada
fonema, e pela curva de F0 para reproduzir a melodia original da
frase.

### 3.2 Medições preliminares da v2 (honestas)

Medido em 2026-12-14 sobre os mesmos dois materiais
(`parte2-voz/v2/medicoes.json`):

| Métrica | v1 | v2 | Leitura |
|---|---:|---:|---|
| Demo: tamanho | 5.536 B (8,48 kbps) | **3.661 B (5,61 kbps)** | v2 menor ✓ |
| Demo: correlação de F0 (entonação) | 0,275 | **0,742** | v2 preserva a melodia muito melhor ✓ |
| Demo: WER | **0,188** | 0,438 | v2 pior ✗ |
| Demo: MCD (distância espectral) | **36,8 dB** | 54,5 dB | v2 pior ✗ |
| Real: tamanho | 4.674 B (8,43 kbps) | **2.515 B (4,54 kbps)** | v2 menor ✓ |
| Real: correlação de F0 | 0,315 | **0,706** | v2 melhor ✓ |
| Real: WER | **0,750** | 0,833 | v2 pior ✗ |

**Veredito honesto:** a v2 cumpre duas das três promessas — arquivo
menor e entonação fiel —, mas a **inteligibilidade regrediu**. A
assinatura espectral por fonema ainda não captura detalhe suficiente
para o ouvido (e para o reconhecedor) distinguir os sons. **A v2 não
está pronta**; a v1 continua sendo a referência de inteligibilidade.

### 3.3 Próximos passos da v2

1. **Picos mais ricos onde importa**: aumentar a resolução espectral
   nas vogais e transições (onde o WER se perde), mantendo o teto de
   ~10 kbps por quantização adaptativa.
2. **Zeros nasais**: 1–2 antirressonâncias por segmento quando
   detectadas — a maior perda conhecida da v1 na voz real.
3. **Excitação mais natural**: pulso glotal com jitter/shimmer leves
   para reduzir o buzz.
4. **Critério de aceite**: a v2 só substitui a v1 quando o WER da demo
   voltar a ≤ 0,2 **e** o da voz real melhorar, com a correlação de
   F0 mantida ≥ 0,7 e o arquivo ≤ ~10 kbps. Medir, não prometer.

## 4. Como reproduzir

```bash
cd parte2-voz
python3 voz.py info demo.taf2                    # tamanhos/comparação
python3 voz.py analisar demo-original-16k.wav    # gera a partitura
python3 voz.py sintetizar demo.taf2.json saida.wav
```

Ouça `demo-reconstruida-binario.wav` (v1) e
`v2/demo-v2-reconstruida-binario.wav` (v2 preliminar) ao lado dos
originais. Metodologia completa das medições em
[RESULTADOS.md](RESULTADOS.md).
