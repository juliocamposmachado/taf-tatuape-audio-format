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

## Backup
- O histórico do git guarda todas as versões; cópias locais ficam fora do repositório.
- Regra: toda evolução gera nova entrada neste registro.
