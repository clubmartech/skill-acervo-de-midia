#!/usr/bin/env python3
"""Busca emoji e bandeira pelo catálogo (nome e palavras-chave em português), não pelo nome do arquivo.

Uso:  python3 buscar_emoji_bandeira.py "termo" [outro termo] [--tipo emoji|bandeira] [--grupo g20|brics|mercosul|cplp-lusofonos|...] [--max 30]
Todos os termos precisam aparecer (sem acento, sem maiúscula). Bandeira também casa por código (BR, SP), continente e grupo.
"""
import argparse
import json
import os
import unicodedata

from _comum import ativos_dir, config


def norm(s):
    return "".join(c for c in unicodedata.normalize("NFD", str(s).lower()) if unicodedata.category(c) != "Mn")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("termos", nargs="*")
    ap.add_argument("--tipo", choices=["emoji", "bandeira"])
    ap.add_argument("--grupo")
    ap.add_argument("--max", type=int, default=30)
    a = ap.parse_args()
    raiz = ativos_dir()
    cfg = config()
    termos = [norm(t) for t in a.termos]
    achou = 0

    def mostra(linha):
        nonlocal achou
        achou += 1
        if achou <= a.max:
            print(linha)

    if a.tipo in (None, "emoji") and not a.grupo:
        pasta = cfg.get("emojis", "midia/emojis")
        for e in json.load(open(os.path.join(raiz, pasta, "emojis.json"), encoding="utf-8")):
            alvo = norm(" ".join([e["nome_pt"], e["nome_en"], e["subgrupo"], e["shortcode"], *e["palavras_chave_pt"]]))
            if termos and all(t in alvo for t in termos):
                mostra(f"[emoji] {e['emoji']}  {e['nome_pt']}  → {pasta}/{e['arquivo']}")
    if a.tipo in (None, "bandeira"):
        pasta = cfg.get("bandeiras", "midia/bandeiras")
        for b in json.load(open(os.path.join(raiz, pasta, "bandeiras.json"), encoding="utf-8")):
            if a.grupo and a.grupo not in b.get("grupos", []):
                continue
            alvo = norm(" ".join([b["codigo"], b["nome_pt"], b.get("nome_en", ""), b.get("continente", ""), b.get("regiao", ""), " ".join(b.get("grupos", []))]))
            if all(t in alvo for t in termos):
                arq = b.get("arquivo_4x3") or b["arquivo"]
                mostra(f"[bandeira] {b['nome_pt']} ({b['codigo']})  → {pasta}/{arq}")
    print(f"-- {achou} resultado(s)" + (f", mostrando {a.max}" if achou > a.max else ""))


if __name__ == "__main__":
    main()
