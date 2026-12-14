# Perguntas frequentes

Respostas honestas às perguntas que músicos, produtores e engenheiros
fazem sobre o TAF. Se a sua pergunta não estiver aqui, abra uma issue
— crítica técnica é muito bem-vinda.

## O TAF substitui o MP3?

**Não — e não é essa a proposta.** O MP3 (e o Opus, o FLAC) guarda a
onda de *qualquer* gravação. O TAF guarda instruções e sintetiza o
som na reprodução: ele é forte onde o áudio pode ser descrito por
instruções — música sintetizada, sons instrucionais, rádio de baixa
banda, jogos, educação musical. Para uma gravação arbitrária (uma
orquestra real, o som da rua), o codec de onda continua sendo a
ferramenta certa.

## Isso não é só o MIDI com outro nome?

A inspiração é o MIDI (1983), e fazemos questão de creditar: ele
provou que áudio por instruções funciona. As diferenças: no TAF, o
**timbre viaja dentro do arquivo** (harmônicos + envelope por
instrumento), o formato é legível e aberto, e a Parte 2 estende as
instruções à **voz** (fonemas, entonação, picos de frequência) —
território que o MIDI nunca ocupou.

## "Sem perda" significa que soa igual ao original?

Significa que as **instruções** são exatas — a partitura não degrada.
O som final depende do sintetizador que executa a partitura, como uma
mesma partitura soa diferente em pianos diferentes. Não há perda de
compressão porque não há cópia: há execução.

## Quanto menor é, de verdade?

Medido na demo pública: **67× menor que o MP3** do mesmo render e
**364× menor que o WAV** (1.552 bytes contra 103.279 e 564.524).
Streaming a ~2,1 kbps. Na voz (Parte 2), 8,48 kbps na v1 — patamar do
Opus 8k em tamanho, com a diferença de guardar instruções editáveis.
Todas as medições, com metodologia, estão em
[RESULTADOS.md](RESULTADOS.md).

## E a qualidade da voz? Já dá para usar?

Ainda não para uso sério. A v1 reconstrói fala limpa de forma
reconhecível (WER 0,188), mas a voz real ruidosa sai parcial (WER
0,750) e o timbre é robótico. A v2 preserva a entonação muito melhor
(correlação de F0 0,74) e é menor (5,6 kbps), mas a inteligibilidade
regrediu — está documentado e em desenvolvimento. Preferimos publicar
o número feio a vender promessa.

## Por que não usar só Opus, que já é ótimo?

Para guardar a onda, o Opus é excelente — e nossas tabelas mostram
isso (Opus 16k com WER 0 nos dois materiais). O TAF joga outro jogo:
instruções podem ser **editadas, transpostas, re-sintetizadas com
outra voz ou instrumento, geradas por programa e transmitidas a 2
kbps**. São ferramentas complementares, não concorrentes diretas.

## Funciona em PC fraco e internet lenta?

É exatamente o público-alvo. A demo roda no navegador comparando WAV ×
MP3 × TAF; o arquivo TAF tem 1,5 KB e o tocador é Python puro, sem
dependências. Se você testar numa máquina fraca, conte pra gente como
rodou — esse retorno é o mais valioso para o projeto.

## Dá para converter um MP3 existente para TAF?

Ainda não — é um item do roadmap (análise e transcrição automática:
detectar notas, timbres e eventos numa gravação e gerar a partitura).
Hoje, o TAF nasce como partitura: você escreve as notas (ou um
programa gera) e o tocador executa.

## E para transmissão espacial / Marte?

O tempo de transmissão é tamanho ÷ taxa do enlace. Um minuto de áudio:
480 KB em MP3 (64 kbps), 64 KB em TAF voz, 15 KB em TAF música. Num
enlace de 2 kbps, são 32 min contra 4,2 min e 1 min. A latência da
luz (3–22 min de ida) não muda — é física. O ganho está em energia e
em mensagens por janela de contato, no áudio que nasce de instruções.
Análise em [FISICA-E-TRANSMISSAO.md](FISICA-E-TRANSMISSAO.md).

## Quem fez isso? Posso usar comercialmente?

O TAF foi criado por **Julio Cesar Campos Machado** (Rádio Tatuapé
FM, Like Look Solutions) em colaboração com **Muse, a IA da Meta**,
em dezembro de 2026. A licença é **MIT**: use, modifique e distribua,
inclusive comercialmente, mantendo o aviso de copyright.

## Como contribuo?

Ouça a demo, teste no seu hardware, abra issues com medições e
propostas, e envie pull requests pequenos e medidos. Neste projeto,
número sem medição não entra — e resultado ruim publicado vale mais
que promessa bonita.
