# TAF — Tatuape Audio Format

**Audio as instructions: the score instead of the waveform.**

> 🎼 **MP3 stores the concert recording. TAF stores the score — and the device becomes the musician who plays it live. That is why the file is dozens of times smaller: a score weighs grams, a recording weighs kilos.**

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

> Documentação completa em português: [README.md](README.md)

TAF stores audio as **execution instructions** — note, timing,
duration, volume and timbre — instead of storing the sound wave sample
by sample. The player **synthesizes** the sound at playback time.
Measured on the public demo: **67× smaller than the equivalent MP3**,
streamable at **~2 kbps**.

## The idea

A WAV/MP3 file stores the waveform: 44,100 numbers per second
describing air pressure instant by instant. Most of those numbers are
redundant — a sustained piano note is ~22,000 numbers saying one
thing: "play A4, like this, for half a second". MP3 shrinks the
photograph by discarding what the ear barely perceives. TAF stores the
**recipe** instead: the causes of the sound.

The precedent is **MIDI (1983)**, which proved that instruction-based
audio works — a whole song in a few kilobytes. TAF updates the idea
with modern synthesis: timbres travel inside the file (harmonics +
envelopes), the format is readable JSON, and Part 2 extends
instructions to **speech** (phonemes, intonation, spectral peaks).

## Measured results

Part 1 — music demo (15 notes, ~5.9 s):

| Format | Size | Ratio |
|---|---:|---|
| **TAF** | **1,552 B (~2.1 kbps)** | — |
| MP3 of same render | 103,279 B | TAF 67× smaller |
| WAV of same render | 564,524 B | TAF 364× smaller |

Part 2 — speech (5.22 s demo phrase): **8.48 kbps**, WER 0.188 (clean
demo) / 0.750 (noisy real voice) — same size class as Opus 8k, but
storing editable instructions instead of a compressed waveform. The
v2 (phonetics + intonation + spectral peaks) preserves intonation far
better (F0 correlation 0.74 vs 0.28) at 5.6 kbps, but intelligibility
regressed (WER 0.44) — it is **in development**, documented honestly
in [docs/PARTE2-VOZ.md](docs/PARTE2-VOZ.md).

## Honest limits

TAF does **not** replace MP3/WAV for arbitrary recordings, and does
not claim to. It is strong where sound can be described by
instructions and synthesized: synthesized music, instructional audio,
low-bandwidth radio, games, IoT, music education. "Lossless" means
the instructions are exact; the final timbre depends on the
synthesizer — like the same score on different pianos.

## Quick start

```bash
python3 tatuape.py info demo.tatuape            # sizes and comparison
python3 tatuape.py render demo.tatuape out.wav  # render to WAV
python3 tatuape.py tocar demo.tatuape           # render and play
```

Live demo (WAV × MP3 × TAF in your browser):
https://juliocamposmachado.github.io/taf-tatuape-audio-format/

## Deep-space note

One minute of audio weighs 480 KB as MP3 (64 kbps), 64 KB as TAF
voice, 15 KB as TAF music. On a 2 kbps Earth–Mars link, sending that
minute takes 32 min vs 4.2 min vs 1 min. Light-time latency (3–22 min
one way) is physics and does not change; transmission time and energy
per message drop dramatically. See
[docs/FISICA-E-TRANSMISSAO.md](docs/FISICA-E-TRANSMISSAO.md).

## TAF RF: remote controls and wireless devices

The same arithmetic applies on Earth, in low-rate radio links
(433/868/915 MHz, LoRa, Zigbee, BLE). A 5-second alert in TAF
(~1.3 KB) crosses a classic 10 kbps remote-control link in
**1.05 s**, versus **32 s** as MP3 64 kbps — perceived as instant,
with ~30× less transmit energy and ~34 alerts/hour within a 1%
duty-cycle limit (versus ~1 as MP3). Honest limit: TAF does not
improve the radio link itself; it lightens the payload, and the
receiver must synthesize the sound. Full analysis (Portuguese):
[docs/TAF-RF.md](docs/TAF-RF.md).

## TAF for mobile networks

On cellular IoT networks (NB-IoT, LTE-M, GPRS/EDGE), a 5-second
TAF alert crosses NB-IoT in **0.35 s** (MP3: 10.7 s) using **78%
less energy** per alert (2.16 J vs 9.90 J); an NB-IoT device with
a 5 Wh battery sending 20 alerts/day lasts **408 days** with TAF
versus 91 with MP3, and **~760 alerts fit in 1 MB** (MP3: 25). On
LTE/5G the battery gain is small (~2% or less — modem wake-up
cost dominates) and the data gain is large. Full report
(Portuguese): [docs/TAF-CELULARES.md](docs/TAF-CELULARES.md).

## Explainer videos

Two serious explainer videos (Portuguese), credited to Julio Cesar
Campos Machado (Like Look Solutions) with Muse (Meta AI), also
embedded on the [project site](https://juliocamposmachado.github.io/taf-tatuape-audio-format/#videos):

- **TAF RF — instruction audio for remote controls**: a 5-second
  TAF alert fires in ~1 s where MP3 would take 32 s.
  [Video](videos/taf-rf-explicativo.mp4) · [Analysis](docs/TAF-RF.md)
- **TAF for mobile networks — battery and data**: −78% energy per
  alert on NB-IoT; 408 days of battery life vs 91 with MP3.
  [Video](videos/taf-celulares-explicativo.mp4) · [Report](docs/TAF-CELULARES.md)

## Prior-art research

Before claiming any novelty, we surveyed the state of the art up to
December 14, 2026. TAF's ingredients have clear precedents — MIDI
(1983) and trackers store music as instructions; vocoders and
Codec2 store speech as parameters — but no single open format
combined music with in-file parametric timbre **and** speech as
editable phonetic instructions, with a simple spec, a public demo
and published measurements, targeting 1–3 kbps. Summary:
[docs/PRIOR-ART-RESEARCH.md](docs/PRIOR-ART-RESEARCH.md) (full
report in Portuguese:
[docs/PESQUISA-ANTERIORIDADE.md](docs/PESQUISA-ANTERIORIDADE.md)).
If you find an equivalent earlier precedent, please open an issue:
the report will be corrected and the precedent credited.

## Authors and license

Created by **Julio Cesar Campos Machado** (Rádio Tatuapé FM, Like Look
Solutions) in collaboration with **Muse, Meta's AI**, December 2026.
Companion book (Portuguese): *A Composição do Som: Eletricidade e
Ressonância* — https://juliocamposmachado.github.io/livro-composicao-do-som/

License: **MIT**. Technical criticism is very welcome — in this
project, no number enters without measurement.
