#!/usr/bin/env python3
"""Pede ao Codex CLI para gerar UMA imagem e confere o PNG.

Uso:  python3 gerar_imagem_codex.py "prompt em inglês" [--estilo foto|livre] [--formato 3:2|2:3|1:1]
                                    [--recorte 4:5|9:16] [--saida arquivo.png]
      python3 gerar_imagem_codex.py "prompt" --destino story|feed|video|reels-fundo|camada [--espaco topo|base|esquerda|direita|nenhum]
--destino escolhe formato, recorte, tamanho final e uma cláusula de composição (onde fica o espaço livre para texto
e as zonas da interface); entrega o arquivo final já no tamanho da peça (story 1080x1920, feed 1080x1350,
video 1920x1080, reels-fundo 1080x1920) e um .json ao lado com prompt, modelo e destino.
--destino camada gera um objeto isolado sobre magenta chapado e devolve um PNG transparente (chroma key), para
parallax 2.5D em vídeo: gere o fundo e as camadas separados.
Sem --saida, grava na pasta de imagens de IA do acervo com nome datado.
--estilo foto (padrão) acrescenta as regras fixas de estilo da marca (marca.json: cores e, se houver, estilo_imagem).
--recorte gera, ao lado, uma cópia com corte central no formato pedido (use com --formato 2:3).
Uma por vez: o Codex não paraleliza geração de imagem (ver imagens-de-destaque).
Imagem de IA passa por revisão humana antes de publicar.
"""
import argparse
import datetime
import os
import re
import struct
import subprocess
import sys
import time

from _comum import ativos_dir, config, marca

MIN_BYTES = 30 * 1024
TIMEOUT = 900
# O modelo padrao do ~/.codex/config.toml pode nao ser aceito pela conta ChatGPT em uso.
# Fixado aqui sem mexer na config global; troque por CODEX_MODELO.
# Quem desenha e a ferramenta de imagem embutida; o modelo so repassa o pedido. gpt-5.6-luna gasta
# bem menos cota com a mesma imagem, mas as vezes reescreve o prompt: conferido no log e refeito com a RESERVA.
MODELO = os.environ.get("CODEX_MODELO", "gpt-5.6-luna")
RESERVA = os.environ.get("CODEX_MODELO_RESERVA", "gpt-6-astra")


def prompt_fiel(destino, prompt, desde):
    """True/False se a ultima chamada ao gerador de imagem recebeu o prompt literal; None sem log."""
    import glob, json
    sessoes = [f for f in glob.glob(os.path.expanduser("~/.codex/sessions/*/*/*/*.jsonl"))
               if os.path.getmtime(f) >= desde - 5]
    for f in sorted(sessoes, key=os.path.getmtime, reverse=True):
        texto = open(f, encoding="utf-8", errors="ignore").read()
        if destino not in texto:
            continue
        ultima = None
        for linha in texto.splitlines():
            try:
                p = json.loads(linha).get("payload", {})
            except ValueError:
                continue
            entrada = p.get("input", "") if p.get("type") == "custom_tool_call" else ""
            if "image_gen__imagegen(" in entrada:
                ultima = entrada
        if ultima is not None:
            return prompt[:200] in ultima and prompt[-120:] in ultima
    return None

def gerada_agora(destino, desde):
    """Quando o gerador devolve vazio, o agente as vezes copia uma imagem antiga para o destino.
    Vale so se bater visualmente com uma imagem criada pelo gerador nesta execucao. Sem Pillow, nao bloqueia."""
    try:
        from PIL import Image
    except ImportError:
        return True
    import glob

    def mini(p):
        return list(Image.open(p).convert("L").resize((32, 32)).getdata())

    alvo = mini(destino)
    for f in glob.glob(os.path.expanduser("~/.codex/generated_images/*/*.png")):
        if os.path.getmtime(f) >= desde - 5:
            m = mini(f)
            if sum(abs(a - b) for a, b in zip(alvo, m)) / len(m) < 6:
                return True
    return False


FORMATOS = {"3:2": (1536, 1024), "2:3": (1024, 1536), "1:1": (1024, 1024)}
RECORTES = {"4:5": (4, 5), "9:16": (9, 16), "16:9": (16, 9)}

# destino → (formato gerado, recorte, tamanho final, espaço livre padrão, cláusula fixa)
# As zonas seguem as áreas seguras das plataformas (confirme no registro de formatos do seu projeto): no 9:16 a interface do
# Instagram cobre ~13% do topo e ~18% da base; no feed o título mora no terço de cima.
DESTINOS = {
    "story": ("2:3", "9:16", (1080, 1920), "topo",
              "Vertical composition for a phone story. Keep the main subject between 25% and 75% of the image height, "
              "keep the top 13% and bottom 18% calm and free of important detail, and keep the subject within the "
              "central 80% of the width (the sides will be cropped). "),
    "feed": ("2:3", "4:5", (1080, 1350), "topo",
             "Vertical composition for a social feed post; keep the subject within the central 85% of the height. "),
    "video": ("3:2", "16:9", (1920, 1080), "esquerda",
              "Wide cinematic 16:9 composition for a video frame, shallow depth of field; keep everything important "
              "within the central 80% of the height (top and bottom will be cropped). "),
    "reels-fundo": ("2:3", "9:16", (1080, 1920), "nenhum",
                    "Abstract background plate with no focal subject, soft gradients and subtle texture, low detail so "
                    "text and a person can sit on top of it. "),
    "camada": ("1:1", None, (1024, 1024), "nenhum",
               "A single isolated object, fully visible with margin on all sides, on a perfectly flat solid magenta "
               "(#FF00FF) background with no shadow, no gradient, no floor and no reflection. The object itself must "
               "contain no magenta or pink, and no visible text, letters or numbers. "),
}
ESPACOS = {
    "topo": "Leave the upper third as calm negative space for a headline. ",
    "base": "Leave the lower third as calm negative space for captions. ",
    "esquerda": "Place the subject on the right third and leave the left 40% as calm negative space for text. ",
    "direita": "Place the subject on the left third and leave the right 40% as calm negative space for text. ",
    "nenhum": "",
}

# Mesma regra de imagens-de-destaque/scripts/gerar_lote.py — mudar la, mudar aqui.
def estilo_foto():
    """Regras fixas de estilo (em inglês, para o gerador) montadas a partir do marca.json.
    marca.json pode trazer "estilo_imagem" (frase completa) para substituir a paleta automática."""
    m = marca()
    if m.get("estilo_imagem"):
        return m["estilo_imagem"].rstrip() + " "
    c = m["cores"]
    return ("Create an ultra-realistic photograph with rich full details and natural textures. "
            f"The predominant colors should be {c['secundaria']}, {c['primaria']} and {c['fundo']}, with accent touches of "
            f"{c['destaque']} and dramatic lighting. Avoid generic stock-photo backgrounds (flat gray or cyan-blue). "
            "Do not include illustrations, visible text, letters, numbers, "
            "screens, virtual or holographic elements. ")


def dimensao_png(dados):
    return struct.unpack(">II", dados[16:24])


def conferir_png(caminho, esperado):
    if not os.path.exists(caminho):
        return False, "arquivo nao foi criado"
    with open(caminho, "rb") as f:
        dados = f.read()
    if dados[:8] != b"\x89PNG\r\n\x1a\n":
        return False, "assinatura PNG invalida (pode ser JPEG renomeado)"
    if dados[-8:-4] != b"IEND":
        return False, "sem IEND (arquivo truncado)"
    if len(dados) < MIN_BYTES:
        return False, f"muito pequeno ({len(dados)} bytes)"
    w, h = dimensao_png(dados)
    if (w, h) != esperado:
        return True, f"{w}x{h} (pedido {esperado[0]}x{esperado[1]}: confira antes de usar), {len(dados) // 1024} KB"
    return True, f"{w}x{h}, {len(dados) // 1024} KB"


def recortar(origem, proporcao):
    with open(origem, "rb") as f:
        w, h = dimensao_png(f.read(24))
    pw, ph = RECORTES[proporcao]
    if w / h > pw / ph:
        nw, nh = int(h * pw / ph), h
    else:
        nw, nh = w, int(w * ph / pw)
    base, ext = os.path.splitext(origem)
    destino = f"{base}-{proporcao.replace(':', 'x')}{ext}"
    subprocess.run(["sips", "-c", str(nh), str(nw), origem, "--out", destino], capture_output=True, check=True)
    return destino, nw, nh


def finalizar(origem, destino_cfg):
    """Corta no formato do destino (centro), leva ao tamanho final com lanczos e devolve o caminho."""
    nome, recorte, (fw, fh), _, _ = destino_cfg
    base, ext = os.path.splitext(origem)
    final = f"{base}-{nome}{ext}"
    vf = []
    if recorte:
        pw, ph = RECORTES[recorte]
        vf.append(f"crop='min(iw,ih*{pw}/{ph})':'min(ih,iw*{ph}/{pw})'")
    vf.append(f"scale={fw}:{fh}:flags=lanczos")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", origem, "-vf", ",".join(vf), final], check=True)
    return final


def recortar_magenta(origem):
    """Chroma key do magenta → PNG com alfa; devolve (caminho, fração opaca)."""
    base, ext = os.path.splitext(origem)
    final = f"{base}-camada{ext}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", origem, "-vf",
                    "colorkey=0xFF00FF:0.32:0.08,despill=type=blue:mix=0.4,format=rgba", final], check=True)
    alfa = subprocess.run(["ffmpeg", "-v", "error", "-i", final, "-vf", "alphaextract,scale=64:64", "-f", "rawvideo",
                           "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    return final, sum(1 for b in alfa if b > 128) / max(1, len(alfa))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("--estilo", choices=["foto", "livre"], default="foto")
    ap.add_argument("--formato", choices=list(FORMATOS), default="3:2")
    ap.add_argument("--recorte", choices=list(RECORTES))
    ap.add_argument("--saida")
    ap.add_argument("--destino", choices=list(DESTINOS), help="story, feed, video, reels-fundo ou camada")
    ap.add_argument("--espaco", choices=list(ESPACOS), help="onde deixar espaço livre para texto (padrão do destino)")
    a = ap.parse_args()
    dcfg = None
    if a.destino:
        f, rec, tam, esp, clausula = DESTINOS[a.destino]
        a.formato, a.recorte = f, None
        dcfg = (a.destino, rec, tam, esp, clausula)
    cfg, raiz = config(), ativos_dir()
    if a.saida:
        destino = os.path.abspath(a.saida)
    else:
        slug = re.sub(r"[^a-z0-9]+", "-", a.prompt.lower())[:40].strip("-") or "imagem"
        destino = os.path.join(raiz, cfg["saida_ia"], f"{datetime.date.today():%Y-%m-%d}-{slug}.png")
    if os.path.exists(destino):
        sys.exit(f"ja existe: {destino} (apague para regerar)")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    w, h = FORMATOS[a.formato]
    prompt = (estilo_foto() if a.estilo == "foto" and a.destino != "camada" else "") + a.prompt
    if dcfg:
        prompt = dcfg[4] + ESPACOS[a.espaco or dcfg[3]] + prompt
    msg = (f"Call your image generation tool exactly once, passing the image description below VERBATIM, "
           f"character by character: do not summarize, translate, rewrite or add anything. Size {w}x{h}. Save it "
           f"as a PNG at this exact path: {destino}\nImage description: {prompt}\nDo not write any other file.")
    modelo = MODELO
    for tentativa in (1, 2):
        t0 = time.time()
        try:
            r = subprocess.run(["codex", "exec", "--skip-git-repo-check", "-m", modelo, "--sandbox", "workspace-write",
                                "--add-dir", os.path.dirname(destino), msg],
                               stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=TIMEOUT)
        except FileNotFoundError:
            sys.exit("comando `codex` nao encontrado no PATH (esperado em ~/.local/bin)")
        except subprocess.TimeoutExpired:
            sys.exit(f"timeout de {TIMEOUT}s")
        if os.path.exists(destino) and not gerada_agora(destino, t0):
            os.replace(destino, os.path.splitext(destino)[0] + ".copiada.png")
            print(f"{modelo} copiou uma imagem antiga em vez de gerar")
            if tentativa == 1:
                modelo = RESERVA
                continue
            break
        if tentativa == 1 and os.path.exists(destino) and prompt_fiel(destino, prompt, t0) is False:
            os.replace(destino, os.path.splitext(destino)[0] + ".reescrito.png")
            print(f"{modelo} reescreveu o prompt; refazendo com {RESERVA}")
            modelo = RESERVA
            continue
        break
    ok, nota = conferir_png(destino, (w, h))
    if not ok:
        sys.stderr.write((r.stdout or "")[-800:] + (r.stderr or "")[-800:] + "\n")
        sys.exit(f"FALHOU: {nota}")
    print(f"OK  {destino}  ({nota})")
    if a.recorte:
        rec, rw, rh = recortar(destino, a.recorte)
        print(f"OK  {rec}  (recorte {a.recorte}, {rw}x{rh})")
    if dcfg:
        if a.destino == "camada":
            final, opaco = recortar_magenta(destino)
            aviso = "" if 0.05 < opaco < 0.85 else "  ATENÇÃO: recorte suspeito, confira o fundo"
            print(f"OK  {final}  (PNG transparente, {opaco:.0%} opaco){aviso}")
        else:
            final = finalizar(destino, dcfg)
            print(f"OK  {final}  ({a.destino}, {dcfg[2][0]}x{dcfg[2][1]})")
        import json
        with open(os.path.splitext(final)[0] + ".json", "w", encoding="utf-8") as fj:
            json.dump({"destino": a.destino, "espaco": a.espaco or dcfg[3], "modelo": modelo, "data": str(datetime.date.today()),
                       "pedido": a.prompt, "prompt_enviado": prompt, "gerado": os.path.basename(destino),
                       "final": os.path.basename(final)}, fj, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
