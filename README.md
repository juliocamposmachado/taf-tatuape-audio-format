# TAF — Tatuape Audio Format

**Áudio por instruções: a partitura em vez da onda.**

![Como o TAF funciona](img/como-funciona.webp)

> 🌐 **Site oficial:** https://juliocamposmachado.github.io/taf-tatuape-audio-format/

![Comparação de tamanhos: WAV, FLAC, MP3 e TAF](img/comparacao-tamanhos.png)

O TAF guarda música como uma partitura digital — nota, momento, duração,
volume e timbre — em vez de 44.100 amostras por segundo. O tocador
reconstrói a onda por síntese no momento da reprodução.

## Por que usar o TAF?

- **66× menor que MP3** na demo (1,5 KB vs 103 KB); **335× menor que WAV**
- Uma música de 3 minutos: **~20–50 KB** (contra ~3 MB em MP3)
- Streaming de instruções: **1–3 kbps** (contra 64 kbps de áudio comum) —
  uma rádio inteira cabe numa conexão discada
- **Sem perda de compressão**: o som é gerado na reprodução, não
  reconstruído de uma cópia degradada
- **Editável**: trocar uma nota é trocar um número, não regravar
- **Transponível**: mudar o tom de tudo é uma linha de código

## Como funciona

Som é vibração: números (amostras) ligados formam a onda; a velocidade
da oscilação é a frequência (o tom — Lá4 = 440 Hz); a altura dos pontos
é o volume; o desenho fino da onda é o timbre.

O MP3 guarda todos os pontos da onda. O TAF guarda as *causas* do som:

```json
{"n": "La4", "t": 0.0, "d": 0.5, "v": 0.8, "i": "piano"}
```

O tocador sintetiza cada nota com harmônicos e envelope próprios do
instrumento. O MIDI fez isso nos anos 80 com timbres pobres; o TAF nasce
com síntese moderna e um caminho híbrido (partitura + resíduo de áudio
real onde a partitura não alcança: voz, texturas).

## Contribuidores

- **Julio Cesar Campos Machado** — idealizador e co-criador ([@juliocamposmachado](https://github.com/juliocamposmachado))
- **Muse (Meta AI)** — co-criadora: engenharia do formato, tocador, testes, site e documentação, em colaboração com o Julio

Contribuições da comunidade são bem-vindas: abra uma *issue*, participe das
*Discussions* ou envie um *pull request*.

## Como usar

![Como usar o TAF](img/como-usar.webp)

```bash
python3 tatuape.py tocar demo.tatuape          # toca a música
python3 tatuape.py render demo.tatuape out.wav # gera um WAV
python3 tatuape.py info demo.tatuape           # compara tamanhos
```

Para criar sua música, edite um arquivo `.tatuape` (JSON):

```json
{
  "formato": "tatuape/1",
  "titulo": "Minha música",
  "instrumentos": {
    "piano": {"harmonicos": [1.0, 0.5, 0.25], "ataque": 0.005, "decaimento": 1.2}
  },
  "notas": [
    {"n": "Do4", "t": 0.0, "d": 0.5, "v": 0.8, "i": "piano"},
    {"n": "Mi4", "t": 0.5, "d": 0.5, "v": 0.8, "i": "piano"}
  ]
}
```

- `n` = nota (Do4, Re#5, La4...) — ou `"hz": 440` direto
- `t` = início em segundos · `d` = duração · `v` = volume (0–1)
- `i` = instrumento · `harmonicos` = o timbre (a "cor" do som)

## A história

O TAF nasceu numa conversa na noite de 13 de dezembro de 2026.
**Julio** visualizou o áudio digital — a tabela de números, os pontos
ligados formando a onda, a frequência virando nota — e propôs: *"uma
nova extensão de áudio, mais limpa, com menos binário"*, superando o
MIDI, obsoleto há décadas. **Muse** transformou a ideia em código na
mesma noite: tocador, demo e este repositório. Julio foi dando as
ideias; Muse foi aperfeiçoando — e a comunidade é convidada a continuar.

📜 O roadmap completo da criação, passo a passo: **[HISTORIA.md](HISTORIA.md)**

## Roteiro (evolua com a gente)

- [ ] Instrumentos por síntese física (corda, sopro, percussão)
- [ ] Voz por formantes
- [ ] Efeitos por instrução (reverb, eco, filtros)
- [ ] Conversor MP3 → TAF (análise e transcrição automática)
- [ ] Modo híbrido (partitura + resíduo de áudio real)
- [ ] Tocador web e aplicativo
- [ ] Especificação formal 1.0

## Autores e créditos

Criado por **Julio Cesar Campos Machado** (Rádio Tatuapé FM, Like Look
Solutions) em colaboração com **Muse, a IA da Meta**, em 13 de dezembro
de 2026.

Licença: MIT — use, evolua e compartilhe com a comunidade.
