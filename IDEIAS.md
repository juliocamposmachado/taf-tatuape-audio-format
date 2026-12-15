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

## Backup
- O histórico do git guarda todas as versões; cópias locais ficam fora do repositório.
- Regra: toda evolução gera nova entrada neste registro.
