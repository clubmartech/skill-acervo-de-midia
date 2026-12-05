"""Utilidades compartilhadas: pasta de ativos, pastas.json, marca.json e chaves de API.

Variáveis de ambiente (todas opcionais):
  PROJETO_RAIZ     raiz do projeto (padrão: diretório atual)
  ATIVOS_DIR       pasta de ativos: mídia, logos, sons (padrão: $PROJETO_RAIZ/ativos)
  MARCA_CONFIG     caminho do marca.json (padrão: $PROJETO_RAIZ/marca.json)
  KEYCHAIN_PREFIXO prefixo dos itens do Keychain do macOS (padrão: skills)
"""
import json
import os
import sys

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))

MARCA_PADRAO = {
    "nome": "Empresa Exemplo",
    "site": "https://exemplo.com",
    "cores": {"primaria": "#2563EB", "secundaria": "#0F172A", "destaque": "#F59E0B",
              "fundo": "#FFFFFF", "texto": "#111827"},
    "fontes": {"titulo": "Inter", "texto": "Inter"},
    "logo": {"claro": "logo-claro.svg", "escuro": "logo-escuro.svg"},
}


def projeto_raiz():
    return os.path.abspath(os.environ.get("PROJETO_RAIZ") or os.getcwd())


def ativos_dir():
    """Pasta de ativos (ATIVOS_DIR ou $PROJETO_RAIZ/ativos). Os caminhos de pastas.json são relativos a ela."""
    return os.path.abspath(os.environ.get("ATIVOS_DIR") or os.path.join(projeto_raiz(), "ativos"))


def config():
    """Lê references/pastas.json; PASTAS_JSON aponta para uma cópia própria do projeto."""
    caminho = os.environ.get("PASTAS_JSON") or os.path.join(AQUI, "..", "references", "pastas.json")
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def marca():
    """marca.json do projeto (MARCA_CONFIG); sem ele, paleta neutra embutida e aviso no stderr."""
    caminho = os.environ.get("MARCA_CONFIG") or os.path.join(projeto_raiz(), "marca.json")
    if os.path.isfile(caminho):
        with open(caminho, encoding="utf-8") as f:
            m = json.load(f)
        base = json.loads(json.dumps(MARCA_PADRAO))
        for k, v in m.items():
            if isinstance(v, dict) and isinstance(base.get(k), dict):
                base[k].update(v)
            else:
                base[k] = v
        base["_dir"] = os.path.dirname(os.path.abspath(caminho))
        return base
    sys.stderr.write(f"aviso: marca.json nao encontrado ({caminho}); usando paleta neutra. "
                     "Defina MARCA_CONFIG ou crie marca.json na raiz do projeto.\n")
    m = json.loads(json.dumps(MARCA_PADRAO))
    m["_dir"] = projeto_raiz()
    return m


def user_agent():
    """User-Agent das buscas em bancos públicos: ACERVO_UA, ou nome e site do marca.json (padrão neutro)."""
    if os.environ.get("ACERVO_UA"):
        return os.environ["ACERVO_UA"]
    m = marca()
    nome = "".join(c for c in m["nome"] if c.isalnum()) or "Acervo"
    return f"{nome}Acervo/1.0 (+{m['site']})"


def keychain_nome(sufixo):
    """Nome do item no Keychain: '<KEYCHAIN_PREFIXO>-<sufixo>' (prefixo padrão: skills)."""
    return f"{os.environ.get('KEYCHAIN_PREFIXO') or 'skills'}-{sufixo}"


def chave_api(nome_keychain, env):
    """Chave da variável de ambiente ou do Keychain do macOS. Nunca de arquivo do projeto."""
    if os.environ.get(env):
        return os.environ[env]
    try:
        import subprocess
        r = subprocess.run(["security", "find-generic-password", "-s", nome_keychain, "-w"],
                           capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout.strip()
    except FileNotFoundError:
        pass
    return None
