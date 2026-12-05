#!/usr/bin/env python3
"""Trilha ORIGINAL sintetizada, sem material de terceiros e sem licença a arquivar. Só biblioteca padrão do Python.

  python3 trilha_sintetizada.py cosmos|cidade|objetos|prompt|manifesto [--saida arquivo.wav]

Cada preset tem 20 s, andamento e timbre próprios (para respeitar o rodízio "faixa nova a cada vídeo" sem baixar nada):
  cosmos    70 BPM · drone + sinos pentatônicos + sub em meio tempo (universo, abertura)
  cidade   100 BPM · arpejo de sintetizador em colcheias + bumbo 4/4 (tecnologia, futuro)
  objetos   90 BPM · mínimo: estalos no contratempo, sub no 1, pizzicato (explicar conceito)
  prompt    96 BPM · meio tempo suave com pad quente (interface, produto)
  manifesto 112 BPM · backbeat com baixo (cortes rápidos na batida)
  aula      108 BPM · cama de AULA, leve e animada: acordes maiores (I–V–vi–IV), arpejo pinçado claro, bumbo macio e
            chocalho; feita para tocar ~24 LU abaixo da voz; aceita --duracao
  fala      sem pulso · cama para vídeo NARRADO: pad grave (< 250 Hz) + brilho acima de 5 kHz, nada na faixa
            da voz (300 Hz–3,5 kHz), sem percussão; aceita --duracao (padrão 64 s)
  plano     segue o plano do vídeo: --plano plano.json (bpm, duracao, cta, secoes com energia 1–4) --seed N;
            riser antes de a energia subir, 1 tempo de pausa antes do CTA, resolve na tônica e acaba em silêncio
O arquivo sai com pico a −1 dBFS; normalize o mix final a −14 LUFS (ver references/sonoplastia.md).
Para mudar duração, andamento ou progressão, edite o preset: é código curto e legível.
"""
import math, random, struct, sys, wave
sys.dont_write_bytecode = True
SR = 44100
def nota(n):  # n = semitons a partir de A4 (440 Hz)
    return 440.0 * 2 ** (n / 12)
class Mix:
    def __init__(s, dur): s.n = int(dur * SR); s.L = [0.0] * s.n; s.R = [0.0] * s.n
    def add(s, t0, sinal, pan=0.0, g=1.0):
        i0 = int(t0 * SR); gl, gr = g * (1 - max(0, pan)), g * (1 + min(0, pan))
        for k, v in enumerate(sinal):
            j = i0 + k
            if 0 <= j < s.n: s.L[j] += v * gl; s.R[j] += v * gr
    def salvar(s, nome):
        pk = max(1e-9, max(max(abs(x) for x in s.L), max(abs(x) for x in s.R)))
        w = wave.open(nome, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<hh", int(s.L[i] / pk * 0.89 * 32767), int(s.R[i] / pk * 0.89 * 32767)) for i in range(s.n))); w.close()
def kick(d=.35, f0=120, f1=42, g=1.0):
    out, ph = [], 0.0
    for k in range(int(d * SR)):
        t = k / SR; f = f1 + (f0 - f1) * math.exp(-t * 28); ph += 2 * math.pi * f / SR
        out.append(g * math.sin(ph) * math.exp(-t * 7))
    return out
def hat(d=.05, g=.25, seed=1):
    r = random.Random(seed); out, prev = [], 0.0
    for k in range(int(d * SR)):
        x = r.uniform(-1, 1); y = x - prev; prev = x; out.append(g * y * math.exp(-k / SR * 70))
    return out
def clap(d=.18, g=.5, seed=2):
    r = random.Random(seed); return [g * r.uniform(-1, 1) * math.exp(-(k / SR) * 22) * (1 if (k / SR) > .012 or (k // 300) % 2 else .3) for k in range(int(d * SR))]
def tom(freq, d, g=.3, att=.01, dec=3.0, harm=(1.0,), vib=0.0):
    out = []
    for k in range(int(d * SR)):
        t = k / SR; env = min(1, t / att) * math.exp(-t * dec)
        out.append(g * env * sum(a * math.sin(2 * math.pi * freq * (h + 1) * t + vib * math.sin(2 * math.pi * 5 * t)) for h, a in enumerate(harm)))
    return out
def pad(freqs, d, g=.12, att=1.5, rel=1.5):
    out = []
    for k in range(int(d * SR)):
        t = k / SR; env = min(1, t / att) * min(1, max(0, (d - t) / rel))
        out.append(g * env * sum(math.sin(2 * math.pi * f * t) + .6 * math.sin(2 * math.pi * f * 1.003 * t) for f in freqs) / len(freqs))
    return out
def cosmos(nome):  # 70 BPM, drone + sinos pentatônicos + sub em meio tempo a partir de 7 s
    m = Mix(20); b = 60 / 70
    m.add(0, pad([nota(-36), nota(-29), nota(-24)], 20, g=.5, att=2.5, rel=3.0))
    esc = [0, 3, 5, 7, 10, 12, 15]
    for i in range(int(20 / (b / 2))):
        t = i * b / 2
        if 3 < t < 18.5 and i % 3 != 2: m.add(t, tom(nota(esc[(i * 5) % 7]), 1.2, g=.10, att=.005, dec=3.5, harm=(1, .3, .1)), pan=((i % 5) - 2) / 3)
    for i in range(int(20 / b)):
        t = i * b
        if 7 <= t < 12 or 13 <= t < 18: m.add(t, kick(.5, 90, 38, .7) if i % 2 == 0 else hat(.04, .08, i))
    m.salvar(nome)
def cidade(nome):  # 100 BPM, arpejo de sintetizador em colcheias + bumbo 4/4 a partir de 4 s
    m = Mix(20); b = 60 / 100; prog = [[-12, -5, 0, 3], [-16, -9, -4, 0], [-14, -7, -2, 2], [-17, -10, -5, -1]]
    for c in range(int(20 / (4 * b)) + 1):
        acorde = prog[c % 4]; m.add(c * 4 * b, pad([nota(x - 12) for x in acorde], 4 * b + .3, g=.28, att=.3, rel=.5))
        for k in range(8):
            t = c * 4 * b + k * b / 2
            if t < 19: m.add(t, tom(nota(acorde[k % 4] + 12), .25, g=.09, att=.003, dec=12, harm=(1, .5, .25, .12)), pan=.4 if k % 2 else -.4)
    for i in range(int(20 / b)):
        t = i * b
        if 4 <= t < 13.8 or 15 <= t < 18: m.add(t, kick(.3, 130, 45, .9)); m.add(t + b / 2, hat(.05, .14, i))
    m.salvar(nome)
def objetos(nome):  # 90 BPM mínimo: estalos no contratempo, sub no 1, pizzicato
    m = Mix(20); b = 60 / 90
    for i in range(int(20 / b)):
        t = i * b
        if t < 18.5:
            m.add(t + b / 2, hat(.03, .10, i), pan=.3)
            if i % 4 == 0: m.add(t, tom(nota(-33), 1.0, g=.45, att=.01, dec=2.5))
            if 8 <= t < 16 and i % 2 == 1: m.add(t, tom(nota([0, 7, 3, 10][i % 4]), .4, g=.10, att=.002, dec=9, harm=(1, .2)), pan=-.3)
    m.add(13, pad([nota(-24), nota(-17), nota(-12)], 7, g=.18, att=1.0, rel=2.0))
    m.salvar(nome)
def prompt(nome):  # 96 BPM, meio tempo suave, pad quente
    m = Mix(20); b = 60 / 96; prog = [[-9, -5, -2], [-12, -7, -3], [-14, -10, -7], [-11, -7, -4]]
    for c in range(int(20 / (4 * b)) + 1):
        m.add(c * 4 * b, pad([nota(x) for x in prog[c % 4]], 4 * b + .4, g=.30, att=.6, rel=.6))
    for i in range(int(20 / b)):
        t = i * b
        if 6 <= t < 18.5:
            if i % 4 == 0: m.add(t, kick(.4, 100, 40, .6))
            if i % 4 == 2: m.add(t, clap(.15, .18, i))
            m.add(t + b / 2, hat(.03, .07, i))
    m.salvar(nome)
def manifesto(nome):  # 112 BPM, backbeat com baixo
    m = Mix(20); b = 60 / 112; baixo = [-33, -33, -36, -31]
    for i in range(int(20 / b)):
        t = i * b
        if 0.8 <= t < 19.2:
            if i % 2 == 0: m.add(t, kick(.32, 140, 48, 1.0))
            if i % 4 == 2: m.add(t, clap(.2, .5, i))
            m.add(t, hat(.04, .12, i), pan=.25); m.add(t + b / 2, hat(.03, .07, i + 50), pan=-.25)
            m.add(t, tom(nota(baixo[(i // 4) % 4]), b * .9, g=.35, att=.005, dec=4, harm=(1, .4)))
    m.salvar(nome)
def fala(nome, dur=64.0):  # cama sob voz: grave + ar, vazio no meio (onde a fala mora)
    m = Mix(dur); prog = [[-36, -29, -24, -17], [-40, -33, -28, -21], [-38, -31, -26, -19], [-41, -34, -29, -22]]
    seg = 8.0
    for c in range(int(dur / seg) + 1):
        m.add(c * seg - 1.0 if c else 0, pad([nota(x) for x in prog[c % 4]], seg + 2.0, g=.42, att=2.0, rel=2.0))
    brilho = [43, 46, 48, 50, 53]  # ~5,3–7,9 kHz: ar, não briga com a consoante
    for i in range(int(dur / 4.0)):
        t = 2.0 + i * 4.0
        if t < dur - 3: m.add(t, tom(nota(brilho[(i * 3) % 5]), 3.0, g=.035, att=.4, dec=1.1), pan=.5 if i % 2 else -.5)
    m.salvar(nome)
def aula(nome, dur=300.0):  # leve e animada, para tocar bem baixa sob a explicação (não sombria)
    m = Mix(dur); b = 60 / 108
    prog = [[-16, -12, -9], [-21, -17, -14], [-19, -16, -12], [-14, -11, -7]]   # F, C, Dm, B♭ (maior, claro)
    baixo = [-28, -33, -31, -26]
    compasso = 4 * b
    for c in range(int(dur / compasso) + 1):
        t0 = c * compasso; ac = prog[c % 4]
        m.add(t0, pad([nota(x + 12) for x in ac], compasso + .3, g=.16, att=.25, rel=.4))          # pad mais agudo = mais luz
        m.add(t0, tom(nota(baixo[c % 4]), b * 1.6, g=.30, att=.01, dec=2.2))                         # baixo no 1
        m.add(t0 + 2.5 * b, tom(nota(baixo[c % 4]), b * .9, g=.18, att=.01, dec=3.0))                # e no "e" do 3
        for k in range(8):                                                                            # arpejo em colcheias
            nn = ac[[0, 1, 2, 1, 0, 2, 1, 2][k]] + 24
            m.add(t0 + k * b / 2, tom(nota(nn), .32, g=.055 if k % 2 else .075, att=.003, dec=9, harm=(1, .35, .1)), pan=.35 if k % 2 else -.35)
        for k in range(4):
            if k in (0, 2): m.add(t0 + k * b, kick(.28, 95, 44, .38))
            m.add(t0 + k * b + b / 2, hat(.035, .06, c * 4 + k), pan=.2)
            m.add(t0 + k * b + b / 4, hat(.02, .025, c * 9 + k), pan=-.2)
    m.salvar(nome)
def ruido_subindo(d, g=.10, seed=7):  # riser: ruído que cresce e clareia até o ponto de virada
    r = random.Random(seed); out, lp = [], 0.0
    for k in range(int(d * SR)):
        p = k / (d * SR); a = .04 + .5 * p * p; lp += a * (r.uniform(-1, 1) - lp); out.append(g * p * p * lp * 3)
    return out
def plano(nome, arq, seed=1, dur=None):
    """Trilha que segue o plano do vídeo. plano.json:
    {"bpm": 100, "duracao": 30, "cta": 24.0, "secoes": [{"inicio": 0, "energia": 1}, {"inicio": 4, "energia": 3}, ...]}
    Energia 1 = pad · 2 = + arpejo · 3 = + bumbo e chimbal · 4 = + palma e baixo.
    Riser no compasso antes de a energia subir; 1 tempo de pausa antes do "cta"; resolve na tônica e acaba em silêncio.
    O seed escolhe tom, progressão e desenho do arpejo: mesmo plano + mesmo seed = mesma trilha."""
    import json
    P_ = json.load(open(arq, encoding="utf-8")); r = random.Random(seed)
    bpm = P_.get("bpm", 100); b = 60 / bpm; dur = dur or P_["duracao"]; cta = P_.get("cta")
    sec = sorted(P_["secoes"], key=lambda s: s["inicio"])
    def energia(t): return max([s["energia"] for s in sec if s["inicio"] <= t] or [1])
    tom_ = r.choice([-5, -3, -2, 0, 2]); progs = [[[0, 4, 7], [-5, -1, 2], [-3, 0, 4], [-7, -3, 0]],   # I–V–vi–IV
                                                [[-3, 0, 4], [-7, -3, 0], [0, 4, 7], [-5, -1, 2]],   # vi–IV–I–V
                                                [[0, 4, 7], [-3, 0, 4], [-7, -3, 0], [-5, -1, 2]]]   # I–vi–IV–V
    prog = r.choice(progs); desenho = r.choice([[0, 1, 2, 1], [0, 2, 1, 2], [0, 1, 2, 0], [2, 1, 0, 1]])
    pausa = (cta - b, cta) if cta else (None, None)
    def calado(t): return pausa[0] is not None and pausa[0] <= t < pausa[1]
    m = Mix(dur); compasso = 4 * b; fim_musica = dur - 1.5
    n_comp = int(fim_musica / compasso)
    for c in range(n_comp + 1):
        t0 = c * compasso
        ac = [x + tom_ for x in (prog[0] if c >= n_comp else prog[c % 4])]   # o último compasso resolve na tônica
        if t0 >= fim_musica: break
        e = energia(t0); d = min(compasso + .3, dur - t0)
        m.add(t0, pad([nota(x - 12) for x in ac], d, g=.26, att=.4, rel=min(.6, d / 2)))
        for k in range(8 if c < n_comp else 1):
            t = t0 + k * b / 2
            if t >= fim_musica or calado(t): continue
            if energia(t) >= 2:
                m.add(t, tom(nota(ac[desenho[k % 4]] + 12), .3, g=.06 if k % 2 else .08, att=.003, dec=10, harm=(1, .4, .12)), pan=.35 if k % 2 else -.35)
        for k in range(4):
            t = t0 + k * b
            if t >= fim_musica - b or calado(t): continue
            e = energia(t)
            if e >= 3:
                if k in (0, 2): m.add(t, kick(.3, 120, 44, .8))
                m.add(t + b / 2, hat(.04, .10, c * 4 + k), pan=.25)
            if e >= 4:
                if k in (1, 3): m.add(t, clap(.16, .35, c * 4 + k))
                m.add(t, tom(nota(ac[0] - 24), b * .9, g=.30, att=.005, dec=4, harm=(1, .4)))
    for i in range(1, len(sec)):
        if sec[i]["energia"] > sec[i - 1]["energia"] and sec[i]["inicio"] >= compasso:
            m.add(sec[i]["inicio"] - compasso, ruido_subindo(compasso, seed=seed + i))
    m.salvar(nome)
if __name__ == "__main__":
    import argparse
    P = {"cosmos": cosmos, "cidade": cidade, "objetos": objetos, "prompt": prompt, "manifesto": manifesto, "fala": fala, "aula": aula, "plano": plano}
    ap = argparse.ArgumentParser(); ap.add_argument("preset", choices=list(P)); ap.add_argument("--saida")
    ap.add_argument("--duracao", type=float, help="presets fala, aula e plano")
    ap.add_argument("--plano", help="preset plano: JSON com bpm, duracao, cta e secoes (energia 1–4)")
    ap.add_argument("--seed", type=int, default=1, help="preset plano: gera versões; anote o usado na ficha")
    a = ap.parse_args(); saida = a.saida or f"trilha-{a.preset}.wav"
    if a.preset == "plano":
        if not a.plano: ap.error("o preset plano exige --plano arquivo.json")
        plano(saida, a.plano, a.seed, a.duracao); print(f"OK  {saida} · seed {a.seed}")
    else:
        (P[a.preset](saida, a.duracao) if a.preset in ("fala", "aula") and a.duracao else P[a.preset](saida)); print("OK ", saida)
