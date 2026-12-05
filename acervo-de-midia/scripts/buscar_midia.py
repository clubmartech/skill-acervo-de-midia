#!/usr/bin/env python3
"""Busca arquivos de mídia pelo nome nas pastas locais do acervo (ATIVOS_DIR; ver references/pastas.json).

Uso:  python3 buscar_midia.py "termo" [outro termo] [--tipo foto|imagem|icone|marca|video|audio|publico] [--max 40]
Todos os termos precisam aparecer no caminho (sem acento, sem maiúscula).
Nome de arquivo não é conteúdo: abra o candidato antes de afirmar que serve.
"""
import argparse
import os
import unicodedata

from _comum import ativos_dir, config


def norm(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("termos", nargs="+")
    ap.add_argument("--tipo")
    ap.add_argument("--max", type=int, default=40)
    a = ap.parse_args()
    cfg, raiz = config(), ativos_dir()
    tipos = [a.tipo] if a.tipo else list(cfg["pastas"])
    termos = [norm(t) for t in a.termos]
    achou = 0
    for tipo in tipos:
        for rel in cfg["pastas"].get(tipo, []):
            base = os.path.join(raiz, rel)
            for dp, dns, fns in os.walk(base):
                dns[:] = [d for d in dns if d not in cfg["ignorar"]]
                for fn in fns:
                    if fn in cfg["ignorar"]:
                        continue
                    caminho = os.path.join(dp, fn)
                    alvo = norm(os.path.relpath(caminho, raiz))
                    if all(t in alvo for t in termos):
                        achou += 1
                        if achou <= a.max:
                            kb = os.path.getsize(caminho) // 1024
                            print(f"[{tipo}] {os.path.relpath(caminho, raiz)}  ({kb} KB)")
    print(f"-- {achou} resultado(s)" + (f", mostrando {a.max}" if achou > a.max else ""))


if __name__ == "__main__":
    main()
