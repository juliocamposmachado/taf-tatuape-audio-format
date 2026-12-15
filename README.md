# TAF — Tatuape Audio Format

**Áudio por instruções: a partitura em vez da onda.**

> 🎼 **O MP3 guarda a gravação do concerto. O TAF guarda a partitura — e o aparelho vira o músico que toca na hora. Por isso o arquivo é dezenas de vezes menor: partitura pesa gramas, gravação pesa quilos.**

[![Licença: MIT](https://img.shields.io/badge/licença-MIT-green.svg)](LICENSE)
[![Status: parte 1 publicada · parte 2 em desenvolvimento](https://img.shields.io/badge/status-parte%201%20publicada%20·%20parte%202%20em%20desenvolvimento-blue.svg)](#estado-do-projeto)
[![Demo ouvível](https://img.shields.io/badge/demo-ouvir%20no%20navegador-orange.svg)](https://juliocamposmachado.github.io/taf-tatuape-audio-format/)

> English summary: [README.en.md](README.en.md)

![Como o TAF funciona](img/como-funciona.webp)

O TAF guarda áudio como **instruções de execução** — nota, momento,
duração, volume e timbre — em vez de guardar a onda sonora ponto a
ponto. O tocador **sintetiza** o som no momento da reprodução. O
resultado, medido na demo pública: um arquivo **67× menor que o MP3**
equivalente, transmitível a **~2 kbps** — uma rádio inteira numa
conexão discada.

> 🌐 **Site oficial (demo ouvível):** https://juliocamposmachado.github.io/taf-tatuape-audio-format/

![Comparação de tamanhos: WAV, FLAC, MP3 e TAF](img/comparacao-tamanhos.png)

## Índice

- [O que é o TAF](#o-que-é-o-taf)
- [A física e a eletrônica por trás](#a-física-e-a-eletrônica-por-trás)
- [A inspiração: o MIDI de 1983](#a-inspiração-o-midi-de-1983)
- [Pesquisa de anterioridade](#pesquisa-de-anterioridade)
- [Arquitetura — Parte 1: música por instruções](#arquitetura--parte-1-música-por-instruções)
- [Parte 2: voz falada por instruções](#parte-2-voz-falada-por-instruções)
- [Resultados medidos](#resultados-medidos)
- [Limites honestos](#limites-honestos)
- [Aplicações](#aplicações)
- [Como usar](#como-usar)
- [Vídeos](#vídeos)
- [Documentação](#documentação)
- [Roadmap](#roadmap)
- [Como contribuir](#como-contribuir)
- [Estado do projeto](#estado-do-projeto)
- [Autores, créditos e licença](#autores-créditos-e-licença)

## O que é o TAF

Um arquivo de áudio comum (WAV, MP3) guarda a **onda**: dezenas de
milhares de números por segundo descrevendo a pressão do ar instante a
instante. O TAF guarda as **causas** do som: quais notas tocar, quando,
por quanto tempo, com que volume e com que timbre. Na reprodução, um
sintetizador reconstrói a onda a partir dessas instruções.

É a diferença entre guardar a **fotografia de uma orquestra tocando** e
guardar a **partitura**: a partitura é minúscula, editável e
transponível — e a música nasce de novo a cada execução, sem perda de
compressão, porque não há cópia degradada: há instruções executadas.

| | WAV / MP3 | TAF |
|---|---|---|
| O que guarda | A onda (amostras) | As instruções (partitura) |
| 1 min de música | ~960 KB (MP3 128 kbps) | ~15 KB (demo, ~2 kbps) |
| Editar uma nota | Regravar / cortar áudio | Trocar um número |
| Mudar o tom | Processar a onda (artefatos) | Somar um valor às notas |
| Perda de compressão | MP3 descarta informação | Não há: o som é gerado na reprodução |

## A física e a eletrônica por trás

**O som, fisicamente**, é vibração do ar: uma fonte (corda, membrana,
cordas vocais) empurra e puxa o ar, criando ondas de pressão. Três
propriedades dessa onda definem o que ouvimos:

- **Frequência** (Hz) — quantas oscilações por segundo. É o **tom**:
  Lá4 = 440 Hz, Dó4 ≈ 261,6 Hz.
- **Amplitude** — a altura da oscilação. É o **volume**.
- **Forma da onda** — o desenho fino de cada oscilação, composto pela
  soma de harmônicos (múltiplos da frequência fundamental). É o
  **timbre**: o que distingue um piano de um violino tocando a mesma nota.

**Eletricamente**, um microfone transforma a pressão do ar em tensão
elétrica oscilante. O conversor analógico-digital (ADC) **amostra**
essa tensão — no áudio comum, 44.100 vezes por segundo — e guarda cada
amostra como um número. É assim que nasce o WAV: uma tabela gigante de
números.

O problema: essa tabela é **redundante**. Uma nota de piano sustentada
por meio segundo são ~22.000 números que dizem, no fundo, uma coisa só:
"toque Lá4, assim, por meio segundo". São os "zeros do binário" — bits
gastos repetindo o que uma instrução curta descreveria. O MP3 reduz
esse desperdício descartando o que o ouvido mal percebe, mas continua
guardando a onda. O TAF ataca a raiz: **guarda a instrução e descarta
a tabela**.

A demonstração completa dessa física — vibração, eletricidade,
ressonância, amostragem e transmissão — está no livro companheiro do
projeto, [*A Composição do Som: Eletricidade e Ressonância*](https://juliocamposmachado.github.io/livro-composicao-do-som/)
e no documento [docs/FISICA-E-TRANSMISSAO.md](docs/FISICA-E-TRANSMISSAO.md).

## A inspiração: o MIDI de 1983

Em 1983, a indústria musical criou o **MIDI** (Musical Instrument
Digital Interface): em vez de gravar o som, os computadores passaram a
guardar instruções — "toque a nota 60, com força 80, por 1 segundo".
Um arquivo MIDI de uma música inteira tem poucos kilobytes. O MIDI
provou, há mais de 40 anos, que **áudio por instruções funciona**.

Mas o MIDI nasceu limitado: timbres pobres e dependentes do aparelho,
pouca nuance expressiva, nenhum caminho para voz ou texturas. O TAF
retoma a ideia com síntese moderna: instrumentos descritos por
harmônicos e envelopes dentro do próprio arquivo, um formato legível
(JSON na parte 1), e um caminho híbrido em desenvolvimento — partitura
+ resíduo de áudio real onde a partitura não alcança (voz, texturas).

## Pesquisa de anterioridade

Antes de afirmar qualquer novidade, pesquisamos o estado da arte até
14/12/2026. Os ingredientes do TAF têm precedentes claros — MIDI
(1983) e trackers guardam música como instruções; vocoders e o
Codec2 guardam voz como parâmetros —, mas nenhum formato aberto
único reunia música com timbre dentro do arquivo **e** voz por
instruções fonéticas, com especificação simples, demo pública e
medições publicadas, mirando 1–3 kbps. O relatório completo, com
metodologia, tabela comparativa e fontes, está em
[docs/PESQUISA-ANTERIORIDADE.md](docs/PESQUISA-ANTERIORIDADE.md)
(resumo em inglês:
[docs/PRIOR-ART-RESEARCH.md](docs/PRIOR-ART-RESEARCH.md)). Se você
encontrar um precedente equivalente anterior, abra uma issue: o
relatório será corrigido e o precedente, creditado.

## Arquitetura — Parte 1: música por instruções

A Parte 1 (publicada, neste repositório) representa música como um
documento JSON `tatuape/1` com três blocos:

1. **Instrumentos** — cada instrumento é descrito pelo seu timbre:
   amplitudes dos harmônicos, tempo de ataque e taxa de decaimento do
   envelope.
2. **Notas** — cada nota guarda nome ou frequência (`hz`), instante de
   início `t`, duração `d`, volume `v` e instrumento `i`.
3. **Metadados** — título, andamento (bpm) e versão do formato.

```json
{
  "formato": "tatuape/1",
  "titulo": "Minha música",
  "bpm": 120,
  "instrumentos": {
    "piano": {"harmonicos": [1.0, 0.5, 0.25, 0.12], "ataque": 0.005, "decaimento": 1.2}
  },
  "notas": [
    {"n": "Do4", "t": 0.0, "d": 0.9, "v": 0.85, "i": "piano"},
    {"n": "Mi4", "t": 0.5, "d": 0.9, "v": 0.85, "i": "piano"}
  ]
}
```

O tocador (`tatuape.py`) sintetiza cada nota por **síntese aditiva**:
soma senoides nos harmônicos do instrumento, aplica o envelope
(ataque exponencial + decaimento) e mistura tudo num buffer de
44.100 Hz, normalizado. A especificação completa do formato está em
[docs/ESPECIFICACAO.md](docs/ESPECIFICACAO.md).

## Parte 2: voz falada por instruções

A Parte 2 (em desenvolvimento, pasta `parte2-voz/`) estende a ideia
para a **fala**: em vez de 16.000 amostras por segundo, guarda a
"partitura da voz" — segmentos curtos com o tom (F0), os formantes
(os picos de frequência que definem vogais e timbre), a energia e a
classe de cada trecho (vozeado, fricativo, misto, silêncio). O
reconstrutor usa síntese fonte-filtro clássica.

- **v1 (medida)**: análise LPC + polos do trato vocal, binário limpo
  `TAF2` com quantização perceptual e delta-coding. Resultado:
  **8,48 kbps** na frase de demonstração, WER 0,188 (demo limpa) e
  0,750 (voz real ruidosa) — ver [docs/RESULTADOS.md](docs/RESULTADOS.md).
- **v2 (em desenvolvimento)**: reconstrução guiada por **fonética +
  entonação + picos de frequência** de cada fonema, com meta de
  arquivo ≤ ~10 kbps. Medições preliminares mostram a entonação
  preservada muito melhor (correlação de F0 0,28 → 0,74) e arquivo
  menor (5,6 kbps), mas a inteligibilidade ainda **piorou** em relação
  à v1 (WER 0,44 na demo) — por isso a v2 **não está pronta** e os
  números estão documentados com honestidade em
  [docs/PARTE2-VOZ.md](docs/PARTE2-VOZ.md).

## Resultados medidos

Todos os números abaixo foram **medidos** neste repositório (metodologia
completa em [docs/RESULTADOS.md](docs/RESULTADOS.md)):

**Parte 1 — demo musical (15 notas, ~5,9 s):**

| Formato | Tamanho | Relação |
|---|---:|---:|
| **TAF (`demo.tatuape`)** | **1.552 B (~2,1 kbps)** | — |
| MP3 do mesmo render | 103.279 B | TAF 67× menor |
| WAV do mesmo render | 564.524 B | TAF 364× menor |

**Parte 2 — voz (frase de demonstração, 5,22 s):**

| Formato | Tamanho | WER (menor = melhor) |
|---|---:|---:|
| WAV 16 kHz | 167.262 B (256 kbps) | 0,000 (referência) |
| MP3 64k | 42.957 B | — |
| Opus 8k | 5.555 B | 0,062 |
| **TAF2 v1** | **5.536 B (8,48 kbps)** | **0,188** |
| TAF2 v2 (em desenvolvimento) | 3.661 B (5,61 kbps) | 0,438 |

O TAF2 fica no mesmo patamar de tamanho do Opus 8k, com uma diferença
de natureza: o Opus guarda a onda comprimida; o TAF guarda
**instruções editáveis** — que podem ser transpostas, re-sintetizadas
com outra voz e inspecionadas.

## Limites honestos

O TAF **não substitui MP3/WAV para qualquer gravação**, e este projeto
não afirma isso:

- Ele é forte onde o som pode ser **descrito por instruções e
  sintetizado**: música sintetizada, áudio instrucional, rádio de
  baixa banda, jogos, IoT, educação musical.
- Gravações arbitrárias (uma orquestra real, ruído de rua, uma voz com
  toda a sua identidade) não se reduzem a instruções sem perda — para
  isso existem os codecs de onda (MP3, Opus, FLAC).
- "Sem perda", no TAF, significa **instruções sem perda**: a partitura
  é exata; o timbre final depende do sintetizador que a executa.
- A Parte 2 (voz) ainda soa robótica (vocoder clássico) e perde
  consoantes e nasais em gravações ruidosas. Os números estão na
  tabela — não escondemos o que não medimos.

## Aplicações

- **Rádio de baixa banda**: streaming de instruções a ~2 kbps — uma
  rádio inteira numa conexão discada, ou dezenas de rádios num enlace
  fraco.
- **Jogos e IoT**: trilhas e efeitos gerados na reprodução, sem
  arquivos de áudio pesados no dispositivo.
- **Educação musical**: a partitura é o arquivo — transpor, mudar o
  andamento e trocar o instrumento são operações de texto.
- **Catálogos e previews**: distribuir previews leves de catálogos
  enormes, e mercados de internet lenta.
- **Comunicações de espaço profundo**: enlaces Terra–Marte têm poucos
  kbps e cada minuto de transmissão custa energia. Um minuto de áudio
  pesa 480 KB em MP3 (64 kbps), 64 KB em TAF voz e 15 KB em TAF
  música; num enlace de 2 kbps, enviar esse minuto leva 32 min em
  MP3, 4,2 min em TAF voz e 1 min em TAF música. A latência da luz
  (3–22 min só de ida) não muda — é física —, mas o tempo de
  transmissão e a energia por mensagem caem drasticamente. Detalhes em
  [docs/FISICA-E-TRANSMISSAO.md](docs/FISICA-E-TRANSMISSAO.md).
- **TAF RF — controles remotos e dispositivos sem fio**: em enlaces
  de baixa taxa (433/868/915 MHz, LoRa, Zigbee, BLE), um alerta de
  5 s em TAF (~1,3 KB) atravessa um enlace de 10 kbps em **1,05 s**,
  contra **32 s** em MP3 64 kbps — disparo percebido como
  instantâneo, ~30× menos energia de transmissão e ~34 alertas/hora
  dentro do limite regulatório de 1% de tempo de ar (contra ~1 em
  MP3). Análise completa em [docs/TAF-RF.md](docs/TAF-RF.md).
- **TAF para celulares e redes móveis**: nas redes celulares de
  dispositivos (NB-IoT, LTE-M, GPRS/EDGE), um alerta de 5 s em TAF
  atravessa o NB-IoT em **0,35 s** (MP3: 10,7 s) gastando **78%
  menos energia** por alerta (2,16 J × 9,90 J); um dispositivo
  NB-IoT com bateria de 5 Wh e 20 alertas/dia dura **408 dias** em
  TAF contra 91 em MP3, e cabem **~760 alertas por MB** (MP3: 25).
  No LTE/5G, o ganho de bateria é pequeno (~2% ou menos) e o de
  dados é grande — limites honestos no relatório completo em
  [docs/TAF-CELULARES.md](docs/TAF-CELULARES.md).

## Como usar

![Como usar o TAF](img/como-usar.webp)

Requer apenas Python 3 (sem dependências externas para a Parte 1):

```bash
python3 tatuape.py tocar demo.tatuape          # gera e toca a demo (aplay)
python3 tatuape.py render demo.tatuape out.wav # renderiza para WAV
python3 tatuape.py info demo.tatuape           # compara tamanhos
```

Para criar sua música, copie `demo.tatuape` e edite as notas:

- `n` = nota (`Do4`, `Re#5`, `La4`...) — ou `"hz": 440` direto
- `t` = início em segundos · `d` = duração · `v` = volume (0–1)
- `i` = instrumento · `harmonicos` = o timbre (a "cor" do som)
- `ataque` / `decaimento` = envelope do instrumento

Parte 2 (voz), a partir de `parte2-voz/`:

```bash
python3 voz.py info demo.taf2        # tamanhos e comparação
python3 voz.py analisar fala.wav     # gera a partitura da fala
python3 voz.py sintetizar demo.taf2.json saida.wav
```

Demo ouvível no navegador (WAV × MP3 × TAF lado a lado):
**https://juliocamposmachado.github.io/taf-tatuape-audio-format/**

## Vídeos

Dois vídeos sérios e didáticos (pt-BR, 1080p, legendas queimadas), publicados
no YouTube (canal
[@JulioCamposMachado](https://www.youtube.com/@JulioCamposMachado)),
incorporados no [site do projeto](https://juliocamposmachado.github.io/taf-tatuape-audio-format/#videos)
e também disponíveis para download na
[Release v1.1-videos](https://github.com/juliocamposmachado/taf-tatuape-audio-format/releases/tag/v1.1-videos):

1. **Áudio por instruções: a partitura em vez da onda** (4min28s) — a
   física e a eletricidade do som, o MIDI de 1983, o TAF parte 1 (67×
   menor que o MP3 na demo), a parte 2 de voz por fonética + entonação +
   picos de frequência, os números medidos com honestidade e a correção
   em andamento.
   [▶ YouTube](https://youtu.be/3OKI_jASGZ4)
   · [MP4](https://github.com/juliocamposmachado/taf-tatuape-audio-format/releases/download/v1.1-videos/taf-video1-audio-por-instrucoes.mp4)
   · [Roteiro](video-explicativo/roteiro.md)
2. **TAF no Espaço: a física das transmissões Terra–Marte** (2min44s) —
   distância e tempo da luz, enlaces de poucos kbps, o peso de 1 minuto
   de áudio (MP3 480 KB × TAF 15 KB) e a conta da transmissão (32 min ×
   1 min num enlace de 2 kbps).
   [▶ YouTube](https://youtu.be/QZ9tI47XVug)
   · [MP4](https://github.com/juliocamposmachado/taf-tatuape-audio-format/releases/download/v1.1-videos/taf-video2-terra-marte.mp4)
   · [Roteiro](video-marte/roteiro.md)

Limites honestos, como sempre: o TAF não substitui MP3/WAV para qualquer
gravação; ele é forte onde o som nasce de instruções e é sintetizado.
Crítica técnica bem-vinda.

### Vídeos explicativos (RF e celulares)

Dois vídeos explicativos sérios, com os créditos de Julio Cesar Campos
Machado (Like Look Solutions) e Muse (Meta AI), também incorporados na
[seção de vídeos do site](https://juliocamposmachado.github.io/taf-tatuape-audio-format/#videos):

3. **TAF RF — áudio por instruções no controle remoto** — em RF, peso é
   tempo: o alerta de 5 s em TAF dispara em ~1 s onde o MP3 levaria 32 s.
   [▶ Vídeo](videos/taf-rf-explicativo.mp4) · [Análise](docs/TAF-RF.md)
4. **TAF para celulares — bateria e dados nas redes móveis** — do 2G ao
   5G: −78% de energia por alerta no NB-IoT e 408 dias de autonomia
   contra 91 do MP3.
   [▶ Vídeo](videos/taf-celulares-explicativo.mp4) · [Relatório](docs/TAF-CELULARES.md)

## Documentação

| Documento | Conteúdo |
|---|---|
| [docs/ESPECIFICACAO.md](docs/ESPECIFICACAO.md) | Especificação do formato Parte 1 (`tatuape/1`) e do binário `TAF2` |
| [docs/PARTE2-VOZ.md](docs/PARTE2-VOZ.md) | Parte 2: método v1, desenho v2 (fonética + entonação + picos) e estado honesto |
| [docs/FISICA-E-TRANSMISSAO.md](docs/FISICA-E-TRANSMISSAO.md) | Física do som, eletricidade, amostragem e transmissão (incl. espaço profundo) |
| [docs/TAF-RF.md](docs/TAF-RF.md) | TAF RF: tempo de disparo, bateria e robustez em enlaces de rádio de baixa taxa (controle remoto, LoRa, Zigbee, BLE) |
| [docs/TAF-CELULARES.md](docs/TAF-CELULARES.md) | TAF para celulares: bateria, dados e disparo nas redes móveis (2G, NB-IoT, LTE-M, LTE, 5G), com modelo de energia acordar + transmitir + cauda |
| [docs/RESULTADOS.md](docs/RESULTADOS.md) | Todas as medições, com metodologia e tabelas |
| [docs/FAQ.md](docs/FAQ.md) | Perguntas de músicos e engenheiros, com respostas honestas |
| [HISTORIA.md](HISTORIA.md) | O roadmap da criação do TAF, passo a passo |
| [README.en.md](README.en.md) | English summary |

## Roadmap

- [x] Parte 1: formato `tatuape/1`, tocador, demo e site
- [x] Parte 2 v1: voz por instruções (LPC + polos), binário `TAF2`, medições
- [ ] Parte 2 v2: fonética + entonação + picos de frequência (em desenvolvimento)
- [ ] Zeros nasais e excitação glotal mais natural (voz menos robótica)
- [ ] Instrumentos por síntese física (corda, sopro, percussão)
- [ ] Efeitos por instrução (reverb, eco, filtros)
- [ ] Conversor MP3 → TAF (análise e transcrição automática)
- [ ] Modo híbrido (partitura + resíduo de áudio real)
- [ ] Contêiner unificado `tatuape/2` (notas + voz no mesmo arquivo)
- [ ] Tocador web e aplicativo
- [ ] Especificação formal 1.0

## Como contribuir

Crítica técnica é muito bem-vinda — é assim que o formato amadurece:

1. **Ouça a demo** e compare WAV × MP3 × TAF no site.
2. **Teste no seu hardware** (principalmente PC fraco e internet
   lenta — é o público do TAF) e conte como rodou.
3. **Abra uma issue** com medições, dúvidas ou propostas: novos
   instrumentos, melhorias de síntese, o conversor MP3 → TAF, a
   especificação 1.0.
4. **Envie pull requests** pequenos e medidos: neste projeto, número
   sem medição não entra.

## Estado do projeto

- **Parte 1 (música)**: publicada e estável — formato, tocador, demo e
  site no ar.
- **Parte 2 (voz)**: v1 funcional e medida; v2 em desenvolvimento
  (entonação muito melhor, inteligibilidade ainda a recuperar).
- **Livro companheiro**: [*A Composição do Som: Eletricidade e
  Ressonância*](https://juliocamposmachado.github.io/livro-composicao-do-som/)
  (38 páginas, PDF gratuito).

## Autores, créditos e licença

Criado por **Julio Cesar Campos Machado** (Rádio Tatuapé FM, Like Look
Solutions) em colaboração com **Muse, a IA da Meta**, a partir de uma
conversa na noite de 13 de dezembro de 2026: Julio visualizou o áudio
digital — a tabela de números, os pontos ligados formando a onda, a
frequência virando nota — e propôs *"uma nova extensão de áudio, mais
limpa, com menos binário"*. Muse transformou a ideia em código na
mesma noite. Julio foi dando as ideias; Muse foi aperfeiçoando — e a
comunidade é convidada a continuar.

- Site: https://juliocamposmachado.github.io/taf-tatuape-audio-format/
- Livro: https://juliocamposmachado.github.io/livro-composicao-do-som/
- Rádio Tatuapé FM: a rádio que toca sozinha
- Registro de autoria e divulgação: [REGISTRO-E-DIVULGACAO.md](REGISTRO-E-DIVULGACAO.md) — provas gratuitas de autoria (OpenTimestamps, Software Heritage, Wayback) e a lista de todos os órgãos, redações, empresas e comunidades a quem o TAF foi comunicado.

Licença: **MIT** — use, evolua e compartilhe com a comunidade. Ver
[LICENSE](LICENSE).
