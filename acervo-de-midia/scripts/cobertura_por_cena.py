#!/usr/bin/env python3
"""Cobertura por cena: imagem de apoio (B-roll) para cada cena do roteiro, com prévia, aprovação humana,
corte no trecho escolhido e entrega pronta para a edição.

  1. iniciar   python3 cobertura_por_cena.py iniciar  --projeto PASTA [--cenas cenas.json] [--todas]
  2. (editar)  PASTA/cobertura/plano.json: escrever a `consulta` de cada cena (em inglês rende mais nos bancos)
  3. buscar    python3 cobertura_por_cena.py buscar   --projeto PASTA [--cena C03] [--fontes pexels,commons] [--max 8]
  4. painel    python3 cobertura_por_cena.py painel   --projeto PASTA         → PASTA/cobertura/painel.html
  5. (revisar) abrir o painel no navegador, escolher/recusar, marcar entrada e saída, baixar decisoes.json
  6. importar  python3 cobertura_por_cena.py importar --projeto PASTA decisoes.json
  7. baixar    python3 cobertura_por_cena.py baixar   --projeto PASTA          (lista o que vai baixar e para)
               python3 cobertura_por_cena.py baixar   --projeto PASTA --confirmo   (só depois do "sim" do responsável)
  8. exportar  python3 cobertura_por_cena.py exportar --projeto PASTA [--fps 30] → EDL, CSV, JSON e créditos
     status    python3 cobertura_por_cena.py status   --projeto PASTA          (onde parou e o próximo passo)

Regras (as mesmas da skill acervo-de-midia): busca só em bancos com licença livre para uso comercial; licença
NC, ND, SA ou desconhecida não entra como candidato; CC BY entra marcada "crédito na peça"; nada é baixado sem
escolha registrada no painel E --confirmo depois da aprovação do responsável; cada arquivo baixado vira uma linha em
registro-fontes.jsonl (no projeto e no Banco Público do acervo). O painel usa as miniaturas e prévias direto
das fontes, no navegador de quem revisa; nada vai para o drive antes do passo 7.

Entrada: `cenas.json` gerado por producao-de-video/scripts/roteiro_para_brief.py (padrão: PASTA/cenas.json).
Por padrão entram as cenas de tipo broll/cena/ilustracao ou com asset "banco"/"pendente"; --todas leva todas.
Saída em PASTA/cobertura/: plano.json, candidatos.json, painel.html, decisoes.json, entrega/CNN-nome/,
registro-fontes.jsonl, creditos.md, cobertura.edl, cobertura.csv, cobertura-hyperframes.json.
Só biblioteca padrão + ffmpeg/ffprobe.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import baixar_midia_publica as bmp  # noqa: E402  (FONTES, classificar_licenca, fontes_padrao, UA)
from _comum import ativos_dir, config  # noqa: E402

TIPOS_APOIO = {"broll", "cena", "ilustracao"}
FORMATOS = {"16x9": (1920, 1080), "9x16": (1080, 1920), "1x1": (1080, 1080), "4x5": (1080, 1350)}
EXT_VIDEO = (".mp4", ".mov", ".webm", ".ogv", ".m4v", ".mkv")


# ---------- utilidades ----------

def pasta_cob(projeto):
    return os.path.join(os.path.abspath(projeto), "cobertura")


def ler(caminho, padrao=None):
    if not os.path.exists(caminho):
        return padrao
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def gravar(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    tmp = caminho + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    os.replace(tmp, caminho)


def slug(txt, n=32):
    t = unicodedata.normalize("NFKD", txt or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:n] or "cena"


def id_candidato(fonte, url):
    return hashlib.sha1(f"{fonte}|{url}".encode()).hexdigest()[:10]


def tc(seg, fps):
    q = int(round(seg * fps))
    h, q = divmod(q, 3600 * fps)
    m, q = divmod(q, 60 * fps)
    s, f = divmod(q, fps)
    return f"{h:02d}:{m:02d}:{s:02d}:{f:02d}"


def fmt(seg):
    return f"{int(seg // 60)}:{seg % 60:04.1f}"


def duracao_midia(arq):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                            "default=nw=1:nk=1", arq], capture_output=True, text=True, timeout=60)
        return float(r.stdout.strip())
    except (ValueError, subprocess.SubprocessError, FileNotFoundError):
        return None


def eh_video(url):
    return urllib.parse.urlparse(url or "").path.lower().endswith(EXT_VIDEO)


# ---------- 1. iniciar ----------

def cmd_iniciar(a):
    cob = pasta_cob(a.projeto)
    destino = os.path.join(cob, "plano.json")
    if os.path.exists(destino) and not a.refazer:
        sys.exit(f"já existe {destino} — edite-o ou use --refazer (perde as consultas escritas)")
    origem = a.cenas or os.path.join(a.projeto, "cenas.json")
    dados = ler(origem)
    if not dados or not dados.get("cenas"):
        sys.exit(f"sem cenas em {origem}: gere com producao-de-video/scripts/roteiro_para_brief.py")
    cenas = []
    for c in dados["cenas"]:
        tipo = (c.get("tipo") or "").split(":")[0]
        asset = (c.get("asset") or "").lower()
        if not (a.todas or tipo in TIPOS_APOIO or "banco" in asset or "pendente" in asset):
            continue
        ini, fim = c.get("inicio"), c.get("fim")
        if ini is None or fim is None:
            sys.exit(f"{c.get('id')}: cena sem início/fim normalizados — rode roteiro_para_brief.py antes")
        cenas.append({"id": c["id"], "inicio": ini, "fim": fim, "fala": c.get("fala", ""),
                      "visual": c.get("visual", ""), "consulta": "", "midia": "video", "fontes": []})
    if not cenas:
        sys.exit("nenhuma cena de apoio (tipo broll/cena/ilustracao ou asset banco/pendente). Use --todas.")
    gravar(destino, {"origem": os.path.abspath(origem), "formato": a.formato, "cenas": cenas})
    print(f"→ {destino}: {len(cenas)} cena(s). Escreva a `consulta` de cada uma (curta, concreta, em inglês),")
    print("  `midia` video|foto e, se quiser, `fontes` (ex.: [\"nasa\"]). Depois: buscar.")


# ---------- 3. buscar ----------

def cmd_buscar(a):
    cob = pasta_cob(a.projeto)
    plano = ler(os.path.join(cob, "plano.json"))
    if not plano:
        sys.exit("sem plano.json: rode iniciar")
    cand = ler(os.path.join(cob, "candidatos.json"), {})
    alvo = [c for c in plano["cenas"] if not a.cena or c["id"] == a.cena]
    if not alvo:
        sys.exit(f"cena {a.cena} não está no plano")
    total = 0
    for c in alvo:
        consulta = (c.get("consulta") or "").strip()
        if not consulta:
            print(f"{c['id']}: sem consulta no plano — pulando")
            continue
        fontes = (a.fontes.split(",") if a.fontes else None) or c.get("fontes") or bmp.fontes_padrao()
        video = c.get("midia", "video") != "foto"
        achados = {x["cid"]: x for x in cand.get(c["id"], [])} if not a.substituir else {}
        for f in fontes:
            if f not in bmp.FONTES:
                print(f"  fonte desconhecida: {f}")
                continue
            try:
                for r in bmp.FONTES[f](consulta, video, a.max):
                    uso = bmp.classificar_licenca(r["licenca"])
                    if uso == "bloqueada":
                        continue
                    cid = id_candidato(r["fonte"], r["url"])
                    r.update({"cid": cid, "uso": uso, "consulta": consulta,
                              "video": eh_video(r["url"]) or (video and f in ("pexels", "pixabay"))})
                    achados.setdefault(cid, r)
            except urllib.error.HTTPError as e:
                print(f"  [{f}] HTTP {e.code} — seguindo", file=sys.stderr)
            except urllib.error.URLError as e:
                print(f"  [{f}] sem conexão: {e.reason} — seguindo", file=sys.stderr)
            except SystemExit as e:  # fonte sem chave
                print(f"  [{f}] {e} — seguindo", file=sys.stderr)
        cand[c["id"]] = list(achados.values())
        total += len(achados)
        print(f"{c['id']} '{consulta}': {len(achados)} candidato(s) ({', '.join(fontes)})")
    gravar(os.path.join(cob, "candidatos.json"), cand)
    print(f"→ candidatos.json ({total}). Próximo: painel")


# ---------- 4. painel ----------

def cmd_painel(a):
    cob = pasta_cob(a.projeto)
    plano = ler(os.path.join(cob, "plano.json"))
    cand = ler(os.path.join(cob, "candidatos.json"), {})
    if not plano:
        sys.exit("sem plano.json: rode iniciar")
    dec = ler(os.path.join(cob, "decisoes.json"), {"cenas": {}})
    dados = {"projeto": os.path.basename(os.path.abspath(a.projeto)), "gerado": datetime.datetime.now().isoformat(timespec="seconds"),
             "formato": plano.get("formato", "16x9"), "cenas": plano["cenas"], "candidatos": cand,
             "decisoes": dec.get("cenas", {})}
    with open(os.path.join(AQUI, "painel_cobertura.html"), encoding="utf-8") as f:
        modelo = f.read()
    blob = json.dumps(dados, ensure_ascii=False).replace("</", "<\\/")
    html = modelo.replace("/*__DADOS__*/null", blob)
    destino = os.path.join(cob, "painel.html")
    with open(destino, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"→ {destino}\n  Abra no navegador, decida cada cena e clique em 'Baixar decisões'. Depois: importar")


# ---------- 6. importar ----------

def cmd_importar(a):
    cob = pasta_cob(a.projeto)
    plano = ler(os.path.join(cob, "plano.json"))
    cand = ler(os.path.join(cob, "candidatos.json"), {})
    novo = ler(a.arquivo)
    if not plano or novo is None:
        sys.exit("faltam plano.json ou o arquivo de decisões")
    ids = {c["id"]: c for c in plano["cenas"]}
    atual = ler(os.path.join(cob, "decisoes.json"), {"cenas": {}, "historico": []})
    problemas, aplicadas = [], 0
    for cena, d in (novo.get("cenas") or {}).items():
        if cena not in ids:
            problemas.append(f"{cena}: cena fora do plano — ignorada")
            continue
        validos = {x["cid"] for x in cand.get(cena, [])}
        if d.get("escolha") and d["escolha"] not in validos:
            problemas.append(f"{cena}: candidato {d['escolha']} não está em candidatos.json — ignorada")
            continue
        if any(r not in validos for r in d.get("recusados", [])):
            d["recusados"] = [r for r in d.get("recusados", []) if r in validos]
        try:
            ent = None if d.get("entrada") is None else float(d["entrada"])
            sai = None if d.get("saida") is None else float(d["saida"])
        except (TypeError, ValueError):
            problemas.append(f"{cena}: entrada/saída não numérica — ignorada")
            continue
        if (ent is not None and ent < 0) or (sai is not None and sai <= 0):
            problemas.append(f"{cena}: entrada/saída negativa — ignorada")
            continue
        d["entrada"], d["saida"] = ent, sai
        if ent is not None and sai is not None and sai <= ent:
            problemas.append(f"{cena}: saída antes da entrada — ignorada")
            continue
        anterior = atual["cenas"].get(cena)
        if anterior and anterior.get("baixado") and anterior.get("escolha") != d.get("escolha"):
            problemas.append(f"{cena}: já foi baixada com outra escolha; a nova decisão substitui e pede novo download")
        d.pop("baixado", None)
        atual["cenas"][cena] = {**d, "importado_em": datetime.datetime.now().isoformat(timespec="seconds")}
        aplicadas += 1
    atual.setdefault("historico", []).append({"data": datetime.datetime.now().isoformat(timespec="seconds"),
                                              "arquivo": os.path.basename(a.arquivo), "revisor": novo.get("revisor", ""),
                                              "aplicadas": aplicadas})
    gravar(os.path.join(cob, "decisoes.json"), atual)
    for p in problemas:
        print("  ! " + p)
    print(f"→ decisoes.json: {aplicadas} cena(s) atualizada(s). Próximo: baixar (sem --confirmo, para listar)")


# ---------- 7. baixar e cortar ----------

def escolhidos(cob):
    plano = ler(os.path.join(cob, "plano.json"))
    cand = ler(os.path.join(cob, "candidatos.json"), {})
    dec = ler(os.path.join(cob, "decisoes.json"), {"cenas": {}})
    for c in plano["cenas"]:
        d = dec["cenas"].get(c["id"]) or {}
        if not d.get("escolha"):
            continue
        r = next((x for x in cand.get(c["id"], []) if x["cid"] == d["escolha"]), None)
        if r:
            yield c, d, r


def cmd_baixar(a):
    cob = pasta_cob(a.projeto)
    plano = ler(os.path.join(cob, "plano.json"))
    if not plano:
        sys.exit("sem plano.json")
    dec = ler(os.path.join(cob, "decisoes.json"), {"cenas": {}})
    lista = [x for x in escolhidos(cob) if a.refazer or not x[1].get("baixado")]
    if not lista:
        print("nada a baixar: nenhuma cena com escolha nova em decisoes.json")
        return
    for c, d, r in lista:  # a licença é conferida de novo aqui: candidatos.json pode ter sido editado à mão
        uso = bmp.classificar_licenca(r.get("licenca"))
        if uso == "bloqueada" or not str(r.get("url", "")).startswith(("http://", "https://")):
            sys.exit(f"recusado: {c['id']} tem licença '{r.get('licenca')}' ou URL fora de http(s). Escolha outro candidato.")
        r["uso"] = uso
    larg, alt = FORMATOS[a.formato or plano.get("formato", "16x9")]
    print(f"{len(lista)} arquivo(s) para baixar e cortar em {larg}x{alt}:")
    for c, d, r in lista:
        kb = r.get("kb") or bmp.tamanho_kb(r["url"])
        print(f"  {c['id']} · {r['fonte']} · {r['licenca']} · {r['autor'][:40]} · {kb or '?'} KB\n      {r['pagina']}")
    if not a.confirmo:
        print("\nNADA FOI BAIXADO. Mostre esta lista ao responsável; com o 'sim' dele, rode de novo com --confirmo.")
        sys.exit(2)
    raiz = ativos_dir()
    cache = os.path.join(cob, ".originais")
    os.makedirs(cache, exist_ok=True)
    reg_proj = os.path.join(cob, "registro-fontes.jsonl")
    reg_acervo = os.path.join(raiz, config()["saida_publico"], "registro-fontes.jsonl")
    for c, d, r in lista:
        dur_cena = round(c["fim"] - c["inicio"], 3)
        ext = os.path.splitext(urllib.parse.urlparse(r["url"]).path)[1].lower() or ".bin"
        bruto = os.path.join(cache, f"{r['fonte']}-{r['cid']}{ext}")
        if not os.path.exists(bruto):
            req = urllib.request.Request(r["url"], headers=bmp.UA)
            with urllib.request.urlopen(req, timeout=180) as resp, open(bruto + ".parcial", "wb") as f:
                shutil.copyfileobj(resp, f)
            os.replace(bruto + ".parcial", bruto)
        pasta = os.path.join(cob, "entrega", f"{c['id']}-{slug(r.get('consulta') or c.get('visual'))}")
        os.makedirs(pasta, exist_ok=True)
        saida = os.path.join(pasta, f"{c['id']}.mp4")
        vf = (f"scale={larg}:{alt}:force_original_aspect_ratio=increase,crop={larg}:{alt},"
              f"fps={a.fps},scale=out_range=tv:out_color_matrix=bt709,format=yuv420p")
        avisos = []
        if r.get("video") or ext in EXT_VIDEO:
            total = duracao_midia(bruto) or 0
            ent = float(d.get("entrada") or 0)
            sai = float(d.get("saida") or min(total or dur_cena, ent + dur_cena))
            if total and sai > total:
                avisos.append(f"saída ajustada ao fim do arquivo ({total:.1f} s)")
                sai = total
            if sai - ent < dur_cena - 0.05:
                avisos.append(f"trecho de {sai - ent:.1f} s é menor que a cena ({dur_cena:.1f} s): segurar quadro, "
                              "repetir ou trocar o plano")
            cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{ent:.3f}", "-i", bruto, "-t", f"{sai - ent:.3f}",
                   "-vf", vf, "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                   "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                   "-movflags", "+faststart", saida]
        else:  # foto: quadro parado com a duração da cena
            ent, sai = 0.0, dur_cena
            cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", bruto, "-t", f"{dur_cena:.3f}",
                   "-vf", vf, "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                   "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                   "-movflags", "+faststart", saida]
            shutil.copy2(bruto, os.path.join(pasta, f"{c['id']}-original{ext}"))
        subprocess.run(cmd, check=True)
        credito = f"{r['autor']} / {r['licenca']}" if r["uso"] == "credito" else ""
        origem = {"cena": c["id"], "inicio_na_timeline": c["inicio"], "fim_na_timeline": c["fim"],
                  "arquivo": os.path.relpath(saida, a.projeto), "duracao": round(duracao_midia(saida) or 0, 3),
                  "entrada_na_fonte": ent, "saida_na_fonte": sai, "fonte": r["fonte"], "titulo": r["titulo"],
                  "url": r["url"], "pagina": r["pagina"], "autor": r["autor"], "licenca": r["licenca"],
                  "uso": r["uso"], "credito_na_peca": credito, "aprovado_por": d.get("revisor", ""),
                  "nota": d.get("nota", ""), "baixado_em": datetime.datetime.now().isoformat(timespec="seconds")}
        gravar(os.path.join(pasta, "origem.json"), origem)
        linha = {"data": datetime.date.today().isoformat(), "arquivo": os.path.relpath(saida, raiz) if saida.startswith(raiz) else saida,
                 "origem": r["url"], "pagina": r["pagina"], "fonte": r["fonte"], "autor": r["autor"],
                 "licenca": r["licenca"], "uso": r["uso"], "credito_na_peca": credito,
                 "projeto": os.path.basename(os.path.abspath(a.projeto)), "cena": c["id"]}
        # o registro central acompanha arquivos que moram no drive; projeto fora do drive fica só com o próprio
        for reg in (reg_proj, reg_acervo) if saida.startswith(raiz) else (reg_proj,):
            os.makedirs(os.path.dirname(reg), exist_ok=True)
            with open(reg, "a", encoding="utf-8") as f:
                f.write(json.dumps(linha, ensure_ascii=False) + "\n")
        dec["cenas"][c["id"]]["baixado"] = origem["baixado_em"]
        print(f"OK {c['id']} → {os.path.relpath(saida, a.projeto)} ({origem['duracao']:.1f} s)")
        for av in avisos:
            print(f"   ! {av}")
        if credito:
            print(f"   ! CC BY: crédito na peça — {credito}")
        if r["fonte"] in bmp.AVISOS:
            print(f"   ! {bmp.AVISOS[r['fonte']]}")
    gravar(os.path.join(cob, "decisoes.json"), dec)
    if not a.manter_originais:
        shutil.rmtree(cache, ignore_errors=True)  # o arquivo inteiro não fica: a URL está no registro
    print("→ entrega/ pronta. Próximo: exportar")


# ---------- 8. exportar ----------

def cmd_exportar(a):
    cob = pasta_cob(a.projeto)
    itens = []
    for raiz_e, _, arqs in os.walk(os.path.join(cob, "entrega")):
        if "origem.json" in arqs:
            itens.append(ler(os.path.join(raiz_e, "origem.json")))
    if not itens:
        sys.exit("nada em entrega/: rode baixar --confirmo")
    itens.sort(key=lambda x: x["inicio_na_timeline"])
    fps = a.fps
    titulo = re.sub(r"[^A-Za-z0-9 _-]", "", os.path.basename(os.path.abspath(a.projeto)))[:60] or "COBERTURA"
    edl = [f"TITLE: {titulo} COBERTURA", "FCM: NON-DROP FRAME", ""]
    for n, it in enumerate(itens, 1):
        dur = min(it["duracao"], it["fim_na_timeline"] - it["inicio_na_timeline"])
        nome = os.path.basename(it["arquivo"])
        rec_in = it["inicio_na_timeline"]
        edl += [f"{n:03d}  {it['cena'][:8]:<8} V     C        {tc(0, fps)} {tc(dur, fps)} {tc(rec_in, fps)} {tc(rec_in + dur, fps)}",
                f"* FROM CLIP NAME: {nome}", f"* SOURCE FILE: {it['arquivo']}", ""]
    with open(os.path.join(cob, "cobertura.edl"), "w", encoding="utf-8") as f:
        f.write("\n".join(edl))
    cab = "cena;inicio;fim;arquivo;fonte;autor;licenca;credito_na_peca;pagina"
    linhas = [cab] + [";".join(str(it[k]).replace(";", ",") for k in
                               ("cena", "inicio_na_timeline", "fim_na_timeline", "arquivo", "fonte", "autor", "licenca",
                                "credito_na_peca", "pagina")) for it in itens]
    with open(os.path.join(cob, "cobertura.csv"), "w", encoding="utf-8") as f:
        f.write("\n".join(linhas) + "\n")
    gravar(os.path.join(cob, "cobertura-hyperframes.json"),
           [{"cena": it["cena"], "inicio": it["inicio_na_timeline"], "fim": it["fim_na_timeline"],
             "arquivo": it["arquivo"], "duracao": it["duracao"], "credito": it["credito_na_peca"]} for it in itens])
    cred = ["# Créditos de imagem de apoio", ""]
    for it in itens:
        extra = " — **crédito obrigatório na peça**" if it["credito_na_peca"] else ""
        cred.append(f"- {it['cena']} ({fmt(it['inicio_na_timeline'])}): {it['autor']} · {it['licenca']} · "
                    f"{it['fonte']} · {it['pagina']}{extra}")
    with open(os.path.join(cob, "creditos.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(cred) + "\n")
    print(f"→ cobertura.edl ({len(itens)} evento(s), {fps} fps) · cobertura.csv · cobertura-hyperframes.json · creditos.md")
    print("  EDL: importar no Premiere/DaVinci com a pasta entrega/ ao lado; relinkar pelo nome do clipe se pedir.")


# ---------- status ----------

def cmd_status(a):
    cob = pasta_cob(a.projeto)
    plano = ler(os.path.join(cob, "plano.json"))
    if not plano:
        print("sem cobertura neste projeto. Próximo: iniciar")
        return
    cand = ler(os.path.join(cob, "candidatos.json"), {})
    dec = ler(os.path.join(cob, "decisoes.json"), {"cenas": {}})["cenas"]
    sem_consulta = [c["id"] for c in plano["cenas"] if not c.get("consulta")]
    sem_cand = [c["id"] for c in plano["cenas"] if c.get("consulta") and not cand.get(c["id"])]
    sem_dec = [c["id"] for c in plano["cenas"] if cand.get(c["id"]) and not (dec.get(c["id"]) or {}).get("escolha")]
    a_baixar = [c for c, d in dec.items() if d.get("escolha") and not d.get("baixado")]
    baixadas = [c for c, d in dec.items() if d.get("baixado")]
    print(f"{len(plano['cenas'])} cena(s) · sem consulta {sem_consulta or '-'} · sem candidato {sem_cand or '-'} · "
          f"sem decisão {sem_dec or '-'} · a baixar {a_baixar or '-'} · baixadas {len(baixadas)}")
    if sem_consulta:
        print("Próximo: escrever a consulta dessas cenas em cobertura/plano.json e rodar buscar")
    elif sem_cand:
        print("Próximo: buscar (ou trocar a consulta/fonte das cenas sem candidato)")
    elif sem_dec:
        print("Próximo: painel → revisão no navegador → importar")
    elif a_baixar:
        print("Próximo: baixar (listar) → aprovação do responsável → baixar --confirmo")
    else:
        print("Próximo: exportar")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("iniciar")
    p.add_argument("--projeto", required=True)
    p.add_argument("--cenas")
    p.add_argument("--todas", action="store_true")
    p.add_argument("--formato", choices=list(FORMATOS), default="16x9")
    p.add_argument("--refazer", action="store_true")
    p = sub.add_parser("buscar")
    p.add_argument("--projeto", required=True)
    p.add_argument("--cena")
    p.add_argument("--fontes")
    p.add_argument("--max", type=int, default=8)
    p.add_argument("--substituir", action="store_true", help="descarta os candidatos anteriores da cena")
    p = sub.add_parser("painel")
    p.add_argument("--projeto", required=True)
    p = sub.add_parser("importar")
    p.add_argument("--projeto", required=True)
    p.add_argument("arquivo")
    p = sub.add_parser("baixar")
    p.add_argument("--projeto", required=True)
    p.add_argument("--confirmo", action="store_true")
    p.add_argument("--formato", choices=list(FORMATOS))
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--refazer", action="store_true", help="baixa de novo cenas já baixadas")
    p.add_argument("--manter-originais", action="store_true", help="guarda o arquivo inteiro em cobertura/.originais")
    p = sub.add_parser("exportar")
    p.add_argument("--projeto", required=True)
    p.add_argument("--fps", type=int, default=30)
    p = sub.add_parser("status")
    p.add_argument("--projeto", required=True)
    a = ap.parse_args()
    {"iniciar": cmd_iniciar, "buscar": cmd_buscar, "painel": cmd_painel, "importar": cmd_importar,
     "baixar": cmd_baixar, "exportar": cmd_exportar, "status": cmd_status}[a.cmd](a)


if __name__ == "__main__":
    main()
