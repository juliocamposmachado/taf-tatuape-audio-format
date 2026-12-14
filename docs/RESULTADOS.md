# Resultados medidos

Todas as medições do TAF, com metodologia. Regra do projeto: **número
sem medição não entra** — e resultado ruim também é publicado.

## 1. Metodologia

- **Tamanhos**: bytes reais dos arquivos gerados neste repositório;
  bitrate = `bytes × 8 ÷ duração (s)`.
- **Inteligibilidade (WER)**: Whisper `small` local, português,
  beam 5, transcrevendo a reconstrução e comparando com a frase de
  referência. WER 0 = transcrição perfeita; menor é melhor.
- **Correlação de F0**: correlação de Pearson entre a curva de tom do
  original e a da reconstruída, nos quadros vozeados — mede se a
  **entonação** (a melodia da frase) foi preservada. 1 = idêntica.
- **MCD** (mel-cepstral distortion, dB): distância espectral média
  entre original e reconstruída — mede proximidade de **timbre**.
  Menor é melhor.
- **Materiais da Parte 2**: *demo* = frase gerada com Piper TTS local
  (voz pt-BR `pt_BR-faber-medium`): "Rádio Tatuapé FM, a rádio que
  toca sozinha, direto de São Paulo para o mundo inteiro" (5,22 s).
  *Real* = nota de voz real do Julio (4,43 s): "não está tocando
  nada, põe um som ambiente para a gente ouvir".

## 2. Parte 1 — demo musical

Demo: 15 notas, ~5,9 s (`demo.tatuape`), renderizada pelo tocador de
referência.

| Formato | Tamanho | Bitrate | Relação |
|---|---:|---:|---|
| **TAF** | **1.552 B** | **~2,1 kbps** | — |
| MP3 do render | 103.279 B | ~140 kbps | TAF **67× menor** |
| WAV do render | 564.524 B | 706 kbps | TAF **364× menor** |

Na densidade da demo, uma música de 3 minutos ocuparia ~47 KB em TAF
contra ~1,4 MB em MP3 64 kbps. Verifique você mesmo:

```bash
python3 tatuape.py info demo.tatuape
```

## 3. Parte 2 — voz

### 3.1 Tamanhos (mesma fala)

| Formato | Demo (5,22 s) | Real (4,43 s) |
|---|---:|---:|
| WAV 16 kHz 16-bit | 167.262 B (256 kbps) | 141.950 B (256 kbps) |
| JSON da partitura (v1) | 66.293 B (101,5 kbps) | 54.105 B (97,6 kbps) |
| **TAF2 v1 binário** | **5.536 B (8,48 kbps)** | **4.674 B (8,43 kbps)** |
| TAF2 v1 + zlib | 4.324 B (6,62 kbps) | 3.573 B (6,45 kbps) |
| **TAF2 v2 binário** | **3.661 B (5,61 kbps)** | **2.515 B (4,54 kbps)** |
| MP3 32k | 21.537 B | 18.369 B |
| MP3 64k | 42.957 B | 36.621 B |
| Opus 8k | 5.555 B | 4.504 B |
| Opus 16k | 10.599 B | 8.631 B |
| Opus 32k | 20.332 B | 16.068 B |

### 3.2 Inteligibilidade e fidelidade

| Áudio | WER demo | WER real | Corr. F0 demo | Corr. F0 real | MCD demo | MCD real |
|---|---:|---:|---:|---:|---:|---:|
| Original | 0,000 | 0,000 | — | — | — | — |
| MP3 32k | 0,188 | 0,000 | — | — | — | — |
| Opus 8k | 0,062 | 0,500 | — | — | — | — |
| Opus 16k | 0,000 | 0,000 | — | — | — | — |
| **TAF2 v1 (binário)** | **0,188** | **0,750** | 0,275 | 0,315 | **36,8** | **38,6** |
| TAF2 v1 (JSON) | 0,125 | 0,667 | — | — | — | — |
| Teto LPC quadro a quadro | 0,125 | 0,500 | — | — | — | — |
| **TAF2 v2 (binário)** | 0,438 | 0,833 | **0,742** | **0,706** | 54,5 | 53,7 |

Transcrições (Whisper) das reconstruções:

- v1 demo: *"ajuda a topete fm a rádio que toca sozinha direto de são
  paulo para o mundo inteiro"* — frase reconhecível, tropeço no nome.
- v1 real: *"vem tocando para consumir e ter pra gente ouvir"* —
  esqueleto da frase; consoantes e nasais perdidas.
- v2 demo: *"Rádio Tapopeche, a Rádio de Troca Sozinha, direto de São
  Paulo para o Rio de Janeiro"* — melodia certa, palavras trocadas.

### 3.3 Leitura honesta

- **Tamanho**: o TAF2 (v1 e v2) compete com o Opus 8k em bytes, com a
  diferença de natureza: instruções editáveis × onda comprimida.
- **Inteligibilidade**: a v1 empata com o MP3 32k na demo limpa e
  perde feio na voz real ruidosa (0,750). O Opus 16k, com o dobro do
  tamanho, é perfeito nos dois — é o estado da arte a perseguir.
- **Entonação**: a v2 mais que dobra a correlação de F0 (0,28 → 0,74):
  a melodia da frase agora é preservada. Mas o WER e o MCD pioraram —
  a v2 trocou detalhe espectral por melodia. **A v2 não está pronta**
  (critério de aceite em [PARTE2-VOZ.md](PARTE2-VOZ.md)).
- **Timbre**: robótico nas duas versões (vocoder clássico). Não
  afirmamos qualidade que não medimos.

## 4. Transmissão (calculado, não medido em enlace real)

A partir dos bitrates medidos acima, o tempo de transmissão de 1
minuto de áudio (`tempo = bitrate × 60 ÷ taxa do enlace`):

| Enlace | MP3 64 kbps (480 KB/min) | TAF voz 8,5 kbps (64 KB/min) | TAF música ~2 kbps (15 KB/min) |
|---|---:|---:|---:|
| 2 kbps | 32,0 min | 4,2 min | 1,0 min |
| 10 kbps | 6,4 min | 0,8 min | 0,2 min |
| 100 kbps | 0,6 min | 0,1 min | ~0,0 min |

Latência da luz Terra–Marte (55–401 milhões de km): 3,1–22,3 min só
de ida, inalterada por qualquer formato. Análise completa em
[FISICA-E-TRANSMISSAO.md](FISICA-E-TRANSMISSAO.md).

## 5. Reprodução

Todos os arquivos de medição estão no repositório: `demo.tatuape`,
`demo-render.wav`, `demo-tatuape-render.mp3`, `parte2-voz/*.taf2`,
`parte2-voz/v2/medicoes.json` e os WAVs originais e reconstruídos.
Quem quiser conferir: rode os comandos da seção 2 e compare com as
tabelas.
