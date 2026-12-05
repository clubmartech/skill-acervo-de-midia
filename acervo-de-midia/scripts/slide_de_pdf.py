#!/usr/bin/env python3
"""Extrai páginas de uma apresentação nativa (PDF exportado do Google Slides) como PNG nítido.

  listar:   python3 slide_de_pdf.py listar [termo]
  extrair:  python3 slide_de_pdf.py extrair "Boas Vindas" --paginas 5,9,11 --saida pasta [--dpi 100]

Slide nativo é melhor que print de vídeo: resolução cheia, sem a webcam, sem compressão.
100 dpi num slide de 1440x810 pt dá 2000x1125 px. Precisa de `pdftoppm` (brew install poppler).
"""
import argparse
import os
import shutil
import subprocess
import sys

from _comum import ativos_dir, config

os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")  # poppler do Homebrew

PASTA = config().get("apresentacoes", "apresentacoes")


def pdfs(termo=None):
    base = os.path.join(ativos_dir(), PASTA)
    achados = [f for f in sorted(os.listdir(base)) if f.lower().endswith(".pdf") and (not termo or termo.lower() in f.lower())]
    return base, achados


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("listar").add_argument("termo", nargs="?")
    e = sp.add_parser("extrair")
    e.add_argument("termo")
    e.add_argument("--paginas", required=True, help="ex.: 5,9,11")
    e.add_argument("--saida", required=True)
    e.add_argument("--dpi", type=int, default=100)
    a = ap.parse_args()
    base, achados = pdfs(a.termo)
    if a.cmd == "listar":
        for f in achados:
            info = subprocess.run(["pdfinfo", os.path.join(base, f)], capture_output=True, text=True).stdout
            pg = next((l.split()[-1] for l in info.splitlines() if l.startswith("Pages")), "?")
            print(f"{pg:>4} páginas  {f}")
        return
    if not shutil.which("pdftoppm"):
        sys.exit("pdftoppm nao encontrado: brew install poppler")
    if len(achados) != 1:
        sys.exit(f"termo '{a.termo}' casou {len(achados)} PDF(s); seja mais especifico:\n  " + "\n  ".join(achados))
    os.makedirs(a.saida, exist_ok=True)
    nome = os.path.splitext(achados[0])[0]
    slug = "".join(c if c.isalnum() else "-" for c in nome.lower()).strip("-")
    for p in a.paginas.split(","):
        saida = os.path.join(a.saida, f"{slug}-p{int(p):02d}")
        subprocess.run(["pdftoppm", "-r", str(a.dpi), "-png", "-singlefile", "-f", p, "-l", p,
                        os.path.join(base, achados[0]), saida], check=True)
        print("OK ", saida + ".png")


if __name__ == "__main__":
    main()
