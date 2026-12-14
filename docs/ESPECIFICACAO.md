# Especificação do TAF

Este documento especifica os dois formatos do TAF — Tatuape Audio
Format: a Parte 1 (`tatuape/1`, música por instruções) e o binário
`TAF2` da Parte 2 (voz falada por instruções). É a referência para quem
quer escrever um tocador, um editor ou um conversor compatível.

## 1. Parte 1 — `tatuape/1` (música)

### 1.1 Natureza do formato

Um arquivo `.tatuape` é um documento **JSON** UTF-8 que descreve uma
partitura executável: instrumentos (timbres) e notas (eventos). Um
tocador compatível lê o documento e **sintetiza** o áudio; nenhum dado
de onda é armazenado.

### 1.2 Estrutura do documento

```json
{
  "formato": "tatuape/1",
  "titulo": "Demo Tatuapé — primeira música do formato",
  "bpm": 120,
  "instrumentos": {
    "piano": {"harmonicos": [1.0, 0.5, 0.25, 0.12], "ataque": 0.005, "decaimento": 1.2},
    "baixo": {"harmonicos": [1.0, 0.3, 0.1], "ataque": 0.01, "decaimento": 0.6}
  },
  "notas": [
    {"n": "Do4", "t": 0.0, "d": 0.9, "v": 0.85, "i": "piano"}
  ]
}
```

### 1.3 Campos de topo

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `formato` | string | sim | Identificador de versão: `"tatuape/1"` |
| `titulo` | string | não | Título da obra (exibição) |
| `bpm` | número | não | Andamento de referência (informativo na v1) |
| `instrumentos` | objeto | sim | Mapa nome → definição de timbre |
| `notas` | lista | sim | Eventos de nota (ver 1.5) |

### 1.4 Instrumentos

Cada instrumento é um objeto com:

| Campo | Tipo | Padrão | Descrição |
|---|---|---|---|
| `harmonicos` | lista de números | `[1.0]` | Amplitude relativa de cada harmônico (1º = fundamental, 2º = 2× a frequência, ...) |
| `ataque` | número (s) | `0.005` | Tempo de subida do envelope até o pico |
| `decaimento` | número (1/s) | `1.0` | Taxa do decaimento exponencial após o ataque; `0` = sustentação plena |

O timbre de um instrumento é, portanto, uma **assinatura espectral
estática** (os harmônicos) combinada a um **envelope temporal**
(ataque/decaimento). Exemplos de leitura: um piano tem harmônicos
decrescentes e decaimento rápido; um órgão teria harmônicos ímpares e
decaimento ~0.

### 1.5 Notas

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `n` | string | um de `n`/`hz` | Nome da nota em português: `Do`, `Do#`, `Re`, `Re#`, `Mi`, `Fa`, `Fa#`, `Sol`, `Sol#`, `La`, `La#`, `Si` + oitava (ex.: `La4`) |
| `hz` | número | um de `n`/`hz` | Frequência direta em Hz (alternativa a `n`) |
| `t` | número (s) | sim | Instante de início |
| `d` | número (s) | sim | Duração |
| `v` | número 0–1 | não (0,8) | Volume |
| `i` | string | não (`"piano"`) | Nome do instrumento |

A conversão nome → frequência segue o temperamento igual com Lá4 =
440 Hz: `midi = 12·(oitava+1) + semitom`, `hz = 440 · 2^((midi−69)/12)`.

### 1.6 Síntese de referência

O tocador de referência (`tatuape.py`) renderiza a 44.100 Hz mono:

1. Para cada nota, gera `Σ aₖ·sin(2π·hz·(k+1)·t)` sobre os harmônicos
   `aₖ` do instrumento, normalizado por `max(1, Σaₖ)`.
2. Aplica o envelope `env(t) = min(1, t/ataque) · exp(−t·decaimento)`
   (com `decaimento = 0`, apenas o ataque).
3. Multiplica pelo volume `v` e soma no buffer mixado.
4. Normaliza o buffer pelo pico (0,9 de fundo de escala) e quantiza
   para PCM 16-bit quando exporta WAV.

Implementações alternativas podem usar síntese física, wavetables ou
outros motores — o formato guarda a **intenção musical**, não uma
forma de onda específica. "Sem perda" refere-se às instruções; o
timbre final é responsabilidade do sintetizador.

### 1.7 Comandos do tocador de referência

```bash
python3 tatuape.py info demo.tatuape            # tamanhos e comparação
python3 tatuape.py render demo.tatuape out.wav  # renderiza WAV 44,1 kHz
python3 tatuape.py tocar demo.tatuape           # renderiza e toca (aplay)
```

## 2. Parte 2 — binário `TAF2` (voz)

A Parte 2 representa fala como uma sequência de **segmentos** de até
20 ms (2 ticks de 10 ms), cada um com classe, tom (F0), energia e os
polos do trato vocal (formantes e polos complementares). A
representação legível é JSON (`*.taf2.json`); a representação de
transporte é o binário limpo `TAF2`.

### 2.1 Cabeçalho

| Campo | Codificação |
|---|---|
| Magic | `TAF2` (4 bytes ASCII) |
| Versão | 1 byte (2) |
| sr_code | 1 byte (0 = 16 kHz) |
| tick_ms | 1 byte (10) |
| flags | 1 byte (0; reservado p/ contêiner unificado) |
| Nº de segmentos | varint |
| Título | 1 byte de tamanho + UTF-8 |

### 2.2 Segmentos

| Campo | Codificação |
|---|---|
| Duração | varint (ticks de 10 ms) |
| Classe + nº de polos | 1 byte: classe nos 2 bits baixos (0 silêncio, 1 vozeado, 2 fricativo, 3 misto), nº de polos nos bits altos |
| F0 (vozeado/misto) | delta zigzag-varint, quantizado em 5 cents (log, ref. 55 Hz) |
| Energia | delta zigzag-varint, passos de 0,5 dB (clamp −60…0 dBFS) |
| Cada polo: frequência | delta zigzag-varint por índice, quantizado em 6 mel |
| Cada polo: largura de banda | delta zigzag-varint por índice, escala log (16 passos/oitava a partir de 40 Hz) |

A quantização é **perceptual**: 5 cents de F0 e 6 mel de formante
estão abaixo do limiar de discriminação do ouvido para esses
parâmetros, e o delta-coding explora a continuidade natural da fala
(segmentos vizinhos diferem pouco). O resultado medido: o binário fica
**12× menor que o JSON** equivalente e **30× menor que o WAV**.

Exemplo real (início de `demo.taf2`):

```
54 41 46 32 02 00 0a 00 83 02 22 52 c3 a1 64 69 6f 20 ...
"TAF2"      v2 sr tick fl  259 seg.  título (34 bytes)
```

### 2.3 Síntese de referência (voz)

Modelo fonte-filtro clássico, parâmetros constantes por segmento:
excitação por trem de impulsos na F0 (vozeado), ruído branco
(fricativo) ou mistura (misto) → filtro só-polos do trato vocal →
de-ênfase `1/(1 − 0,97z⁻¹)` → ganho por tick seguindo a energia
guardada. Detalhes e medições em [PARTE2-VOZ.md](PARTE2-VOZ.md).

## 3. Versionamento

- `tatuape/1` — Parte 1 atual (música, JSON).
- `TAF2` v2 — binário de voz atual.
- `tatuape/2` (planejado) — contêiner unificado com trilhas de notas e
  de voz no mesmo arquivo; o byte `flags` do `TAF2` já reserva espaço
  para isso.

Mudanças incompatíveis sobem o número de versão; tocadores devem
recusar versões desconhecidas em vez de adivinhar.
