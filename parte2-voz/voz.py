#!/usr/bin/env python3
"""
TAF Parte 2 — voz falada por instruções (Rádio Tatuapé FM, 2026)

A Parte 1 guardava a PARTITURA da música (nota, tempo, timbre).
A Parte 2 guarda a PARTITURA DA FALA: em vez de 16.000 amostras/s,
guarda segmentos com F0 (tom da voz), formantes F1–F4 (a "forma da
boca": vogais e timbre), os polos complementares do trato vocal,
energia e tipo (vozeado / misto / fricativo / silêncio). O tocador
reconstrói a fala com síntese fonte-filtro clássica: excitação
pulsada ou ruído -> filtro dos polos do segmento -> de-ênfase.
O binário limpo TAF2 quantiza F0 em cents, polos em mel e energias
em 0,5 dB, tudo com delta-coding + varint (~8,5 kbps medidos).

Uso:
  python3 voz.py analisar fala.wav fala.taf2.json   # extrai a partitura
  python3 voz.py sintetizar fala.taf2.json saida.wav
  python3 voz.py empacotar fala.taf2.json fala.taf2  # JSON -> binário limpo
  python3 voz.py desempacotar fala.taf2 fala.taf2.json
  python3 voz.py info fala.taf2                      # tamanhos

Só numpy/scipy. Taxa de trabalho: 16.000 Hz (padrão de fala).
"""
import json, math, struct, sys, wave
import numpy as np
from scipy.signal import lfilter

SR = 16000
HOP = 160            # 10 ms entre quadros
WIN = 400            # 25 ms de janela
LPC_ORDEM = 16
F0_MIN, F0_MAX = 60.0, 400.0

# ---------------------------------------------------------------- utilidades

def ler_wav(caminho):
    with wave.open(caminho, "rb") as w:
        sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        bruto = w.readframes(n)
    x = np.frombuffer(bruto, dtype=np.int16).astype(np.float64) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    if sr != SR:  # reamostragem simples por interpolação (suficiente p/ protótipo)
        t_old = np.arange(len(x)) / sr
        t_new = np.arange(int(len(x) * SR / sr)) / SR
        x = np.interp(t_new, t_old, x)
    return x

def salvar_wav(x, caminho):
    x = np.clip(x, -1.0, 1.0)
    with wave.open(caminho, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())

def mel(f):
    return 2595.0 * math.log10(1.0 + f / 700.0)

def mel_inv(m):
    return 700.0 * (10 ** (m / 2595.0) - 1.0)

# ---------------------------------------------------------------- análise

def f0_autocorrelacao(quadro):
    """F0 por autocorrelação normalizada + interpolação parabólica."""
    q = quadro - quadro.mean()
    energia = float(np.dot(q, q))
    if energia < 1e-9:
        return 0.0, 0.0
    ac = np.correlate(q, q, mode="full")[len(q) - 1:]
    ac = ac / (ac[0] + 1e-12)
    lo, hi = int(SR / F0_MAX), int(SR / F0_MIN)
    hi = min(hi, len(ac) - 2)
    if hi <= lo:
        return 0.0, 0.0
    pico = lo + int(np.argmax(ac[lo:hi]))
    forca = float(ac[pico])
    # guarda contra erro de oitava: se metade do período também é forte, prefere o menor
    metade = pico // 2
    if metade >= lo and ac[metade] > 0.85 * forca:
        pico = metade
        forca = float(ac[pico])
    # interpolação parabólica
    if 0 < pico < len(ac) - 1:
        a, b, c = ac[pico - 1], ac[pico], ac[pico + 1]
        delta = 0.5 * (a - c) / (a - 2 * b + c + 1e-12)
    else:
        delta = 0.0
    return SR / (pico + delta), forca

def levinson(r, ordem):
    """Levinson-Durbin: autocorrelação -> coeficientes LPC."""
    a = np.zeros(ordem + 1); a[0] = 1.0
    e = r[0]
    if e <= 0:
        return a
    for i in range(1, ordem + 1):
        acc = r[i] + np.dot(a[1:i], r[i - 1:0:-1])
        k = -acc / e
        a_novo = a.copy()
        a_novo[1:i] = a[1:i] + k * a[i - 1:0:-1]
        a_novo[i] = k
        a = a_novo
        e *= (1.0 - k * k)
        if e <= 0:
            break
    return a

def polos_lpc(quadro):
    """Polos do LPC do quadro: pares complexos (formantes + polos
    complementares) e polos reais (f=0 ou f=Nyquist, inclinação
    espectral), como (freq, largura de banda), ordenados por freq."""
    pre = np.append(quadro[0], quadro[1:] - 0.97 * quadro[:-1])
    pre = pre * np.hamming(len(pre))
    r = np.correlate(pre, pre, mode="full")[len(pre) - 1: len(pre) + LPC_ORDEM]
    if r[0] <= 0:
        return []
    a = levinson(r, LPC_ORDEM)
    a = a * (0.98 ** np.arange(len(a)))  # expansão de banda (estabilidade)
    polos = []
    for z in np.roots(a):
        bw = -math.log(abs(z)) * SR / math.pi
        bw = float(np.clip(bw, 30, 1500))
        if z.imag > 1e-6:
            f = abs(np.angle(z)) * SR / (2 * math.pi)
            polos.append((float(f), bw))
        elif abs(z.imag) <= 1e-6:
            polos.append((0.0 if z.real >= 0 else float(SR // 2), bw))
    polos.sort()
    return polos

def formantes_lpc(quadro):
    """Candidatos a formante: picos do envelope espectral LPC, com
    amplitude (dB do envelope) e largura de banda estimada (-3 dB)."""
    pre = np.append(quadro[0], quadro[1:] - 0.97 * quadro[:-1])
    pre = pre * np.hamming(len(pre))
    r = np.correlate(pre, pre, mode="full")[len(pre) - 1: len(pre) + LPC_ORDEM]
    if r[0] <= 0:
        return []
    a = levinson(r, LPC_ORDEM)
    a = a * (0.98 ** np.arange(len(a)))  # expansão de banda
    nfft = 2048
    A = np.fft.rfft(a, nfft)
    env = -20 * np.log10(np.abs(A) + 1e-9)
    freqs = np.fft.rfftfreq(nfft, 1 / SR)
    from scipy.signal import find_peaks
    picos, props = find_peaks(env, prominence=2.5, distance=12)
    cand = []
    for idx in picos:
        f = float(freqs[idx])
        if not (90 <= f <= 4500):
            continue
        # largura a -3 dB em torno do pico
        alvo = env[idx] - 3.0
        e = idx
        while e > 0 and env[e] > alvo:
            e -= 1
        d = idx
        while d < len(env) - 1 and env[d] > alvo:
            d += 1
        bw = float(np.clip(freqs[d] - freqs[e], 40, 500))
        cand.append((f, float(env[idx]), bw))
    cand.sort(key=lambda c: -c[1])
    escolhidos = []
    for f, g, bw in cand:
        if all(abs(f - e[0]) > 120 for e in escolhidos):
            escolhidos.append((f, g, bw))
    escolhidos.sort()
    return escolhidos

def analisar(x):
    """Retorna lista de quadros: (t, classe, f0, [f1,f2,f3], db)."""
    nq = max(1, (len(x) - WIN) // HOP + 1)
    janela = np.hamming(WIN)
    rms = np.array([np.sqrt(np.mean(x[i * HOP: i * HOP + WIN] ** 2) + 1e-12) for i in range(nq)])
    db = 20 * np.log10(rms + 1e-9)
    limiar = max(np.percentile(db, 10) + 12.0, -48.0)
    quadros = []
    for i in range(nq):
        q = x[i * HOP: i * HOP + WIN] * janela
        f0, forca = f0_autocorrelacao(q)
        if db[i] < limiar:
            classe = "silencio"
        elif forca > 0.42 and f0 > 0:
            classe = "vozeado"
        elif forca > 0.22 and f0 > 0:
            classe = "misto"  # fricativa vozeada (z, v, j): pulsos + ruído
        else:
            classe = "fricativo"
        forms = formantes_lpc(q) if classe != "silencio" else []
        quadros.append({"t": i * HOP / SR, "classe": classe, "f0": f0,
                        "forca": forca, "forms": forms, "db": float(db[i]),
                        "polos": polos_lpc(x[i * HOP: i * HOP + WIN])})
    # suaviza F0: mediana móvel larga + correção de saltos (erros de oitava)
    for _ in range(2):
        f0s = np.array([q["f0"] if q["classe"] in ("vozeado", "misto") else 0.0
                        for q in quadros])
        for i in range(nq):
            if quadros[i]["classe"] in ("vozeado", "misto") and f0s[i] > 0:
                viz = [f0s[j] for j in range(max(0, i - 2), min(nq, i + 3)) if f0s[j] > 0]
                if viz:
                    med = float(np.median(viz))
                    if med > 0 and not (0.75 <= f0s[i] / med <= 1.33):
                        quadros[i]["f0"] = med
                    else:
                        quadros[i]["f0"] = float(np.median(viz))
    trilhas, amps, bws = _trilhas_formantes(quadros)
    for i, q in enumerate(quadros):
        for k in range(4):
            q[f"f{k+1}"] = float(trilhas[i, k])
            q[f"a{k+1}"] = float(amps[i, k])
            q[f"bw{k+1}"] = float(bws[i, k])
    return quadros

def _trilhas_formantes(quadros):
    """Rastreia F1–F4 por programação dinâmica (Viterbi) sobre os
    candidatos de cada quadro. Retorna arrays (freq, amp_db, bw) [nq,4]."""
    nq = len(quadros)
    faixas = [(150, 1050), (450, 2900), (1300, 3800), (2400, 4500)]
    centros = [500.0, 1500.0, 2500.0, 3400.0]
    F = np.zeros((nq, 4)); A = np.zeros((nq, 4)); B = np.zeros((nq, 4))
    for k in range(4):
        lo, hi = faixas[k]
        estados = []
        for q in quadros:
            if q["classe"] == "silencio":
                estados.append([])
            else:
                estados.append([(f, g, bw) for f, g, bw in q["forms"] if lo <= f <= hi])
        INF = 1e9
        custos, pais = [], []
        for i in range(nq):
            est = estados[i]
            linha, pai_linha = [], []
            for j in range(len(est) + 1):
                if j < len(est):
                    f, g, bw = est[j]
                    emissao = -min(g, 30.0) * 0.15 + abs(mel(f) - mel(centros[k])) * 0.02
                else:
                    f, emissao = None, 2.0
                if i == 0:
                    linha.append(emissao); pai_linha.append(-1)
                    continue
                melhor, melhor_pai = INF, -1
                for pj in range(len(estados[i - 1]) + 1):
                    if custos[i - 1][pj] >= INF:
                        continue
                    if pj < len(estados[i - 1]) and f is not None:
                        trans = abs(mel(f) - mel(estados[i - 1][pj][0])) * 0.08
                    elif f is None and pj == len(estados[i - 1]):
                        trans = 0.3
                    else:
                        trans = 1.0
                    total = custos[i - 1][pj] + trans + emissao
                    if total < melhor:
                        melhor, melhor_pai = total, pj
                linha.append(melhor); pai_linha.append(melhor_pai)
            custos.append(linha); pais.append(pai_linha)
        caminho = [0] * nq
        caminho[-1] = int(np.argmin(custos[-1]))
        for i in range(nq - 1, 0, -1):
            caminho[i - 1] = pais[i][caminho[i]]
        colf = np.full(nq, np.nan); cola = np.full(nq, np.nan); colb = np.full(nq, np.nan)
        for i in range(nq):
            j = caminho[i]
            if j < len(estados[i]):
                colf[i], cola[i], colb[i] = estados[i][j]
        idx = np.arange(nq)
        for col, padrao in ((colf, centros[k]), (cola, 0.0), (colb, 120.0)):
            ok = ~np.isnan(col)
            if ok.sum() >= 2:
                col[:] = np.interp(idx, idx[ok], col[ok])
            elif ok.sum() == 1:
                col[:] = col[ok][0]
            else:
                col[:] = padrao
        F[:, k], A[:, k], B[:, k] = colf, cola, colb
    F[:, 1] = np.maximum(F[:, 1], F[:, 0] + 150)
    F[:, 2] = np.maximum(F[:, 2], F[:, 1] + 250)
    F[:, 3] = np.maximum(F[:, 3], F[:, 2] + 300)
    return F, A, B

# ---------------------------------------------------------------- segmentação

def segmentar(quadros, tol_f0=0.07, tol_mel=55.0, max_ticks=2, min_ticks=2):
    """Agrupa quadros vizinhos parecidos: a partitura da fala."""
    def parecido(a, b):
        if a["classe"] != b["classe"]:
            return False
        if a["classe"] in ("vozeado", "misto"):
            if abs(math.log2(b["f0"] / a["f0"])) > tol_f0:
                return False
        if a["classe"] != "silencio":
            for k in (1, 2, 3, 4):
                if abs(mel(b[f"f{k}"]) - mel(a[f"f{k}"])) > tol_mel:
                    return False
            if abs(b["db"] - a["db"]) > 9.0:
                return False
        return True

    segmentos = []
    i, nq = 0, len(quadros)
    while i < nq:
        j = i + 1
        while j < nq and j - i < max_ticks and parecido(quadros[i], quadros[j]):
            j += 1
        trecho = quadros[i:j]
        seg = {"dur_ticks": j - i, "classe": trecho[0]["classe"],
               "db": round(float(np.mean([q["db"] for q in trecho])), 1)}
        if seg["classe"] in ("vozeado", "misto"):
            seg["f0"] = round(float(np.median([q["f0"] for q in trecho])), 1)
        if seg["classe"] != "silencio":
            seg["f"] = [int(round(np.median([q[f"f{k}"] for q in trecho]))) for k in (1, 2, 3, 4)]
            amps = [float(np.median([q[f"a{k}"] for q in trecho])) for k in (1, 2, 3, 4)]
            topo = max(amps)
            seg["a"] = [round(a - topo, 1) for a in amps]  # dB relativos ao formante mais forte
            seg["bw"] = [int(round(np.median([q[f"bw{k}"] for q in trecho]))) for k in (1, 2, 3, 4)]
        # polos do segmento: reais (0/Nyquist) se presentes em >= metade
        # dos quadros; complexos por mediana ordenada (formantes + extras)
        polos = []
        for alvo in (0.0, float(SR // 2)):
            bws = [bw for q in trecho for (f, bw) in q["polos"] if f == alvo]
            if len(bws) >= max(1, len(trecho) // 2):
                polos.append([int(alvo), int(round(np.median(bws)))])
        complexos = [[(f, bw) for (f, bw) in q["polos"] if 10 < f < SR // 2 - 10]
                     for q in trecho]
        contagens = [len(c) for c in complexos]
        n_c = int(np.clip(np.median(contagens), 3, 8)) if contagens else 0
        for k in range(n_c):
            vals = [c[k] for c in complexos if len(c) > k]
            if not vals:
                continue
            polos.append([int(round(np.median([v[0] for v in vals]))),
                          int(round(np.median([v[1] for v in vals])))])
        polos.sort()
        seg["polos"] = polos
        segmentos.append(seg)
        i = j
    # funde segmentos curtíssimos com o vizinho anterior de mesma classe
    fundidos = []
    for seg in segmentos:
        if (fundidos and seg["dur_ticks"] < min_ticks
                and fundidos[-1]["classe"] == seg["classe"]):
            fundidos[-1]["dur_ticks"] += seg["dur_ticks"]
        else:
            fundidos.append(seg)
    return fundidos

def partitura(x, titulo=""):
    quadros = analisar(x)
    segs = segmentar(quadros)
    return {"formato": "tatuape/2-voz", "titulo": titulo, "sr": SR,
            "tick_ms": 10, "segmentos": segs}

# ---------------------------------------------------------------- síntese

def _poli_de_polos(polos):
    """Polinômio denominador A(z) a partir dos polos (freq, BW)."""
    a = np.array([1.0])
    for f, bw in polos:
        bw = float(np.clip(bw, 30, 1500))
        r = math.exp(-math.pi * bw / SR)
        if f <= 10:
            a = np.convolve(a, [1, -r])
        elif f >= SR // 2 - 10:
            a = np.convolve(a, [1, r])
        else:
            th = 2 * math.pi * float(f) / SR
            a = np.convolve(a, [1, -2 * r * math.cos(th), r * r])
    if len(a) - 1 < LPC_ORDEM:
        a = np.pad(a, (0, LPC_ORDEM - (len(a) - 1)))
    return a[:LPC_ORDEM + 1]

def sintetizar(doc):
    """Reconstrói a fala dos segmentos (fonte-filtro clássico):
    excitação pulsada (vozeado) ou ruído (fricativo) -> filtro do trato
    vocal montado dos polos do segmento (formantes F1-F4 + polos
    complementares) -> de-ênfase (inclinação glotal + radiação labial).
    Parâmetros constantes por segmento; ganho por tick segue a energia
    (dB) guardada na partitura."""
    segs = doc["segmentos"]
    n_ticks = sum(s["dur_ticks"] for s in segs)
    total = n_ticks * HOP
    f0t = np.full(n_ticks, 120.0)
    vozt = np.zeros(n_ticks)
    dbt = np.full(n_ticks, -60.0)
    polis = []
    ultimos = [(500, 150), (1500, 180), (2500, 240), (3400, 300)]
    tick = 0
    for s in segs:
        if s.get("polos"):
            ultimos = [tuple(p) for p in s["polos"]]
        a_seg = _poli_de_polos(ultimos)
        for _ in range(s["dur_ticks"]):
            f0t[tick] = s.get("f0", 120.0)
            vozt[tick] = {"vozeado": 1.0, "misto": 0.55}.get(s["classe"], 0.0)
            dbt[tick] = s["db"]
            polis.append(a_seg)
            tick += 1
    f0_am = np.repeat(f0t, HOP)[:total]
    voz_am = np.repeat(vozt, HOP)[:total]
    fase = np.cumsum(f0_am) / SR
    pulso = (np.mod(fase, 1.0) < (f0_am / SR)).astype(float)
    rng = np.random.default_rng(42)
    ruido = rng.standard_normal(total)
    fonte = pulso * voz_am * 4.0 + ruido * (1 - voz_am) * 0.5
    y = np.zeros(total)
    zi = np.zeros(LPC_ORDEM)
    for i in range(n_ticks):
        y[i * HOP:(i + 1) * HOP], zi = lfilter([1.0], polis[i],
                                               fonte[i * HOP:(i + 1) * HOP], zi=zi)
    y = lfilter([1.0], [1, -0.97], y)  # de-ênfase: inclinação glotal + radiação
    alvo = 10 ** (dbt / 20.0)
    ganhos = np.ones(n_ticks)
    for i in range(n_ticks):
        r = np.sqrt(np.mean(y[i * HOP:(i + 1) * HOP] ** 2)) + 1e-9
        ganhos[i] = alvo[i] / r
    gs = np.array([np.median(ganhos[max(0, i - 1):i + 2]) for i in range(n_ticks)])
    y = y * np.repeat(gs, HOP)[:total]
    excesso = np.abs(y) > 0.85
    y = np.where(excesso,
                 np.sign(y) * (0.85 + 0.12 * np.tanh((np.abs(y) - 0.85) / 0.12)), y)
    return y

# ---------------------------------------------------------------- binário limpo

CLASSES = {"silencio": 0, "vozeado": 1, "fricativo": 2, "misto": 3}

def _varint(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)

def _ler_varint(buf, pos):
    valor, shift = 0, 0
    while True:
        b = buf[pos]; pos += 1
        valor |= (b & 0x7F) << shift
        if not (b & 0x80):
            return valor, pos
        shift += 7

def _zigzag(n):
    return (n << 1) ^ (n >> 63) if n >= 0 else ((-n << 1) - 1)

def _unzigzag(n):
    return (n >> 1) if n % 2 == 0 else -((n + 1) >> 1)

F0_REF, F0_PASSO_CENTS = 55.0, 5.0      # F0 quantizado em cents de 5
MEL_PASSO = 6.0                         # polos quantizados em mel de 6

def _q_f0(f0):
    return int(round(1200 * math.log2(f0 / F0_REF) / F0_PASSO_CENTS))

def _dq_f0(q):
    return F0_REF * 2 ** (q * F0_PASSO_CENTS / 1200)

def _q_mel(f):
    return int(round(mel(f) / MEL_PASSO))

BW_REF, BW_PASSOS_POR_OITAVA = 40.0, 16  # BW em escala log (16 passos/oitava)

def _q_bw(bw):
    return int(np.clip(round(BW_PASSOS_POR_OITAVA * math.log2(max(bw, BW_REF) / BW_REF)), 0, 90))

def _dq_bw(q):
    return BW_REF * 2 ** (q / BW_PASSOS_POR_OITAVA)

POLOS_PADRAO = (0, 500, 1200, 2200, 3200, 4200, 5200, 6200, 7200, 8000)

def empacotar(doc):
    """Binário limpo TAF2: cabeçalho mínimo + por segmento duração,
    classe/nº de polos, F0 (cents, delta), energia (dB, delta) e polos
    (mel, delta por índice; largura de banda em tabela, delta)."""
    segs = doc["segmentos"]
    titulo = doc.get("titulo", "").encode("utf-8")[:255]
    out = bytearray(b"TAF2")
    out += bytes([2, 0, 10, 0])  # versão, sr_code(0=16000), tick_ms, flags
    out += _varint(len(segs))
    out += bytes([len(titulo)]) + titulo
    f0_ant = _q_f0(120.0)
    mel_ant = [_q_mel(f) for f in POLOS_PADRAO]
    bw_ant = [_q_bw(150)] * 10
    db_ant = -80
    for s in segs:
        polos = s.get("polos", [])
        out += _varint(s["dur_ticks"])
        out.append(CLASSES[s["classe"]] | (len(polos) << 2))
        if s["classe"] in ("vozeado", "misto"):
            q = _q_f0(s["f0"])
            out += _varint(_zigzag(q - f0_ant)); f0_ant = q
        dbq = int(round(max(-60, min(0, s["db"])) * 2))  # passos de 0,5 dB
        out += _varint(_zigzag(dbq - db_ant)); db_ant = dbq
        for k, (f, bw) in enumerate(polos[:10]):
            q = _q_mel(f)
            out += _varint(_zigzag(q - mel_ant[k])); mel_ant[k] = q
            qb = _q_bw(bw)
            out += _varint(_zigzag(qb - bw_ant[k])); bw_ant[k] = qb
    return bytes(out)

def desempacotar(buf):
    assert buf[:4] == b"TAF2", "magic inválido"
    versao, sr_code, tick_ms, flags = buf[4], buf[5], buf[6], buf[7]
    pos = 8
    nseg, pos = _ler_varint(buf, pos)
    tlen = buf[pos]; pos += 1
    titulo = buf[pos:pos + tlen].decode("utf-8"); pos += tlen
    inv = {v: k for k, v in CLASSES.items()}
    f0_ant = _q_f0(120.0)
    mel_ant = [_q_mel(f) for f in POLOS_PADRAO]
    bw_ant = [_q_bw(150)] * 10
    db_ant = -80
    segs = []
    for _ in range(nseg):
        dur, pos = _ler_varint(buf, pos)
        cab = buf[pos]; pos += 1
        classe = inv[cab & 0x03]
        n_polos = cab >> 2
        seg = {"dur_ticks": dur, "classe": classe}
        if classe in ("vozeado", "misto"):
            d, pos = _ler_varint(buf, pos)
            f0_ant += _unzigzag(d)
            seg["f0"] = round(_dq_f0(f0_ant), 1)
        d, pos = _ler_varint(buf, pos)
        db_ant += _unzigzag(d)
        seg["db"] = db_ant / 2.0
        if n_polos:
            seg["polos"] = []
            for k in range(n_polos):
                d, pos = _ler_varint(buf, pos)
                mel_ant[k] += _unzigzag(d)
                f = int(round(mel_inv(mel_ant[k] * MEL_PASSO)))
                d, pos = _ler_varint(buf, pos)
                bw_ant[k] += _unzigzag(d)
                bw = int(round(_dq_bw(max(0, bw_ant[k]))))
                seg["polos"].append([f, bw])
            seg["f"] = [p[0] for p in seg["polos"][:4]]
        segs.append(seg)
    return {"formato": "tatuape/2-voz", "titulo": titulo, "sr": SR,
            "tick_ms": tick_ms, "segmentos": segs}

# ---------------------------------------------------------------- CLI

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "analisar":
        x = ler_wav(sys.argv[2])
        doc = partitura(x, titulo=sys.argv[4] if len(sys.argv) > 4 else "")
        json.dump(doc, open(sys.argv[3], "w"), ensure_ascii=False)
        dur = len(x) / SR
        print(f"{len(doc['segmentos'])} segmentos em {dur:.2f}s "
              f"({len(doc['segmentos'])/dur:.1f} seg/s)")
    elif cmd == "sintetizar":
        doc = json.load(open(sys.argv[2]))
        salvar_wav(sintetizar(doc), sys.argv[3])
        print("WAV gerado:", sys.argv[3])
    elif cmd == "empacotar":
        doc = json.load(open(sys.argv[2]))
        b = empacotar(doc)
        open(sys.argv[3], "wb").write(b)
        print(f"binário: {len(b)} bytes")
    elif cmd == "desempacotar":
        doc = desempacotar(open(sys.argv[2], "rb").read())
        json.dump(doc, open(sys.argv[3], "w"), ensure_ascii=False)
        print(f"{len(doc['segmentos'])} segmentos restaurados")
    elif cmd == "info":
        import os, zlib
        b = open(sys.argv[2], "rb").read()
        doc = desempacotar(b)
        dur = sum(s["dur_ticks"] for s in doc["segmentos"]) * 0.01
        print(f"Título: {doc['titulo']}")
        print(f"Segmentos: {len(doc['segmentos'])} | duração {dur:.2f}s")
        print(f"Binário TAF2: {len(b)} bytes = {len(b)*8/dur/1000:.2f} kbps")
        print(f"Binário+zlib: {len(zlib.compress(b,9))} bytes")
        print(f"WAV 16kHz: {int(dur*SR*2)} bytes ({int(dur*SR*2)/len(b):.0f}× maior)")
