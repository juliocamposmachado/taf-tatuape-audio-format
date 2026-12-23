#!/usr/bin/env python3
"""
TAF Parte 2 — tocador com equalizador NA GERAÇÃO (2026-12-23).

Pedido do Julio depois de ouvir a amostra equalizada só na
apresentação: "tirou os picos e apareceram outros picos...
tem que equalizar automaticamente ali na geração" e
"onde está vermelho é onde fica totalmente robótico".

Medição que motivou (frase 1, áudio A da escuta cega):
- nos instantes vermelhos (0,6/1,6/2,1/3,8/4,3 s) a crista
  (pico − RMS em 100 ms) era 15–17 dB, contra 13–14 dB da
  voz de origem nos mesmos instantes;
- o salto da onda nas fronteiras de tick (10 ms) era 3,5× o
  salto dentro do tick (origem: 1,0×) — degrau de ganho/filtro
  a cada tick, assinatura robótica;
- a reconstrução gerava subgrave/DC (35–52% da energia
  abaixo de 60 Hz) e brilho áspero entre 6–8 kHz.

Este tocador corrige na origem, automático e igual para
qualquer frase, sem mutar pedaço nenhum:
1. Teto de força por sílaba nos parâmetros do Julio: a
   tônica sobe no máximo +2 dB sobre a vizinhança (mediana
   móvel de 410 ms); acima disso, joelho suave 0,30×.
2. Caminho entre pontos suavizado: polos interpolados a
   cada 2,5 ms (não degrau de 10 ms), trajetórias de
   formante com mediana+gaussiana, piso suave de largura
   de banda (menos ressonância metálica), polo real em
   0 Hz fora (era ele que gerava o subgrave).
3. Fonte glotal moldada (pulso com abertura de 45% do
   período + derivada), mistura voz/ar com transição de
   ~2 ms, ruído de fricativa menos áspero no topo.
4. De-ênfase gentil (0,80, não 0,97) + passa-alta de
   90 Hz (4ª ordem) dentro da geração: sem subgrave.
5. Agudo sob controle dentro da geração: −3 dB acima de
   4 kHz e −9 dB extras acima de 6 kHz (shelves).
6. Ganho por tick interpolado em log, amostra a amostra:
   nenhum degrau de ganho a cada 10 ms.

TAF criado por Julio Cesar Campos Machado com Muse.
"""
import math
import numpy as np
from scipy.signal import lfilter, butter, sosfilt
from scipy.ndimage import gaussian_filter1d, median_filter

from voz import SR, HOP, mel, mel_inv, _poli_de_polos

# parâmetros do equalizador de geração (fixos, iguais p/ todos)
TETO_TONICA_DB = 2.0        # tônica no máximo +2 dB sobre a vizinhança
JOELHO_TONICA = 0.30        # acima do teto, sobe só 30% do excesso
PISO_BANDA_HZ = 90.0        # piso suave de largura de banda dos polos
DEENFASE = 0.80
PASSA_ALTA_HZ = 90.0
SHELF_4K_DB = -3.0
SHELF_6K_DB = -9.0
TETO_POLO_HZ = 6800.0       # acima disso o polo vira clique de Nyquist


def _shelf(y, fc, gain_db):
    """High-shelf biquad (RBJ)."""
    A = 10 ** (gain_db / 40)
    w = 2 * math.pi * fc / SR
    alpha = math.sin(w) / 2 * math.sqrt(2)
    cw = math.cos(w)
    b = [A * ((A + 1) + (A - 1) * cw + 2 * math.sqrt(A) * alpha),
         -2 * A * ((A - 1) + (A + 1) * cw),
         A * ((A + 1) + (A - 1) * cw - 2 * math.sqrt(A) * alpha)]
    a = [(A + 1) - (A - 1) * cw + 2 * math.sqrt(A) * alpha,
         2 * ((A - 1) - (A + 1) * cw),
         (A + 1) - (A - 1) * cw - 2 * math.sqrt(A) * alpha]
    return lfilter(np.array(b) / a[0], np.array(a) / a[0], y)


def sintetizar_eq(doc):
    """Reconstrói a fala dos segmentos com equalização na
    geração. Mesma partitura de entrada do sintetizar()
    clássico (segmentos por tick após interpolação)."""
    segs = doc["segmentos"]
    n = len(segs)
    total = n * HOP
    f0 = np.array([s.get("f0", 120.0) for s in segs], float)
    voz = np.array([{"vozeado": 1.0, "misto": 0.55}.get(s["classe"], 0.0)
                    for s in segs])
    db = np.array([s["db"] for s in segs], float)
    classe = [s["classe"] for s in segs]

    # 1) teto de força por sílaba (parâmetros do Julio)
    audivel = db > -45
    db_fill = db.copy()
    if audivel.any():
        idx = np.arange(n)
        db_fill = np.interp(idx, idx[audivel], db[audivel])
    ref = gaussian_filter1d(median_filter(db_fill, size=41, mode="nearest"), 3)
    excesso = db - (ref + TETO_TONICA_DB)
    db_eq = np.where(excesso > 0,
                     ref + TETO_TONICA_DB + excesso * JOELHO_TONICA, db)
    db_s = gaussian_filter1d(db_eq, 1.2)
    db_eq = np.where(np.array(classe) == "silencio",
                     np.minimum(db_s, db), db_s)

    # 2) polos: caminho suavizado, piso de banda, sem polo em 0 Hz
    maxp = max(len(s.get("polos", [])) for s in segs)
    F = np.zeros((n, maxp))
    BW = np.full((n, maxp), math.log(300.0))
    NP = np.zeros(n, int)
    ult = [(500, 150), (1500, 180), (2500, 240), (3400, 300)]
    for i, s in enumerate(segs):
        # polos no teto (8 kHz = Nyquist) fora: par complexo ali
        # oscila alternando o sinal a cada amostra e vira clique/
        # palma nas trocas de som (medido 2026-12-23 à noite)
        polos = [tuple(p) for p in s.get("polos", [])
                 if 10 < p[0] < TETO_POLO_HZ]
        if polos:
            ult = polos
        NP[i] = len(ult)
        for k, (f, bw) in enumerate(ult):
            F[i, k] = mel(max(f, 60))
            BW[i, k] = math.log(max(bw, 30))
    for k in range(maxp):
        F[:, k] = gaussian_filter1d(
            median_filter(F[:, k], 3, mode="nearest"), 1.0)
        BW[:, k] = gaussian_filter1d(BW[:, k], 1.0)
    BW = np.sqrt(np.exp(BW) ** 2 + PISO_BANDA_HZ ** 2)

    # 3) fonte glotal moldada + mistura voz/ar suavizada
    f0_am = np.repeat(np.exp(gaussian_filter1d(
        np.log(np.maximum(f0, 50)), 1.0)), HOP)[:total]
    voz_am = gaussian_filter1d(
        np.repeat(voz, HOP)[:total].astype(float), 32)
    fase = np.cumsum(f0_am) / SR
    p = np.mod(fase, 1.0)
    abertura = 0.45
    pulso = np.where(p < abertura, np.sin(np.pi * p / abertura) ** 2, 0.0)
    pulso = np.gradient(pulso) * 8.0
    rng = np.random.default_rng(42)
    ruido = lfilter([0.35, 0.35, 0.3], [1.0], rng.standard_normal(total))
    fonte = pulso * voz_am * 2.2 + ruido * (1 - voz_am) * 0.55

    # filtro do trato com coeficientes interpolados a cada 2,5 ms
    y = np.zeros(total)
    zi = np.zeros(16)
    sub = 40
    for start in range(0, total, sub):
        t = start / HOP
        i0 = min(n - 1, int(math.floor(t)))
        i1 = min(n - 1, i0 + 1)
        w = t - i0
        npolos = int(round(NP[i0] * (1 - w) + NP[i1] * w)) or NP[i0]
        polos = []
        for k in range(npolos):
            f = mel_inv(F[i0, k] * (1 - w) + F[i1, k] * w)
            bw = BW[i0, k] * (1 - w) + BW[i1, k] * w
            polos.append((float(np.clip(f, 60, 7900)), float(bw)))
        a = _poli_de_polos(polos)
        y[start:start + sub], zi = lfilter(
            [1.0], a, fonte[start:start + sub], zi=zi)

    # 4) e 5) de-ênfase gentil, sem subgrave, agudo sob controle
    y = lfilter([1.0], [1, -DEENFASE], y)
    sos = butter(4, PASSA_ALTA_HZ, btype="highpass", fs=SR, output="sos")
    y = sosfilt(sos, y)
    y = _shelf(y, 4000, SHELF_4K_DB)
    y = _shelf(y, 6000, SHELF_6K_DB)

    # 6) ganho interpolado em log, amostra a amostra (sem degrau)
    alvo = 10 ** (db_eq / 20)
    ganhos = np.ones(n)
    for i in range(n):
        r = np.sqrt(np.mean(y[i * HOP:(i + 1) * HOP] ** 2)) + 1e-9
        ganhos[i] = alvo[i] / r
    lg = gaussian_filter1d(np.log(ganhos), 1.0)
    g_am = np.exp(np.interp(np.arange(total) / HOP, np.arange(n), lg))
    y = y * g_am

    teto = 0.85
    excesso_pico = np.abs(y) > teto
    y = np.where(excesso_pico,
                 np.sign(y) * (teto + 0.12 * np.tanh(
                     (np.abs(y) - teto) / 0.12)), y)
    return y
