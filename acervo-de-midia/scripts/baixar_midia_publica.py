#!/usr/bin/env python3
"""Busca e baixa foto/vídeo de bancos públicos de licença livre.

  buscar:  python3 baixar_midia_publica.py buscar "termo" [--fonte commons|pexels|pixabay|nasa|filmes-arquivo|openverse]
               [--video] [--max 8]
  baixar:  python3 baixar_midia_publica.py baixar URL --fonte F --autor "..." --licenca "..." --pagina URL \
               --confirmo [--ss 00:00:03 --t 5]

`baixar` só roda com --confirmo, e só depois de o usuário aprovar aquele arquivo (guardrails).
Cada download grava uma linha em registro-fontes.jsonl (URL, autor, licença, data).
Pexels e Pixabay precisam de chave (variável de ambiente ou Keychain; veja references/contexto-do-projeto.md).
--ss/--t cortam um trecho do vídeo com ffmpeg e apagam o inteiro (--manter-original guarda).
Licença NC, ND, SA ou desconhecida é recusada; CC BY baixa e avisa que exige crédito na peça.
NASA, filmes de arquivo (Archive.org) e Openverse não pedem chave; ficam fora da ordem padrão e entram
com --fonte, quando o tema pede acervo histórico, científico ou espacial
(references/acervos-dominio-publico.md).
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

from _comum import ativos_dir, chave_api, config, keychain_nome, user_agent

# Contato genérico (URL do site), aceito pela política de User-Agent do Commons. Nada pessoal aqui;
# quem precisar de outro contato define ACERVO_UA no próprio ambiente.
UA = {"User-Agent": user_agent()}
UA_GENERICO = UA


def classificar_licenca(lic):
    """ok = livre para uso comercial; credito = pode, com autor e licenca na peca; bloqueada = nao use."""
    l = (lic or "").lower().replace("-", " ")
    if not l or l == "?":
        return "bloqueada"
    if any(t in l for t in (" nc", "noncommercial", " nd", "noderiv", " sa", "sharealike")):
        return "bloqueada"
    if any(t in l for t in ("cc0", "public domain", "pd ", "domínio público", "pexels license", "pixabay",
                            "nasa media usage")) or l.startswith("pd"):
        return "ok"
    if l.startswith("cc by"):
        return "credito"
    return "bloqueada"


def tamanho_kb(url):
    try:
        req = urllib.request.Request(url, method="HEAD", headers=UA_GENERICO)
        with urllib.request.urlopen(req, timeout=15) as r:
            return int(r.headers.get("Content-Length") or 0) // 1024
    except Exception:
        return 0


def get_json(url, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def buscar_commons(q, video, n):
    tipo = "video" if video else "bitmap"
    url = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6"
           f"&gsrlimit={n}&gsrsearch={urllib.parse.quote(q + ' filetype:' + tipo)}"
           "&prop=imageinfo&iiprop=url|size|extmetadata|mime|metadata&iiurlwidth=640")
    pags = get_json(url).get("query", {}).get("pages", {})
    for p in sorted(pags.values(), key=lambda x: x.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = meta.get("LicenseShortName", {}).get("value", "?")
        autor = re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value", "?"))
        yield {"fonte": "commons", "titulo": p["title"], "url": ii.get("url"), "pagina": ii.get("descriptionurl"),
               "autor": autor, "licenca": lic, "dim": f"{ii.get('width')}x{ii.get('height')}",
               "kb": (ii.get("size") or 0) // 1024,
               "previa": ii.get("thumburl") or "", "video_previa": ii.get("url") if video else "",
               "duracao": _duracao_commons(ii)}


def _duracao_commons(ii):
    for m in ii.get("metadata") or []:
        if m.get("name") in ("playtime_seconds", "length"):
            try:
                return round(float(m.get("value")), 1)
            except (TypeError, ValueError):
                return None
    return None


def buscar_pexels(q, video, n):
    k = chave_api(keychain_nome("pexels-api-key"), "PEXELS_API_KEY")
    if not k:
        sys.exit(f"sem chave do Pexels (defina PEXELS_API_KEY ou o item '{keychain_nome('pexels-api-key')}' no Keychain)")
    base = "https://api.pexels.com/videos/search" if video else "https://api.pexels.com/v1/search"
    d = get_json(f"{base}?query={urllib.parse.quote(q)}&per_page={n}", {"Authorization": k})
    for it in d.get("videos" if video else "photos", []):
        if video:
            arqs = sorted(it["video_files"], key=lambda f: f.get("width") or 0, reverse=True)
            arq = next((f for f in arqs if (f.get("width") or 0) <= 1920), arqs[0])
            url, dim = arq["link"], f"{arq.get('width')}x{arq.get('height')} {it.get('duration')}s"
            autor = it["user"]["name"]
            menor = min(arqs, key=lambda f: f.get("width") or 10 ** 6)
            previa, vprev, dur = it.get("image", ""), menor.get("link", ""), it.get("duration")
        else:
            url, dim, autor = it["src"]["original"], f"{it['width']}x{it['height']}", it["photographer"]
            previa, vprev, dur = it["src"].get("medium", ""), "", None
        yield {"fonte": "pexels", "titulo": str(it["id"]), "url": url, "pagina": it["url"], "autor": autor,
               "licenca": "Pexels License", "dim": dim, "kb": 0, "previa": previa, "video_previa": vprev,
               "duracao": dur}


def buscar_pixabay(q, video, n):
    k = chave_api(keychain_nome("pixabay-api-key"), "PIXABAY_API_KEY")
    if not k:
        sys.exit(f"sem chave do Pixabay (defina PIXABAY_API_KEY ou o item '{keychain_nome('pixabay-api-key')}' no Keychain)")
    base = "https://pixabay.com/api/videos/" if video else "https://pixabay.com/api/"
    d = get_json(f"{base}?key={k}&q={urllib.parse.quote(q)}&per_page={max(n, 3)}")
    for it in d.get("hits", [])[:n]:
        if video:
            v = it["videos"].get("large") or it["videos"]["medium"]
            url, dim = v["url"], f"{v['width']}x{v['height']} {it.get('duration')}s"
            tiny = it["videos"].get("tiny") or it["videos"].get("small") or v
            previa, vprev, dur = tiny.get("thumbnail") or v.get("thumbnail", ""), tiny.get("url", ""), it.get("duration")
        else:
            url, dim = it.get("largeImageURL"), f"{it.get('imageWidth')}x{it.get('imageHeight')}"
            previa, vprev, dur = it.get("webformatURL", ""), "", None
        yield {"fonte": "pixabay", "titulo": str(it["id"]), "url": url, "pagina": it["pageURL"], "autor": it["user"],
               "licenca": "Pixabay Content License", "dim": dim, "kb": 0, "previa": previa, "video_previa": vprev,
               "duracao": dur}


def buscar_nasa(q, video, n):
    """images-api.nasa.gov: sem chave. O arquivo vem do manifesto do item (~orig ou ~medium)."""
    d = get_json(f"https://images-api.nasa.gov/search?q={urllib.parse.quote(q)}"
                 f"&media_type={'video' if video else 'image'}&page_size={n}", UA_GENERICO)
    for it in d.get("collection", {}).get("items", [])[:n]:
        meta = (it.get("data") or [{}])[0]
        try:
            arqs = get_json(it["href"], UA_GENERICO)
        except Exception:
            continue
        ext = ".mp4" if video else ".jpg"
        pref = ("~medium", "~orig", "~mobile") if video else ("~orig", "~large", "~medium")
        url = next((a for p in pref for a in arqs if p + ext in a), None)
        if not url:
            continue
        credito = meta.get("photographer") or meta.get("secondary_creator") or ""
        autor = credito or f"NASA {meta.get('center', '')}".strip()
        # O acervo da NASA guarda material de empresas e parceiros (ex.: crédito "Rocket Lab"): não é domínio público.
        terceiro = credito and "nasa" not in credito.lower()
        lic = "terceiro no acervo NASA (verificar direitos)" if terceiro else "NASA Media Usage Guidelines"
        yield {"fonte": "nasa", "titulo": meta.get("title", meta.get("nasa_id", "?")),
               "url": url.replace("http://", "https://"),
               "pagina": f"https://images.nasa.gov/details/{meta.get('nasa_id', '')}",
               "autor": autor, "licenca": lic, "dim": (meta.get("date_created") or "")[:10], "kb": 0,
               "previa": ((it.get("links") or [{}])[0].get("href") or "").replace("http://", "https://"),
               "video_previa": url.replace("http://", "https://") if video else "", "duracao": None}


# Identificador técnico da coleção no Archive.org; troque pela variável de ambiente se necessário.
COLECAO_FILMES_ARQUIVO = os.environ.get("ARCHIVE_COLECAO_FILMES", "")  # vazio = qualquer filme marcado como domínio público


def buscar_filmes_arquivo(q, video, n):
    """Archive.org, só a coleção curada de filmes de arquivo (filmes institucionais e educativos, domínio público pela coleção).
    Fora dela, a marca de domínio público é declarada por quem subiu o arquivo e não prova nada."""
    if not video:
        return
    filtro = f"collection:({COLECAO_FILMES_ARQUIVO})" if COLECAO_FILMES_ARQUIVO else "licenseurl:(*publicdomain*)"
    consulta = urllib.parse.quote(f"({q}) AND mediatype:(movies) AND {filtro}")
    d = get_json(f"https://archive.org/advancedsearch.php?q={consulta}&fl[]=identifier&fl[]=title&fl[]=year"
                 f"&rows={n}&output=json", UA_GENERICO)
    for doc in d.get("response", {}).get("docs", []):
        ident = doc["identifier"]
        try:
            arqs = get_json(f"https://archive.org/metadata/{ident}", UA_GENERICO).get("files", [])
        except Exception:
            continue
        mp4 = sorted((f for f in arqs if f.get("name", "").endswith(".mp4")), key=lambda f: int(f.get("size") or 0))
        if not mp4:
            continue
        f = mp4[0]
        yield {"fonte": "filmes-arquivo", "titulo": doc.get("title", ident),
               "url": f"https://archive.org/download/{ident}/{urllib.parse.quote(f['name'])}",
               "pagina": f"https://archive.org/details/{ident}", "autor": "coleção de filmes de arquivo (Archive.org)",
               "licenca": "Public domain (coleção de filmes de arquivo)", "dim": str(doc.get("year") or "ano ?"),
               "kb": int(f.get("size") or 0) // 1024, "previa": f"https://archive.org/services/img/{ident}",
               "video_previa": f"https://archive.org/download/{ident}/{urllib.parse.quote(f['name'])}",
               "duracao": _segundos(f.get("length"))}


def _segundos(v):
    """Archive.org devolve duração como '123.4' ou 'mm:ss'."""
    if not v:
        return None
    try:
        partes = [float(x) for x in str(v).split(":")]
    except ValueError:
        return None
    total = 0.0
    for p in partes:
        total = total * 60 + p
    return round(total, 1)


_OPENVERSE_LIC = {"cc0": "CC0", "pdm": "Public Domain Mark", "by": "CC BY"}


def buscar_openverse(q, video, n):
    """Openverse (Flickr, museus, Commons): só imagem; SA, NC e ND saem pelo classificador."""
    if video:
        return
    d = get_json(f"https://api.openverse.org/v1/images/?q={urllib.parse.quote(q)}"
                 f"&license_type=commercial,modification&page_size={n}", UA_GENERICO)
    for it in d.get("results", []):
        lic = it.get("license", "")
        nome = _OPENVERSE_LIC.get(lic, f"CC {lic.upper()}")
        yield {"fonte": "openverse", "titulo": it.get("title") or it.get("id"), "url": it.get("url"),
               "pagina": it.get("foreign_landing_url"), "autor": it.get("creator") or "?",
               "licenca": f"{nome} {it.get('license_version') or ''}".strip(),
               "dim": f"{it.get('width')}x{it.get('height')} via {it.get('source')}",
               "kb": (it.get("filesize") or 0) // 1024, "previa": it.get("thumbnail") or it.get("url"),
               "video_previa": "", "duracao": None}


FONTES = {"commons": buscar_commons, "pexels": buscar_pexels, "pixabay": buscar_pixabay,
          "nasa": buscar_nasa, "filmes-arquivo": buscar_filmes_arquivo, "openverse": buscar_openverse}
AVISOS = {
    "nasa": "NASA: sem logo/insígnia na peça e sem sugerir endosso; confira na página se o crédito é de terceiro.",
    "filmes-arquivo": "Filmes de arquivo: confira a página do item; pessoas identificáveis e marcas no filme não viram endosso.",
}


def fontes_padrao():
    """Pexels e Pixabay antes do Commons quando ha chave: o Commons traz mais ruido e mais BY-SA."""
    ordem = []
    if chave_api(keychain_nome("pexels-api-key"), "PEXELS_API_KEY"):
        ordem.append("pexels")
    if chave_api(keychain_nome("pixabay-api-key"), "PIXABAY_API_KEY"):
        ordem.append("pixabay")
    return ordem + ["commons"]


def cmd_buscar(a):
    fontes = [a.fonte] if a.fonte else fontes_padrao()
    for f in fontes:
        try:
            resultados = list(FONTES[f](a.termo, a.video, a.max))
        except urllib.error.HTTPError as e:
            dica = " (chave recusada: confira o valor no Keychain)" if e.code in (401, 403) else ""
            print(f"[{f}] erro HTTP {e.code}{dica} — seguindo para a proxima fonte", file=sys.stderr)
            continue
        except urllib.error.URLError as e:
            print(f"[{f}] sem conexao: {e.reason} — seguindo", file=sys.stderr)
            continue
        for r in resultados:
            uso = classificar_licenca(r["licenca"])
            if uso == "bloqueada" and not a.todas:
                continue
            kb = r["kb"] or tamanho_kb(r["url"])
            print(f"[{r['fonte']}] [{uso}] {r['titulo']} | {r['dim']} | {kb} KB | {r['licenca']} | {r['autor'][:40]}"
                  f"\n    arquivo: {r['url']}\n    pagina:  {r['pagina']}")


def cmd_baixar(a):
    if not a.confirmo:
        sys.exit("recusado: baixar exige --confirmo, depois de o usuario aprovar este arquivo")
    uso = classificar_licenca(a.licenca)
    if uso == "bloqueada" and not a.aceito_licenca:
        sys.exit(f"recusado: licenca '{a.licenca}' nao serve para uso comercial da marca (NC, ND, SA ou desconhecida). "
                 "So com decisao explicita do usuario: --aceito-licenca")
    raiz, cfg = ativos_dir(), config()
    pasta = os.path.join(raiz, cfg["saida_publico"])
    os.makedirs(pasta, exist_ok=True)
    nome = urllib.parse.unquote(os.path.basename(urllib.parse.urlparse(a.url).path)) or "arquivo"
    nome = re.sub(r"[^\w.\-]+", "_", nome)
    destino = os.path.join(pasta, f"{a.fonte}-{nome}")
    if os.path.exists(destino):
        sys.exit(f"ja existe: {destino}")
    req = urllib.request.Request(a.url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r, open(destino, "wb") as f:
        shutil.copyfileobj(r, f)
    final = destino
    if a.ss or a.t:
        base, ext = os.path.splitext(destino)
        final = f"{base}-trecho{ext if ext else '.mp4'}"
        cmd = ["ffmpeg", "-y", "-loglevel", "error"] + (["-ss", a.ss] if a.ss else []) + ["-i", destino] \
              + (["-t", str(a.t)] if a.t else []) + ["-c:v", "libx264", "-c:a", "aac", final]
        subprocess.run(cmd, check=True)
        if not a.manter_original:
            os.remove(destino)  # o drive nao precisa do video inteiro; a URL de origem fica no registro
    reg = {"data": datetime.date.today().isoformat(), "arquivo": os.path.relpath(final, raiz), "origem": a.url,
           "pagina": a.pagina, "fonte": a.fonte, "autor": a.autor, "licenca": a.licenca, "uso": uso,
           "credito_na_peca": f"{a.autor} / {a.licenca}" if uso == "credito" else ""}
    with open(os.path.join(pasta, "registro-fontes.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(reg, ensure_ascii=False) + "\n")
    print(f"OK  {final}  ({os.path.getsize(final) // 1024} KB) — registrado em registro-fontes.jsonl")
    if uso == "credito":
        print(f"ATENCAO: CC BY exige credito na peca: \"{a.autor} / {a.licenca}\"")
    if a.fonte in AVISOS:
        print(f"ATENCAO: {AVISOS[a.fonte]}")


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("buscar")
    b.add_argument("termo")
    b.add_argument("--fonte", choices=list(FONTES))
    b.add_argument("--video", action="store_true")
    b.add_argument("--max", type=int, default=8)
    b.add_argument("--todas", action="store_true", help="mostra tambem as de licenca bloqueada")
    d = sp.add_parser("baixar")
    d.add_argument("url")
    d.add_argument("--fonte", required=True, choices=list(FONTES))
    d.add_argument("--autor", default="?")
    d.add_argument("--licenca")
    d.add_argument("--pagina", default="")
    d.add_argument("--ss")
    d.add_argument("--t")
    d.add_argument("--confirmo", action="store_true")
    d.add_argument("--aceito-licenca", action="store_true")
    d.add_argument("--manter-original", action="store_true", help="com --ss/--t, guarda tambem o video inteiro")
    a = ap.parse_args()
    {"buscar": cmd_buscar, "baixar": cmd_baixar}[a.cmd](a)


if __name__ == "__main__":
    main()
