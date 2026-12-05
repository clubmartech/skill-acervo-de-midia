#!/usr/bin/env python3
"""Gera um kit de efeitos sonoros SINTETIZADOS com ffmpeg: zero download, zero licença, determinístico.

  python3 sfx_sintetizados.py [--saida PASTA] [--so nome1,nome2]

Padrão de saída: <ATIVOS_DIR>/marca/audio/sfx-sintetizados/ (ver pastas.json) (WAV 48 kHz estéreo, pico em −3 dBFS).
Kit: whoosh-curto, whoosh-longo, riser, riser-curto, impacto, impacto-curto, sub-drop, pop, tick, click,
brilho, sucesso, conexao, varredura-reversa, pad-swell; família de ENTRADA DE OBJETO: entrada-whoosh, pouso,
pouso-leve, encaixe, zap, glitch, swish-agudo, boom-espacial, drone-cosmico.
Tom afinado para a escala de lá menor (A). Sintetizado é limpo, mas seno puro soa "de brinquedo" em batida
mecânica (tecla, thock): para isso use gravação real (ver references/sonoplastia.md §5).
Precisa de ffmpeg (brew install ffmpeg).
"""
import argparse
import os
import re
import subprocess
import sys

from _comum import ativos_dir, config

SR = 48000
ST = "aformat=sample_rates=48000:channel_layouts=stereo"


def aeval(expr, d):
    return ["-f", "lavfi", "-i", f"aevalsrc='{expr}':d={d}:s={SR}"]


def noise(color, d, amp=0.5):
    return ["-f", "lavfi", "-i", f"anoisesrc=color={color}:amplitude={amp}:duration={d}:sample_rate={SR}"]


# nome -> (entradas, filter_complex ou -af, descrição)
KIT = {
    "whoosh-curto": (noise("pink", 0.45), "highpass=f=150,lowpass=f=9000,afade=t=in:d=0.16:curve=qsin,afade=t=out:st=0.16:d=0.29:curve=exp",
                     "transição normal: macio, sem rumble, subida de ~160 ms"),
    "whoosh-longo": (noise("pink", 0.9), "highpass=f=180,lowpass=f=8000,afade=t=in:d=0.4:curve=qsin,afade=t=out:st=0.4:d=0.5:curve=exp",
                     "mudança de capítulo"),
    "riser": (aeval("0.28*sin(2*PI*(180*t+(2200-180)*t*t/(2*1.6)))*pow(t/1.6,2)", 1.6) + noise("white", 1.6, 0.2),
              "[1]highpass=f=2500,afade=t=in:d=1.5:curve=exp[n];[0][n]amix=inputs=2:normalize=0,afade=t=out:st=1.55:d=0.05",
              "sobe até o corte"),
    "riser-curto": (aeval("0.28*sin(2*PI*(260*t+(2600-260)*t*t/(2*0.8)))*pow(t/0.8,2)", 0.8) + noise("white", 0.8, 0.2),
                    "[1]highpass=f=3000,afade=t=in:d=0.75:curve=exp[n];[0][n]amix=inputs=2:normalize=0,afade=t=out:st=0.76:d=0.04",
                    "tensão curta"),
    "impacto": (aeval("0.9*sin(2*PI*52*t)*exp(-2.2*t)+0.35*sin(2*PI*104*t)*exp(-4*t)+0.22*sin(2*PI*180*t)*exp(-9*t)", 1.8) + noise("pink", 0.6, 0.6),
                "[1]lowpass=f=3000,afade=t=out:d=0.55:curve=exp[n];[0][n]amix=inputs=2:normalize=0,aecho=0.7:0.5:90|180:0.3|0.18",
                "golpe no corte; a camada de 100–250 Hz sobrevive em caixa pequena"),
    "impacto-curto": (aeval("0.8*sin(2*PI*70*t)*exp(-6*t)+0.3*sin(2*PI*200*t)*exp(-14*t)", 0.7), "afade=t=out:st=0.6:d=0.1",
                      "pouso de título, cartão final"),
    "sub-drop": (aeval("0.9*sin(2*PI*(90*t-(90-35)*t*t/2))*exp(-1.4*t)", 1.2), "afade=t=out:st=1.0:d=0.2", "queda de grave depois de um golpe"),
    "pop": (aeval("0.8*sin(2*PI*(700*t-(700-320)*t*t/(2*0.14)))*exp(-t*9)", 0.14), "afade=t=out:st=0.12:d=0.02", "item que surge"),
    "tick": (aeval("0.5*sin(2*PI*1900*t)*exp(-t*70)", 0.05), "anull", "contador, troca de dígito"),
    "click": (noise("white", 0.03, 0.5) + aeval("0.5*sin(2*PI*1200*t)*exp(-t*160)", 0.03),
              "[0]highpass=f=1500,afade=t=out:d=0.03[n];[n][1]amix=inputs=2:normalize=0", "clique/toque"),
    "brilho": (aeval("0.18*(sin(2*PI*2093*t)+0.8*sin(2*PI*3136*t)+0.6*sin(2*PI*4186*t)+0.4*sin(2*PI*5274*t))*exp(-3.2*t)", 0.9),
               "afade=t=in:d=0.01,aecho=0.6:0.4:60|120:0.3|0.2", "varredura de luz, shimmer"),
    "sucesso": (aeval("0.45*sin(2*PI*880*t)*exp(-6*t)*lt(t,0.18)+0.45*sin(2*PI*1318.5*(t-0.12))*exp(-5*(t-0.12))*gte(t,0.12)", 0.8),
                "aecho=0.6:0.5:70:0.25", "confirmação (lá → mi)"),
    "conexao": (aeval("0.4*sin(2*PI*(440*t+(660-440)*t*t/(2*0.35)))*exp(-3*t)+0.4*sin(2*PI*(880*t-(880-660)*t*t/(2*0.35)))*exp(-3*t)", 0.6),
                "aecho=0.6:0.5:60:0.25,afade=t=out:st=0.5:d=0.1", "dois tons que se encontram: linha que liga elementos"),
    "varredura-reversa": (noise("pink", 1.2, 0.5), "highpass=f=400,lowpass=f=9000,afade=t=in:d=1.15:curve=exp,afade=t=out:st=1.15:d=0.05",
                          "termina na revelação"),
    # --- família ENTRADA DE OBJETO: o pico do som cai no quadro do pouso (comece o arquivo ~0,25 s antes) ---
    "entrada-whoosh": (noise("pink", 0.38, 0.6), "highpass=f=250,lowpass=f=9000,afade=t=in:d=0.30:curve=exp,afade=t=out:st=0.30:d=0.08",
                       "objeto chegando: sobe e corta seco no pouso (comece 0,30 s antes)"),
    "pouso": (aeval("0.9*sin(2*PI*(140*t-(140-60)*t*t/(2*0.25)))*exp(-18*t)", 0.25) + noise("brown", 0.06, 0.5),
              "[1]lowpass=f=1800,afade=t=out:d=0.06[n];[0][n]amix=inputs=2:normalize=0", "pouso grave e curto (cartão, objeto pesado)"),
    "pouso-leve": (aeval("0.6*sin(2*PI*(420*t-(420-220)*t*t/(2*0.12)))*exp(-30*t)", 0.12), "afade=t=out:st=0.1:d=0.02",
                   "pouso de elemento pequeno (pill, ícone)"),
    "encaixe": (aeval("0.6*sin(2*PI*2400*t)*exp(-90*t)+0.6*sin(2*PI*1600*(t-0.045))*exp(-90*(t-0.045))*gte(t,0.045)", 0.12), "anull",
                "dois cliques: peça encaixando no lugar"),
    "zap": (aeval("0.45*sin(2*PI*(2400*t-(2400-180)*t*t/(2*0.22)))*exp(-6*t)", 0.22), "aecho=0.5:0.4:40:0.2",
            "entrada digital rápida (interface, dado, glitch-in)"),
    "glitch": (noise("white", 0.32, 0.5), "acrusher=bits=4:mode=log:samples=8,tremolo=f=28:d=0.95,highpass=f=600,afade=t=out:st=0.25:d=0.07",
               "falha digital curta"),
    "swish-agudo": (noise("white", 0.22, 0.4), "highpass=f=3000,afade=t=in:d=0.08:curve=qsin,afade=t=out:st=0.08:d=0.14:curve=exp",
                    "texto ou elemento leve cruzando a tela"),
    "boom-espacial": (aeval("0.9*sin(2*PI*(60*t-(60-28)*t*t/(2*2.5)))*exp(-1.1*t)", 2.5) + noise("brown", 2.5, 0.25),
                      "[1]lowpass=f=400,afade=t=out:d=2.4:curve=exp[n];[0][n]amix=inputs=2:normalize=0,aecho=0.8:0.6:180|420:0.35|0.2",
                      "revelação no espaço: grave longo com cauda"),
    "drone-cosmico": (aeval("0.12*(sin(2*PI*55*t)+sin(2*PI*55.4*t)+0.6*sin(2*PI*110.3*t)+0.3*sin(2*PI*164.8*t))*(0.6+0.4*sin(2*PI*0.25*t))", 6),
                      "lowpass=f=900,afade=t=in:d=1.5,afade=t=out:st=4.5:d=1.5", "cama de universo (6 s, emendável)"),
    "pad-swell": (aeval("0.14*(sin(2*PI*220*t)+sin(2*PI*220.9*t)+0.7*sin(2*PI*329.6*t)+0.7*sin(2*PI*331*t)+0.5*sin(2*PI*440*t))", 2.5),
                  "lowpass=f=2500,afade=t=in:d=1.4:curve=qsin,afade=t=out:st=1.7:d=0.8:curve=exp", "cola entre cenas / cauda de final"),
}



# Conjunto-base de efeitos por uso, escolhido por audição lado a lado.
# Ruído por amostra: (random(0)*2-1). Mesmas fórmulas ouvidas na página.
_N = "(random(0)*2-1)"
ESCOLHIDOS = {
    "pop-clique-duplo": (aeval("" + _N + "*(exp(-260*t)+gt(t,0.06)*exp(-260*(t-0.06)))", 0.16), "highpass=f=1500,lowpass=f=7000,afade=t=out:st=0.140:d=0.02", "item que surge (escolha do dono 2026-10-04, substitui pop)"),
    "pouso-grave-abafado": (aeval("sin(2*PI*(70*t-25*t*t))*exp(-12*t)", 0.5), "lowpass=f=300,afade=t=out:st=0.480:d=0.02", "cartão/objeto pesado pousando (substitui pouso)"),
    "clique-trackpad": (aeval("" + _N + "*exp(-420*t)", 0.08), "lowpass=f=3500,highpass=f=300,afade=t=out:st=0.060:d=0.02", "clique do cursor (substitui click)"),
    "digitacao-teclas": (aeval("gt(t,0)*exp(-300*(t-0))*" + _N + " + gt(t,0.11)*exp(-300*(t-0.11))*" + _N + " + gt(t,0.19)*exp(-300*(t-0.19))*" + _N + " + gt(t,0.33)*exp(-300*(t-0.33))*" + _N + " + gt(t,0.41)*exp(-300*(t-0.41))*" + _N + " + gt(t,0.52)*exp(-300*(t-0.52))*" + _N + " + gt(t,0.66)*exp(-300*(t-0.66))*" + _N + " + gt(t,0.71)*exp(-300*(t-0.71))*" + _N + " + gt(t,0.84)*exp(-300*(t-0.84))*" + _N + "", 1.0), "bandpass=f=3000:width_type=o:w=1.5,afade=t=out:st=0.980:d=0.02", "digitação: campo, busca, terminal"),
    "cta-ding-curto": (aeval("(sin(2*PI*1568*t)+0.6*sin(2*PI*2349*t))*exp(-8*t)*0.5", 0.5), "afade=t=out:st=0.480:d=0.02", "CTA final — único som tonal permitido, só no botão do cartão final"),
    "whoosh-ar": (aeval("" + _N + "*pow(sin(PI*t/0.45),2)", 0.45), "lowpass=f=2200,highpass=f=200,afade=t=out:st=0.430:d=0.02", "troca de cena (substitui whoosh-curto e entrada-whoosh)"),
    "longo-prato-reverso": (aeval("" + _N + "*pow(t/1.2,3)*lt(t,1.2)", 1.25), "highpass=f=4000,afade=t=out:st=1.230:d=0.02", "capítulo e cartão final; o pico fica no FIM (substitui whoosh-longo)"),
    "tech-laser-varredura": (aeval("sin(2*PI*(200*t+1500*t*t))*pow(sin(PI*t/0.9),2)*0.6", 0.9), "lowpass=f=5000,afade=t=out:st=0.880:d=0.02", "linha que liga elementos (substitui conexao)"),
    "golpe-tambor-seco": (aeval("(sin(2*PI*(62*t-18*t*t))+0.5*" + _N + "*exp(-60*t))*exp(-10*t)", 0.5), "lowpass=f=1800,afade=t=out:st=0.480:d=0.02", "golpe de título (substitui impacto-curto)"),
    "assinatura-metal": (aeval("(sin(2*PI*320*t)+0.7*sin(2*PI*787*t)+0.5*sin(2*PI*1430*t)+0.35*sin(2*PI*2210*t))*exp(-3*t)", 1.6), "lowpass=f=7000,afade=t=out:st=1.580:d=0.02", "golpe-assinatura, 1 por vídeo (substitui impacto)"),
    "espaco-whomp": (aeval("sin(2*PI*(40*t+30*t*t))*exp(-1.5*t)*(1-exp(-30*t))", 1.8), "lowpass=f=400,afade=t=out:st=1.780:d=0.02", "revelação no espaço (substitui boom-espacial)"),
    "brilho-sinos": (aeval("(sin(2*PI*2637*t)+gt(t,0.07)*sin(2*PI*3136*(t-0.07))+gt(t,0.14)*sin(2*PI*3951*(t-0.14)))*exp(-5*t)*0.4", 0.9), "afade=t=out:st=0.880:d=0.02", "luz e brilho (substitui brilho)"),
    "tech-decodificacao": (aeval("gt(t,0)*lt(t,0+0.025)*sin(2*PI*2600*t) + gt(t,0.06)*lt(t,0.06+0.025)*sin(2*PI*1900*t) + gt(t,0.12)*lt(t,0.12+0.025)*sin(2*PI*3100*t) + gt(t,0.2)*lt(t,0.2+0.025)*sin(2*PI*2200*t) + gt(t,0.3)*lt(t,0.3+0.025)*sin(2*PI*2800*t) + gt(t,0.43)*lt(t,0.43+0.025)*sin(2*PI*2000*t) + gt(t,0.6)*lt(t,0.6+0.025)*sin(2*PI*2500*t)+gt(t,0.8)*exp(-200*(t-0.8))*0.8", 0.95), "lowpass=f=6000,afade=t=out:st=0.930:d=0.02", "efeito 20, decodificação de texto"),
    "tech-holograma": (aeval("(0.4*sgn(sin(2*PI*120*t))*0.3+0.3*sin(2*PI*240*t))*(0.6+0.4*sin(2*PI*7*t))*pow(sin(PI*t/1.4),2)", 1.4), "lowpass=f=1800,afade=t=out:st=1.380:d=0.02", "efeito 22, holograma do mascote"),
    "tech-hud-trava": (aeval("0.5*sin(2*PI*(180+40*sin(2*PI*30*t))*t)*lt(t,0.35)+gt(t,0.4)*sin(2*PI*660*t)*exp(-18*(t-0.4))*0.6", 0.75), "lowpass=f=4000,afade=t=out:st=0.730:d=0.02", "efeito 21, HUD que mede e trava"),
    "tech-interruptor-filamento": (aeval("" + _N + "*exp(-350*t)+gt(t,0.05)*0.12*sin(2*PI*60*t)*(1-exp(-6*(t-0.05)))", 1.2), "lowpass=f=4000,afade=t=out:st=0.9:d=0.3,afade=t=out:st=1.180:d=0.02", "efeito 39, lâmpada que encontra a palavra"),
    "tech-neon-partida": (aeval("0.4*sgn(sin(2*PI*120*t))*(lt(t,0.08)+gt(t,0.18)*lt(t,0.24)+gt(t,0.36))", 1.2), "lowpass=f=2500,afade=t=out:st=0.9:d=0.3,afade=t=out:st=1.180:d=0.02", "efeito 38, neon que desenha"),
    "riser-tique-acelerando": (aeval("gt(sin(2*PI*(4*t+6*t*t)),0.985)*0.9", 1.5), "highpass=f=800,lowpass=f=6000,afade=t=out:st=1.480:d=0.02", "antes da revelação: tique que acelera (escolha do dono 2026-10-04)"),
    "longo-pad-que-sobe": (aeval("(sin(2*PI*110*t)+0.5*sin(2*PI*165*t)+0.3*sin(2*PI*220*t))*pow(t/1.6,2)*lt(t,1.6)", 1.65), "lowpass=f=1500,afade=t=out:st=1.630:d=0.02", "capítulo/cartão final: acorde grave crescendo (escolha do dono)"),
    "pouso-vidro-suave": (aeval("0.5*(sin(2*PI*1760*t)+0.6*sin(2*PI*2637*t))*exp(-14*t)+0.6*sin(2*PI*80*t)*exp(-20*t)", 0.45), "lowpass=f=6000,afade=t=out:st=0.430:d=0.02", "cartão pesado: grave + leve ting de vidro (escolha do dono)"),
    "whoosh-zip-digital": (aeval("sin(2*PI*(200*t+3000*t*t))*pow(sin(PI*t/0.3),2)", 0.3), "acrusher=bits=6:mix=0.7,lowpass=f=6000,afade=t=out:st=0.280:d=0.02", "troca de cena: varredura digital curta (escolha do dono)"),
    "golpe-estalo": (aeval("" + _N + "*exp(-140*t)", 0.4), "highpass=f=1200,aecho=0.7:0.6:45|90:0.35|0.2,afade=t=out:st=0.380:d=0.02", "golpe de título: estalo com eco (escolha do dono)"),
}
KIT.update(ESCOLHIDOS)

def rodar(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("ffmpeg falhou:\n" + r.stderr[-600:])
    return r.stderr


def pico_db(arq):
    s = subprocess.run(["ffmpeg", "-hide_banner", "-i", arq, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r"max_volume: (-?[\d.]+) dB", s)
    return float(m.group(1)) if m else 0.0


def gerar(nome, pasta):
    entradas, filtro, _ = KIT[nome]
    tmp = os.path.join(pasta, f".{nome}.tmp.wav")
    out = os.path.join(pasta, f"{nome}.wav")
    cmd = ["ffmpeg", "-v", "error", "-y"] + entradas
    if "[" in filtro:
        cmd += ["-filter_complex", f"{filtro},{ST}[o]", "-map", "[o]"]
    else:
        cmd += ["-af", f"{filtro},{ST}"]
    rodar(cmd + [tmp])
    ganho = -3.0 - pico_db(tmp)  # normaliza o pico para −3 dBFS
    rodar(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"volume={ganho:.2f}dB", out])
    os.remove(tmp)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida")
    ap.add_argument("--so")
    a = ap.parse_args()
    os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")
    pasta = a.saida or os.path.join(ativos_dir(), config().get("sfx_sintetizados", "marca/audio/sfx-sintetizados"))
    os.makedirs(pasta, exist_ok=True)
    nomes = a.so.split(",") if a.so else list(KIT)
    for n in nomes:
        if n not in KIT:
            sys.exit(f"desconhecido: {n}. Opções: {', '.join(KIT)}")
        print(f"OK  {os.path.relpath(gerar(n, pasta), pasta)}  — {KIT[n][2]}")
    with open(os.path.join(pasta, "LICENCA-DA-PASTA.txt"), "w", encoding="utf-8") as f:  # buscar_audio.py reconhece a pasta como licenciada
        f.write("Todos os arquivos desta pasta foram SINTETIZADOS pelo proprio acervo (ffmpeg), sem material de terceiros. Sem autor, licenca ou credito.\n")
    with open(os.path.join(pasta, "LEIA-ME.txt"), "w", encoding="utf-8") as f:
        f.write("Efeitos SINTETIZADOS pelo proprio acervo (ffmpeg, aevalsrc/anoisesrc). Sem material de terceiros, sem licenca a arquivar.\n"
                "Gerados por acervo-de-midia/scripts/sfx_sintetizados.py; pico normalizado em -3 dBFS, 48 kHz estereo.\n"
                "Para refazer ou ajustar, edite o KIT no script e rode de novo.\n\nArquivos:\n" +
                "".join(f"- {n}.wav — {KIT[n][2]}\n" for n in KIT))


if __name__ == "__main__":
    main()
