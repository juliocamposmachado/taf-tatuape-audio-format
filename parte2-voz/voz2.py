#!/usr/bin/env python3
"""
TAF Parte 2 v2 — reconstrução por fonética + entonação + picos de frequência.

Pedido do Julio (2026-12-14 20:02): recriar a voz pela FONÉTICA e pela
ENTONAÇÃO de cada frase, capturando os PICOS DE FREQUÊNCIA de cada fonema
(a assinatura espectral que o ouvido reconhece), sem o ruído da v1 e sem
inflar o arquivo (meta ≤ ~10 kbps; a ideia do TAF é tirar os zeros do
binário, não gerar arquivo maior que um MP3).

O que a v2 guarda por fonema (instruções, não amostras):
  - o fonema (sequência fonêmica pt-BR alinhada ao áudio)
  - a duração (ticks de 10 ms)
  - a entonação: contorno de F0 (início/meio/fim do fonema, em cents)
  - a energia (início/fim, em dB)
  - os picos de frequência: formantes dominantes F1–F4 (leitura humana)
    + envelope espectral compacto em mel-cepstro quantizado (c1..c12),
    que é de onde o sintetizador reconstrói o filtro do trato vocal.

Ressíntese: vocoder formântico — excitação glotal LF seguindo o contorno
de F0 guardado (com jitter/shimmer leves e aspiração), filtro LPC
reconstruído do mel-cepstro de cada fonema, com interpolação suave dos
coeficientes entre fonemas (sem cliques) e ganho seguindo a energia.
O timbre final depende do sintetizador; "sem perda" aqui significa
instruções fiéis, não a onda original. O TAF não substitui MP3/WAV para
qualquer gravação — ele guarda a partitura da fala.

Uso:
  python3 voz2.py analisar2 fala.wav palavras.json fala.taf2v2.json
  python3 voz2.py sintetizar2 fala.taf2v2.json saida.wav
  python3 voz2.py empacotar2 fala.taf2v2.json fala.taf2v2
  python3 voz2.py info2 fala.taf2v2

palavras.json: [{"palavra": "rádio", "inicio": 0.0, "fim": 0.44}, ...]
(tempos do Whisper com word_timestamps; ver medir2.py).
"""
import json, math, sys, wave, zlib
import numpy as np
from scipy.signal import lfilter
from scipy.fft import dct, idct

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from voz import (SR, HOP, WIN, ler_wav, salvar_wav, analisar, mel, mel_inv,
                 levinson, _varint, _ler_varint, _zigzag, _unzigzag)

# ------------------------------------------------------------- fonemas pt-BR

# vogais: (F1, F2) alvo aproximado p/ alinhamento (adulto)
VOGAIS = {
    "a": (800, 1200), "ɐ": (600, 1300), "ɛ": (600, 1800), "e": (450, 2000),
    "i": (300, 2300), "ɔ": (600, 1000), "o": (450, 900), "u": (320, 800),
    "ã": (750, 1200), "ẽ": (500, 1800), "ĩ": (320, 2200), "õ": (500, 950),
    "ũ": (340, 820),
}
FRICATIVAS = {"f", "v", "s", "z", "ʃ", "ʒ", "h"}
OCLUSIVAS = {"p", "b", "t", "d", "k", "g"}
NASAIS = {"m", "n", "ɲ"}
LIQUIDAS = {"l", "ʎ", "ɾ", "r", "R"}
GLIDES = {"j", "w"}
VOZEADAS_CONS = {"b", "d", "g", "v", "z", "ʒ", "m", "n", "ɲ", "l", "ʎ",
                 "ɾ", "r", "R", "j", "w"}

FONEMAS = (["_"] + list(VOGAIS) + sorted(FRICATIVAS) + sorted(OCLUSIVAS)
           + sorted(NASAIS) + sorted(LIQUIDAS) + sorted(GLIDES))
FON_ID = {f: i for i, f in enumerate(FONEMAS)}

def g2p(palavra):
    """Grafema->fonema pt-BR simplificado (regras; cobre o vocabulário
    das frases de teste e o português comum razoavelmente)."""
    w = palavra.lower().strip(".,!?;:")
    if w == "fm":
        return ["ɛ", "f", "i", "ɛ", "m", "i"]  # "éfe-ême" soletrado
    # dígrafos e substituições primeiro
    w = w.replace("ch", "ʃ").replace("lh", "ʎ").replace("nh", "ɲ")
    w = w.replace("rr", "R").replace("ss", "s").replace("ç", "s")
    w = w.replace("qu", "k").replace("gu", "g")
    fons = []
    i = 0
    vogais_g = "aeiouáéíóúâêôãõàü"
    while i < len(w):
        c = w[i]
        prox = w[i + 1] if i + 1 < len(w) else ""
        if c == "h":
            i += 1; continue
        if c == "c":
            fons.append("s" if prox in "eiéí" else "k")
        elif c == "g":
            fons.append("ʒ" if prox in "eiéí" else "g")
        elif c == "x":
            fons.append("ʃ")
        elif c == "j":
            fons.append("ʒ")
        elif c == "r":
            if i == 0 or (fons and fons[-1] in ("n", "l", "s")):
                fons.append("R")
            elif prox in vogais_g and i > 0:
                fons.append("ɾ")
            else:
                fons.append("ɾ")
        elif c == "s":
            if prox in vogais_g and i > 0 and w[i - 1] in vogais_g:
                fons.append("z")
            else:
                fons.append("s")
        elif c in "mn" and prox and prox not in vogais_g:
            # nasaliza a vogal anterior, sem consoante nasal plena
            if fons and fons[-1] in VOGAIS and fons[-1] not in ("ã", "ẽ", "ĩ", "õ", "ũ"):
                fons[-1] = {"a": "ã", "e": "ẽ", "i": "ĩ", "o": "õ", "u": "ũ",
                            "ɛ": "ẽ", "ɔ": "õ", "ɐ": "ã"}.get(fons[-1], fons[-1])
            i += 1; continue
        elif c == "m":
            fons.append("m")
        elif c == "n":
            fons.append("n")
        elif c in "ptkbdgflv":
            fons.append(c)
        elif c == "w":
            fons.append("w")
        elif c == "y":
            fons.append("j")
        elif c in vogais_g:
            mapa = {"á": "a", "à": "a", "â": "ɐ", "ã": "ã", "é": "ɛ", "ê": "e",
                    "ẽ": "ẽ", "í": "i", "ó": "ɔ", "ô": "o", "õ": "õ", "ú": "u",
                    "ü": "u"}
            v = mapa.get(c, c)
            # ditongos: i/u átonos após vogal viram glide
            if c in "iu" and fons and fons[-1] in VOGAIS:
                fons.append("j" if c == "i" else "w")
            elif c == "e" and i == len(w) - 1 and len(w) > 1:
                fons.append("i")  # -e final átono
            elif c == "o" and i == len(w) - 1 and len(w) > 1:
                fons.append("u")  # -o final átono
            else:
                fons.append(v)
        i += 1
    # vogal final seguida de m/n já tratada; remove duplicados de glide
    return fons

# ------------------------------------------------------------- mel-cepstro

N_MEL = 24
N_CEP = 13  # c0..c12

def _banco_mel():
    lo, hi = mel(80.0), mel(SR / 2)
    pontos = mel_inv(np.linspace(lo, hi, N_MEL + 2))
    freqs = np.fft.rfftfreq(512, 1 / SR)
    banco = np.zeros((N_MEL, len(freqs)))
    for m in range(N_MEL):
        f0, f1, f2 = pontos[m], pontos[m + 1], pontos[m + 2]
        banco[m] = np.maximum(0, np.minimum((freqs - f0) / max(f1 - f0, 1),
                                            (f2 - freqs) / max(f2 - f1, 1)))
    return banco

_BANCO = _banco_mel()
_JANELA = np.hamming(512)

def mel_cepstro(quadro512):
    esp = np.abs(np.fft.rfft(quadro512 * _JANELA, 512)) ** 2
    mel_e = _BANCO @ esp
    log_mel = np.log(np.maximum(mel_e, 1e-10))
    return dct(log_mel, type=2, norm="ortho")[:N_CEP]

def cepstro_para_lpc(cep, ordem=16):
    """Mel-cepstro -> espectro -> autocorrelação -> LPC (Levinson)."""
    log_mel = idct(np.pad(cep, (0, N_MEL - len(cep))), type=2, norm="ortho")
    mel_e = np.exp(np.clip(log_mel, -20, 20))
    pontos = mel_inv(np.linspace(mel(80.0), mel(SR / 2), N_MEL + 2))[1:-1]
    freqs = np.fft.rfftfreq(512, 1 / SR)
    esp = np.interp(freqs, pontos, mel_e, left=mel_e[0], right=mel_e[-1])
    esp = np.maximum(esp, esp.max() * 1e-6)
    r = np.fft.irfft(esp, 512)[:ordem + 1]
    a = levinson(r, ordem)
    a = a * (0.985 ** np.arange(len(a)))
    return a

# ------------------------------------------------------------- alinhamento

def _custo_frame_fonema(q, fon, cep_centroide=None):
    """Custo de atribuir o quadro q ao fonema fon (menor = melhor)."""
    classe, f1, f2 = q["classe"], q.get("f1", 500), q.get("f2", 1500)
    if fon == "_":
        return 0.0 if classe == "silencio" else 6.0 + max(0.0, q["db"] + 45) * 0.1
    if classe == "silencio":
        return 1.2 if fon in OCLUSIVAS else 5.0
    if fon in VOGAIS:
        t1, t2 = VOGAIS[fon]
        d = abs(mel(f1) - mel(t1)) / 120.0 + abs(mel(f2) - mel(t2)) / 160.0
        if classe not in ("vozeado", "misto"):
            d += 2.0
        return d
    if fon in FRICATIVAS:
        base = 0.2 if classe == "fricativo" else (0.8 if classe == "misto" else 2.2)
        if fon in ("s", "z"):
            base += 0.0 if f2 > 2200 else 0.6
        return base
    if fon in OCLUSIVAS:
        if classe == "vozeado" and q["db"] > -20:
            return 3.2  # quadro de vogal clara não é oclusão
        return 0.6 if q["db"] < -22 else 1.6
    if fon in NASAIS:
        d = 0.4 if classe in ("vozeado", "misto") else 2.0
        return d + (0.0 if f1 < 600 else 0.5)
    if fon in LIQUIDAS or fon in GLIDES:
        return 0.5 if classe in ("vozeado", "misto") else 1.8
    return 2.0

DUR_MIN = {"vogal": 3, "fric": 3, "oclu": 2, "nasal": 3, "liq": 2, "glide": 2, "_": 1}
DUR_TIPICA = {"vogal": 8, "fric": 7, "oclu": 5, "nasal": 6, "liq": 5, "glide": 4, "_": 8}
DUR_MAX = {"vogal": 26, "fric": 22, "oclu": 12, "nasal": 16, "liq": 14, "glide": 10, "_": 60}

def _grupo(fon):
    if fon == "_":
        return "_"
    if fon in VOGAIS:
        return "vogal"
    if fon in FRICATIVAS:
        return "fric"
    if fon in OCLUSIVAS:
        return "oclu"
    if fon in NASAIS:
        return "nasal"
    if fon in GLIDES:
        return "glide"
    return "liq"

def alinhar(quadros, fonemas, t_ini, t_fim):
    """DP: distribui os fonemas de uma palavra nos quadros [t_ini,t_fim]."""
    i0 = max(0, int(t_ini * 100))
    i1 = min(len(quadros), max(i0 + 1, int(round(t_fim * 100))))
    qs = quadros[i0:i1]
    n, m = len(qs), len(fonemas)
    if m == 0:
        return []
    INF = 1e18
    # custo[i][j]: fonemas[0..i] cobrindo quadros[0..j]
    custo = np.full((m, n), INF)
    pai = np.full((m, n), -1, dtype=int)
    for i, fon in enumerate(fonemas):
        g = _grupo(fon)
        dmin, dtip = DUR_MIN[g], DUR_TIPICA[g]
        # custo acumulado do fonema terminando em cada quadro
        acc = np.zeros(n)
        for j in range(n):
            acc[j] = _custo_frame_fonema(qs[j], fon) + (acc[j - 1] if j else 0)
        dmax = DUR_MAX[g]
        for j in range(n):
            melhor, mp = INF, -1
            for k in range(max(0, j - dmax + 1), j - dmin + 2):
                dur = j - k + 1
                if dur < dmin or dur > dmax:
                    continue
                ant = 0.0 if i == 0 else (custo[i - 1][k - 1] if k > 0 else INF)
                if i == 0 and k != 0:
                    continue
                c = ant + (acc[j] - (acc[k - 1] if k else 0)) \
                    + 1.6 * abs(math.log(max(dur, 1) / dtip))
                if c < melhor:
                    melhor, mp = c, k
            custo[i][j], pai[i][j] = melhor, mp
    # volta: último fonema termina no último quadro
    j = n - 1
    spans = []
    for i in range(m - 1, -1, -1):
        k = pai[i][j]
        if k < 0:
            k = max(0, j - DUR_MIN[_grupo(fonemas[i])] + 1)
        spans.append((fonemas[i], i0 + k, i0 + j + 1))
        j = k - 1
    spans.reverse()
    return spans

# ------------------------------------------------------------- análise v2

def analisar2(x, palavras, passo=2):
    quadros = analisar(x)
    nq = len(quadros)
    ceps = []
    for i in range(nq):
        trecho = x[i * HOP: i * HOP + 512]
        if len(trecho) < 512:
            trecho = np.pad(trecho, (0, 512 - len(trecho)))
        ceps.append(mel_cepstro(trecho))
    ceps = np.array(ceps)

    spans = []
    cursor = 0.0
    for p in palavras:
        ini, fim = float(p["inicio"]), float(p["fim"])
        if ini - cursor > 0.09:
            spans.append(("_", int(cursor * 100), int(ini * 100)))
        fons = g2p(p["palavra"])
        spans.extend(alinhar(quadros, fons, ini, fim))
        cursor = fim
    if nq - int(cursor * 100) > 3:
        spans.append(("_", int(cursor * 100), nq))

    # F0 mediano do falante (referência p/ cents relativos)
    f0s = [q["f0"] for q in quadros if q["classe"] in ("vozeado", "misto") and q["f0"] > 0]
    f0_ref = float(np.median(f0s)) if f0s else 120.0

    def cents(f):
        return int(round(1200 * math.log2(f / f0_ref))) if f > 0 else None

    def polos_de(qs):
        complexos = [[(f, bw) for (f, bw) in q["polos"] if 10 < f < SR // 2 - 10]
                     for q in qs]
        contagens = [len(c) for c in complexos if c]
        n_c = int(np.clip(np.median(contagens), 4, 8)) if contagens else 0
        polos = []
        for k in range(n_c):
            vals = [c[k] for c in complexos if len(c) > k]
            if vals:
                polos.append([int(round(np.median([v[0] for v in vals]))),
                              int(round(np.median([v[1] for v in vals])))])
        bws0 = [bw for q in qs for (f, bw) in q["polos"] if f == 0.0]
        if len(bws0) >= max(1, len(qs) // 2):
            polos.insert(0, [0, int(round(np.median(bws0)))])
        return polos

    unidades = []
    for fon, a, b in spans:
        a, b = max(0, a), min(nq, max(a + 1, b))
        qs = quadros[a:b]
        dur = b - a
        u = {"fon": fon, "dur_ticks": int(dur)}
        if fon != "_":
            # picos de frequência do fonema (leitura humana): F1–F4 medianos
            u["picos"] = [int(round(np.median([q[f"f{k}"] for q in qs])))
                          for k in (1, 2, 3, 4)]
            # instantâneos espectrais a cada 2 ticks (20 ms): os picos
            # dominantes (polos) + entonação (F0 em cents) + energia.
            # É a resolução que preserva consoantes e transições.
            inst = []
            polos_ant = [[500, 150], [1500, 180], [2500, 240], [3400, 300]]
            for s in range(a, b, passo):
                sub = quadros[s:min(b, s + passo)]
                f0v = [cents(q["f0"]) for q in sub
                       if q["classe"] in ("vozeado", "misto") and q["f0"] > 0]
                pol = polos_de(sub)
                if pol:
                    polos_ant = pol
                inst.append({
                    "f0_cents": int(np.median(f0v)) if f0v else None,
                    "db": round(float(np.mean([q["db"] for q in sub])), 1),
                    "polos": polos_ant,
                })
            u["inst"] = inst
        unidades.append(u)
    return {"formato": "tatuape/2-voz-v2", "sr": SR, "tick_ms": 10,
            "passo": passo, "f0_ref": round(f0_ref, 1), "unidades": unidades}

# ------------------------------------------------------------- síntese v2

def _pulso_lf(f0, sr, rng):
    """Um período de pulso glotal LF simplificado (forma suave)."""
    n = max(8, int(round(sr / f0)))
    t = np.arange(n) / n
    tp, te = 0.55, 0.85
    subida = np.clip(np.sin(np.pi * np.minimum(t, tp) / tp), 0, None) ** 1.5
    descida = np.cos(np.pi * np.clip(t - tp, 0, te - tp) / (2 * (te - tp))) ** 2
    pulso = np.where(t < tp, subida, np.where(t < te, descida, 0.0))
    return pulso - pulso.mean()

def sintetizar2(doc, excitacao="lf", deenfase=0.85, interp="suave"):
    us = doc["unidades"]
    f0_ref = doc["f0_ref"]
    passo = doc.get("passo", 2)
    n_ticks = sum(u["dur_ticks"] for u in us)
    total = n_ticks * HOP
    # trilhas por tick: polos espectrais, F0 (Hz), vozeamento, dB
    f0_t = np.full(n_ticks, f0_ref)
    voz_t = np.zeros(n_ticks)
    db_t = np.full(n_ticks, -60.0)
    tick = 0
    centros = []  # (tick central, polos) p/ interpolação suave
    f0_pontos = []  # (tick, cents) p/ contorno de entonação
    db_pontos = []  # (tick, dB)
    for u in us:
        d = u["dur_ticks"]
        if u["fon"] == "_":
            db_t[tick:tick + d] = -70.0
            db_pontos.append((tick, -70.0)); db_pontos.append((tick + d, -70.0))
            tick += d
            continue
        voz = 1.0 if (u["fon"] in VOGAIS or u["fon"] in VOZEADAS_CONS) else 0.0
        if u["fon"] in ("v", "z", "ʒ"):
            voz = 0.55
        if u["fon"] in OCLUSIVAS and u["fon"] in ("b", "d", "g"):
            voz = 0.35
        voz_t[tick:tick + d] = voz
        for j, ins in enumerate(u["inst"]):
            t_c = tick + j * passo + passo / 2
            centros.append((t_c, [tuple(p) for p in ins["polos"]]))
            if ins["f0_cents"] is not None:
                f0_pontos.append((t_c, ins["f0_cents"]))
            db_pontos.append((t_c, ins["db"]))
        tick += d
    # contorno de F0: interpola os cents guardados (a melodia da frase)
    if f0_pontos:
        xs = np.array([p[0] for p in f0_pontos]); ys = np.array([p[1] for p in f0_pontos])
        cents_t = np.interp(np.arange(n_ticks), xs, ys)
        f0_t = f0_ref * 2 ** (cents_t / 1200)
    if db_pontos:
        xs = np.array([p[0] for p in db_pontos]); ys = np.array([p[1] for p in db_pontos])
        db_t = np.interp(np.arange(n_ticks), xs, ys)
    # interpola os polos entre centros de fonema (suave, sem cliques):
    # casa polos por ordem de frequência e interpola freq/BW por tick
    from voz import _poli_de_polos
    def interp_polos(pa, pb, w):
        n = max(len(pa), len(pb))
        out = []
        for k in range(n):
            fa, ba = pa[min(k, len(pa) - 1)]
            fb, bb = pb[min(k, len(pb) - 1)]
            f = mel_inv(mel(max(fa, 1)) * (1 - w) + mel(max(fb, 1)) * w) if fa > 10 and fb > 10 else (fa if w < 0.5 else fb)
            out.append((f, ba * (1 - w) + bb * w))
        return out
    polis_t = []
    for i in range(n_ticks):
        prev = None; prox = None
        for c_tick, c_polos in centros:
            if c_polos is None:
                continue
            if c_tick <= i:
                prev = (c_tick, c_polos)
            if c_tick > i and prox is None:
                prox = (c_tick, c_polos)
        if prev and prox:
            w = (i - prev[0]) / max(prox[0] - prev[0], 1e-9)
            if interp == "constante":
                polis_t.append(_poli_de_polos(prev[1] if w < 0.5 else prox[1]))
            else:
                polis_t.append(_poli_de_polos(interp_polos(prev[1], prox[1], w)))
        elif prev:
            polis_t.append(_poli_de_polos(prev[1]))
        elif prox:
            polis_t.append(_poli_de_polos(prox[1]))
        else:
            polis_t.append(_poli_de_polos([(500, 150), (1500, 180)]))
    # excitação: pulsos LF seguindo F0 + aspiração; ruído nas fricativas
    rng = np.random.default_rng(7)
    fonte = np.zeros(total)
    f0_am = np.repeat(f0_t, HOP)[:total]
    voz_am = np.repeat(voz_t, HOP)[:total]
    if excitacao == "impulso":
        fase = np.cumsum(f0_am) / SR
        fonte += (np.mod(fase, 1.0) < (f0_am / SR)).astype(float) * voz_am * 4.0
    else:
        pos = 0
        while pos < total:
            f0 = max(50.0, f0_am[pos] * (1 + rng.normal(0, 0.004)))  # jitter leve
            pulso = _pulso_lf(f0, SR, rng)
            amp = 1.0 + rng.normal(0, 0.03)  # shimmer leve
            fim = min(total, pos + len(pulso))
            fonte[pos:fim] += pulso[:fim - pos] * amp * voz_am[pos:fim] * 2.2
            pos += len(pulso)
    ruido = rng.standard_normal(total)
    fonte += ruido * (1 - voz_am) * 0.55          # fricativas
    fonte += ruido * voz_am * 0.06                 # aspiração nos vozeados
    # filtro por tick (polos espectrais interpolados), estado contínuo
    y = np.zeros(total)
    zi = np.zeros(16)
    for i in range(n_ticks):
        y[i * HOP:(i + 1) * HOP], zi = lfilter([1.0], polis_t[i],
                                               fonte[i * HOP:(i + 1) * HOP], zi=zi)
    y = lfilter([1.0], [1, -deenfase], y)
    # ganho segue a energia guardada (suave)
    alvo = 10 ** (db_t / 20.0)
    ganhos = np.ones(n_ticks)
    for i in range(n_ticks):
        r = np.sqrt(np.mean(y[i * HOP:(i + 1) * HOP] ** 2)) + 1e-9
        ganhos[i] = alvo[i] / r
    gs = np.array([np.median(ganhos[max(0, i - 1):i + 2]) for i in range(n_ticks)])
    # suaviza ganho entre ticks (rampa por amostra)
    g_am = np.interp(np.arange(total), np.arange(n_ticks) * HOP + HOP / 2, gs)
    y = y * g_am
    excesso = np.abs(y) > 0.85
    y = np.where(excesso,
                 np.sign(y) * (0.85 + 0.12 * np.tanh((np.abs(y) - 0.85) / 0.12)), y)
    return y

# ------------------------------------------------------------- binário v2
# Quantização forte (restrição do Julio: não inflar; meta ≤ ~10 kbps):
#  fonema: varint | duração: varint (ticks)
#  F0: 3 valores em cents, passo 25 cents, delta zigzag-varint (None = 0 c/ flag)
#  energia: ini/fim em passos de 1 dB, delta
#  picos F1-F4: mel passo 12, delta por índice
#  cepstro c1..c12: passo 0,08, delta zigzag-varint (c0 fora: energia já cobre)
#  arquivo final comprimido com zlib nível 9.

F0_PASSO = 50
MEL_PASSO2 = 9
BW_REF2, BW_PASSOS2 = 40.0, 12

def _q_bw2(bw):
    return int(np.clip(round(BW_PASSOS2 * math.log2(max(bw, BW_REF2) / BW_REF2)), 0, 90))

def _dq_bw2(q):
    return BW_REF2 * 2 ** (q / BW_PASSOS2)

POLOS_REF2 = (0, 500, 1200, 2200, 3200, 4200, 5200, 6200, 7200)

def empacotar2(doc):
    us = doc["unidades"]
    out = bytearray(b"TAF2")
    out += bytes([3, 0, 10, doc.get("passo", 2)])  # versão 3; flags = passo (ticks/instantâneo)
    out += _varint(int(round(doc["f0_ref"] * 10)))
    out += _varint(len(us))
    f0_ant = 0
    db_ant = -60
    mel_ant = [int(round(mel(f) / MEL_PASSO2)) for f in POLOS_REF2]
    bw_ant = [_q_bw2(150)] * 9
    for u in us:
        out += _varint(FON_ID[u["fon"]])
        out += _varint(u["dur_ticks"])
        if u["fon"] == "_":
            continue
        for ins in u["inst"]:
            out.append(1 if ins["f0_cents"] is not None else 0)
            if ins["f0_cents"] is not None:
                q = int(round(ins["f0_cents"] / F0_PASSO))
                out += _varint(_zigzag(q - f0_ant)); f0_ant = q
            q = int(round(max(-60, min(0, ins["db"])) / 2))
            out += _varint(_zigzag(q - db_ant)); db_ant = q
            polos = ins["polos"][:9]
            out.append(len(polos))
            for k, (f, bw) in enumerate(polos):
                q = int(round(mel(f) / MEL_PASSO2))
                out += _varint(_zigzag(q - mel_ant[k])); mel_ant[k] = q
                qb = _q_bw2(bw)
                out += _varint(_zigzag(qb - bw_ant[k])); bw_ant[k] = qb
    return zlib.compress(bytes(out), 9)

def desempacotar2(buf):
    buf = zlib.decompress(buf)
    assert buf[:4] == b"TAF2" and buf[4] == 3, "não é TAF2 v3"
    passo = buf[7] or 2
    pos = 8
    f0_ref10, pos = _ler_varint(buf, pos)
    nun, pos = _ler_varint(buf, pos)
    f0_ant = 0
    db_ant = -60
    mel_ant = [int(round(mel(f) / MEL_PASSO2)) for f in POLOS_REF2]
    bw_ant = [_q_bw2(150)] * 9
    us = []
    for _ in range(nun):
        fid, pos = _ler_varint(buf, pos)
        fon = FONEMAS[fid]
        dur, pos = _ler_varint(buf, pos)
        u = {"fon": fon, "dur_ticks": dur}
        if fon != "_":
            inst = []
            for _ in range((dur + passo - 1) // passo):
                tem_f0 = buf[pos]; pos += 1
                cents = None
                if tem_f0:
                    d, pos = _ler_varint(buf, pos)
                    f0_ant += _unzigzag(d)
                    cents = f0_ant * F0_PASSO
                d, pos = _ler_varint(buf, pos)
                db_ant += _unzigzag(d)
                n_polos = buf[pos]; pos += 1
                polos = []
                for k in range(n_polos):
                    d, pos = _ler_varint(buf, pos)
                    mel_ant[k] += _unzigzag(d)
                    f = int(round(mel_inv(mel_ant[k] * MEL_PASSO2)))
                    d, pos = _ler_varint(buf, pos)
                    bw_ant[k] += _unzigzag(d)
                    polos.append([f, int(round(_dq_bw2(max(0, bw_ant[k]))))])
                inst.append({"f0_cents": cents, "db": float(db_ant * 2), "polos": polos})
            u["inst"] = inst
            u["picos"] = [p[0] for p in inst[len(inst) // 2]["polos"] if p[0] > 10][:4]
        us.append(u)
    return {"formato": "tatuape/2-voz-v2", "sr": SR, "tick_ms": 10,
            "passo": passo, "f0_ref": f0_ref10 / 10.0, "unidades": us}

# ------------------------------------------------------------- CLI

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "analisar2":
        x = ler_wav(sys.argv[2])
        palavras = json.load(open(sys.argv[3]))
        doc = analisar2(x, palavras)
        json.dump(doc, open(sys.argv[4], "w"), ensure_ascii=False)
        dur = len(x) / SR
        print(f"{len(doc['unidades'])} fonemas em {dur:.2f}s "
              f"({len(doc['unidades'])/dur:.1f} fon/s), F0 ref {doc['f0_ref']} Hz")
    elif cmd == "sintetizar2":
        doc = json.load(open(sys.argv[2]))
        salvar_wav(sintetizar2(doc), sys.argv[3])
        print("WAV gerado:", sys.argv[3])
    elif cmd == "empacotar2":
        doc = json.load(open(sys.argv[2]))
        b = empacotar2(doc)
        open(sys.argv[3], "wb").write(b)
        dur = sum(u["dur_ticks"] for u in doc["unidades"]) * 0.01
        print(f"binário v2: {len(b)} bytes = {len(b)*8/dur/1000:.2f} kbps")
    elif cmd == "info2":
        b = open(sys.argv[2], "rb").read()
        doc = desempacotar2(b)
        dur = sum(u["dur_ticks"] for u in doc["unidades"]) * 0.01
        print(f"Fonemas: {len(doc['unidades'])} | duração {dur:.2f}s | F0 ref {doc['f0_ref']}")
        print(f"Binário v2: {len(b)} bytes = {len(b)*8/dur/1000:.2f} kbps")
