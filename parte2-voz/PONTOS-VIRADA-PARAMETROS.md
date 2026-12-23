# TAF por pontos de virada — parâmetros da rodada 1 (antes de rodar)

Registro público dos parâmetros do teste de voz por pontos de
virada, publicado **antes** de gerar ou ouvir qualquer áudio
base/A/B desta rodada, conforme a trava combinada em
2026-12-23 (ver `IDEIAS.md`). Mudar qualquer parâmetro depois
abre rodada nova registrada — nunca ajuste silencioso.

- Arquivo completo de parâmetros:
  `parte2-voz/PONTOS-VIRADA-PARAMETROS.json`
- SHA-256 do arquivo de parâmetros:
  `33943bf4ad0bb9a4149104087da0c74beb7670ec35ea84a9e8f3d9ed666aa44f`
- Registrado em: 2026-12-23T19:09:00-03:00

## Resumo do desenho

- **Base** = relógio fixo atual, um ponto a cada 20 ms.
- **A** = só fluxo espectral decide (limiar 0,70 no fluxo
  log-espectral definido no JSON).
- **B** = pontuação ponderada (fluxo como alarme acima de
  0,35; pesos 0,5 fluxo + 0,3 velocidade de formantes + 0,2
  energia; limiar 0,50; troca voz↔ar obrigatória).
- Travas iguais em A e B: distância mínima de 20 ms entre
  pontos e tempo máximo sem ponto de **60 ms**.
- Mesmas três frases, mesma voz (Piper
  `pt_BR-faber-medium`), mesmo tocador e mesma quantização
  TAF2 nos três métodos; áudio renderizado do binário
  quantizado, com interpolação entre pontos como definido no
  JSON.
- Escuta cega: 4 áudios por frase (base, A, B e um repetido
  escondido), codificados e embaralhados, mesmo volume,
  chave separada; notas de humanidade e entendimento (1–5,
  âncoras no `IDEIAS.md`) antes de abrir a chave e antes de
  revelar pontos, kbps, WER e correlação de F0.
- Frases reserva seguem lacradas fora do repositório
  (SHA-256 `54cc0c2a69823396e65d9ea7e8e6556e4fe2c436439be5859a4d0c6ac9a5ab16`,
  lacre público no commit `03e97bc`), sem uso no ajuste.

Crédito: TAF criado por Julio Cesar Campos Machado com Muse
(Meta AI). Desenho do teste a partir de conversa de Julio com
a Assistente para empresas da Meta AI na madrugada de
2026-12-23; decisão e ouvido final de Julio.

Limite honesto: os ingredientes têm precedentes (MIDI,
trackers, vocoders, Codec2 e literatura de seleção de
quadros); não se afirma que nada parecido existia. Esta
rodada compara seleção de pontos dentro do TAF, com voz
sintética limpa.
