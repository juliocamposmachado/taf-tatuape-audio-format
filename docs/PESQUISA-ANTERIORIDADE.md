# Pesquisa de anterioridade (prior art) do TAF

**Pergunta da pesquisa:** até a criação do TAF — Tatuape Audio Format,
criado por Julio Cesar Campos Machado em colaboração com Muse (Meta
AI) em 14 de dezembro de 2026 — existia tecnologia parecida ou
equivalente?

**Resposta curta e honesta:** os *ingredientes* do TAF têm precedentes
claros e antigos — guardar música como instruções existe desde o MIDI
(1983) e os trackers (1987); guardar voz como parâmetros de síntese
existe desde os vocoders dos anos 1930–1970 e, em forma aberta e
moderna, no Codec2 (2010). O que a pesquisa **não** encontrou, até a
data de corte de 14/12/2026, é um **formato aberto único** que reúna
ao mesmo tempo: (1) música por instruções com o timbre descrito
*dentro* do arquivo, (2) voz por instruções fonéticas (fonemas,
entonação F0 e picos de frequência/formantes) no mesmo formato e sob
a mesma ideia de "partitura", (3) especificação simples e legível,
com demo pública ouvível e medições publicadas, e (4) meta de
1–3 kbps para música sintetizada. A novidade do TAF está nessa
**combinação e na sua forma aberta e documentada** — não na invenção
isolada de "áudio por instruções", que é anterioridade conhecida e
declarada neste relatório.

Este documento registra a pesquisa completa para que qualquer pessoa
possa conferir, contestar e melhorar a afirmação. Se um precedente
equivalente for encontrado, ele deve ser acrescentado aqui — o projeto
prefere corrigir a afirmação a mantê-la errada.

## 1. Metodologia

- **Data de corte:** 14 de dezembro de 2026 (criação do TAF).
- **Método:** busca na web pública por famílias de tecnologia que
  guardam ou transmitem áudio como instruções, parâmetros ou códigos
  gerados, em vez da onda amostrada: (a) música por instruções
  (MIDI, trackers, MusicXML, Csound/FAUST); (b) voz paramétrica
  (vocoders, LPC/CELP/MELP, Codec2, síntese por formantes e TTS
  paramétrico); (c) codecs de onda comprimida (MP3, AAC, Opus) como
  contraste; (d) codecs neurais generativos (SoundStream, Lyra,
  EnCodec).
- **Critérios de comparação:** o que o formato guarda (onda ×
  instruções × parâmetros × códigos neurais); domínio (música, voz ou
  geral); taxa típica; aberto ou fechado; se a síntese acontece no
  aparelho que reproduz; e se o arquivo é editável/inspecionável como
  "partitura".
- **Fontes:** páginas e artigos públicos citados com URL ao longo do
  texto e listados na seção 7. Números de taxa e datas vêm dessas
  fontes; números do TAF vêm das medições deste repositório
  ([RESULTADOS.md](RESULTADOS.md)).

## 2. O que o TAF é (para comparar)

O TAF guarda **instruções de execução** em vez da onda:

- **Parte 1 (música, publicada):** documento JSON `tatuape/1` com
  instrumentos descritos por harmônicos e envelopes (ataque e
  decaimento) e notas com instante, duração, volume e instrumento. O
  tocador sintetiza por soma aditiva de senoides. Medido: demo de
  15 notas em **1.552 B (~2,1 kbps)**, 67× menor que o MP3 do mesmo
  render.
- **Parte 2 (voz, em desenvolvimento):** "partitura da voz" —
  segmentos com tom (F0/entonação), formantes (picos de frequência
  fonética), energia e classe fonética (vozeado, fricativo, misto,
  silêncio), reconstruída por síntese fonte-filtro. Medido: v1 a
  **8,48 kbps** (WER 0,188 na demo limpa); v2 fonética a 5,61 kbps
  com entonação melhor preservada, ainda em desenvolvimento.

Slogan do projeto: *"O MP3 guarda a gravação do concerto. O TAF
guarda a partitura — e o aparelho vira o músico que toca na hora."*

## 3. Estado da arte até dez/2026

### 3.1 Música por instruções

**MIDI (1983).** O Musical Instrument Digital Interface foi
padronizado em 1983 (especificação publicada em agosto de 1983) e
carrega instruções de performance — nota, força (velocity), duração,
canal — em vez de áudio; o instrumento receptor transforma as
mensagens em som com o timbre que tiver. O arquivo MIDI padrão (SMF,
1985) e o General MIDI (1991, 128 timbres padronizados) tornaram
músicas inteiras arquivos de poucos kilobytes. Limites conhecidos: o
timbre **não viaja no arquivo** (depende do aparelho; o GM só fixa
nomes de programas), a expressividade é limitada e não há caminho
para voz. Fontes: [Wikipedia — MIDI](https://en.wikipedia.org/w/index.php?title=MIDI&oldid=1353022894);
[MIDI Explained](https://tissimo.co/articles/midi-explained-what-it-is-and-how-it-works).

**Trackers — MOD/XM/S3M/IT (1987–1995).** Os módulos de tracker são
"o oposto de uma gravação": guardam uma grade de eventos de nota
(qual sample, em que altura, com qual efeito) em patterns, **mais os
samples** que as notas disparam. MOD (Amiga, 1987, 4 canais), XM
(FastTracker II, 1994, instrumentos com envelopes), IT (Impulse
Tracker, 1995, 64 canais, filtros) formam a gramática clássica.
Diferença para o TAF: o timbre viaja como **áudio amostrado**
(samples de onda), não como descrição paramétrica de síntese; e o
domínio é só música, sem voz por instruções. Fontes:
[Tracker Module File Formats Explained](https://www.mattcurrent.org/blog/tracker-module-file-formats-mod-xm-s3m-it-explained-2026/);
[Tracker Music Guide](https://www.mattcurrent.org/tracker-music-guide/).

**MusicXML (2004; 4.0 em 2021).** Formato XML de intercâmbio de
**partitura escrita** (notas, durações, articulações, layout) entre
editores de partitura. É uma partitura no sentido gráfico/analítico:
otimiza para a página gravada e para consulta, não para síntese de
áudio nem para taxa de bits; não descreve timbre de síntese nem voz.
Fonte: [Wikipedia — MusicXML](https://en.wikipedia.org/wiki/MusicXML).

**Csound e FAUST (síntese por código).** O Csound separa
**orquestra** (`.orc`, instrumentos definidos por opcodes) e
**partitura** (`.sco`, eventos de nota com tempo, duração e
parâmetros); o FAUST é uma linguagem funcional de DSP compilada para
C++ eficiente. São ambientes de **programação** de síntese — poderosos
e abertos —, não um formato de arquivo de áudio enxuto pensado para
distribuição a 1–3 kbps nem um formato único de música+voz para
tocadores simples. Fontes:
[Csound/FAUST — capítulo técnico](https://github.com/turbofish-pk/linux-graphics-stack-book/blob/HEAD/chapters/part-28-linux-multimedia/ch219-midi-synthesis-music-production.md);
[PLUM Language List](https://www.nosuch.com/plum/cgi/showlist.cgi?sort=name&concise=yes).

**Chiptune.** A estética e a técnica de gerar música com os chips de
som de consoles/computadores antigos (ondas simples, arpejos por
canal limitado) são um precedente cultural e técnico do "som gerado
por instruções mínimas", mas vivem dentro dos formatos de tracker e
dos drivers de cada máquina — não constituem um formato aberto único
de música+voz. Ver as fontes de trackers acima.

### 3.2 Voz paramétrica e síntese de fala

**Vocoders clássicos (1937–1997).** O vocoder de Homer Dudley (Bell
Labs, patentes de 1937/1939) já enviava apenas os parâmetros de um
modelo vocal em vez da onda. A codificação preditiva linear (LPC,
anos 1970) estima o envelope espectral (formantes) com um filtro
todos-polos; os padrões federais americanos LPC-10/FS-1015 (1984,
2,4 kbps) e CELP/FS-1016 (1991, 4,8 kbps) e o MELP (1997, 2,4 kbps;
MELPe até 600 bps) consolidaram voz inteligível a poucos kbps —
sempre **só voz**, em padrões de telecomunicação/militares, sem
música e sem a ideia de arquivo-partitura editável. Fontes:
[Real-Time Implementation of MELP Vocoder](https://anadolu.sdsu.edu/abut/EE658/MELP0.pdf);
[Speech Signal Processing — codificadores históricos](https://pgarner.github.io/ssp-course/week09.pdf);
[Vocoder — enciclopédia](https://public.earthlibraries.com/encyclopedia/ga32678).

**Codec2 (2010).** O precedente aberto mais próximo da Parte 2 do
TAF: codec de voz livre de patentes (LGPL 2.1), criado por David
Rowe para rádio amador, que modela a fala como soma de senoides
harmônicas e transmite apenas frequência fundamental, vozeamento,
energia e envelope espectral (LSP/LPC) — modos de **3.200 a 450
bps**, sem resíduo de onda. Diferenças para o TAF: é um **codec de
comunicação de voz** (fluxo de quadros de 10 ms a 8 kHz), não um
formato de arquivo musical+voz; não guarda notas/instrumentos; não
expõe a fala como sequência fonética editável (fonemas + entonação
como "partitura"); e não tem uma Parte 1 musical. Fontes:
[Wikipedia — Codec 2](https://en.wikipedia.org/wiki/codec2);
[repositório Codec2](https://github.com/drowe67/codec2-dev).

**Síntese por formantes e TTS paramétrico.** A síntese por formantes
(Klatt, 1980, KLSYN) gera fala a partir de 20–40 parâmetros
variáveis no tempo (F0, F1–F5, fontes de ruído) sem áudio gravado; o
TTS estatístico paramétrico (HMM/HTS, anos 2000) gera parâmetros
espectrais, F0 e durações a partir de **texto** e um vocoder os
transforma em onda; pesquisas recentes ("neural formant synthesis",
Interspeech 2023) controlam formantes e pitch com redes neurais.
São sistemas de **geração a partir de texto**, não um formato de
arquivo que guarda a "partitura" de uma fala gravada para
re-síntese, transposição ou troca de voz — e não cobrem música.
Fontes: [Speech Synthesis](https://crvscience.com/wiki/speech-synthesis);
[Text-to-Speech — história](https://www.codesota.com/learn/lessons/1-7-text-to-speech);
[Speaker-independent neural formant synthesis](https://lacuna.tiptreesystems.com/work/speaker-independent-neural-formant-synthesis).

### 3.3 Codecs de onda comprimida (o contraste)

**MP3, AAC, Opus** guardam a **onda comprimida**: descartam, por
modelo psicoacústico (mascaramento), o que o ouvido mal percebe, e
codificam o restante. MP3 chega a 320 kbps; o Opus (IETF RFC 6716,
2012) cobre de 6 kbps (voz telefônica) a 510 kbps (música estéreo),
com voz clara a 16–20 kbps e música estéreo a 64+ kbps. São o
padrão de distribuição de gravações — e exatamente o paradigma que o
TAF não segue: neles não há instruções editáveis nem síntese no
aparelho a partir de uma partitura. Fontes:
[How Audio Compression Actually Works](https://priodemy.com/blog/audio-compression-explained);
[Opus Codec Explained](https://compresto.app/blog/opus-codec);
[Comparison of audio coding formats](https://www.edgepedia.org/comparison-of-audio-coding-formats).

### 3.4 Codecs neurais generativos (2021–2022)

**SoundStream** (Google, 2021) e **EnCodec** (Meta, 2022) aprendem,
com redes neurais, a transformar a onda em códigos discretos
(quantização vetorial residual, RVQ) e a reconstruí-la — EnCodec a
1,5–24 kbps (24 kHz) e 3–24 kbps (48 kHz estéreo); o **Lyra** (Google)
leva a ideia a chamadas telefônicas a 3,2–9,2 kbps. São
compressores de onda aprendidos: os códigos são índices de um
codebook neural, **não instruções legíveis** (não dá para transpor,
editar uma nota ou trocar a voz a partir deles), exigem o modelo
neural no decodificador e não se apresentam como formato-partitura
aberto e simples. Fontes:
[High Fidelity Neural Audio Compression (EnCodec)](https://arxiv.org/pdf/2210.13438);
[EnCodec — AI Wiki](https://aiwiki.ai/wiki/encodec);
[Neural audio codecs](https://www.edgepedia.org/neural-audio-codecs).

## 4. Tabela comparativa

| Tecnologia | O que guarda | Domínio | Taxa típica | Aberto? | Síntese no aparelho | Partitura editável? |
|---|---|---|---|---|---|---|
| **TAF parte 1** | Instruções: notas + timbre (harmônicos/envelopes) no arquivo | Música | ~2 kbps (demo medida) | Sim (MIT, JSON legível) | Sim (aditiva) | Sim |
| **TAF parte 2** | Instruções: fonemas, F0, formantes, energia | Voz | 5,6–8,5 kbps (medido) | Sim (MIT) | Sim (fonte-filtro) | Sim (em desenvolvimento) |
| MIDI/SMF | Instruções de nota; timbre fora do arquivo | Música | poucos KB/música | Padrão aberto (MMA) | Sim (depende do aparelho) | Sim |
| Trackers MOD/XM/IT | Patterns de notas + samples de onda | Música | dezenas–centenas de KB | Formatos documentados | Sim (tocador) | Sim (patterns) |
| MusicXML | Partitura escrita (notação) | Música (página) | arquivos XML grandes | Sim (W3C CG) | Não (é notação) | Sim (notação) |
| Csound/FAUST | Código de síntese + partitura de eventos | Geral (programação) | n/a (ambiente) | Sim | Sim (motor Csound) | Sim (código) |
| Vocoders LPC/CELP/MELP | Parâmetros vocais (LPC, pitch, vozeamento) | Voz | 0,6–4,8 kbps | Padrões federais/militares | Sim (vocoder) | Não |
| Codec2 | Parâmetros vocais (senoides harmônicas) | Voz | 0,45–3,2 kbps | Sim (LGPL, sem patentes) | Sim (vocoder) | Não |
| Síntese por formantes / TTS | Parâmetros gerados de texto | Voz (geração) | n/a (sistema) | Vários | Sim | Texto, não arquivo de fala |
| MP3/AAC/Opus | Onda comprimida (psicoacústica) | Geral (gravações) | 6–510 kbps | Opus sim; MP3/AAC licenças históricas | Não (decodifica a onda) | Não |
| SoundStream/EnCodec/Lyra | Códigos neurais (RVQ) | Geral (gravações) | 1,5–24 kbps | EnCodec sim (MIT); modelos grandes | Sim (rede neural) | Não |

## 5. Conclusão fundamentada

**O que tem precedente claro (e o TAF reconhece):**

1. Guardar música como instruções de execução: MIDI (1983) e
   trackers (1987) provaram a ideia há décadas.
2. Guardar voz como parâmetros de síntese a poucos kbps: vocoders
   desde 1937, LPC/CELP/MELP padronizados e o Codec2 aberto (2010)
   fazem isso — o Codec2 inclusive abaixo das taxas atuais da
   Parte 2 do TAF.
3. Gerar fala por parâmetros fonéticos (formantes, F0): síntese por
   formantes (1980) e TTS paramétrico.
4. Comprimir áudio a taxas de um dígito de kbps: Opus (voz) e
   codecs neurais (EnCodec a 1,5 kbps) — mas guardando onda
   comprimida ou códigos neurais, não instruções.

**O que a pesquisa não encontrou até 14/12/2026:**

Um único formato aberto que junte, sob a mesma ideia de "partitura
em vez da onda": **(a)** música por instruções com o **timbre
descrito parametricamente dentro do arquivo** (não samples, não
programa MIDI dependente do aparelho); **(b)** voz por instruções
**fonéticas editáveis** (fonemas + entonação + picos de
frequência) no mesmo projeto/formato; **(c)** especificação simples
e legível (JSON na Parte 1), demo pública ouvível no navegador e
**medições publicadas com limites declarados**; e **(d)** meta
explícita de 1–3 kbps para música sintetizada transmitível (rádio de
baixa banda, enlaces fracos), demonstrada a ~2,1 kbps.

Portanto, a afirmação correta — e a que este projeto faz — é:
**não existia, até a criação do TAF, um formato aberto único com
essa combinação**; os componentes individuais têm anterioridade
conhecida e citada acima. Afirmar "nada parecido existia" sem essa
ressalva seria falso: MIDI, trackers e Codec2 são parentes
diretos e declarados do TAF.

**Ressalvas da pesquisa:** a busca cobriu a web pública e as
famílias de tecnologia mais relevantes; não é uma busca de patentes
nem de literatura fechada. Precedentes obscuros (formatos de nicho,
trabalhos acadêmicos pouco indexados, patentes) podem existir. O
convite do projeto permanece: quem encontrar um precedente
equivalente anterior a 14/12/2026, por favor abra uma issue — o
relatório será corrigido e o precedente, creditado.

## 6. Linha do tempo resumida

| Ano | Marco |
|---|---|
| 1937–1939 | Vocoder de Dudley (Bell Labs): voz como parâmetros |
| 1970s | LPC: envelope espectral/formantes por predição linear |
| 1980 | Síntese por formantes de Klatt (KLSYN) |
| 1983 | MIDI: música como instruções |
| 1984–1997 | LPC-10, CELP, MELP: voz paramétrica padronizada |
| 1987–1995 | Trackers MOD/XM/IT: patterns + samples |
| 2004–2021 | MusicXML: partitura escrita intercambiável |
| 2010 | Codec2: voz paramétrica aberta, 450 bps–3,2 kbps |
| 2012 | Opus: onda comprimida de 6 a 510 kbps |
| 2021–2022 | SoundStream, Lyra, EnCodec: códigos neurais |
| 2026 | **TAF**: formato aberto único de música+voz por instruções |

## 7. Fontes

- MIDI — https://en.wikipedia.org/w/index.php?title=MIDI&oldid=1353022894
- MIDI Explained — https://tissimo.co/articles/midi-explained-what-it-is-and-how-it-works
- Tracker Module File Formats Explained — https://www.mattcurrent.org/blog/tracker-module-file-formats-mod-xm-s3m-it-explained-2026/
- Tracker Music Guide — https://www.mattcurrent.org/tracker-music-guide/
- MusicXML — https://en.wikipedia.org/wiki/MusicXML
- Csound/FAUST — https://github.com/turbofish-pk/linux-graphics-stack-book/blob/HEAD/chapters/part-28-linux-multimedia/ch219-midi-synthesis-music-production.md
- PLUM Language List (Csound, FAUST, MusicXML) — https://www.nosuch.com/plum/cgi/showlist.cgi?sort=name&concise=yes
- MELP Vocoder (implementação e história LPC/CELP) — https://anadolu.sdsu.edu/abut/EE658/MELP0.pdf
- Speech Signal Processing (codificadores históricos) — https://pgarner.github.io/ssp-course/week09.pdf
- Vocoder — https://public.earthlibraries.com/encyclopedia/ga32678
- Codec 2 — https://en.wikipedia.org/wiki/codec2
- Codec2 (repositório) — https://github.com/drowe67/codec2-dev
- Speech Synthesis (formantes/Klatt) — https://crvscience.com/wiki/speech-synthesis
- Text-to-Speech (história) — https://www.codesota.com/learn/lessons/1-7-text-to-speech
- Neural formant synthesis — https://lacuna.tiptreesystems.com/work/speaker-independent-neural-formant-synthesis
- How Audio Compression Actually Works — https://priodemy.com/blog/audio-compression-explained
- Opus Codec Explained — https://compresto.app/blog/opus-codec
- Comparison of audio coding formats — https://www.edgepedia.org/comparison-of-audio-coding-formats
- EnCodec (artigo) — https://arxiv.org/pdf/2210.13438
- EnCodec — https://aiwiki.ai/wiki/encodec
- Neural audio codecs — https://www.edgepedia.org/neural-audio-codecs

*Relatório de pesquisa de anterioridade do TAF — data de corte
14/12/2026. Versão resumida em inglês:
[PRIOR-ART-RESEARCH.md](PRIOR-ART-RESEARCH.md).*
