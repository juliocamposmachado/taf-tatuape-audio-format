# TAF por pontos de virada — nota de volume da escuta cega (rodada 1)

Registro de transparência, 2026-12-23 (America/Sao_Paulo).

O Julio ouviu a frase 1 pelo celular conectado na caixa
Sentinela e relatou estouro. A normalização de escuta
registrada nos parâmetros lacrados era RMS de −20 dBFS com
teto de pico de −1 dBFS; os picos reais medidos nos 12 WAV
ficaram entre −3,6 e −4,7 dBFS, média −20,0 dBFS em todos.

A pedido dele ("ajusta para essa configuração de conversa"),
os mesmos 12 áudios codificados — mesmas frases, mesma voz,
mesmo tocador, mesma ordem embaralhada e mesma chave selada —
foram rebaixados com **ganho uniforme de −8 dB**, igual para
todos, sem compressão nem mudança de dinâmica:

- WAV: média −28,0 dBFS nos 12; picos entre −11,6 e −12,7 dBFS.
- MP3 64 kbps (re-codificado dos WAV ajustados): média entre
  −28,5 e −29,2 dBFS; pico máximo −9,2 dBFS.

Isto é ajuste de **volume de escuta** (apresentação), não de
método. Nenhum parâmetro do método mudou: o arquivo
`PONTOS-VIRADA-PARAMETROS.json` segue intacto, SHA-256
`33943bf4ad0bb9a4149104087da0c74beb7670ec35ea84a9e8f3d9ed666aa44f`,
commit `d922a58`. A chave base/A/B/repetido continua selada e
só abre depois das notas, como registrado.

TAF criado por Julio Cesar Campos Machado com Muse.
