#!/usr/bin/env python3
"""Medição da v2: WER, correlação de F0, MCD e tamanhos (demo + voz real)."""
import json, math, os, subprocess, sys, wave
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voz import ler_wav, salvar_wav, analisar, SR, HOP
from voz2 import analisar2, sintetizar2, empacotar2, desempacotar2, mel_cepstro

BASE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.join(BASE, "v2")
os.makedirs(V2, exist_ok=True)

def carregar(p):
    return ler_wav(os.path.join(BASE, p))

def transcrever(modelo, x):
    segs, _ = modelo.transcribe(x.astype(np.float32), language="pt", beam_size=5,
                                 word_timestamps=True)
    palavras, texto = [], ""
    for s in segs:
        texto += s.text
        for w in s.words:
            palavras.append({"palavra": w.word.strip(), "inicio": w.start, "fim": w.end})
    return texto.strip(), palavras

def normalizar(t):
    import re, unicodedata
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]", " ", t).split()

def wer(ref, hyp):
    r, h = normalizar(ref), normalizar(hyp)
    d = np.zeros((len(r) + 1, len(h) + 1), dtype=int)
    d[:, 0] = np.arange(len(r) + 1); d[0, :] = np.arange(len(h) + 1)
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i, j] = min(d[i-1, j] + 1, d[i, j-1] + 1,
                          d[i-1, j-1] + (0 if r[i-1] == h[j-1] else 1))
    return d[len(r), len(h)] / max(len(r), 1)

def trilha_f0(x):
    qs = analisar(x)
    return np.array([q["f0"] if q["classe"] in ("vozeado", "misto") else 0.0 for q in qs])

def corr_f0(x_ref, x_hyp):
    a, b = trilha_f0(x_ref), trilha_f0(x_hyp)
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]
    m = (a > 0) & (b > 0)
    if m.sum() < 10:
        return float("nan"), int(m.sum())
    la, lb = np.log2(a[m]), np.log2(b[m])
    return float(np.corrcoef(la, lb)[0, 1]), int(m.sum())

def mcd(x_ref, x_hyp):
    def ceps(x):
        n = max(1, (len(x) - 512) // HOP + 1)
        return np.array([mel_cepstro(x[i*HOP:i*HOP+512]) for i in range(n)])
    a, b = ceps(x_ref), ceps(x_hyp)
    n = min(len(a), len(b))
    dif = a[:n, 1:] - b[:n, 1:]
    dist = (10 / math.log(10)) * np.sqrt(2 * np.sum(dif ** 2, axis=1))
    return float(np.mean(dist))

def tamanho_mp3(wav_path, kbps):
    out = "/tmp/_taf_mp3.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav_path,
                    "-codec:a", "libmp3lame", "-b:a", f"{kbps}k", out], check=True)
    return os.path.getsize(out)

def main():
    from faster_whisper import WhisperModel
    modelo = WhisperModel("small", device="cpu", compute_type="int8")
    resultados = {}
    for nome, arq in [("demo", "demo-original-16k.wav"), ("real", "real-original-16k.wav")]:
        print(f"\n===== {nome} =====")
        x = carregar(arq)
        dur = len(x) / SR
        texto_ref, palavras = transcrever(modelo, x)
        print("referência:", texto_ref)
        json.dump(palavras, open(f"{V2}/{nome}-palavras.json", "w"), ensure_ascii=False)

        doc = analisar2(x, palavras, passo=1)
        json.dump(doc, open(f"{V2}/{nome}.taf2v2.json", "w"), ensure_ascii=False)
        b = empacotar2(doc)
        open(f"{V2}/{nome}.taf2v2", "wb").write(b)
        doc_bin = desempacotar2(b)
        y_json = sintetizar2(doc)
        y_bin = sintetizar2(doc_bin)
        salvar_wav(y_json, f"{V2}/{nome}-v2-reconstruida.wav")
        salvar_wav(y_bin, f"{V2}/{nome}-v2-reconstruida-binario.wav")

        v1 = carregar(f"{nome}-reconstruida-binario.wav")
        res = {"duracao_s": round(dur, 2), "referencia": texto_ref,
               "fonemas": len(doc["unidades"]), "f0_ref": doc["f0_ref"]}
        for rotulo, audio in [("v1", v1), ("v2_json", y_json), ("v2_binario", y_bin)]:
            texto, _ = transcrever(modelo, audio)
            c, nvoz = corr_f0(x, audio)
            res[rotulo] = {"transcricao": texto, "wer": round(wer(texto_ref, texto), 3),
                           "corr_f0": round(c, 3), "quadros_vozeados": nvoz,
                           "mcd_db": round(mcd(x, audio), 2)}
            print(rotulo, res[rotulo])
        wav_b = os.path.getsize(os.path.join(BASE, arq))
        v1_b = os.path.getsize(os.path.join(BASE, f"{nome}.taf2"))
        res["tamanhos"] = {
            "wav_bytes": wav_b, "wav_kbps": round(wav_b * 8 / dur / 1000, 1),
            "mp3_32k_bytes": tamanho_mp3(os.path.join(BASE, arq), 32),
            "mp3_64k_bytes": tamanho_mp3(os.path.join(BASE, arq), 64),
            "taf2_v1_bytes": v1_b, "taf2_v1_kbps": round(v1_b * 8 / dur / 1000, 2),
            "taf2_v2_bytes": len(b), "taf2_v2_kbps": round(len(b) * 8 / dur / 1000, 2),
        }
        print("tamanhos:", res["tamanhos"])
        resultados[nome] = res
    json.dump(resultados, open(f"{V2}/medicoes.json", "w"), ensure_ascii=False, indent=1)
    print("\nmedicoes.json salvo")

if __name__ == "__main__":
    main()
