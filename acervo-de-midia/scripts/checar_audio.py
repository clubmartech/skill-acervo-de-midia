#!/usr/bin/env python3
"""Confere o áudio de um vídeo/trilha SEM ouvir: loudness, pico, balanço por banda, pousos e espectrograma.

  python3 checar_audio.py arquivo.mp4 [--em 3.95,20.4,27] [--alvo -14] [--espectro saida.png]

--em    tempos (s) dos golpes: mede quanto a loudness sobe logo depois de cada um (antes × depois).
--alvo  LUFS integrada desejada (padrão −14: Instagram, TikTok, YouTube). ±1,5 LU é aceitável.
Relata números e avisos; quem decide é você. Medida não julga gosto: diga se alguém ouviu.
Faixas de referência de balanço (dB, para mix de vídeo curto com baixo presente), da fonte da receita:
sub −8…−4 · grave −7…−3 · médio-grave −16…−10 · médio −20…−14 · presença −26…−18 · ar −30…−18.
Precisa de ffmpeg (brew install ffmpeg).
"""
import argparse
import os
import re
import statistics
import subprocess
import sys

BANDAS = [("sub", 20, 60), ("grave", 60, 250), ("médio-grave", 250, 500), ("médio", 500, 2000), ("presença", 2000, 6000), ("ar", 6000, 16000)]
REF = {"sub": (-8, -4), "grave": (-7, -3), "médio-grave": (-16, -10), "médio": (-20, -14), "presença": (-26, -18), "ar": (-30, -18)}


def ff(args):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats"] + args, capture_output=True, text=True)
    return r.stderr


def medir_loudness(arq):
    s = ff(["-loglevel", "verbose", "-i", arq, "-vn", "-af", "ebur128=peak=true:framelog=verbose", "-f", "null", "-"])
    quadros = []
    for m in re.finditer(r"t:\s*([\d.]+).*?M:\s*(-?[\d.]+|-inf)\s+S:\s*(-?[\d.]+|-inf)", s):
        t, mm, ss = float(m.group(1)), m.group(2), m.group(3)
        quadros.append((t, -120.0 if "inf" in mm else float(mm), -120.0 if "inf" in ss else float(ss)))
    resumo = s[s.rfind("Summary:"):] if "Summary:" in s else s[-800:]
    def num(rx):
        m = re.search(rx, resumo)
        return float(m.group(1)) if m else None
    return quadros, num(r"I:\s*(-?[\d.]+) LUFS"), num(r"LRA:\s*([\d.]+) LU"), num(r"Peak:\s*(-?[\d.]+) dBFS")


def banda(arq, lo, hi):
    s = ff(["-i", arq, "-vn", "-af", f"highpass=f={lo},lowpass=f={hi},volumedetect", "-f", "null", "-"])
    m = re.search(r"mean_volume:\s*(-?[\d.]+) dB", s)
    return float(m.group(1)) if m else None


def media(quadros, a, b, campo=1):
    v = [q[campo] for q in quadros if a <= q[0] <= b and q[campo] > -100]
    return sum(v) / len(v) if v else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arquivo")
    ap.add_argument("--em")
    ap.add_argument("--alvo", type=float, default=-14.0)
    ap.add_argument("--espectro")
    a = ap.parse_args()
    os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")
    if not os.path.exists(a.arquivo):
        sys.exit("arquivo nao existe: " + a.arquivo)
    quadros, integrada, lra, pico = medir_loudness(a.arquivo)
    avisos = []
    print(f"Arquivo : {a.arquivo}")
    print(f"Loudness: integrada {integrada} LUFS (alvo {a.alvo}) · faixa {lra} LU · pico real {pico} dBFS")
    if integrada is not None and abs(integrada - a.alvo) > 1.5:
        avisos.append(f"loudness {integrada} LUFS fora de {a.alvo} ±1,5: normalize (loudnorm) ou ajuste os níveis")
    if pico is not None and pico > -1.0:
        avisos.append(f"pico real {pico} dBFS acima de −1: risco de estourar em AAC; abaixe ou limite")
    print("\nBalanço por banda (loudness média, dB) — referência vale para mix conduzido por música; vídeo conduzido por voz fica mais baixo em sub e grave, e isso é normal:")
    for nome, lo, hi in BANDAS:
        v = banda(a.arquivo, lo, hi)
        ref = REF[nome]
        marca = "" if v is None or ref[0] - 3 <= v <= ref[1] + 3 else "  ◂ fora da faixa de referência (±3 dB)"
        print(f"  {nome:<12} {lo:>5}-{hi:<5} Hz  {v if v is not None else '—':>7}   ref {ref[0]}…{ref[1]}{marca}")
        if v is not None and nome in ("médio-grave",) and v > ref[1] + 3:
            avisos.append("médio-grave alto: lama; passa-altos de 150–250 Hz em pads e teclas")
        if v is not None and nome == "ar" and v > ref[1] + 3:
            avisos.append("ar alto: aspereza/chiado; reveja ruído nos efeitos")
    if quadros:
        s = [q[2] for q in quadros if q[2] > -100]
        if len(s) > 10 and statistics.pstdev(s) < 1.5:
            avisos.append("arco de energia plano (variação < 1,5 LU): falta contraste entre cenas")
        # janela momentânea do ebur128 tem 400 ms e mistura o que veio antes: mede só os últimos 150 ms
        f = ff(["-sseof", "-0.15", "-i", a.arquivo, "-vn", "-af", "volumedetect", "-f", "null", "-"])
        m = re.search(r"mean_volume:\s*(-?[\d.]+) dB", f)
        if m and float(m.group(1)) > -30:
            avisos.append(f"final abrupto (últimos 150 ms em {float(m.group(1)):.0f} dB): faça cauda/fade ≥ 1,5 s até o silêncio")
    if a.em:
        print("\nPousos (loudness momentânea, 1 s antes × 0,7 s depois):")
        for t in [float(x) for x in a.em.split(",")]:
            antes, depois = media(quadros, t - 1.0, t - 0.1), media(quadros, t + 0.1, t + 0.8)
            if antes is None or depois is None:
                print(f"  {t:>6.2f} s  sem dados")
                continue
            d = depois - antes
            ok = "ok" if d >= 3 else ("fraco" if d >= 1 else "NÃO pousa")
            print(f"  {t:>6.2f} s  {antes:6.1f} → {depois:6.1f}   {d:+5.1f} LU   {ok}")
            if d < 1:
                avisos.append(f"golpe em {t:.2f} s não sobe a loudness ({d:+.1f} LU): impacto fraco ou música alta demais antes")
    if a.espectro:
        ff(["-y", "-i", a.arquivo, "-vn", "-lavfi", "showspectrumpic=s=1600x520:legend=1:scale=log", a.espectro])
        print(f"\nEspectrograma: {a.espectro}  (batida = faixa vertical clara sobre a linha do tempo; drop mais denso que intro; cauda some até o preto)")
    print("\nAvisos:" + ("" if avisos else " nenhum"))
    for w in avisos:
        print("  ! " + w)


if __name__ == "__main__":
    main()
