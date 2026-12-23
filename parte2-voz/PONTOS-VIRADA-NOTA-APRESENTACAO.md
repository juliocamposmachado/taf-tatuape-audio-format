# TAF por pontos de virada — nota de apresentação corrigida (rodada 1)

Registro de transparência, 2026-12-23 (America/Sao_Paulo).

O Julio ouviu a frase 1, áudio A, pelo celular conectado na
caixa Sentinela, na apresentação anterior (nível de conversa,
ver `PONTOS-VIRADA-NOTA-VOLUME.md`), e deu nota 1: "muito
robótico", sem humanidade, com uma camada áspera estourando
por cima da voz suave de baixo.

A medição do mesmo arquivo que ele ouviu mostrou a camada
entre 6.000 e 8.000 Hz: na voz de origem da frase 1 essa
faixa tem 0,24% da energia; no arquivo reconstruído tinha
excesso de +11 dB sobre a origem. No RÁ a força não
estourava — o que estourava era o brilho agudo por cima das
sílabas fortes.

A pedido dele ("regenera para a gente ouvir aqui no estúdio
para ver se fica humanizado"), os mesmos 12 áudios
codificados — mesmas frases, mesma voz, mesmo tocador, mesma
ordem embaralhada e mesma chave selada — foram regerados com
**apresentação corrigida**, igual para todos os códigos,
antes do MP3:

- −3 dB acima de 4.000 Hz;
- −12 dB extras acima de 6.000 Hz;
- −3 dB no todo, para conforto de conversa.

Medido depois da regeneração:

- WAV: média entre −31,3 e −31,7 dBFS nos 12; picos entre
  −14,6 e −15,7 dBFS.
- MP3 64 kbps: média entre −31,8 e −32,3 dBFS; picos entre
  −14,8 e −16,0 dBFS.
- Energia entre 6.000 e 8.000 Hz: entre 0,19% e 0,71% do
  total no WAV. Frase 1, áudio A: de 7,50% para 0,32%
  (voz de origem da frase 1: 0,24%).

A rodada passa a valer como **apresentação corrigida** e a
escuta recomeça do zero. A nota anterior (frase 1, áudio A
= 1, robótico) fica registrada como escuta da apresentação
anterior e não conta para esta rodada.

Isto é ajuste de **apresentação de escuta**, não de método.
Nenhum parâmetro do método mudou: o arquivo
`PONTOS-VIRADA-PARAMETROS.json` segue intacto, SHA-256
`33943bf4ad0bb9a4149104087da0c74beb7670ec35ea84a9e8f3d9ed666aa44f`,
commit `d922a58`. A chave base/A/B/repetido continua selada e
só abre depois das notas, como registrado.

TAF criado por Julio Cesar Campos Machado com Muse.
