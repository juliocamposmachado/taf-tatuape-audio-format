#!/usr/bin/env python3
"""Grade rápida de parâmetros da v2 no demo (WER/MCD/tamanho)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voz import ler_wav, SR
from voz2 import analisar2, sintetizar2, empacotar2
from medir2 import transcrever, wer, mcd, corr_f0

BASE = os.path.dirname(os.path.abspath(__file__))
x = ler_wav(os.path.join(BASE, "demo-original-16k.wav"))
dur = len(x) / SR
palavras = json.load(open(os.path.join(BASE, "v2/demo-palavras.json")))

from faster_whisper import WhisperModel
modelo = WhisperModel("small", device="cpu", compute_type="int8")
ref, _ = transcrever(modelo, x)

for passo in (2, 1):
    doc = analisar2(x, palavras, passo=passo)
    b = empacotar2(doc)
    kbps = len(b) * 8 / dur / 1000
    for exc, dee, interp in [("lf", 0.85, "suave"), ("lf", 0.85, "constante"),
                             ("lf", 0.97, "constante"), ("impulso", 0.97, "constante"),
                             ("impulso", 0.97, "suave")]:
        y = sintetizar2(doc, excitacao=exc, deenfase=dee, interp=interp)
        texto, _ = transcrever(modelo, y)
        c, _ = corr_f0(x, y)
        print(f"passo={passo} exc={exc:8s} dee={dee} interp={interp:9s} "
              f"kbps={kbps:.2f} WER={wer(ref, texto):.3f} MCD={mcd(x, y):.1f} "
              f"corrF0={c:.3f} | {texto[:70]}")
