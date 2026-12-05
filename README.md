# acervo-de-midia

> Skill para agentes de IA (Claude Code, Codex, Antigravity e outros que leem `SKILL.md`) · grupo **Design e visual**
> Autor: **Dionatha Rodrigues - Club Martech** · licença MIT

Acha, gera, edita e aprimora imagens, fotos e outras mídias. Busca primeiro no acervo; geração e edição seguem o executor autorizado. Usa bancos públicos com licença e confirmação.

**Quando usar.** Use para "melhorar qualidade da imagem", "aumentar resolução", "upscale", "tirar ruído", "recuperar nitidez", "restaurar sem alterar", "editar foto", "tem foto de X?", "gera uma imagem", "ícone", "emoji", "bandeira" ou "b-roll".

**Quando não usar.** NÃO use para capa de artigo em lote (`imagens-de-destaque`) nem para cor e logo (`identidade-de-marca`).

Funciona para qualquer empresa, nicho, mercado e país: o que é do seu negócio vem da configuração abaixo,
não do texto da skill.

## Como usar

1. Informe o que a peça precisa mostrar (foto, vídeo, ícone, trilha, efeito sonoro) e a licença aceitável.
2. A skill busca primeiro no acervo local, depois em bancos públicos com licença; todo download é pedido a você com nome, fonte, licença e tamanho.
3. Guarde as chaves gratuitas de Pexels e Pixabay em variáveis de ambiente para ampliar a busca.
4. Confira o registro-fontes.jsonl e o crédito exigido (CC BY) antes de publicar.

## Exemplo

**Pedido ao agente:**

> Preciso de um vídeo de arquivo de escritórios dos anos 1960 e de três fotos de plantações de café para um vídeo institucional de uma cooperativa em Minas Gerais.

**O que você recebe:**

Lista de candidatos com miniatura, fonte, licença e tamanho (domínio público, CC0 ou Pexels), pedido de aprovação do download, arquivos salvos com origem.json e linha no registro-fontes.jsonl, e aviso de que pessoas identificáveis e marcas nos filmes de arquivo exigem conferência.

**Script da skill, para conferir instalação e opções** — rode dentro da pasta da skill (`acervo-de-midia/` neste repositório ou `~/.claude/skills/acervo-de-midia/` depois de instalar):

```bash
python3 scripts/baixar_midia_publica.py buscar --help
```

## O que vem no repositório

```
SKILL.md
references/
  acervos-dominio-publico.md
  aprimoramento-fiel.md
  catalogo-prompts.md
  cobertura-por-cena.md
  contexto-do-projeto.md
  direcao-de-prompts.md
  edicao-de-foto-modelos.md
  fila-do-acervo-visual.md
  fontes-de-sfx-gratuitas.md
  interface.md
  pastas.json
  preservacao-de-identidade.md
  receitas-de-video.md
  sfx-fontes-e-capacidades.md
  sonoplastia.md
scripts/
  _comum.py
  baixar_midia_publica.py
  buscar_audio.py
  buscar_emoji_bandeira.py
  buscar_midia.py
  checar_audio.py
  cobertura_por_cena.py
  gerar_imagem_codex.py
  medir_fidelidade.py
  painel_cobertura.html
  sfx_sintetizados.py
  slide_de_pdf.py
  trilha_sintetizada.py
```

## Configuração

## Contexto do projeto

A skill se adapta ao seu negócio, mercado e país pelo arquivo `CONTEXTO-DO-PROJETO.md` na raiz do projeto
(ou o caminho em `CONTEXTO_PROJETO`). O modelo completo vem neste repositório
(`CONTEXTO-DO-PROJETO.modelo.md`); a skill lê só os campos abaixo. Se faltar algum, o agente pergunta só o que
a tarefa precisa e oferece gravar — nunca inventa.

| Campo | O que é / exemplo |
| --- | --- |
| `marca.nome` | Empresa Exemplo |
| `marca.site` | https://exemplo.com |
| `marca.descricao` | uma frase sobre o que a empresa faz e para quem |
| `marca.tom_de_voz` | ex.: direto e próximo; técnico e sóbrio; divertido |
| `marca.config_visual` | caminho do `marca.json` (paleta, fontes, logo) |
| `mercado.paises` | ex.: Brasil; Portugal; México; Estados Unidos |
| `operacao.repositorio_ativos` | onde ficam imagens, vídeos, sons (ver `ATIVOS_DIR`) |
| `operacao.aprovacao` | quem aprova antes de publicar |
| `operacao.regras_do_projeto` | arquivo de regras/guardrails do projeto, se houver |

Detalhes, exemplos e o que acontece sem cada campo: `references/contexto-do-projeto.md` dentro da skill.

### Variáveis de ambiente

| Variável | Obrigatória | Segredo | Para que serve | Como preencher |
| --- | --- | --- | --- | --- |
| `ACERVO_UA` | não | não | User-Agent das buscas | padrão derivado de marca.json Ex.: `MinhaMarcaAcervo/1.0 (+https://exemplo.com)`. |
| `ARCHIVE_COLECAO_FILMES` | não | não | Coleção do Archive.org para a fonte filmes-arquivo (opcional) | Deixe vazio para buscar qualquer filme em domínio público; para uma coleção, copie o identificador da URL archive.org/details/<identificador>. |
| `ATIVOS_DIR` | não | não | Pasta de ativos (imagens, vídeos, sons, logos). | padrão $PROJETO_RAIZ/ativos Ex.: `/home/u/projeto/ativos`. |
| `CODEX_MODELO` | não | não | modelo do Codex e reserva | trocar pelos que a conta aceita Ex.: `gpt-5.6-luna`. |
| `CODEX_MODELO_RESERVA` | não | não | modelo do Codex e reserva | trocar pelos que a conta aceita Ex.: `gpt-5.6-luna`. |
| `KEYCHAIN_PREFIXO` | não | não | Prefixo dos itens de segredo no Keychain do macOS. | itens <prefixo>-pexels-api-key e -pixabay-api-key Ex.: `skills`. |
| `MARCA_CONFIG` | não | não | Caminho do `marca.json` (paleta, fontes, logo). | sem arquivo: paleta neutra + aviso Ex.: `./marca.json`. |
| `PASTAS_JSON` | não | não | cópia própria do pastas.json | padrão references/pastas.json Ex.: `./pastas.json`. |
| `PEXELS_API_KEY` | não | sim | chave Pexels | pexels.com/api No macOS também pode ficar no Keychain, item `<KEYCHAIN_PREFIXO>-pexels-api-key`. |
| `PIXABAY_API_KEY` | não | sim | chave Pixabay | pixabay.com/api/docs No macOS também pode ficar no Keychain, item `<KEYCHAIN_PREFIXO>-pixabay-api-key`. |
| `PROJETO_RAIZ` | não | não | Raiz do seu projeto. | padrão: diretório atual Ex.: `/home/u/projeto`. |

## Identidade visual (`marca.json`)

Os scripts e modelos visuais leem cores, fontes e logo do `marca.json` (caminho em `MARCA_CONFIG`; padrão
`marca.json` na raiz do projeto). Sem ele, usam uma paleta neutra e avisam. Partida: `marca.exemplo.json`
deste repositório. Para criar a identidade do zero, use a skill
[`identidade-de-marca`](https://github.com/clubmartech/skill-identidade-de-marca).

## Requisitos

**Programas de linha de comando**

- `codex` — `npm i -g @openai/codex` e `codex login`
- `ffmpeg` — `brew install ffmpeg`
- `ffprobe` — vem com o ffmpeg
- `pdftoppm` — `brew install poppler`
- `security` — nativo no macOS (Keychain)
- `sips` — nativo no macOS

**Pacotes Python** (Python 3.10+)

```bash
python3 -m pip install numpy pillow
```

## Instalação

```bash
gh repo clone clubmartech/skill-acervo-de-midia
cd skill-acervo-de-midia
./instalar.sh                                  # Claude Code, para você (~/.claude/skills)
./instalar.sh claude --projeto ~/meu-projeto   # só num projeto (recomendado: já prepara o contexto)
```

Outros agentes: `./instalar.sh codex` (`~/.agents/skills`), `./instalar.sh antigravity`
(`~/.antigravity/skills`) ou `./instalar.sh todos`. Qualquer agente que leia `SKILL.md` com frontmatter
`name` + `description` funciona: copie a pasta da skill para onde ele procura skills.

Versão já instalada é guardada ao lado como `.<nome>.antes-<data>`; nada é apagado.

Com `--projeto`, o instalador também cria no projeto o `CONTEXTO-DO-PROJETO.md` (a partir do modelo) e o
`marca.json` (a partir do exemplo), **só se ainda não existirem**. Preencha os dois com os dados do seu negócio.

Em terminal interativo, o `instalar.sh` pergunta cada variável do `.env.example` e grava em
`~/.config/skills/skills.env` (permissão 600); as chaves de API que os scripts sabem ler do Keychain do macOS
podem ir para lá. Para carregar as variáveis em todo terminal:

```bash
echo '[ -f "$HOME/.config/skills/skills.env" ] && source "$HOME/.config/skills/skills.env"' >> ~/.zshrc
```

Prefere à mão? `cp .env.example .env`, preencha e rode `set -a; source .env; set +a` antes dos scripts.

Depois, abra uma sessão nova do agente.

## Como conferir

1. Abra uma sessão nova e peça algo que case com "Quando usar".
2. O agente deve carregar a skill `acervo-de-midia` (no Claude Code, `/skills` lista as instaladas).
3. Rode um script com `--help` para conferir dependências e variáveis antes do uso real.

## Skills relacionadas

Da mesma suíte (cada uma tem repositório próprio e todas estão em [`Skills`](https://github.com/clubmartech/Skills)). Sem elas, esta skill funciona e só não encaminha:

- [`animacao-lottie`](https://github.com/clubmartech/skill-animacao-lottie)
- [`carrossel`](https://github.com/clubmartech/skill-carrossel)
- [`componentes-visuais-layout`](https://github.com/clubmartech/skill-componentes-visuais-layout)
- [`dados-e-metricas`](https://github.com/clubmartech/skill-dados-e-metricas)
- [`ganchos-de-video`](https://github.com/clubmartech/skill-ganchos-de-video)
- [`governanca-e-privacidade`](https://github.com/clubmartech/skill-governanca-e-privacidade)
- [`identidade-de-marca`](https://github.com/clubmartech/skill-identidade-de-marca)
- [`imagens-de-destaque`](https://github.com/clubmartech/skill-imagens-de-destaque)
- [`infograficos`](https://github.com/clubmartech/skill-infograficos)
- [`producao-de-video`](https://github.com/clubmartech/skill-producao-de-video)
- [`roteador-de-skills`](https://github.com/clubmartech/skill-roteador-de-skills)
- [`roteiro-motion-design`](https://github.com/clubmartech/skill-roteiro-motion-design)

Complementares de terceiros, opcionais (se instaladas, a skill aproveita): `sfx`, `sound-effects`.

---

**Autor:** Dionatha Rodrigues - Club Martech · [clubmartech.com.br](https://clubmartech.com.br) · Licença [MIT](LICENSE): use, adapte e redistribua mantendo o aviso de copyright.
