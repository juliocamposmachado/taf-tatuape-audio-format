# TAF para celulares e redes móveis — bateria, dados e tempo de disparo

Este documento analisa, com números, o que acontece quando o som
que precisa atravessar uma **rede celular** é descrito por
**instruções de síntese** — o TAF — em vez de uma gravação da
onda. O foco é o que o Julio pediu para medir: **quanto diminui o
uso de bateria**, rede por rede, do 2G ao 5G, passando pelas redes
celulares feitas para dispositivos: **NB-IoT** e **LTE-M**.

A tese em uma frase: **em rede celular, acordar o rádio custa —
e ficar acordado custa mais**. Cada transmissão tem um custo fixo
(acordar, sincronizar, abrir a conexão) e um custo variável
proporcional ao tempo de ar, mais uma "cauda" em que o rádio
permanece ligado depois de transmitir. Como o TAF guarda a
partitura em vez da gravação, ele ataca o custo variável e as
retransmissões — e é nas redes lentas e econômicas (NB-IoT,
GPRS, EDGE, LTE-M) que isso vira **anos de bateria**.

> "O MP3 guarda a gravação do concerto. O TAF guarda a partitura —
> e o aparelho vira o músico que toca na hora. Por isso o arquivo é
> dezenas de vezes menor: partitura pesa gramas, gravação pesa
> quilos."

Este documento é o irmão celular do [TAF RF](TAF-RF.md): lá, os
enlaces eram controles remotos e rádios sub-GHz; aqui, a "antena"
é a rede da operadora.

## 1. As redes móveis, em uma tabela

| Rede | Taxa útil típica (uplink) | Latência típica | Perfil |
|---|---|---|---|
| 2G GSM/GPRS | 30–80 kbps | 300–700 ms | Legado; ainda move medidores e alarmes antigos |
| 2G EDGE | 100–250 kbps | 150–400 ms | Evolução do GPRS |
| 3G UMTS/HSPA | 0,4–5 Mbps | 50–150 ms | Em desligamento em muitos países |
| **NB-IoT** | **20–60 kbps** | 1,6–10 s (estabelecimento) | IoT celular: bateria de anos, cobertura profunda, pacotes pequenos |
| **LTE-M (Cat-M1)** | **300 kbps–1 Mbps** | 50–500 ms | IoT celular com mobilidade e voz ocasional |
| 4G LTE | 5–50 Mbps | 30–60 ms | Banda larga móvel |
| 5G NR | 50–500+ Mbps | 10–30 ms | Banda larga móvel, baixa latência |

Duas observações que governam todo o resto:

1. **O celular de bolso vive no LTE/5G**, onde a taxa é alta e o
   tempo de transmissão de um alerta é fração de segundo em
   qualquer formato. Lá, a economia do TAF é de **dados,
   confiabilidade em sinal fraco e armazenamento** — não de
   bateria do rádio (ver seção 4, com honestidade).
2. **O dispositivo IoT vive no NB-IoT/LTE-M/GPRS**, onde a taxa é
   baixa, cada transmissão acorda um rádio que dormia há minutos
   ou horas, e a bateria precisa durar **anos sem troca**. É aí
   que o peso do áudio decide se o produto existe.

## 2. Quanto pesa um alerta de 5 segundos

O caso concreto, o mesmo do TAF RF: um alerta/melodia de
**5 segundos** (aviso sonoro, sirene curta, confirmação,
lembrete falado por síntese):

| Formato | Taxa | Tamanho (5 s) | Natureza |
|---|---|---|---|
| WAV (CD: 44,1 kHz, 16 bits, estéreo) | 1.411 kbps | 882.000 B | Amostras cruas |
| MP3 | 64 kbps | 40.000 B | Onda comprimida |
| Opus | 16 kbps | 10.000 B | Onda comprimida |
| **TAF** | **~2,1 kbps** | **~1.315 B** | **Instruções de síntese** |

O número do TAF vem da demo medida do projeto: 5,9 s em 1.552
bytes ≈ 263 bytes/s ≈ 2,1 kbps. Razões: **30× menor que o MP3
64**, **7,6× menor que o Opus 16**, **670× menor que o WAV de
CD**.

## 3. Tempo de transmissão, rede por rede

Tempo de ar = bits do pacote ÷ taxa do enlace (sem overhead de
protocolo; ver nota):

| Rede (taxa usada) | WAV (CD) | MP3 64 | Opus 16 | **TAF** |
|---|---|---|---|---|
| GPRS (50 kbps) | 141 s | 6,4 s | 1,6 s | **0,21 s** |
| EDGE (200 kbps) | 35,3 s | 1,6 s | 0,40 s | **0,05 s** |
| NB-IoT (30 kbps) | 235 s | 10,7 s | 2,7 s | **0,35 s** |
| LTE-M (300 kbps) | 23,5 s | 1,07 s | 0,27 s | **0,04 s** |
| LTE 4G (10 Mbps) | 0,71 s | 0,03 s | 0,01 s | **0,001 s** |
| 5G NR (100 Mbps) | 0,07 s | 0,003 s | 0,001 s | **< 0,001 s** |

Leitura da tabela:

- **No NB-IoT**, um alerta em MP3 ocupa o rádio por **10,7
  segundos**; em TAF, **0,35 segundo**. Em cobertura difícil —
  o porão, o subsolo, a caixa de medição — o NB-IoT repete cada
  transmissão várias vezes para atravessar o concreto (repetições
  de cobertura): o tempo de ar multiplica para todos os formatos,
  e a penalidade absoluta do MP3 vira minutos, enquanto a do TAF
  continua em segundos.
- **No GPRS**, o MP3 leva 6,4 s e o TAF 0,21 s: é a diferença
  entre o alerta "chegar" e o alerta **disparar**.
- **No LTE/5G**, todos os formatos transmitem em frações de
  segundo. A latência percebida passa a ser dominada pelo
  estabelecimento da conexão, não pelo tamanho do áudio — o TAF
  continua vencendo em dados e em sinal fraco, mas não é mais
  uma questão de tempo de disparo.

**Primeiro som:** como no TAF RF, as instruções tocam conforme
chegam. O receptor precisa do cabeçalho de timbres e da primeira
nota — dezenas de bytes. Num enlace NB-IoT, o primeiro som pode
sair em **menos de 0,5 s** após o início da transmissão (somada a
latência de estabelecimento da rede, que é igual para todos os
formatos). Um MP3 de 64 kbps num enlace de 30 kbps **não pode
tocar enquanto chega**: a taxa do enlace é menor que a do codec,
então é preciso baixar os 40 KB inteiros (10,7 s) antes do
primeiro som. O TAF, a ~2,1 kbps, toca em tempo real em qualquer
rede desta tabela.

**Nota sobre overhead:** IP/UDP, cabeçalhos e sinalização somam
tipicamente 50–100 bytes por pacote. O alerta TAF inteiro
(~1,3 KB) viaja em 1–2 pacotes pequenos — no NB-IoT, cabe até
nas otimizações de "dados pequenos" da rede, que transportam
poucos bytes sem abrir uma conexão IP completa. O MP3 exige
dezenas de pacotes, cada um com seu overhead e sua chance de
retransmissão.

## 4. Bateria: quanto diminui, rede por rede

### O modelo (transparente, para poder ser criticado)

A energia de um alerta transmitido por um módulo celular tem
três parcelas:

```
E_alerta = E_acordar + P_tx × t_ar + E_cauda
```

- **E_acordar**: sair do sono profundo (PSM/eDRX), sincronizar
  com a rede e abrir a conexão (RRC). É um custo **fixo por
  sessão**, igual para qualquer formato.
- **P_tx × t_ar**: a transmissão em si — potência elétrica do
  módulo durante o envio × tempo de ar. É a parcela que o
  **tamanho do arquivo** controla.
- **E_cauda (tail energy)**: depois de transmitir, o rádio não
  desliga na hora; a rede mantém a conexão aberta por segundos
  (temporizador de inatividade) esperando mais dados. Esse
  tempo acordado também consome.

Parâmetros usados (módulos IoT típicos, ordem de grandeza da
literatura de fabricantes; o leitor pode trocar os valores e
refazer a conta — as fórmulas estão todas aqui):

| Rede | P_tx (elétrica) | E_acordar | E_cauda |
|---|---|---|---|
| GPRS | 1,00 W | 0,8 J | 0,5 J |
| EDGE | 1,00 W | 0,8 J | 0,5 J |
| NB-IoT | 0,75 W | 1,5 J | 0,4 J |
| LTE-M | 0,90 W | 1,2 J | 0,6 J |
| LTE 4G | 1,20 W | 0,6 J | 1,0 J |
| 5G NR | 1,80 W | 0,5 J | 0,8 J |

### Energia por alerta e economia do TAF

| Rede | WAV | MP3 64 | Opus 16 | **TAF** | Economia TAF × MP3 | Economia TAF × Opus |
|---|---|---|---|---|---|---|
| GPRS | 142,4 J | 7,70 J | 2,90 J | **1,51 J** | **−80%** | −48% |
| EDGE | 36,6 J | 2,90 J | 1,70 J | **1,35 J** | **−53%** | −20% |
| NB-IoT | 178,3 J | 9,90 J | 3,90 J | **2,16 J** | **−78%** | −45% |
| LTE-M | 23,0 J | 2,76 J | 2,04 J | **1,83 J** | **−34%** | −10% |
| LTE 4G | 2,45 J | 1,64 J | 1,61 J | **1,60 J** | −2% | −1% |
| 5G NR | 1,43 J | 1,31 J | 1,30 J | **1,30 J** | −0,4% | −0,1% |

A leitura honesta dessa tabela é o coração do relatório:

1. **Nas redes IoT lentas (NB-IoT, GPRS, EDGE), o TAF corta
   53–80% da energia por alerta** contra o MP3 — e ainda corta
   20–48% contra o Opus 16, o codec de onda mais econômico.
   Nessas redes, o tempo de ar domina a conta, e o TAF o reduz
   por um fator de 30.
2. **No LTE-M, a economia é de ~34%** contra o MP3: o custo fixo
   de acordar já pesa mais que o tempo de ar do TAF, mas o MP3
   ainda paga 1 segundo extra de transmissão.
3. **No LTE e no 5G, a economia de bateria do rádio é
   desprezível (~2% e ~0,4%)** — e dizemos isso sem rodeio. Nessas
   redes, o alerta inteiro atravessa em milissegundos; quem
   manda na conta é o custo fixo de acordar e a cauda, iguais
   para todos os formatos. Ninguém deve vender TAF para celular
   5G prometendo bateria: o ganho lá é outro (dados, sinal
   fraco, armazenamento, preview instantâneo — seção 6).

### O efeito multiplicador: retransmissões e cobertura

A tabela acima supõe transmissão perfeita, sem erro. Na vida
real de um dispositivo IoT — subsolo, caixa metálica, área rural
— três efeitos ampliam a vantagem do pacote pequeno:

- **Repetições de cobertura (NB-IoT)**: em cobertura profunda, a
  rede repete cada transmissão 4, 16, até 128 vezes. Com 16
  repetições, o alerta MP3 no NB-IoT passa de 10,7 s para
  ~171 s de ar (energia de TX ~128 J); o TAF vai de 0,35 s para
  ~5,6 s (~4,2 J). O fator 30 entre os formatos se mantém, mas
  a **diferença absoluta** vira a diferença entre "funciona" e
  "não funciona".
- **Retransmissão por erro**: pacote maior = mais pacotes IP =
  mais chances de um se perder e precisar de reenvio, com o
  rádio acordado esperando. O alerta TAF, em 1–2 pacotes,
  praticamente elimina esse custo.
- **Sessões agrupadas**: como o custo fixo é por sessão, um
  dispositivo esperto agrupa vários eventos numa única acordada.
  Com TAF, dez alertas cabem em ~13 KB — uma única sessão curta.
  Em MP3, seriam 400 KB e uma sessão longa (ou várias).

### Quantos alertas cabem numa bateria?

Bateria de referência: **5 Wh** (18.000 J) — uma bateria de lítio
modesta, típica de dispositivo IoT. Contando só a energia do
rádio por alerta:

| Rede | MP3 64 | Opus 16 | **TAF** |
|---|---|---|---|
| GPRS | ~2.340 | ~6.210 | **~11.920** |
| NB-IoT | ~1.820 | ~4.620 | **~8.320** |
| LTE-M | ~6.520 | ~8.820 | **~9.830** |

Cenário completo (sono + alertas): dispositivo NB-IoT em PSM
(consumo de sono ~10 µW ≈ 0,86 J/dia) enviando **20 alertas por
dia**:

| Formato | Energia/dia | Autonomia (5 Wh) |
|---|---|---|
| WAV (CD) | 3.567 J | **5 dias** |
| MP3 64 | 199 J | **91 dias** |
| Opus 16 | 79 J | **228 dias** |
| **TAF** | **44 J** | **408 dias (~1,1 ano)** |

E no LTE-M (sono ~15 µW ≈ 1,3 J/dia, 20 alertas/dia): MP3 dura
~319 dias, Opus ~428 dias, **TAF ~475 dias**.

Em dispositivos que enviam poucos alertas por dia, o sono passa
a dominar e todos os formatos duram anos — mas o TAF é o único
que mantém a autonomia em **anos** mesmo quando o dispositivo
fica "falante" (dezenas de alertas/dia), porque o custo marginal
de cada alerta é o menor possível: o custo fixo de acordar,
quase sem custo de transmissão.

## 5. Custo de dados: quantos alertas por megabyte

Planos IoT/M2M cobram por MB (ou incluem franquias pequenas,
como 10–100 MB/mês). Alertas de 5 s por MB (1 MB = 1.000.000 B):

| Formato | Alertas por MB | Num plano de 10 MB/mês |
|---|---|---|
| WAV (CD) | 1,1 | 11 alertas/mês |
| MP3 64 | 25 | 250 alertas/mês |
| Opus 16 | 100 | 1.000 alertas/mês |
| **TAF** | **~760** | **~7.600 alertas/mês** |

Para um parque de 10.000 dispositivos enviando 20 alertas/dia
(6 milhões de alertas/mês), o tráfego mensal é de **240 GB em
MP3** contra **7,9 GB em TAF** — diferença que aparece na fatura
da operadora e, em muitos contratos M2M, decide a viabilidade do
projeto.

No celular de bolso, a mesma conta vale para o usuário: toques,
vinhetas, previews e alertas sonoros em TAF consomem 30× menos
franquia que em MP3 — relevante em planos pré-pagos e em roaming.

## 6. Casos de uso em redes celulares

- **Alarmes e rastreadores com som**: central de alarme celular
  que dispara padrões sonoros distintos por evento (intrusão,
  pânico, bateria fraca) na sirene remota — NB-IoT, disparo em
  < 1 s de ar, bateria de anos.
- **Medidores inteligentes com aviso sonoro**: medidor de água/
  energia que apita padrões de vazamento ou corte — som como
  interface para quem não tem tela.
- **Fechaduras e controles de acesso celulares**: confirmações
  sonoras distintas (abriu, negado, visita) enviadas pela rede
  móvel a fechaduras em portarias e condomínios.
- **Aparelhos médicos e de assistência**: lembrete de medicação
  com melodia identificável, chamada de paciente com padrão
  sonoro — dispositivos em que bateria longa e disparo confiável
  são requisito, não luxo.
- **Brinquedos conectados e educativos**: musiquinhas e sons
  trocáveis via rede celular, sem chip decodificador de MP3 —
  o receptor é um microcontrolador com saída PWM.
- **Acessibilidade sonora**: dispositivos que "falam" por
  padrões melódicos para pessoas com baixa visão (códigos
  sonoros de status), com custo de dados mínimo.
- **Toques, vinhetas e previews no celular**: ringtones e
  previews de catálogo em TAF — download instantâneo mesmo em
  2G/EDGE ou sinal fraco, 30× menos franquia, e o aparelho pode
  transpor e remixar o toque porque o arquivo é a partitura.
- **Alertas de emergência e utilidade pública**: padrões sonoros
  padronizados transmitidos a dispositivos simples em áreas de
  cobertura precária, onde cada segundo de ar conta.

O padrão é o mesmo do TAF RF: **o som é um evento curto, gerado
por regras** — nota, ritmo, timbre — transportado por uma rede
que cobra por tempo de ar, por byte e por bateria.

## 7. Limites honestos

1. **Chamada de voz não é território do TAF.** A voz da ligação
   celular já usa codecs de fala especializados — AMR (3G),
   AMR-WB e EVS (4G/5G) — que comprimem a fala humana a
   6–24 kbps com qualidade telefônica. Fala gravada é uma onda
   complexa e única; não existe receita curta de harmônicos que
   a reproduza fielmente. O TAF não substitui o codec de voz da
   chamada, e ninguém deve prometê-lo. (A Parte 2 do TAF, voz
   por instruções fonéticas, ataca a fronteira da voz
   **sintetizada** — avisos gerados por máquina, não a voz
   gravada de uma pessoa; ver [PARTE2-VOZ.md](PARTE2-VOZ.md).)
2. **Streaming de música comercial idem.** Uma gravação de
   estúdio, com vocal, banda e produção, não vira partitura
   fiel. O TAF é para som que **nasce** de instruções:
   melodias, alertas, vinhetas, acompanhamento sintetizável —
   ou o modo híbrido, com resíduo de onda onde a partitura não
   alcança.
3. **No LTE/5G, bateria não é o argumento.** Como a seção 4
   mostra com números, a economia de energia do rádio num
   smartphone 4G/5G é de ~2% ou menos por alerta — o custo fixo
   de acordar o modem domina. Quem ganha no celular de bolso é
   a franquia de dados, a confiabilidade em sinal fraco e o
   armazenamento. A economia de bateria de verdade mora no
   NB-IoT, no LTE-M e nos legados 2G.
4. **O receptor precisa sintetizar.** Tocar TAF exige gerar a
   onda a partir das instruções. Num smartphone isso é trivial;
   num microcontrolador IoT, é barato (PWM/DAC modesto, poucas
   vozes), mas impõe um teto de polifonia e realismo conforme o
   hardware — e o custo de síntese, embora pequeno, não é zero.
5. **Latência de rede não muda.** O tempo de estabelecimento do
   NB-IoT (segundos), a latência do LTE (~50 ms) e a do 5G são
   propriedades da rede, idênticas para qualquer formato. O TAF
   reduz o tempo **de transmissão** e permite tocar conforme as
   instruções chegam; não acelera a rede em si.
6. **Padronização**: modems e celulares de terceiros não tocam
   TAF nativamente hoje. O ganho vale para sistemas em que
   transmissor e receptor são projetados juntos — o caso típico
   de IoT celular e de aplicativos próprios.

## 8. Conclusão, com números

Para um alerta sonoro de 5 segundos:

| Métrica | MP3 64 | Opus 16 | **TAF** |
|---|---|---|---|
| Tamanho | 40.000 B | 10.000 B | **~1.315 B** |
| Tempo de ar no NB-IoT (30 kbps) | 10,7 s | 2,7 s | **0,35 s** |
| Energia por alerta no NB-IoT | 9,90 J | 3,90 J | **2,16 J (−78%)** |
| Energia por alerta no GPRS | 7,70 J | 2,90 J | **1,51 J (−80%)** |
| Energia por alerta no LTE-M | 2,76 J | 2,04 J | **1,83 J (−34%)** |
| Energia por alerta no LTE/5G | ~1,3–1,6 J | ~1,3–1,6 J | **~1,3–1,6 J (−0,4% a −2%)** |
| Alertas por MB | 25 | 100 | **~760** |
| Autonomia NB-IoT, 20 alertas/dia, 5 Wh | 91 dias | 228 dias | **408 dias** |
| Primeiro som (NB-IoT) | após baixar (10,7 s) | após baixar (2,7 s) | **< 0,5 s de ar** |

A conclusão, dita com a mesma honestidade do TAF RF: **o TAF não
melhora a rede celular — ele remove o áudio da lista de problemas
da rede**. Nas redes feitas para dispositivos (NB-IoT, LTE-M,
GPRS/EDGE), onde cada segundo de ar custa bateria, franquia e
confiabilidade, trocar a gravação pela partitura corta 34–80% da
energia por alerta, multiplica por 30 os alertas por megabyte e
transforma meses de autonomia em anos. No celular de bolso
(LTE/5G), o ganho de bateria é pequeno e o de dados é grande —
e é assim, com os números na mesa, que o TAF deve ser
apresentado: forte onde o som nasce de instruções, em qualquer
rede que cobre por peso.

---

*Documento do projeto TAF — Tatuape Audio Format, de Julio Cesar
Campos Machado em colaboração com o Muse (Meta AI). Tamanhos do
TAF medidos na demo pública (5,9 s, 1.552 bytes); tempos de ar,
energia e autonomias calculados com as fórmulas e parâmetros
mostrados (modelo simplificado de módulo celular: acordar +
transmitir + cauda). Valores absolutos variam por módulo, rede e
cobertura; as razões entre formatos são robustas a essas
variações. Crítica técnica bem-vinda.*
