# TAF RF — áudio por instruções em enlaces de radiofrequência

Este documento analisa, com números, o que acontece quando o som que
precisa atravessar um enlace de rádio (RF) é descrito por
**instruções de síntese** — o TAF — em vez de uma gravação da onda.
O foco são os dispositivos sem fio de baixa taxa: controles remotos,
campainhas, alarmes, brinquedos, fechaduras e sensores que precisam
**disparar um som rápido, com pouca bateria e sem falhar**.

A tese em uma frase: **em RF, peso é tempo**. Cada byte a mais é
tempo de ar a mais — e tempo de ar é latência, energia, chance de
colisão e limite regulatório. Como o TAF guarda a partitura em vez
da gravação, ele reduz o tempo de ar de um alerta sonoro por um
fator de 30 a 670, conforme o formato de comparação.

> "O MP3 guarda a gravação do concerto. O TAF guarda a partitura —
> e o aparelho vira o músico que toca na hora. Por isso o arquivo é
> dezenas de vezes menor: partitura pesa gramas, gravação pesa
> quilos."

> "A natureza já faz áudio por instruções: o raio é a nota, o ar é o
> instrumento."

## 1. O problema: áudio em enlaces RF de baixa taxa

Os enlaces de rádio usados por controles remotos e dispositivos
embarcados simples são, por projeto, **estreitos**:

| Tecnologia | Faixa típica | Taxa útil típica | Observação |
|---|---|---|---|
| ASK/OOK (módulos 433 MHz) | 433 MHz | 1–10 kbps | O clássico controle remoto barato |
| FSK/GFSK sub-GHz | 868/915 MHz | 10–100 kbps | Sensores, alarmes, medidores |
| LoRa | 868/915 MHz | 0,3–5,5 kbps | Longo alcance, taxa mínima |
| Zigbee / 802.15.4 | 2,4 GHz | 250 kbps | Automação residencial |
| BLE (Bluetooth Low Energy) | 2,4 GHz | 100–700 kbps úteis | Periféricos, wearables |

Nesses enlaces, quatro custos dominam o projeto:

1. **Tempo de ar (airtime)**: quanto tempo o transmissor fica
   ocupado enviando o pacote. É o relógio que governa tudo o resto.
2. **Latência de disparo**: do comando (aperto do botão, evento do
   sensor) até o som começar a sair no receptor.
3. **Energia**: a corrente de transmissão é, de longe, o maior
   consumo de um dispositivo a bateria; a energia gasta é
   proporcional ao tempo de ar.
4. **Robustez**: quanto maior o pacote, maior a probabilidade de
   um bit errar ou de outro transmissor colidir no meio do caminho
   — e mais caro fica retransmitir.

Há ainda um quinto custo, regulatório: em faixas compartilhadas,
o **ciclo de trabalho (duty cycle)** limita a fração do tempo em
que um aparelho pode transmitir. Na subfaixa europeia de 868 MHz
com limite de 1%, por exemplo, são no máximo **36 segundos de
transmissão por hora**. Um único alerta em MP3 pode consumir quase
toda essa cota (ver seção 5).

Áudio gravado é o pior tipo de carga para esse mundo: mesmo um
alerta de 5 segundos em MP3 64 kbps são 40.000 bytes — uma
eternidade a 2 ou 10 kbps. É por isso que, historicamente, esses
aparelhos só fazem "bips" fixos gravados em ROM: o enlace nunca
foi capaz de transportar som de verdade. O TAF muda essa conta
porque transporta **a receita do som**, não o som.

## 2. Quanto pesa um alerta de 5 segundos

Tomemos o caso concreto: um alerta/melodia de **5 segundos**
(campainha, sirene curta, confirmação sonora). Tamanhos:

| Formato | Taxa | Tamanho (5 s) | Natureza |
|---|---|---|---|
| WAV (CD: 44,1 kHz, 16 bits, estéreo) | 1.411 kbps | 882.000 B | Amostras cruas |
| WAV (voz: 16 kHz, 16 bits, mono) | 256 kbps | 160.000 B | Amostras cruas |
| MP3 | 64 kbps | 40.000 B | Onda comprimida |
| Opus | 32 kbps | 20.000 B | Onda comprimida |
| Opus | 16 kbps | 10.000 B | Onda comprimida |
| **TAF** | **~2,1 kbps** | **~1.315 B** | **Instruções de síntese** |

O número do TAF vem da demo medida do projeto: 5,9 s de música em
1.552 bytes ≈ 263 bytes por segundo ≈ 2,1 kbps. Um alerta simples
(poucas notas, um timbre) tende a ser ainda mais leve por segundo
que a demo musical; usamos a densidade da demo por conservadorismo.

Razões de tamanho: o TAF é **30× menor que o MP3 64**, **7,6× menor
que o Opus 16** e **670× menor que o WAV de CD** para o mesmo
alerta de 5 segundos.

## 3. Tempo de transmissão: a tabela central

Tempo de ar = bits do pacote ÷ taxa do enlace. Para o alerta de
5 segundos (sem overhead de protocolo; ver nota abaixo):

| Formato | 2 kbps (ASK/LoRa lento) | 10 kbps (ASK/FSK) | 50 kbps (FSK) | 250 kbps (Zigbee/BLE) |
|---|---|---|---|---|
| WAV (CD) | 58,8 min | 11,8 min | 2,4 min | 28,2 s |
| WAV (voz 16 kHz) | 10,7 min | 2,1 min | 25,6 s | 5,1 s |
| MP3 64 kbps | 2,7 min | 32,0 s | 6,4 s | 1,3 s |
| Opus 32 kbps | 1,3 min | 16,0 s | 3,2 s | 0,64 s |
| Opus 16 kbps | 40,0 s | 8,0 s | 1,6 s | 0,32 s |
| **TAF ~2,1 kbps** | **5,3 s** | **1,05 s** | **0,21 s** | **0,04 s** |

Leitura da tabela:

- A **10 kbps** — a taxa clássica do controle remoto 433 MHz — um
  alerta em MP3 leva **32 segundos** para atravessar o enlace. Em
  TAF, **1,05 segundo**. É a diferença entre "o som chega meio
  minuto depois" e "o som dispara".
- A **2 kbps**, só o TAF permanece na escala de segundos; todos os
  formatos de onda entram na escala de minutos.
- A **250 kbps** (Zigbee/BLE), todos os formatos são rápidos em
  tempo absoluto — mas o TAF continua 30× menor, e a vantagem
  migra para energia, custo do receptor e simplicidade (seções 5
  e 8).

**Nota sobre overhead:** preâmbulo, cabeçalho, CRC e codificação
de canal acrescentam tipicamente 10–30% ao tempo de ar de qualquer
formato. Como o overhead é aproximadamente proporcional (e em
pacotes pequenos pode ser dominado pelo preâmbulo fixo), as razões
entre formatos se mantêm; os tempos absolutos sobem um pouco para
todos.

## 4. Tempo de resposta: quando o som começa

A latência percebida de disparo é:

```
latência ≈ tempo de ar até o receptor poder tocar + processamento
```

Aqui aparece a segunda vantagem estrutural do TAF: **as instruções
podem ser executadas conforme chegam**. O receptor não precisa do
arquivo inteiro — precisa do cabeçalho (definições de timbre) e da
primeira nota. Para o alerta de 5 s, isso é da ordem de algumas
dezenas de bytes: mesmo a 2 kbps, o primeiro som pode sair em
**menos de meio segundo** após o início da transmissão, e as notas
seguintes chegam muito antes de serem necessárias (a taxa de
instruções, ~2,1 kbps, é menor que a taxa de quase todo enlace
prático — o receptor nunca "fica sem partitura" no meio da música).

Com codecs de onda, o streaming também é possível em princípio,
mas com duas restrições duras:

1. **A taxa do enlace precisa ser maior que a taxa do codec** para
   tocar em tempo real. Um MP3 de 64 kbps num enlace de 10 kbps
   não pode ser tocado enquanto chega: é preciso baixar o arquivo
   inteiro (32 s) antes de tocar, ou aceitar pausas. O TAF, a
   ~2,1 kbps, toca em tempo real até em enlaces de 2–5 kbps.
2. **Buffer de jitter e de quadro**: decodificadores de onda
   trabalham com quadros e buffers de dezenas a centenas de
   milissegundos; instruções de nota são atômicas e imediatas.

Resultado prático: num enlace de 10 kbps, o disparo em TAF é
percebido como **instantâneo** (≈0,1–0,3 s até o primeiro som,
incluindo processamento de um microcontrolador modesto), enquanto
o MP3 impõe **32 s** de espera — ou nem é viável como alerta.

## 5. Bateria: energia é tempo de ar

A energia de uma transmissão é, em primeira ordem,
`E = P_tx × t_ar`. Com um módulo sub-GHz típico consumindo
~30 mA a 3,3 V em transmissão (P ≈ 0,1 W), a 10 kbps:

| Formato | Tempo de ar | Energia por alerta | Alertas por CR2032* |
|---|---|---|---|
| MP3 64 kbps | 32,0 s | 3,20 J | ~740 |
| Opus 16 kbps | 8,0 s | 0,80 J | ~2.970 |
| **TAF** | **1,05 s** | **0,105 J** | **~22.600** |

\* CR2032 ≈ 220 mAh × 3 V ≈ 2.376 J; contagem apenas da energia de
transmissão (ignora recepção, repouso e autodescarga — serve para
comparar formatos, não como autonomia absoluta).

Ou seja: **30× mais disparos por bateria** que o MP3, no mesmo
hardware. Para dispositivos que vivem anos com uma moeda de lítio,
essa é frequentemente a diferença entre o produto existir ou não.

O mesmo raciocínio vale para o **duty cycle regulatório**: com
limite de 1% (36 s de ar por hora) a 10 kbps, cabem ~1 alerta/hora
em MP3, ~4,5 em Opus 16 — e **~34 alertas/hora em TAF**. Em
aplicações de alarme e telemetria sonora, o formato de onda
simplesmente não cabe na regulação; o TAF cabe com folga.

## 6. Robustez: pacote menor erra menos e retransmite barato

Num canal com taxa de erro de bit (BER) `p`, a probabilidade de um
pacote de `N` bits chegar sem erro é `(1−p)^N`. Para o alerta de
5 s transmitido como um bloco único:

| BER | MP3 64 (320.000 bits) | TAF (10.520 bits) |
|---|---|---|
| 10⁻⁵ | 95,9% de erro | 10,0% de erro |
| 10⁻⁴ | ~100% de erro | 65,1% de erro |

Na prática, nenhum sistema sério envia 40 KB como bloco único:
fragmenta-se em pacotes com CRC e retransmissão. Mas a conta
continua desfavorável ao formato pesado:

- **Mais pacotes = mais chances de colisão** com outros
  transmissores no meio da rajada; a janela de vulnerabilidade é o
  tempo de ar total.
- **Retransmissão custa tempo de ar**: perder um pacote de um
  arquivo de 200 pacotes custa reenviar; num arquivo de 7 pacotes,
  a probabilidade de precisar reenviar algo é muito menor, e o
  custo quando acontece é pequeno.
- **Correção de erro (FEC) fica barata**: proteger 1,3 KB com
  redundância generosa (ex.: Reed–Solomon ou repetição) ainda sai
  mais leve que o MP3 sem proteção. Proteger 40 KB com a mesma
  margem multiplica um número já inviável.
- **Degradação graciosa**: se uma instrução de nota se perde, o
  receptor pode pular aquela nota ou repetir a anterior — o alerta
  continua reconhecível. Num codec de onda, perder quadros gera
  silêncio, estalos ou dessincronia.

## 7. Casos de uso em controle remoto e dispositivos sem fio

- **Campainha sem fio com melodias de verdade**: hoje, melodias
  são ROM fixa no receptor. Com TAF, o transmissor envia a melodia
  (ou o código de uma partitura curta) em ~1 s a 10 kbps — melodias
  trocáveis, sazonais, por morador, sem trocar hardware.
- **Alarme e sirene com padrões sonoros distintos**: padrões de
  alerta diferentes por tipo de evento (intrusão, fumaça, bateria
  fraca) descritos como instruções — identificáveis pelo ouvido,
  com disparo sub-segundo mesmo em LoRa.
- **Brinquedos e brinquedos educativos**: sons, musiquinhas e
  "vozes" sintetizadas enviadas pelo controle ou por outro
  brinquedo; receptor é um microcontrolador barato com saída PWM,
  sem chip decodificador de MP3.
- **Fechaduras e controles de acesso**: confirmações sonoras
  distintas (abriu, negado, bateria fraca) com latência percebida
  zero e consumo desprezível.
- **Interfonia de alertas e rádios IoT**: avisos sonoros curtos
  ("portão aberto", chamada de emergência) em redes sub-GHz ou
  LoRa onde voz gravada não cabe. Em LoRa SF7 (~5,5 kbps), o
  alerta TAF leva ~1,9 s; o MP3 levaria ~1 minuto. Em SF12
  (~0,29 kbps), o TAF leva ~36 s — lento, mas é o único formato
  que sequer atravessa; o MP3 levaria ~18 minutos.
- **Dispositivos médicos e de assistência**: alertas sonoros
  remotos (chamada de paciente, lembrete de medicação) com
  bateria longa e disparo confiável — exatamente o perfil em que
  tempo de ar curto e retransmissão barata importam.
- **Sensores com retorno sonoro local**: o sensor não precisa de
  alto-falante "inteligente"; recebe instruções e sintetiza.

Em todos os casos, o padrão é o mesmo: **o som é um evento
curto, gerado por regras** — nota, ritmo, timbre — e não uma
gravação única e irrepetível. É o território natural do TAF.

## 8. Limites honestos

Seriedade exige dizer o que o TAF **não** faz:

1. **O TAF não melhora o enlace RF.** Alcance, modulação,
   sensibilidade do receptor, interferência e propagação são
   idênticos. O que muda é **o peso da carga** que o enlace
   transporta. Quem promete "melhorar o rádio" com um formato de
   arquivo está vendendo ilusão; o ganho é de tempo de ar,
   energia e robustez estatística.
2. **O receptor precisa sintetizar.** Tocar TAF exige gerar as
   formas de onda a partir das instruções (soma de harmônicos com
   envelope). Isso é barato — um microcontrolador de 8/32 bits
   com PWM ou DAC modesto faz isso para poucas vozes — mas não é
   grátis: há custo de processamento, memória para as receitas de
   timbre (centenas de bytes) e um teto prático de polifonia e
   realismo conforme o hardware.
3. **Sons gravados complexos não viram instruções fiéis.** Voz
   humana natural, música com vocal e banda, ruídos do mundo real:
   não há receita curta de harmônicos que os reproduza com
   fidelidade. Para esses casos, o caminho é o **híbrido**:
   instruções TAF para a parte sintetizável (melodias, alertas,
   acompanhamento) e, quando indispensável, um codec de onda de
   baixa taxa para o resíduo — ou simplesmente aceitar que aquele
   som não pertence a um enlace de 2 kbps. (A Parte 2 do TAF,
   voz por instruções fonéticas, ataca exatamente essa fronteira;
   ver [PARTE2-VOZ.md](PARTE2-VOZ.md).)
4. **Em enlaces rápidos, a vantagem encolhe.** A 250 kbps ou mais
   (Zigbee, BLE, Wi-Fi), todos os formatos disparam rápido; o TAF
   segue vencendo em energia e simplicidade do receptor, mas a
   latência deixa de ser o argumento decisivo.
5. **Padronização**: receptores de terceiros não tocam TAF
   nativamente hoje. O ganho descrito vale para sistemas em que
   transmissor e receptor são projetados juntos — o caso típico
   de controle remoto e dispositivos embarcados.

## 9. O antecessor: o que o MIDI provou — e onde o TAF difere

O MIDI (1983) é a prova histórica de que áudio por instruções
funciona: ele transporta "nota ligada/desligada" a 31,25 kbps e
moveu a indústria musical inteira com cabos e enlaces mínimos. O
TAF nasce dessa linhagem, com diferenças pensadas para o receptor
embarcado simples:

- **Autossuficiência de timbre**: no MIDI clássico, o som depende
  do banco de instrumentos do receptor (General MIDI e afins) — o
  mesmo arquivo soa diferente em cada aparelho. No TAF, a receita
  de harmônicos e o envelope **viajam com as instruções**: o
  receptor burro toca o timbre certo sem banco prévio.
- **Arquivo, não só fluxo**: o TAF é um formato de arquivo
  (legível em JSON na Parte 1, binário limpo nas evoluções),
  pensado para ser armazenado, transmitido em pacotes e tocado
  depois — não apenas um protocolo de performance ao vivo.
- **Frequência livre**: além de notas nomeadas, o TAF aceita
  frequência direta em Hz, o que serve a alertas, sirenes e sons
  não-musicais típicos de RF.
- **Alvo**: o MIDI mira instrumentos musicais; o TAF RF mira o
  microcontrolador de poucos reais com um buzzer ou alto-falante
  pequeno — onde cada kilobyte e cada milissegundo contam.

## 10. Conclusão, com números

Para um alerta sonoro de 5 segundos num enlace de controle remoto
a 10 kbps:

| Métrica | MP3 64 kbps | Opus 16 kbps | TAF |
|---|---|---|---|
| Tamanho | 40.000 B | 10.000 B | **~1.315 B** |
| Tempo de ar | 32,0 s | 8,0 s | **1,05 s** |
| Primeiro som | após baixar (32 s) | após baixar (8 s) | **< 0,5 s (streaming de instruções)** |
| Energia de TX (0,1 W) | 3,20 J | 0,80 J | **0,105 J** |
| Alertas/hora (duty 1%) | ~1 | ~4,5 | **~34** |
| Erro de bloco (BER 10⁻⁵) | 95,9% | 55,1% | **10,0%** |

A conclusão não é que o TAF "melhora o rádio" — é que ele
**remove o áudio da lista de problemas do rádio**. Com instruções
de ~2 kbps, um enlace pensado para acender um LED passa a ser
capaz de disparar melodias, padrões de alarme e confirmações
sonoras com latência de botão, bateria de anos e margem de erro
confortável. Onde o som nasce de regras — e em controle remoto
ele quase sempre nasce — a partitura é a carga certa para o ar.

---

*Documento do projeto TAF — Tatuape Audio Format, de Julio Cesar
Campos Machado em colaboração com o Muse (Meta AI). Números de
tamanho do TAF medidos na demo pública (5,9 s, 1.552 bytes);
tempos de ar, energia e probabilidades calculados a partir deles
com as fórmulas mostradas. Crítica técnica bem-vinda.*
