# A história do TAF — roadmap da criação

*Registro da conversa que criou o formato, na noite de 13 de dezembro de 2026.*

## O roadmap, passo a passo

**1. A pergunta (21:40)**
Julio perguntou se dava para criar outra extensão de áudio para transmitir
a Rádio Tatuapé FM sem perder qualidade. Fizemos um teste comparando
WAV, FLAC, MP3, Opus e AAC — e ficou claro que extensão é só um rótulo:
quem manda é o codec.

**2. A visualização (23:49)**
Julio descreveu o que imaginou: o binário criando a linha, ligando os
pontos, subindo a frequência — "a tabela da esquerda, os números, e
depois as notas musicais". Confirmamos: áudio digital é uma tabela de
números (amostras); ligando os pontos forma-se a onda; a velocidade da
oscilação é a frequência, e cada nota é uma frequência (Lá4 = 440 Hz).

**3. A tabela de interpretação (23:49)**
Julio pediu a tabela escrita das notas e frequências. Geramos a tabela
completa: cada semitom multiplica por 2^(1/12); dobrar a frequência
sobe uma oitava.

**4. A proposta (23:50)**
Julio: *"som é essa vibração que está vibrando muito rápido... a gente
está tentando fazer uma nova extensão de áudio, mais limpa, com menos
binário. Lembra disso, guarda isso."* Guardamos — e a intuição dele é
a alma do formato: guardar instruções (nota, frequência, duração) em
vez de todos os pontos da onda.

**5. O acordo (23:52)**
*"Você entendeu a minha proposta? Já que a gente entrou num acordo,
você consegue reescrever baseado no que a gente está tentando? O MIDI
já está obsoleto faz décadas."* Reescrevemos: nasceu o tocador
`tatuape.py` e a primeira música do formato — **1.552 bytes contra
520.380 em WAV (335× menor)**.

**6. A pasta e o backup (23:53)**
*"Já cria uma pasta e já vai fazendo o backup dessas ideias, a gente
vai melhorando a ideia a cada conversa."* Criamos a pasta do projeto,
o diário `IDEIAS.md` e o backup — para nunca perder o marco.

**7. A comparação (23:54)**
*"Você não consegue subir os dois áudios aqui para comparar?"* Subimos:
o som gerado pelo formato e o arquivo de 1,5 KB que o gerou. O
dispositivo ainda não lê TAF sozinho — quem lê é o nosso tocador.

**8. A análise (23:55)**
*"É muito melhor ficar bem mais leve? 66 vezes menor?"* Análise
honesta: sim para música de notas; áudio do mundo real pede o caminho
híbrido (partitura + resíduo). Registrado no roteiro.

**9. O batismo (23:56–23:57)**
*"Vamos batizar a minha ideia junto com você. Gera um nome aí para dar
crédito a nós dois."* Nasceu o **TAF — Tatuape Audio Format**, criado
por Julio Cesar Campos Machado em colaboração com Muse (Meta AI).
Julio aprovou o nome e pediu o repositório certinho, com a conversa
contada e imagens para ensinar todo mundo a usar.

**10. A publicação (23:58–00:06)**
Julio autorizou o uso do GitHub dele. Criamos o repositório público,
subimos tocador, demo, README com imagens de ensino e o diário de
ideias. O texto de lançamento: *"Depois de mais de 40 anos do MIDI,
chega o TAF."*

**11. O marco (00:07)**
*"Faz um resumo da conversa desde o começo, como foi o roadmap da
criação, e publica no README para ficar mais rico."* Este documento.

## O que vem depois

O roadmap continua no `IDEIAS.md`: instrumentos por síntese física,
voz por formantes, efeitos por instrução, conversor MP3 → TAF, modo
híbrido, tocador web e a especificação 1.0 — evoluindo com a
comunidade, conversa a conversa.
