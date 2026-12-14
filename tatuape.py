#!/usr/bin/env python3
"""
Formato .tatuape — áudio por instruções (Rádio Tatuapé FM, 2026)
Em vez de guardar 44.100 números/segundo, guarda a PARTITURA:
nota, início, duração, volume e timbre. O tocador reconstrói a onda.

Uso:
  python3 tatuape.py tocar musica.tatuape          # gera e toca (aplay)
  python3 tatuape.py render musica.tatuape saida.wav
  python3 tatuape.py info musica.tatuape           # tamanho/comparação

Formato do arquivo (JSON):
{
  "formato": "tatuape/1",
  "titulo": "...",
  "bpm": 120,
  "instrumentos": {"piano": {"harmonicos": [1.0, 0.5, 0.25], "ataque": 0.005, "decaimento": 1.5}},
  "notas": [{"n": "La4", "t": 0.0, "d": 0.5, "v": 0.8, "i": "piano"}]
}
n = nota (Do4, Re#5...) ou Hz direto ("hz": 440)
t = início em segundos | d = duração | v = volume 0–1 | i = instrumento
"""
import json, math, struct, subprocess, sys, wave, os

SR = 44100
SEMITONS = {"Do":0,"Do#":1,"Re":2,"Re#":3,"Mi":4,"Fa":5,"Fa#":6,"Sol":7,"Sol#":8,"La":9,"La#":10,"Si":11}

def nota_para_hz(n):
    nome = n.rstrip("0123456789"); oitava = int(n[len(nome):])
    midi = 12*(oitava+1) + SEMITONS[nome]
    return 440.0 * 2**((midi-69)/12)

def render(doc):
    dur_total = max((n["t"]+n["d"] for n in doc["notas"]), default=0) + 0.5
    total = int(dur_total*SR)
    buf = [0.0]*total
    for nota in doc["notas"]:
        hz = nota.get("hz") or nota_para_hz(nota["n"])
        inst = doc["instrumentos"][nota.get("i","piano")]
        harm = inst.get("harmonicos",[1.0])
        ataque = inst.get("ataque",0.005); dec = inst.get("decaimento",1.0)
        ini = int(nota["t"]*SR); fim = int((nota["t"]+nota["d"])*SR)
        vol = nota.get("v",0.8)
        for s in range(ini, min(fim,total)):
            t = (s-ini)/SR
            env = min(1.0, t/ataque) * math.exp(-t*dec) if dec>0 else min(1.0,t/ataque)
            v = sum(a*math.sin(2*math.pi*hz*(k+1)*t) for k,a in enumerate(harm))
            buf[s] += vol*env*v/max(1.0,sum(harm))
    pico = max(1e-9, max(abs(x) for x in buf))
    return [int(max(-1,min(1,x/pico*0.9))*32767) for x in buf]

def salvar_wav(amostras, caminho):
    with wave.open(caminho,"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h",a) for a in amostras))

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv)>1 else "info"
    arq = sys.argv[2]
    doc = json.load(open(arq))
    if cmd == "info":
        wav_equiv = int((max(n["t"]+n["d"] for n in doc["notas"])+0.5)*SR*2)
        print(f"Título: {doc.get('titulo','—')}")
        print(f"Notas: {len(doc['notas'])} | Arquivo .tatuape: {os.path.getsize(arq)} bytes")
        print(f"O mesmo áudio em WAV: ~{wav_equiv:,} bytes "
              f"({wav_equiv/max(1,os.path.getsize(arq)):.0f}× maior)")
    elif cmd == "render":
        salvar_wav(render(doc), sys.argv[3]); print("WAV gerado:", sys.argv[3])
    elif cmd == "tocar":
        tmp = "/tmp/tatuape-demo.wav"; salvar_wav(render(doc), tmp)
        subprocess.run(["aplay","-q",tmp])
