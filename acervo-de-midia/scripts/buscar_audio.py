#!/usr/bin/env python3
"""Trilha e efeito sonoro de licença livre, com rodízio: cada uso pede faixa nova.

  local:   python3 buscar_audio.py local [--max 10]
  buscar:  python3 buscar_audio.py buscar "termo" [--tipo musica|sfx] [--fonte openverse|commons]
               [--min 20] [--max-seg 600] [--sem-atribuicao] [--n 6]
  baixar:  python3 buscar_audio.py baixar URL --id ID --fonte F --autor "..." --licenca L \
               --atribuicao "texto de crédito" --pagina URL --confirmo
  usar:    python3 buscar_audio.py usar --arquivo CAMINHO_RELATIVO --projeto "nome do vídeo" \
               [--gancho "fórmula"] [--tese "tese em uma frase"]
  historico: python3 buscar_audio.py historico [--n 10]   (últimos vídeos: trilha, gancho, tese)

Rodízio: `buscar` e `local` descartam toda faixa já registrada em registro-de-uso.jsonl
(por id ou URL) e ordenam o acervo local da menos usada para a mais usada.
Licenças aceitas: CC0, domínio público (PDM) e CC BY. Ficam de fora NC (não comercial),
ND (derivação — sincronizar com vídeo é derivação) e SA (obriga a licenciar o vídeo igual).
`baixar` só roda com --confirmo, depois de o usuário aprovar aquele arquivo (guardrails),
e grava a licença ao lado do arquivo e uma linha em registro-fontes.jsonl.
Openverse indexa Freesound, Jamendo e Wikimedia Commons; não pede chave (limite anônimo diário).
"""
import argparse
import datetime
import json
import os
import random
import re
import shutil
import sys
import urllib.parse
import urllib.request

from _comum import ativos_dir, config, user_agent

sys.dont_write_bytecode = True
UA = {"User-Agent": user_agent()}
PASTA_AUDIO = config().get("audio", "marca/audio")
PASTA_BANCO = PASTA_AUDIO + "/banco-publico"
USO = PASTA_AUDIO + "/registro-de-uso.jsonl"
EXT = (".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac")
LIC_OK = {"cc0", "pdm", "by"}
LIC_SEM_CREDITO = {"cc0", "pdm"}


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)


def ler_jsonl(caminho):
    if not os.path.exists(caminho):
        return []
    with open(caminho, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def usados(raiz):
    """ids, URLs e arquivos já usados em algum vídeo."""
    chaves = set()
    for r in ler_jsonl(os.path.join(raiz, USO)):
        for k in ("id", "url", "arquivo"):
            if r.get(k):
                chaves.add(str(r[k]))
    return chaves


def credito_openverse(r):
    if r.get("attribution"):
        return r["attribution"]
    return f"\"{r.get('title')}\" por {r.get('creator') or '?'} — licença {r.get('license', '?').upper()}"


def buscar_openverse(termo, tipo, n_pag):
    # sfx: o Openverse não rotula categoria no Freesound; filtra-se pela fonte
    filtro = "&source=freesound" if tipo == "sfx" else "&category=music"
    base = ("https://api.openverse.org/v1/audio/?license_type=commercial,modification"
            f"{filtro}&page_size=20&q={urllib.parse.quote(termo)}")
    total = get_json(base).get("result_count", 0)
    paginas = max(1, min(5, -(-total // 20)))
    pag = random.randint(1, paginas) if n_pag else 1  # página sorteada: o refresh
    for r in get_json(f"{base}&page={pag}").get("results", []):
        yield {"fonte": "openverse/" + r.get("source", "?"), "id": r["id"], "titulo": r.get("title", "?"),
               "autor": r.get("creator") or "?", "licenca": r.get("license", "?"),
               "seg": (r.get("duration") or 0) // 1000, "url": r["url"],
               "pagina": r.get("foreign_landing_url", ""), "credito": credito_openverse(r)}


def buscar_commons(termo, tipo, n_pag):
    q = urllib.parse.quote(f"{termo} filetype:audio")
    url = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6"
           f"&gsrlimit=20&gsroffset={random.randint(0, 40) if n_pag else 0}&gsrsearch={q}"
           "&prop=imageinfo&iiprop=url|extmetadata|mime")
    for p in get_json(url).get("query", {}).get("pages", {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        if not str(ii.get("mime", "")).startswith("audio"):
            continue
        if p["title"].startswith("File:LL-"):  # gravação de pronúncia (Lingua Libre), não é trilha
            continue
        meta = ii.get("extmetadata", {})
        lic = meta.get("LicenseShortName", {}).get("value", "?").lower().replace("cc ", "").split(" ")[0]
        autor = re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value", "?"))
        yield {"fonte": "commons", "id": p["title"], "titulo": p["title"], "autor": autor, "licenca": lic,
               "seg": 0, "url": ii.get("url"), "pagina": ii.get("descriptionurl", ""),
               "credito": f"{p['title']} — {autor} — {meta.get('LicenseShortName', {}).get('value', '?')} (Wikimedia Commons)"}


FONTES = {"openverse": buscar_openverse, "commons": buscar_commons}


def cmd_local(a, raiz):
    uso = ler_jsonl(os.path.join(raiz, USO))
    ultimo, contagem = {}, {}
    for r in uso:
        k = r.get("arquivo")
        contagem[k] = contagem.get(k, 0) + 1
        ultimo[k] = max(ultimo.get(k, ""), r.get("data", ""))
    linhas = []
    for dp, _, fs in os.walk(os.path.join(raiz, PASTA_AUDIO)):
        for fn in fs:
            if fn.lower().endswith(EXT):
                rel = os.path.relpath(os.path.join(dp, fn), raiz)
                base = os.path.splitext(os.path.join(dp, fn))[0]
                ident = re.findall(r"\d{4,}", fn)  # id numérico da faixa (ex.: risk-136788)
                tem_lic = any(os.path.exists(base + s) for s in ("-license.txt", ".license.txt")) or \
                    any(f.endswith("license.txt") and f != fn and ident and ident[-1] in f for f in fs) or \
                    os.path.exists(os.path.join(dp, "LICENCA-DA-PASTA.txt"))  # pasta inteira coberta (ex.: SFX sintetizados pelo acervo)
                linhas.append((contagem.get(rel, 0), ultimo.get(rel, ""), rel, tem_lic))
    linhas.sort()
    for c, u, rel, lic in linhas[:a.max]:
        aviso = "" if lic else "  ⚠ SEM licença arquivada — não usar em vídeo publicado"
        print(f"{c} uso(s) · último: {u or 'nunca'} · {rel}{aviso}")
    if not linhas:
        print("acervo local de áudio vazio — use `buscar`")


def cmd_buscar(a, raiz):
    ja = usados(raiz)
    out, vistos = [], set()
    caiu = {"licença (NC/ND/SA)": 0, "sem crédito pedido": 0, "duração": 0, "já usada": 0}
    for f in ([a.fonte] if a.fonte else list(FONTES)):
        try:
            for r in FONTES[f](a.termo, a.tipo, True):
                if r["licenca"] not in LIC_OK:
                    caiu["licença (NC/ND/SA)"] += 1
                    continue
                if a.sem_atribuicao and r["licenca"] not in LIC_SEM_CREDITO:
                    caiu["sem crédito pedido"] += 1
                    continue
                if a.tipo == "musica" and r["seg"] and not (a.min <= r["seg"] <= a.max_seg):
                    caiu["duração"] += 1
                    continue
                if a.tipo == "sfx" and r["seg"] > 20:  # efeito é curto; trilha longa não é efeito
                    caiu["duração"] += 1
                    continue
                if r["id"] in ja or r["url"] in ja or r["url"] in vistos:
                    caiu["já usada"] += 1
                    continue
                vistos.add(r["url"])
                out.append(r)
        except Exception as e:  # uma fonte fora do ar não derruba a busca
            print(f"aviso: fonte {f} falhou ({e})", file=sys.stderr)
    random.shuffle(out)
    if not out:
        motivo = ", ".join(f"{k}: {v}" for k, v in caiu.items() if v) or "a busca não trouxe nada"
        sys.exit(f"nenhum candidato novo ({motivo}). Se caiu muito por licença, troque o termo; "
                 "por duração, use --max-seg maior (trilha longa se corta); senão rode de novo")
    for r in out[:a.n]:
        cred = "sem crédito" if r["licenca"] in LIC_SEM_CREDITO else "EXIGE CRÉDITO"
        dur = f"{r['seg']}s" if r["seg"] else "?"
        print(f"[{r['fonte']}] {r['titulo'][:60]} | {dur} | {r['licenca'].upper()} ({cred}) | {r['autor'][:30]}\n"
              f"    id: {r['id']}\n    arquivo: {r['url']}\n    pagina:  {r['pagina']}\n    crédito: {r['credito']}")


def cmd_baixar(a, raiz):
    if not a.confirmo:
        sys.exit("recusado: baixar exige --confirmo, depois de o usuario aprovar este arquivo")
    if a.licenca.lower() not in LIC_OK:
        sys.exit(f"recusado: licenca {a.licenca!r} fora de {sorted(LIC_OK)}")
    pasta = os.path.join(raiz, PASTA_BANCO)
    os.makedirs(pasta, exist_ok=True)
    nome = re.sub(r"[^\w.\-]+", "_", f"{a.fonte.split('/')[0]}-{a.id}")[:80]
    req = urllib.request.Request(a.url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        tipo = r.headers.get("Content-Type", "")
        ext = ".wav" if "wav" in tipo else ".ogg" if "ogg" in tipo else ".mp3"
        destino = os.path.join(pasta, nome + ext)
        if os.path.exists(destino):
            sys.exit(f"ja existe: {destino}")
        with open(destino, "wb") as f:
            shutil.copyfileobj(r, f)
    with open(os.path.splitext(destino)[0] + "-license.txt", "w", encoding="utf-8") as f:
        f.write(f"{a.atribuicao}\nlicença: {a.licenca}\nfonte: {a.fonte}\npágina: {a.pagina}\nautor: {a.autor}\n"
                f"baixado em: {datetime.date.today().isoformat()}\n")
    reg = {"data": datetime.date.today().isoformat(), "arquivo": os.path.relpath(destino, raiz), "id": a.id,
           "url": a.url, "pagina": a.pagina, "fonte": a.fonte, "autor": a.autor, "licenca": a.licenca,
           "atribuicao": a.atribuicao}
    with open(os.path.join(pasta, "registro-fontes.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(reg, ensure_ascii=False) + "\n")
    print(f"OK  {destino}  ({os.path.getsize(destino) // 1024} KB)")
    if a.licenca.lower() == "by":
        print(f"CRÉDITO OBRIGATÓRIO no vídeo ou na descrição: {a.atribuicao}")


def cmd_usar(a, raiz):
    reg = {"data": datetime.date.today().isoformat(), "arquivo": a.arquivo, "projeto": a.projeto}
    if a.gancho:
        reg["gancho"] = a.gancho
    if a.tese:
        reg["tese"] = a.tese
    if a.id:
        reg["id"] = a.id
    for r in ler_jsonl(os.path.join(raiz, PASTA_BANCO, "registro-fontes.jsonl")):
        if r.get("arquivo") == a.arquivo:
            reg.update(id=r.get("id"), url=r.get("url"), licenca=r.get("licenca"), atribuicao=r.get("atribuicao"))
    with open(os.path.join(raiz, USO), "a", encoding="utf-8") as f:
        f.write(json.dumps(reg, ensure_ascii=False) + "\n")
    print(f"registrado uso: {a.arquivo} em «{a.projeto}»")
    if reg.get("licenca", "").lower() == "by":
        print(f"lembrete — crédito obrigatório: {reg.get('atribuicao')}")


def cmd_historico(a, raiz):
    regs = ler_jsonl(os.path.join(raiz, USO))[-a.n:]
    if not regs:
        print("nenhum vídeo registrado ainda")
    for r in reversed(regs):
        print(f"{r.get('data')} · {r.get('projeto')} · gancho: {r.get('gancho', '?')} · trilha: {r.get('arquivo')}"
              + (f"\n    tese: {r['tese']}" if r.get("tese") else ""))


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("local")
    s.add_argument("--max", type=int, default=10)
    s = sp.add_parser("buscar")
    s.add_argument("termo")
    s.add_argument("--tipo", choices=["musica", "sfx"], default="musica")
    s.add_argument("--fonte", choices=list(FONTES))
    s.add_argument("--min", type=int, default=20)
    s.add_argument("--max-seg", type=int, default=600)
    s.add_argument("--sem-atribuicao", action="store_true")
    s.add_argument("--n", type=int, default=6)
    s = sp.add_parser("baixar")
    s.add_argument("url")
    s.add_argument("--id", required=True)
    s.add_argument("--fonte", required=True)
    s.add_argument("--autor", default="?")
    s.add_argument("--licenca", required=True)
    s.add_argument("--atribuicao", default="")
    s.add_argument("--pagina", default="")
    s.add_argument("--confirmo", action="store_true")
    s = sp.add_parser("usar")
    s.add_argument("--arquivo", required=True)
    s.add_argument("--projeto", required=True)
    s.add_argument("--id")
    s.add_argument("--gancho")
    s.add_argument("--tese")
    s = sp.add_parser("historico")
    s.add_argument("--n", type=int, default=10)
    a = ap.parse_args()
    {"local": cmd_local, "buscar": cmd_buscar, "baixar": cmd_baixar, "usar": cmd_usar,
     "historico": cmd_historico}[a.cmd](a, ativos_dir())


if __name__ == "__main__":
    main()
