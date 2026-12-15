# TAF prior-art research (summary)

**Question:** when TAF (Tatuape Audio Format, created by Julio Cesar
Campos Machado with Muse, Meta AI, on December 14, 2026) was
created, did a similar or equivalent technology already exist?

**Short, honest answer:** TAF's *ingredients* have clear precedents —
music as instructions exists since MIDI (1983) and trackers (1987);
speech as synthesis parameters exists since the vocoders of
1937–1970 and, in open modern form, Codec2 (2010). What this
research did **not** find, as of the December 14, 2026 cutoff, is a
**single open format** combining all of: (1) music as instructions
with the timbre described *inside* the file, (2) speech as editable
phonetic instructions (phonemes, F0 intonation, formant peaks) in
the same format and under the same "score" idea, (3) a simple,
readable specification with a public playable demo and published
measurements, and (4) an explicit 1–3 kbps target for synthesized
music. TAF's novelty lies in that **combination and its open,
documented form** — not in inventing "audio as instructions", which
is acknowledged prior art.

Full report (Portuguese, with methodology, comparative table and
sources): [PESQUISA-ANTERIORIDADE.md](PESQUISA-ANTERIORIDADE.md).

## What clearly came before

- **MIDI (1983):** performance instructions (note, velocity,
  duration) instead of audio; the timbre does not travel in the file.
- **Trackers MOD/XM/IT (1987–1995):** note patterns plus sampled
  waveforms; music only.
- **MusicXML (2004):** written-score interchange for notation, not
  synthesis bitrate.
- **Csound/FAUST:** synthesis-by-code environments (orchestra +
  score), not a lean distribution file format for music+speech.
- **Vocoders (1937–1997) and Codec2 (2010):** speech as parameters
  (pitch, voicing, spectral envelope) at 450 bps–4.8 kbps — speech
  only, no music, no editable phonetic score.
- **Formant synthesis / parametric TTS (1980–):** speech generated
  from text via phonetic parameters, not a file format for recorded
  speech.
- **MP3/AAC/Opus:** compressed waveforms (psychoacoustic discard),
  the paradigm TAF deliberately does not follow.
- **SoundStream/Lyra/EnCodec (2021–2022):** learned neural codes
  (RVQ) at 1.5–24 kbps — opaque indices, not editable instructions.

## Conclusion

As of December 14, 2026, no single open format was found that
unites parametric-timbre music instructions, editable phonetic
speech instructions, a simple readable spec with public demo and
published measurements, and a 1–3 kbps synthesized-music target.
Claiming "nothing similar existed" without qualification would be
false — MIDI, trackers and Codec2 are TAF's declared relatives.
This research covered the public web, not patents or closed
literature; if an equivalent earlier precedent is found, please
open an issue and this report will be corrected and credited.
