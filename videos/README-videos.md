# Vídeos do TAF

Dois vídeos sérios e didáticos sobre o TAF — Tatuape Audio Format
(pt-BR, 1080p, legendas queimadas). Os MP4s vivem na
[Release v1.1-videos](https://github.com/juliocamposmachado/taf-tatuape-audio-format/releases/tag/v1.1-videos)
para não inchar o histórico do repositório; os roteiros e o código de
produção ficam nas pastas `video-explicativo/` e `video-marte/`.

## 1 · Áudio por instruções: a partitura em vez da onda (4min28s)

A física e a eletricidade do som, a amostragem e os "zeros" do WAV, o
MIDI de 1983, o TAF parte 1 (67× menor que o MP3 na demo), a parte 2 de
voz por fonética + entonação + picos de frequência, os números medidos
com honestidade (WER 0,188 / 0,750) e a correção em andamento.

- Download: [taf-video1-audio-por-instrucoes.mp4](https://github.com/juliocamposmachado/taf-tatuape-audio-format/releases/download/v1.1-videos/taf-video1-audio-por-instrucoes.mp4)
- Roteiro: [../video-explicativo/roteiro.md](../video-explicativo/roteiro.md)
- Docs relacionados: [Física e transmissão](../docs/FISICA-E-TRANSMISSAO.md) · [Parte 2 — voz](../docs/PARTE2-VOZ.md) · [Resultados](../docs/RESULTADOS.md)

## 2 · TAF no Espaço: a física das transmissões Terra–Marte (2min44s)

Distância e tempo da luz (3,1 a 22,3 minutos), enlaces de poucos kbps, o
peso de 1 minuto de áudio (MP3 480 KB × TAF 15 KB) e a conta da
transmissão: 32 min × 1 min num enlace de 2 kbps. Robustez das
instruções e os limites honestos (a NASA já usa codecs eficientes; o
ganho do TAF é no áudio que nasce de instruções).

- Download: [taf-video2-terra-marte.mp4](https://github.com/juliocamposmachado/taf-tatuape-audio-format/releases/download/v1.1-videos/taf-video2-terra-marte.mp4)
- Roteiro: [../video-marte/roteiro.md](../video-marte/roteiro.md)
- Docs relacionados: [Física e transmissão](../docs/FISICA-E-TRANSMISSAO.md) · [FAQ](../docs/FAQ.md)

## Onde assistir

- Site do projeto (players incorporados): https://juliocamposmachado.github.io/taf-tatuape-audio-format/#videos
- YouTube: publicação em andamento no canal @JulioCamposMachado (links serão adicionados aqui).

Projeto de Julio Cesar Campos Machado, em colaboração com o Muse
(Meta AI). Código aberto (MIT) — crítica técnica bem-vinda.

## 3 · TAF RF: áudio por instruções no controle remoto

Em RF, peso é tempo: um alerta de 5 s em TAF (~1,3 KB) dispara em
~1 s num enlace de 10 kbps, contra 32 s em MP3 64 kbps — ~30× menos
energia de transmissão. Com os limites honestos: o TAF não melhora o
enlace, alivia a carga; o receptor precisa sintetizar.

- Vídeo: [taf-rf-explicativo.mp4](taf-rf-explicativo.mp4)
- Docs relacionados: [TAF RF](../docs/TAF-RF.md)

## 4 · TAF para celulares: bateria e dados nas redes móveis

Do 2G ao 5G, com o modelo de energia acordar + transmitir + cauda:
no NB-IoT, −78% de energia por alerta contra o MP3 e 408 dias de
autonomia (5 Wh, 20 alertas/dia) contra 91; no LTE/5G, o ganho de
bateria é pequeno (~2% ou menos) e o de dados é grande (~760
alertas/MB contra 25).

- Vídeo: [taf-celulares-explicativo.mp4](taf-celulares-explicativo.mp4)
- Docs relacionados: [TAF para celulares](../docs/TAF-CELULARES.md)
