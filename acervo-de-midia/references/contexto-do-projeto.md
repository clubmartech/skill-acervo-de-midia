# Contexto do projeto — acervo de mídia

Esta skill lê o contexto do projeto (`CONTEXTO-DO-PROJETO.md` na raiz, ou o caminho em `CONTEXTO_PROJETO`), a pasta de ativos (`ATIVOS_DIR`) e o `marca.json` (`MARCA_CONFIG`). Se faltar um campo necessário à tarefa, pergunte só o que faltar e ofereça gravar no arquivo. Nunca invente valores. Modelo completo dos campos: `CONTEXTO-DO-PROJETO.modelo.md` da suíte.

## Campos usados

| Campo | Para que serve | Exemplo neutro | Obrigatório? |
| --- | --- | --- | --- |
| `marca.nome` | `[MARCA]` nos prompts de imagem; User-Agent das buscas em bancos públicos | Empresa Exemplo | recomendado |
| `marca.site` | User-Agent (contato do robô) e referência de estilo | https://exemplo.com | recomendado |
| `marca.descricao` | `[DESCRIÇÃO DA MARCA]` nos prompts, traduzida para o inglês em poucas palavras | software de contabilidade para pequenas empresas | recomendado para gerar imagem |
| `marca.tom_de_voz` | decide o registro da imagem (sóbrio, caloroso, divertido) | direto e próximo | opcional |
| `marca.config_visual` | caminho do `marca.json` (paleta, fontes, logo); vence `MARCA_CONFIG` ausente | ./marca.json | recomendado |
| `mercado.paises` | `[PÚBLICO]`: região, aparência e contexto das pessoas e cenas retratadas; feriados e bandeiras por mercado | Portugal; México | recomendado |
| `operacao.repositorio_ativos` | onde ficam imagens, vídeos, sons (equivale a `ATIVOS_DIR`) | ./ativos | opcional |
| `operacao.aprovacao` | quem aprova download, geração em lote e publicação | gerente de marketing | recomendado |
| `operacao.regras_do_projeto` | arquivo de guardrails do projeto (apagar, gastar, dado de terceiro) | ./REGRAS.md | opcional |

**Sem o campo:** sem `marca.json`, o script usa paleta neutra (azul `#2563EB`, `#0F172A`, `#F59E0B`) e avisa no stderr; sem `marca.descricao`, o prompt usa só `[MARCA]` ou uma descrição genérica pedida ao usuário; sem `operacao.aprovacao`, qualquer download ou lote grande é confirmado com o usuário na hora.

## Variáveis de ambiente

| Variável | Para que serve | Padrão |
| --- | --- | --- |
| `PROJETO_RAIZ` | raiz do projeto | diretório atual |
| `ATIVOS_DIR` | pasta de ativos; `references/pastas.json` é relativo a ela | `$PROJETO_RAIZ/ativos` |
| `MARCA_CONFIG` | caminho do `marca.json` | `$PROJETO_RAIZ/marca.json` |
| `PASTAS_JSON` | cópia própria do `pastas.json` (ajuste de pastas sem editar a skill) | `references/pastas.json` |
| `KEYCHAIN_PREFIXO` | prefixo dos itens do Keychain do macOS | `skills` (itens `skills-pexels-api-key`, `skills-pixabay-api-key`) |
| `PEXELS_API_KEY`, `PIXABAY_API_KEY` | chaves dos bancos (têm precedência sobre o Keychain) | vazio |
| `ACERVO_UA` | User-Agent das buscas em bancos públicos | `<NomeDaMarca>Acervo/1.0 (+site)` do `marca.json` |
| `CODEX_MODELO`, `CODEX_MODELO_RESERVA` | modelo do Codex para gerar imagem e reserva | `gpt-5.6-luna` e `gpt-6-astra` (troque pelos que a sua conta aceita) |

O `marca.json` pode trazer, além do formato da suíte, a chave opcional `"estilo_imagem"`: uma frase em inglês com as regras fixas de estilo (substitui a paleta automática em `--estilo foto`).

## Pastas do acervo

Estrutura sugerida em `$ATIVOS_DIR` (editável em `references/pastas.json`; os scripts leem o que existir e ignoram o resto):

| Tipo | Pasta sugerida | O que guarda |
| --- | --- | --- |
| Fotos | `midia/fotos` · `marca/personagens` | fotos reais (perfil, profissionais) e ilustrações de pessoas da marca |
| Imagens IA | `midia/imagens-ia` | galeria por função (pessoas e bastidor, metáforas e objetos, fundos abstratos, portais de luz, mascote e personagens, ícones e objetos 3D, marca em cena, referências de estilo) |
| Screenshots | `midia/screenshots` | capturas por origem (produto, site, apresentações) |
| Ícones | `marca/icones` (`branco`, `preto`) | biblioteca de ícones; pasta `backups` é ignorada |
| Marca | `marca/logo`, `mascote`, `design-system` | logos, mascote e guia visual |
| Vídeo e GIF | `midia/videos` · `marca/animacoes` | B-roll e animações próprias |
| Áudio | `marca/audio` (+ `banco-publico` com `registro-fontes.jsonl` e `-license.txt` por faixa, `registro-de-uso.jsonl` para o rodízio) | trilhas e efeitos; faixa sem arquivo de licença ao lado não entra |
| Banco público | `midia/banco-publico` (+ `lottie/`) | vídeos e animações baixados com licença |
| Logos de ferramentas | `midia/logos-de-ferramentas` (SVG por marca e `logos.json`) | logos de terceiros para uso nominativo |
| Emojis | `midia/emojis` (PNG e `emojis.json`) | ver seção "Emojis e bandeiras" |
| Bandeiras | `midia/bandeiras` (SVG e `bandeiras.json`) | ver seção "Emojis e bandeiras" |
| Apresentações | `apresentacoes` | PDFs de apresentações, para `slide_de_pdf.py` |

## Codex CLI

O padrão da skill é `codex exec --skip-git-repo-check --sandbox workspace-write "<mensagem>"`, sequencial, timeout de 900 s, com login por conta ChatGPT (mesmo padrão de `imagens-de-destaque/scripts/gerar_lote.py`). Os scripts fixam o modelo com `-m` porque o do `~/.codex/config.toml` pode ser recusado pela conta.

**Modelo:** quem desenha é a ferramenta de imagem embutida do Codex; o modelo do agente só repassa o prompt e salva o arquivo. Prefira o modelo mais barato que entregue a mesma imagem (mesma imagem e mesmo tempo com bem menos cota semanal; meça no `rate_limits.used_percent`). Modelos menores às vezes reescrevem o prompt, então `gerar_imagem_codex.py` e `imagens-de-destaque/scripts/gerar_lote.py` pedem o prompt literal, conferem a última chamada ao gerador no log da sessão (`~/.codex/sessions`) e refazem com a reserva quando houve reescrita. Quando o gerador devolve vazio, o modelo às vezes **copia uma imagem antiga** (outra capa ou outra sessão) para o destino e responde como se tivesse gerado. Os dois scripts só aceitam o arquivo se ele bater visualmente (miniatura 32×32) com uma imagem criada em `~/.codex/generated_images` durante a própria execução; senão descartam e refazem com a reserva. Troque os modelos por `CODEX_MODELO` / `CODEX_MODELO_RESERVA`. Template de prompt de marca e dimensão 1536×1024 das capas: `imagens-de-destaque/references/contexto-do-projeto.md`.

## Bancos públicos

| Fonte | Chave | Licença típica | Estado |
| --- | --- | --- | --- |
| Wikimedia Commons | não precisa | varia por arquivo (CC, domínio público) — o script grava a de cada um | pronto |
| Pexels | `PEXELS_API_KEY` ou Keychain `<KEYCHAIN_PREFIXO>-pexels-api-key` | Pexels License (uso comercial, sem atribuição obrigatória) | precisa de chave gratuita |
| Pixabay | `PIXABAY_API_KEY` ou Keychain `<KEYCHAIN_PREFIXO>-pixabay-api-key` | Pixabay Content License | precisa de chave gratuita |

Guardar a chave no macOS (cada máquina, uma vez; não digite a chave em chat):

```bash
security add-generic-password -a "$USER" -s "${KEYCHAIN_PREFIXO:-skills}-pexels-api-key" -w
```

O `-w` sem valor pede a chave no terminal. Para trocar uma chave errada, apague antes: `security delete-generic-password -s "${KEYCHAIN_PREFIXO:-skills}-pexels-api-key"`. Chave com tamanho estranho (HTTP 401 na primeira busca) costuma estar incompleta. A chave grátis se pede em pexels.com/api e pixabay.com/api/docs. Em Linux ou Windows, use as variáveis de ambiente ou o gerenciador de segredos do sistema.

## Bancos de vídeo público usados

- **NASA Image and Video Library** (`images-api.nasa.gov`, sem chave): busca por `?media_type=video&q=…`; o `collection.json` de cada item lista os MP4 (`~medium.mp4` é 1280×720). Muitos vídeos têm entrevista, legenda e o logo no canto: escolha o trecho por mosaico (`ffmpeg -vf fps=1/2,tile=8x5`) e recorte o logo. Trechos baixados com aprovação ficam em `midia/banco-publico/`, registrados em `registro-fontes.jsonl`.
- **Wikimedia Commons** (vídeo): pouco material com licença comercial; prefira itens CC0.

## Efeitos sintetizados

`$ATIVOS_DIR/marca/audio/sfx-sintetizados/` guarda os efeitos gerados pelo próprio acervo (`scripts/sfx_sintetizados.py`, ffmpeg): whoosh-curto e -longo, riser e riser-curto, impacto e impacto-curto, sub-drop, pop, tick, click, brilho, sucesso, conexao, varredura-reversa, pad-swell e a família de entrada de objeto. WAV 48 kHz estéreo, pico em −3 dBFS. Não têm autor nem licença de terceiros a arquivar. Método de uso: `sonoplastia.md`.

## Bancos de áudio

`buscar_audio.py` usa **Openverse** (agrega Freesound, Jamendo e Wikimedia Commons; API anônima, limite diário) e **Wikimedia Commons**, sem chave. Pixabay Music, Mixkit, YouTube Audio Library, Free Music Archive e Incompetech são manuais — licenças e regras em `roteiro-motion-design/references/trilha-e-audio.md`.

## Figma

Leitura do layout: use a skill de design do seu projeto (`figma`), se instalada.

## Bancos de ícones e logos

Ordem de busca para ícone ou logo: (1) `marca/icones` e `midia/logos-de-ferramentas`; (2) as fontes abaixo. Licença conferida nas páginas oficiais; reconfira antes de uso público.

| Fonte | O que tem | Licença | Como baixar |
| --- | --- | --- | --- |
| [svgl.app](https://svgl.app) | logos de marcas e ferramentas, versões para fundo claro e escuro, wordmark | código MIT; o logo continua marca do dono | fonte nº 1 de `logos-de-ferramentas/` |
| [theSVG](https://thesvg.org) | 7.400+: 4.675 logos de marca, badges de login, ícones de arquitetura AWS, Azure, Google Cloud e Kubernetes; variantes default, mono, claro, escuro e wordmark | código MIT; ícones são marca registrada de cada dono | npm `@thesvg/cli`, CDN jsDelivr, manifesto `/api/registry.json`, servidor MCP |
| [SVG Logos](https://svglogos.dev) | logos de marcas e de produtos de tecnologia | open source, licença exata não declarada na página — conferir no repositório antes de uso público | `cdn.svglogos.dev/logos/<nome>.svg` |
| [Lordicon](https://lordicon.com/icons/wired/outline) | ícones animados (Lottie), coleção Wired Outline | grátis: crédito obrigatório (base CC BY-ND 4.0 com uso comercial permitido); PRO: sem crédito | download no site |

- **Logo de terceiro é uso nominativo** (mostrar que a ferramenta existe ou é ensinada): não altere cor nem proporção fora do guia da marca e não sugira parceria.
- **Pasta de logos vazia ou só com README:** svgl e theSVG cobrem a recuperação; logo que só tinha favicon provisório pode sair do theSVG.
- **Lordicon grátis** é ND (sem derivação): recolorir para a cor da marca pode exigir o plano PRO. Até o responsável confirmar o plano, vale o que diz a seção dos Lottie.

## Emojis e bandeiras

**Emojis** — `midia/emojis/`: PNG 160×160 transparentes, estilo de um conjunto de emojis (ex.: Apple, Noto, Twemoji), uma imagem por emoji (versões com e sem seletor de variação unidas), sem variações de tom de pele. `emojis.json` traz nome e palavras-chave no idioma do projeto (`mercado.idioma`), categoria e arquivo; o script `buscar_emoji_bandeira.py` espera os campos `nome_pt`, `nome_en`, `subgrupo`, `shortcode`, `palavras_chave_pt`, `emoji` e `arquivo` (renomear exige ajustar o script). Limites: 160 px borra em peça grande (acima de ~120 px na tela use fonte vetorial, Noto ou Twemoji); a arte de cada conjunto tem licença própria (a da Apple serve a peça de comunicação, não a redistribuição nem a elemento de marca).

**Bandeiras** — `midia/bandeiras/`: SVG de países (`paises/4x3` e `paises/1x1`, 250 ISO, pacote flag-icons, MIT), organizações e regiões (UE, ONU, Liga Árabe, ASEAN, Inglaterra, Escócia, Catalunha…), subdivisões do seu país (estados, províncias, comunidades; Wikimedia Commons, link por arquivo em `bandeiras.json`; conferir a página do arquivo antes de uso comercial) e `diversidade/` (bandeiras de orgulho, gênero, neurodiversidade e deficiência, só com licença livre). `bandeiras.json` traz nome, continente, capital e `grupos` (g7, g20, brics, mercosul, cplp, uniao-europeia, america-latina, principais-mercados, ou os do seu mercado). **Os grupos são recortes editoriais**: a composição de BRICS e G20 muda, conferir antes de afirmar em conteúdo.

Busca: `scripts/buscar_emoji_bandeira.py "foguete"`, `"sao paulo" --tipo bandeira`, `--grupo brics --tipo bandeira`. Reconstruir ou ampliar: baixe de novo as fontes acima (os scripts de montagem não fazem parte da skill). Em thumbnail e carrossel, bandeira entra como adesivo ou azulejo, não solta.

## Política de licença

Trate todo uso como comercial se a marca vende ou promove algo. CC0, domínio público, Pexels e Pixabay: livres. CC BY: livre com crédito na peça. BY-SA, NC, ND e desconhecida: o script recusa. Exceção só com `--aceito-licenca` e decisão do usuário.

## Ícones animados (Lottie)

Uma pasta de ícones Lottie recoloridos (JSON, 60 qps) pode vir de uma coleção de terceiro com licença própria (ex.: Wired Outline da Lordicon: o plano gratuito exige crédito; o pago dispensa). **Registre a licença junto da pasta.** Uso interno e testes: livre. **Peça pública: só depois de o responsável confirmar o plano** (ou com o crédito exigido). Entram na HyperFrames pelo runtime Lottie (`hyperframes` › `references/runtimes.md`), seekável quadro a quadro. Método de recolorir e conferir: skill `animacao-lottie`.

## Ampliação e recorte fora do modelo de imagem 

Ampliar resolução e recortar fundo são os dois pedidos em que o modelo generativo redesenha o
rosto. O método está em [preservação de identidade](preservacao-de-identidade.md) §4; os
executores candidatos ficam aqui. **Confira o que está instalado na sua máquina** — instalar depende de autorização do usuário, e o comando exato se confere com `--help` antes do primeiro uso real.

| Trabalho | Candidato | Licença e pré-requisito | Status |
| --- | --- | --- | --- |
| Ampliar sem redesenhar | **Upscayl** (app, roda offline, motor Real-ESRGAN) | backend AGPL-3.0; exige placa de vídeo compatível com Vulkan — integrada de notebook costuma falhar | a testar |
| Ampliar por linha de comando | `real-esrgan-ncnn-vulkan` / `upscayl-ncnn` | mesmo motor, mesmo requisito de Vulkan | a testar |
| Recortar em lote | **rembg** (CLI Python; `rembg i` para arquivo, `rembg p` para pasta) | MIT; Python 3.10+; modelo baixa no primeiro uso e fica em `~/.u2net/` | a testar |
| Recortar uma foto, sem instalar nada | Pré-Visualização do macOS (Remover Fundo, salva PNG) | nativo | disponível (macOS) |
| Restaurar rosto, pele e cabelo ao ampliar  | **SeedVR2** (ByteDance, difusão em 1 passo; 3B e 7B). Vias: fluxo pronto do ComfyUI (busca "SeedVR2" nos Templates), CLI `inference_cli.py` do nó `numz/ComfyUI-SeedVR2_VideoUpscaler` para pasta inteira, ou API de terceiro | Apache-2.0 no modelo (`ByteDance-Seed/SeedVR2-7B`) e no nó, conferido no Hugging Face e no GitHub; reconfira a licença vigente — saída pode ir para peça comercial. Num Mac o **3B** cabe (Metal, sem BlockSwap); o 7B pede placa de 24 GB ou versão fp8/int8 | a testar |

**SeedVR2 não é Upscayl.** É difusão: recupera textura melhor, e por isso também pode inventar pinta,
poro ou fio que não existiam. Toda saída dele passa pelo `scripts/medir_fidelidade.py` (abaixo) além do
gate visual. SUPIR e HYPIR ficam fora: o README de cada um declara uso só não comercial.
Antes de rodar o 7B localmente, ou de qualquer API paga, rode 5 fotos reais no Space gratuito do 3B no
Hugging Face e compare: se o 3B já resolve, não há motivo para o resto. Treinar um ampliador próprio
(professor e aluno) só se justifica com volume alto e repetitivo — sem esse volume, trate como hipótese.

**Detalhe inventado ou apagado, medido** (`scripts/medir_fidelidade.py`): reduz a
ampliada ao tamanho da original e compara a textura fina (alta frequência) das duas em janelas
locais. Onde a ampliada tem muito mais textura → **inventado** (pinta, mancha, fio novo); onde tem
muito menos → **apagado** (sarda, cicatriz, ruga sumida; pele plástica); a mediana avisa quando a
imagem inteira foi alisada. Devolve frações, PSNR e um mapa colorido. Roda com
`uv run --with numpy --with pillow` (o Python do sistema não tem numpy). Testado em pares sintéticos;
os limiares (1,8× e 0,45×) são ponto de partida: calibre com 10–20 pares reais olhados a 100%. Semelhança de identidade facial é outra métrica (um modelo de embedding de rosto, como FaceNet, rodado localmente: vetor de rosto é dado biométrico, guarde fora da pasta compartilhada); nenhuma das duas métricas dispensa olhar.

Para retrato, o modelo indicado do rembg é `birefnet-portrait` (qualidade alta, arquivo grande).
A opção que tira a cor de fundo grudada no cabelo aparece na fonte externa como `-dc` e **não foi
confirmada na documentação oficial** — conferir em `rembg i --help` antes de registrar como fato.

Dados conferidos em páginas de terceiros e no repositório dos projetos; preço e
limite de plano de ferramenta de IA não entram neste arquivo, porque mudam sem aviso.

