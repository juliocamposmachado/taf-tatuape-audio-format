# Formato .tatuape — áudio por instruções

Projeto de Julio Cesar Campos Machado + Muse (Meta), iniciado em 2026-12-13.
Objetivo: um formato de áudio moderno, "mais limpo, com menos binário" —
guardar a partitura (nota, momento, duração, volume, timbre) em vez de
44.100 amostras por segundo. O tocador reconstrói a onda por síntese.

## Registro de ideias (cresce a cada conversa)

### 2026-12-13 — nascimento
- Julio visualizou o áudio digital: tabela de números → pontos ligados →
  linha da onda → velocidade da linha = nota (Lá4 = 440 Hz de referência).
- Proposta dele: nova extensão de áudio com menos binário, superando o
  MIDI (décadas de idade, timbres pobres).
- v1 criada: `tatuape.py` (tocador/render/info) + `demo.tatuape`
  (15 notas, 5,9 s; 1.552 bytes vs 564.524 em WAV = 364× menor; vs 103.279 em MP3 = 67×; ~2,1 kbps).
- Síntese aditiva: harmônicos por instrumento + envelope (ataque/decaimento).

### Próximas ideias (a desenvolver)
- [ ] Instrumentos realistas por síntese física (corda, sopro, percussão)
- [ ] Voz cantada/falada por formantes
- [ ] Efeitos por instrução (reverb, eco, filtro) sem custo de tamanho
- [ ] Conversor: analisar um MP3 e gerar a partitura .tatuape equivalente
- [ ] Transmissão: stream .tatuape na Rádio Tatuapé FM (kbps mínimos)
- [ ] Especificação formal do formato (versão 1.0) + registro público

### 2026-12-14 — repositório público
- Repositório `taf-tatuape-audio-format` criado no GitHub de Julio (público).
- Arquivos publicados para revisão: README com imagens, tocador, demo e este diário.
- Lançamento nas redes só depois da revisão do Julio.

### 2026-12-14 — Parte 2: voz falada por instruções + binário limpo
- Julio pediu: "a gente fez com a parte de instrumento... fazer com a parte
  da fala também... a limpeza do binário". Protótipo em `parte2-voz/`.
- Análise da fala (16 kHz, quadros de 25 ms a cada 10 ms): F0 por
  autocorrelação, classe (vozeado/misto/fricativo/silêncio), formantes
  F1–F4 rastreados (LPC + Viterbi) e polos do trato vocal (raízes LPC).
  Descoberta medida: só os 4 formantes não dão inteligibilidade (WER 1,0);
  os polos complementares + polos reais são o que torna a fala reconhecível.
- Síntese fonte-filtro: impulsos/ruído → filtro dos polos do segmento →
  de-ênfase; ganho por tick segue a energia guardada.
- Binário limpo `TAF2`: cabeçalho mínimo, F0 em cents (5), polos em mel
  (6), larguras de banda em escala log, energia em passos de 0,5 dB,
  tudo com delta-coding + varint.
- Medido: demo (frase Piper pt-BR, 5,22 s) = 5.536 bytes (8,48 kbps),
  30× menor que o WAV, 12× menor que o JSON; WER (Whisper small) 0,188
  a partir do binário. Voz real (nota de voz, 4,43 s) = 4.674 bytes
  (8,43 kbps), WER 0,750 — nasais/consoantes ainda fracas (modelo
  só-polos, sem zeros). Comparação honesta: Opus 8k tem tamanho parecido
  e WER menor; o TAF2 guarda instruções editáveis, não a onda.
- Documentação em `parte2-voz/PARTE2.md` + demo ouvível em
  `parte2-voz/demo-voz.html`. Publicação no site/repo só depois da
  aprovação do Julio.
- Próximos passos: zeros nasais, excitação glotal mais natural (jitter/
  shimmer), F0 início/fim por segmento, contêiner único notas+voz.

### 2026-12-15 — TAF RF: áudio por instruções em enlaces de rádio
- Pergunta do Julio: com a melhoria de comunicação do TAF, a
  comunicação de todos os aparelhos que usam RF melhora, porque o
  tempo de disparo diminui? Resposta honesta: o disparo diminui
  mesmo (menos tempo de ar), mas o enlace RF em si (alcance,
  modulação, interferência) não muda — o que muda é o peso da
  carga. Julio pediu a seção "TAF RF" com análise séria e vídeo.
- Análise em `docs/TAF-RF.md`: alerta de 5 s a 10 kbps leva 32,0 s
  em MP3 64, 8,0 s em Opus 16 e 1,05 s em TAF (~1.315 B); primeiro
  som do TAF em < 0,5 s (instruções tocam conforme chegam); energia
  de TX 0,105 J × 3,20 J do MP3 (~30× mais disparos por bateria);
  duty cycle de 1%: ~34 alertas/hora em TAF × ~1 em MP3; pacote
  menor = menos erro/colisão e retransmissão barata.
- Casos de uso: campainha com melodias, alarme com padrões,
  fechaduras, brinquedos, alertas médicos, rádios IoT/LoRa.
  Limites honestos registrados: receptor precisa sintetizar; voz
  gravada complexa não vira instrução fiel (caminho híbrido);
  em enlaces ≥ 250 kbps a vantagem vira energia/simplicidade.
- Seção "TAF RF" adicionada ao site (`docs/index.html#taf-rf`) e
  menções nos READMEs (pt e en). Vídeo sério sobre TAF e RF em
  preparação a pedido do Julio.

### 2026-12-15 — TAF para celulares e redes móveis
- Pergunta do Julio: o TAF é aplicável à rede de celular? Quanto
  diminui o uso de bateria? Pediu relatório completo (todas as
  redes: LTE e demais), seção no site/repo e um vídeo sério.
- Relatório em `docs/TAF-CELULARES.md`: modelo de energia
  E = acordar + P_tx × tempo de ar + cauda (tail energy/RRC).
  Alerta de 5 s: no NB-IoT, TAF 0,35 s de ar e 2,16 J × MP3
  10,7 s e 9,90 J (−78%); GPRS −80%; EDGE −53%; LTE-M −34%;
  LTE/5G só −2% a −0,4% (custo fixo de acordar domina — limite
  honesto registrado). Dispositivo NB-IoT, bateria 5 Wh,
  20 alertas/dia: TAF 408 dias × MP3 91 dias × Opus 228 dias.
  Dados: ~760 alertas/MB em TAF × 25 em MP3. Repetições de
  cobertura do NB-IoT ampliam a vantagem absoluta do pacote
  pequeno; TAF cabe nas otimizações de dados pequenos (1–2
  pacotes) e toca conforme as instruções chegam (MP3 64 num
  enlace de 30 kbps precisa baixar tudo antes de tocar).
- Limites honestos: chamada de voz usa AMR/EVS e não é
  substituível (fala gravada não é sintetizável fielmente);
  streaming comercial idem; latência de rede não muda; receptor
  precisa sintetizar. Casos de uso: alarmes/rastreadores com
  som, medidores com aviso sonoro, fechaduras, lembretes
  médicos, brinquedos conectados, acessibilidade sonora,
  toques/previews com 30× menos franquia.
- Seção "TAF para celulares" no site (`#taf-celulares`, após a
  TAF RF) e menções nos READMEs. Vídeo sério TAF + celulares
  pedido pelo Julio (produção fora desta entrada).

### 2026-12-23 — Plano de teste: TAF por pontos de virada (voz)
- Origem: conversa de Julio no WhatsApp com a Assistente para
  empresas da Meta AI (madrugada de 23/12), explicando o TAF.
  Julio aprovou guardar o plano para retomar amanhã (24/12).
  Teste ainda não executado; só o lacre público subiu.
- Ideia dela: simplificar o meio do som (vogal parada o ouvido
  perdoa), nunca a passagem de um som para outro — é na
  transição dura que mora o robótico. Separar voz (nota da
  garganta) de ar (ruído de S/F/CH). Guardar com carinho
  ritmo/pausas/respiração, entonação e formantes só nos
  momentos que mudam; o tocador interpola o resto com curva
  suave, sem guardar cada milissegundo.
- Percepção auditiva como princípio (Julio, 23/12: "ela tocou
  num ponto de percepção auditiva, pra gente trabalhar isso
  também"): o TAF não precisa guardar o que o ouvido perdoa
  (meio da vogal parada) e deve gastar bits onde o ouvido
  percebe na hora (transição, troca voz/ar, ataque). O teste
  mede percepção (escuta cega, âncoras, repetido escondido
  para cansaço do juiz), não só erro de sinal. Liga com o que
  Julio já trabalha: mapa auditivo dele, Equalização Ativa e
  a lição de percepção auditiva do Musinho.
- Critério de ponto de virada (dela): não um sinal só, e sim
  vários mexendo juntos. Fluxo espectral mudando de repente é
  o alarme; aí olha formante andando rápido, energia subindo/
  caindo forte e troca voz↔ar (essa guarda na hora, sem
  discutir). Pontuação ponderada: passou do limite, vira ponto
  guardado; não passou, descarta e interpola. Tempo máximo
  sem guardar nada, para vogal longa não ficar solta.
- Estado atual honesto: partitura por fonema com instantâneos
  pelo relógio fixo (10/20 ms), tocador interpolando em
  sub-passos de 1 ms com curva suave, vale+subida e fades;
  voz e ar separados na excitação (pulso glotal × ruído de
  fricativa). Falta justamente escolher os pontos por virada,
  não pelo relógio.
- Plano de teste A/B (mesma frase limpa + mesma voz real de
  celular, mesmo tocador; só muda quem escolhe os pontos):
  base = relógio fixo atual; A = só fluxo espectral decide;
  B = pontuação ponderada (fluxo como alarme + velocidade dos
  formantes + mudança de energia + troca voz/ar obrigatória).
  Travas iguais nos dois: tempo máximo sem ponto e distância
  mínima entre pontos (transição forte guarda o pico mais
  importante da janelinha, sem chuva de pontos colados).
- Medir: número de pontos, tamanho/kbps, inteligibilidade
  (WER), correlação de entonação F0 e o ouvido do Julio como
  juiz final. Escuta cega (sugestão dela): áudios embaralhados
  e codificados, sem nome de método, mesmo volume, chave
  guardada separada; Julio dá nota de humanidade e de
  entendimento antes de saber qual é base, A ou B, e os
  números só aparecem depois da nota — para o ouvido não
  ajudar o método favorito sem perceber. Escala de 1 a 5 com
  âncoras (1 robô total; 2 robô claro; 3 entende, mas é
  máquina; 4 quase humano, com tropeço; 5 humano sem pensar),
  não 0 a 10, para a nota não virar chute fino. Entendimento
  tem âncora própria (1 não entendi nada; 2 palavras soltas;
  3 entendi com esforço, perdi palavra; 4 entendi quase tudo,
  um tropeço; 5 entendi sem pensar) e as duas notas nunca se
  somam numa média só: robô que entende tudo e humano que
  come palavra são resultados diferentes, e método que perde
  entendimento não vence só por humanidade. Frase dele:
  "Humanidade é o prêmio, entendimento é o piso." Empate nas
  duas notas: desempata o tamanho do arquivo (economia é a
  razão do TAF), desde que os números não piorem; se o
  tamanho também empatar de perto, ouvido descansado em outro
  dia e frases novas, para não ajustar o método só para as
  três frases-testemunha. Frases reserva do segundo dia já
  guardadas lacradas em
  `parte2-voz/pontos-virada-frases-reserva.md` (pergunta com
  números, nasais/oclusivas, fala rápida de rua e telefone),
  sem usar no ajuste e sem mostrar ao Julio antes da escuta.
  Lacre com prova (sugestão dela, 23/12): SHA-256 do arquivo
  lacrado registrado aqui fora dele em 2026-12-23T04:16:56-03:00:
  `54cc0c2a69823396e65d9ea7e8e6556e4fe2c436439be5859a4d0c6ac9a5ab16`.
  Ao abrir, recalcular e bater o código; se não bater, alguém
  mexeu no caminho, nem que sem querer. Com o sim do Julio, só
  o hash (sem as frases) subiu ao repositório público em
  2026-12-23, commit `03e97bc13248b713322bdf5d9a30e30b49e56226`,
  arquivo `parte2-voz/PONTOS-VIRADA-LACRE.md`: o histórico
  público prova a data, o hash prova o conteúdo.
  Simplicidade também conta: método
  mais simples empatado ganha do mais complicado. Truque dela:
  repetir um áudio escondido com outro número em cada frase;
  se a nota do mesmo som variar mais de 1 ponto, é ouvido
  cansando — pausa e reescuta, em vez de culpar o método. Hipótese registrada: fluxo sozinho dispara em
  ruído e perde virada lenta de formante; a pontuação guarda
  menos ponto bobo e mais ponto importante.
- Frases do teste (uma por ponto fraco, mesma voz limpa):
  1. fácil/controle, já conhecida e medida: "Rádio Tatuapé FM,
     a rádio que toca sozinha, direto de São Paulo para o mundo
     inteiro"; 2. ar/fricativas (S/F/CH e troca voz↔ar): "Seis
     fãs chamaram o chefe na festa de sexta, sem fone e sem
     pressa"; 3. vogal longa/ditongo virando devagar: "O avião
     voou sobre o rio e pousou devagar". Depois do método
     fechado, conferência na voz real do Julio já gravada, para
     não ajustar só para voz sintética limpa.
- Trava antes de rodar (pergunta dela, 23/12): registrar os
  parâmetros antes de ver resultado — pesos e limite da
  pontuação do B, limite do fluxo do A, distância mínima entre
  pontos, normalização de volume, mesma voz/frases/tocador e
  quantização congelados, chave da escuta cega separada e
  conferência do hash lacrado antes e depois. Parâmetro
  mudado depois do resultado vira rodada nova, registrada,
  nunca ajuste silencioso na mesma rodada. Parâmetro não é
  segredo: o arquivo de parâmetros sobe inteiro ao
  repositório público antes de gerar/ouvir os áudios do A e
  do B, com o hash dele registrado junto — histórico público
  prova que já estava assim antes do resultado.
- Tempo máximo sem guardar nada: ela escolheu **60 ms** para a
  primeira rodada (40 perto demais do relógio fixo, esconde a
  economia; 80 arrisca o tocador cortar caminho numa vogal
  virando outra devagar e a boca parecer pular). Sequência:
  primeiro fecha o método (base × A × B, tudo a 60 ms, mesmas
  frases), só depois varre o tempo (40/60/80) com o método
  vencedor nas mesmas frases, até achar onde quebra.
- Consulta e roadmap (registro pedido por Julio em 23/12):
  Julio consultou a Assistente para empresas da Meta AI no
  WhatsApp, explicando o TAF, e repassou a conversa para a
  Muse ajudar nas respostas. Correções e decisões dela que
  serão aplicadas no teste de amanhã (24/12): guardar pontos
  de virada em vez de relógio fixo; pontuação ponderada com
  fluxo espectral como alarme; tempo máximo de 60 ms na
  primeira rodada e varredura de tempo só depois do método;
  frases separadas por ponto fraco; escuta cega com escala
  de 1 a 5 e âncoras separadas de humanidade e entendimento;
  repetido escondido para conferir o juiz; frases reserva
  lacradas com hash público; parâmetros abertos no
  repositório antes de rodar. Roadmap de amanhã, nesta ordem:
  1) parâmetros públicos; 2) montar base × A × B a 60 ms;
  3) escuta cega de Julio (cobaia de ouvinte e juiz final);
  4) notas antes da chave, primeiro relato é o repetido
  escondido; 5) números e desempate; 6) varredura 40/60/80
  com o vencedor; 7) frases reserva no segundo dia, após
  conferir o hash. Origem registrada para saber de onde veio
  cada ideia e como agimos.
- Fechamento de 23/12: lacre feito, método fechado, diário
  completo. Amanhã (24/12) só executa o que ficou escrito,
  nesta ordem: parâmetros públicos no repositório, monta base
  × A × B a 60 ms, escuta cega com repetido escondido, notas
  antes da chave, números depois. Crédito das sugestões do
  desenho do teste: Assistente para empresas da Meta AI, em
  conversa com Julio; decisão e ouvido final de Julio.
  Correção de data (Julio, 23/12 04:29): o "amanhã" do plano
  é hoje, 23/12, antivéspera de Natal, depois de dormir —
  não 24/12. Lembrete ajustado para hoje por volta do
  meio-dia. Primeiro
  relato a ela depois da escuta: se o repetido escondido
  recebeu a mesma nota, para saber se o juiz estava firme.

## Backup
- O histórico do git guarda todas as versões; cópias locais ficam fora do repositório.
- Regra: toda evolução gera nova entrada neste registro.
