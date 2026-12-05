---
name: acervo-de-midia
description: >-
  Acha, gera, edita e aprimora imagens, fotos e outras mídias. Busca primeiro no acervo; geração e edição seguem o executor autorizado. Usa bancos públicos com licença e confirmação. Use para "melhorar qualidade da imagem", "aumentar resolução", "upscale", "tirar ruído", "recuperar nitidez", "restaurar sem alterar", "editar foto", "tem foto de X?", "gera uma imagem", "ícone", "emoji", "bandeira" ou "b-roll". NÃO use para capa de artigo em lote (`imagens-de-destaque`) nem para cor e logo (`identidade-de-marca`).
license: MIT
metadata:
  author: "Dionatha Rodrigues - Club Martech"
---

<!-- INTERFACE:BEGIN -->
## Interface de entrada e passagem

Consulte [o contrato desta skill](references/interface.md) quando precisar escolher contexto, formato ou encaminhar o resultado. Ele define entrada, saída, limites e relações; o método específico continua abaixo.
<!-- INTERFACE:END -->

# Acervo de mídia — local primeiro, Codex depois, banco público por último

Imagem genérica é o que mais tira uma peça da marca: o clichê de circuito azul, a pessoa de banco de foto apontando para tela. O acervo local já tem foto, ícone, mascote (se a marca tiver um) e textura aprovados; imagem gerada segue as mesmas regras de estilo das capas; banco público entra por último e só com licença que o uso comercial aguenta.

## Antes de começar: contexto do projeto

Esta skill se adapta ao seu negócio pelo arquivo de contexto do projeto (`CONTEXTO-DO-PROJETO.md` na raiz do projeto, ou o caminho em `CONTEXTO_PROJETO`), pela pasta de ativos (`ATIVOS_DIR`, padrão `$PROJETO_RAIZ/ativos`; as pastas varridas estão em `references/pastas.json`) e pelo `marca.json` (`MARCA_CONFIG`: cores, fontes e logo). Campos que ela usa: `marca.nome`, `marca.site`, `marca.tom_de_voz`, `marca.config_visual`, `mercado.paises`, `operacao.repositorio_ativos`, `operacao.aprovacao`, `operacao.regras_do_projeto`. Se o arquivo não existir ou faltar um campo necessário, pergunte ao usuário só o que faltar para a tarefa atual e ofereça gravar no arquivo (modelo em `references/contexto-do-projeto.md`). Nunca invente valores.

## Aprimorar imagem existente

Para "melhorar qualidade", "aumentar resolução", "upscale", "tirar ruído" ou "recuperar nitidez", leia [aprimoramento fiel](references/aprimoramento-fiel.md). Trabalhe sobre a referência fornecida, preserve o original e confira o antes/depois. Esse ramo precede a busca de mídia: não substitua uma foto enviada por outra imagem do acervo.

Ampliar resolução e recortar fundo saem do modelo generativo: é nesses dois pedidos que ele redesenha o rosto. Rota e executor em [preservação de identidade](references/preservacao-de-identidade.md) §4.

Preservar a fonte inclui cor, luz, composição, geometria, identidade e transparência. Não aplique automaticamente paleta, luz dramática, recorte ou formato de uma peça. Se a ferramenta não aceitar a imagem como entrada, declare a limitação; não use geração por texto como se fosse edição.

## Ordem de busca

| Passo | Quando | Comando (em `scripts/`) |
| --- | --- | --- |
| 1. Local | sempre primeiro | `python3 buscar_midia.py "termo" [--tipo foto\|imagem\|icone\|marca\|video\|audio\|publico]` |
| 2. Codex | cena inventada, metáfora, fundo, objeto | `python3 gerar_imagem_codex.py "prompt" --estilo foto --formato 3:2 [--recorte 4:5]` |
| 3. Banco público | foto real ou trecho de vídeo | `python3 baixar_midia_publica.py buscar "termo" [--video]` → aprovação → `baixar ... --confirmo` |
| 3a. Banco público para várias cenas de um roteiro | B-roll de vídeo com revisão lado a lado | `python3 cobertura_por_cena.py iniciar --projeto PASTA` → `buscar` → `painel` (aprovação no navegador) → `importar` → `baixar` (lista) → `baixar --confirmo` → `exportar`: [`references/cobertura-por-cena.md`](references/cobertura-por-cena.md) |
| 3b. Acervo histórico ou científico | filme de arquivo, época, espaço, Terra, oceano | `buscar "termo" --fonte filmes-arquivo --video` · `--fonte nasa [--video]` · `--fonte openverse`; outras fontes e o que cada licença permite: [`references/acervos-dominio-publico.md`](references/acervos-dominio-publico.md) |

| Trilha original (sem terceiros) | quando não há faixa nova licenciada no rodízio | `python3 trilha_sintetizada.py cosmos\|cidade\|objetos\|prompt\|manifesto --saida faixa.wav` (20 s, cinco andamentos); para vídeo narrado, `fala --duracao N` (cama sem pulso, vazia na faixa da voz) |
| Efeito sonoro (kit) | whoosh, riser, impacto, pop, tick, brilho, sucesso | `python3 sfx_sintetizados.py` → arquivos em `$ATIVOS_DIR/marca/audio/sfx-sintetizados/` (sintetizados, sem licença a arquivar) |
| Conferir o áudio | antes de entregar | `python3 checar_audio.py video.mp4 --em 3.95,20.4 --espectro saida.png` — loudness, pico, balanço, se cada golpe "pousa" |
| Emoji ou bandeira | emoji, bandeira de país ou estado, grupo (G20, BRICS, Mercosul) | `python3 buscar_emoji_bandeira.py "termo" [--tipo emoji\|bandeira] [--grupo g20]` — busca pelo catálogo em português, devolve o arquivo |
| Slide nativo | peça com slide de aula | `python3 slide_de_pdf.py listar` → `extrair "Boas Vindas" --paginas 5,9 --saida pasta` |
| Trilha e efeito | todo vídeo — **faixa nova a cada vídeo** (rodízio) | `python3 buscar_audio.py local` → `buscar "humor" [--tipo musica\|sfx]` → aprovação → `baixar ... --confirmo` → `usar` ao fechar o vídeo |

Nome de arquivo não é conteúdo: abra o candidato antes de dizer que serve. Resultado local cobre o pedido → não gere nem baixe. Áudio é a exceção: o rodízio pede faixa que ainda não foi usada, mesmo havendo local. Protocolo completo, humores e bibliotecas: `roteiro-motion-design/references/trilha-e-audio.md`.

## Quando o pedido vem de um roteiro

O `roteiro-motion-design` termina com a ficha **"falta antes de produzir"**. Resolva cada asset dela nesta ordem (local → Codex → banco) e devolva **uma tabela, não uma lista solta**:

| Beat (tempo) | Asset pedido | Arquivo escolhido | Origem | Licença / crédito | Pendência |
| --- | --- | --- | --- | --- | --- |
| 0:00–0:03 | trilha de abertura | `ativos/.../faixa.mp3` | Openverse/Jamendo | CC BY — crédito na descrição | aprovar download |

- Uma linha por asset do roteiro; asset que não achou fica com **pendência** escrita, nunca some.
- A tabela vai junto com o roteiro para o `hyperframes`: a direção de arte diz o que entra, esta tabela diz **qual arquivo**.
- Dado ou número que a ficha pede não é mídia: volta para `dados-e-metricas`.

## Gerar com o Codex

- **Prompt em inglês, cena física concreta como metáfora** — não "uma imagem sobre IA". Template e exemplos: `imagens-de-destaque` (mesma regra, mesmo Codex).
- `--estilo foto` (padrão) acrescenta as regras fixas montadas do `marca.json`: as cores da marca (secundária, primária e fundo, com o destaque em toques) ou, se o arquivo trouxer `estilo_imagem`, essa frase inteira; fotografia, sem ilustração, sem texto visível, sem holograma ou tela; luz dramática. `--estilo livre` não acrescenta nada — use só para peça que não é da marca.
- **Formato:** o modelo entrega 3:2 (1536×1024), 2:3 (1024×1536) ou 1:1. Para feed 4:5 ou story 9:16, gere 2:3 e use `--recorte 4:5` ou `--recorte 9:16` (corte central, arquivo separado). Dimensão de cada peça: o registro de formatos do seu projeto (se houver) ou a ficha da plataforma.
- **Por destino:** `--destino story|feed|video|reels-fundo|camada` escolhe formato, recorte, tamanho final e composição, e grava um `.json` ao lado (prompt, modelo, destino):

  | Destino | Sai | Composição pedida |
  | --- | --- | --- |
  | `story` | 1080×1920 | sujeito entre 25% e 75% da altura; topo 13% e base 18% livres (interface do Instagram) |
  | `feed` | 1080×1350 | terço de cima livre para o título |
  | `video` | 1920×1080 | 16:9 cinematográfico; sujeito no terço direito, 40% à esquerda livre para texto |
  | `reels-fundo` | 1080×1920 | fundo abstrato sem foco, para pôr texto e rosto por cima |
  | `camada` | PNG 1024×1024 transparente | um objeto isolado sobre magenta, recortado por chroma key: camada para parallax 2.5D em vídeo |

  `--espaco topo|base|esquerda|direita|nenhum` troca onde fica o espaço livre. O texto da peça entra na composição (HTML), nunca na imagem. Imagem com destino `camada` não leva as regras de foto da marca (o fundo é magenta de propósito); gere o fundo e as camadas separados.
- **Uma por vez**, nunca em paralelo. Lote grande gasta cota: avise antes.
- **Nunca gere rosto para fazer papel de cliente, aluno, paciente ou depoimento.** Pessoa inventada em prova social é dado fabricado.

## Direção de imagem com função explicativa

Ao buscar ou gerar uma metáfora, defina **conceito → objeto → relação observável**; abra o candidato e confira se ele mostra a relação no crop de destino. Uma imagem apenas associada ao tema não basta. Consulte [metáforas e curadoria](../componentes-visuais-layout/references/metaforas-e-curadoria.md) quando a peça for pôster, comparação ou curadoria. Gere a cena pelo fluxo existente e deixe título, numeração e metadados para o executor da peça. Referência baixada para estudo não vira asset liberado para publicação; reutilizar depende da licença e da autorização aplicáveis.

## Banco público — licença decide

| Licença | Pode? |
| --- | --- |
| CC0, domínio público, Pexels License, Pixabay Content License | sim |
| CC BY | sim, **com crédito na peça** (autor + licença) |
| NASA (images-api.nasa.gov) | sim, como domínio público pelas diretrizes da NASA: **sem logo/insígnia na peça** (recorte o canto) e **sem sugerir endosso**. Item com crédito de empresa ou parceiro não é da NASA: o script bloqueia |
| Coleção curada de filmes de arquivo do Archive.org | sim, domínio público declarado pela coleção. Fora dela, a marca de domínio público do Archive.org é do próprio usuário que subiu e não prova direitos |
| CC BY-SA, qualquer NC ou ND, licença desconhecida | **não** — o script recusa; exceção é decisão do usuário |

- **Download é sempre pedido ao usuário** com nome, fonte, licença e tamanho. Sem exceção por lote.
- Cada arquivo baixado vira uma linha em `registro-fontes.jsonl` (URL, página, autor, licença, data).
- Pessoa de banco de imagem **não** vira cliente, aluno nem porta-voz da marca (a licença dos bancos proíbe sugerir endosso).
- Foto de banco passa no mesmo filtro de cor da marca: fundo cinza ou azul-ciano "tech stock" genérico não entra, a menos que esteja na paleta.
- Chave de API só em variável de ambiente ou no gerenciador de segredos (Keychain, cofre do seu projeto); nunca em arquivo do projeto nem em chat. Siga as regras do projeto (`operacao.regras_do_projeto`), se houver.

## Bugs conhecidos

- O modelo do `~/.codex/config.toml` pode não ser aceito pela conta: o script fixa o modelo com `-m` (troque por `CODEX_MODELO`; reserva em `CODEX_MODELO_RESERVA`). Sintoma: `model is not supported when using Codex with a ChatGPT account`.
- O Commons devolve muito resultado fora de contexto e muita licença BY-SA. Com chave, Pexels e Pixabay vêm antes.
- A API do Openverse oscila (500/504); o script registra o erro e segue para a próxima fonte. A da Library of Congress recusa acesso automatizado (403): busque pelo navegador.

## Direção e revisão criativa por modalidade

Na seleção ou edição fotográfica, separe câmera, enquadramento, pose, foco, luz e composição. Registre origem, invariantes e alterações permitidas; confira o asset no tamanho e recorte de uso antes de encaminhar.

Quando a tarefa exigir direção, continuidade ou avaliação criativa, consulte as diretrizes criativas do seu projeto, se houver. Para câmera, luz e gesto, use respectivamente as skills `fotografia`, `iluminacao` e `acao` (opcionais, se instaladas), apenas quando necessárias.

## Formato para o site

Gere e guarde sempre em **PNG** (matriz sem perda); o que sobe para o site é **WebP**. Converta com `../imagens-de-destaque/scripts/png_para_webp.py` (largura máx. 1200 px, qualidade 80, alfa preservado) antes do upload e nunca apague o PNG. Vale para capa, imagem interna e infográfico publicados no seu CMS (WordPress, Webflow, Ghost...).

## Referências

| Se a pergunta é… | Abra |
| --- | --- |
| direção fotográfica, invariantes de edição e QA de mídia com referência externa | [`references/catalogo-prompts.md`](references/catalogo-prompts.md) |
| campos de contexto usados, pastas, chaves de API, modelo do Codex, bancos de ícones/logos, emojis e bandeiras | [`references/contexto-do-projeto.md`](references/contexto-do-projeto.md) |
| **editar uma foto de pessoa** (retrato DSLR, ensaio, viagem, restaurar, trocar cenário, capa): sete modelos com invariantes e conferência | [`references/edicao-de-foto-modelos.md`](references/edicao-de-foto-modelos.md) |
| aprimoramento conservador, ampliação, redução de ruído e nitidez sem mudar identidade ou composição | [`references/aprimoramento-fiel.md`](references/aprimoramento-fiel.md) |
| **mesma pessoa em várias edições**: instrução persistente, ordem dos pedidos, recuperação quando o rosto mudou, o que não pedir ao modelo | [`references/preservacao-de-identidade.md`](references/preservacao-de-identidade.md) |
| **B-roll por cena do roteiro**: busca, painel de aprovação com entrada e saída, corte no formato, entrega por cena, EDL/CSV/JSON e créditos | [`references/cobertura-por-cena.md`](references/cobertura-por-cena.md) |
| mudar as pastas varridas | [`references/pastas.json`](references/pastas.json) |
| **acervo em domínio público** (NASA, filmes de arquivo, NOAA, NARA, Library of Congress, Openverse e bancos de vídeo): o que cada um tem, como acessar, licença e se passa | [`references/acervos-dominio-publico.md`](references/acervos-dominio-publico.md) |
| **método de som**: briefing, mapa de efeitos, mix, loudness, música editada ao quadro, licença de áudio por IA | [`references/sonoplastia.md`](references/sonoplastia.md) |
| cortar fala sem cortar a frase, correção de cor, riser e impacto sintetizados, armadilhas do HyperFrames | [`references/receitas-de-video.md`](references/receitas-de-video.md) |
| emojis e bandeiras: resolução, licença, grupos e limites | [`references/contexto-do-projeto.md`](references/contexto-do-projeto.md) (seção "Emojis e bandeiras") |
| **"processa a fila do acervo visual"** (opcional): pedidos de apagar, regerar, expandir, revisar e variar marcados numa página de acervo | [`references/fila-do-acervo-visual.md`](references/fila-do-acervo-visual.md) |

## Conecta com

| Quando o trabalho for… | Vá para |
| --- | --- |
| capa de artigo, verbete ou notícia (lote) | `imagens-de-destaque` |
| cor, logo, mascote, quando é marca e quando é pessoal | `identidade-de-marca` |
| peça única ou multi-slide com a mídia | `infograficos` · `carrossel` |
| o roteiro que pede a mídia (vem **antes** desta skill) | `roteiro-motion-design` |
| o vídeo inteiro, com render e autoverificação | `producao-de-video` |
| vídeo com a mídia (vem **depois**) | `hyperframes` · mixagem em `media-use` |
| animação Lottie: recolorir na paleta, conferir, usar no vídeo ou no site | `animacao-lottie` |
| imagem de pessoa real, autorização | `governanca-e-privacidade` |

## Histórico de método

- Critérios de metáfora e curadoria vêm do método compartilhado de componentes visuais; esta skill não altera identidade nem executor.
- Aprimoramento conservador: prompt com restrições de reconstrução e gate de fidelidade (`references/aprimoramento-fiel.md`).
- Preservação de identidade entre edições: instrução persistente, serialização dos pedidos, recuperação de deriva e executores de ampliação e recorte fora do modelo.
- Mapa de acervos públicos de foto e vídeo e fontes `nasa`, `filmes-arquivo` e `openverse` no `baixar_midia_publica.py`; item da NASA com crédito de terceiro é bloqueado; User-Agent sem contato pessoal.
- Cobertura por cena (`cobertura_por_cena.py` + `painel_cobertura.html`), construída do zero após avaliar uma ferramenta proprietária de terceiro que não pôde ser instalada.

## Efeitos sonoros para animações e vídeos

Para buscar, baixar ou gerar SFX, consultar [fontes, capacidades e licenças](references/sfx-fontes-e-capacidades.md). Usar o padrão por evento já aprovado; os novos pacotes são candidatos complementares. Passar arquivo, origem, licença, duração e instante do evento ao projeto. Conferir por audição e no render final.
