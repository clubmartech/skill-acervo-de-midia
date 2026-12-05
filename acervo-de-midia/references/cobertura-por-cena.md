# Cobertura por cena — imagem de apoio do roteiro à edição

Fluxo para cobrir as cenas de apoio (B-roll) de um roteiro com material de banco público: busca por cena,
prévia em grade, aprovação humana no navegador, corte do trecho escolhido e entrega pronta para a edição.
Script: `scripts/cobertura_por_cena.py` (+ modelo `scripts/painel_cobertura.html`). Código próprio da
suíte; não usa código, texto nem nome de ferramenta de terceiros.

## Quando usar

Vídeo com várias cenas de apoio (YouTube longo, explicador, notícia em vídeo, VSL) em que vale revisar as
opções lado a lado antes de baixar. Uma imagem avulsa continua pelo caminho curto da skill
(`baixar_midia_publica.py buscar` → aprovação → `baixar --confirmo`). A ordem da skill não muda: acervo
local primeiro, Codex para cena inventada, banco público por último.

## Passo a passo

| # | Comando (em `scripts/`) | O que acontece |
| --- | --- | --- |
| 1 | `cobertura_por_cena.py iniciar --projeto PASTA [--formato 16x9\|9x16\|1x1\|4x5] [--todas]` | lê `PASTA/cenas.json` (de `producao-de-video/scripts/roteiro_para_brief.py`) e cria `cobertura/plano.json` com as cenas de tipo `broll`, `cena` ou `ilustracao`, ou com asset `banco`/`pendente` |
| 2 | editar `cobertura/plano.json` | escrever a `consulta` de cada cena (curta, concreta, **em inglês** rende mais), `midia` (`video` ou `foto`) e, se quiser, `fontes` (ex.: `["nasa"]`, `["filmes-arquivo"]`) |
| 3 | `buscar --projeto PASTA [--cena C03] [--fontes pexels,commons] [--max 8] [--substituir]` | consulta as fontes e guarda candidatos com miniatura, prévia, duração e licença; licença bloqueada nem entra |
| 4 | `painel --projeto PASTA` | gera `cobertura/painel.html` |
| 5 | revisão no navegador | escolher ou recusar por cena, tocar a prévia, **marcar entrada e saída** no player, deixar nota; modo storyboard mostra a sequência; "Baixar decisões" gera `decisoes.json` |
| 6 | `importar --projeto PASTA decisoes.json` | valida cena e candidato, registra revisor e data, guarda histórico das importações |
| 7 | `baixar --projeto PASTA` | **só lista** cena, fonte, licença, autor, tamanho e página, e sai sem baixar |
| 7b | `baixar --projeto PASTA --confirmo` | só depois do "sim" do responsável à lista: baixa, corta o trecho, enquadra no formato, entrega e registra |
| 8 | `exportar --projeto PASTA [--fps 30]` | gera EDL, CSV, JSON para o HyperFrames e créditos |
| — | `status --projeto PASTA` | onde parou e o próximo passo |

## O que sai em `PASTA/cobertura/`

- `entrega/CNN-assunto/CNN.mp4`: o trecho aprovado, H.264, `yuv420p`, faixa de TV, cor bt709, 30 fps, sem
  áudio, enquadrado no formato por preenchimento e corte central. Foto vira quadro parado com a duração da
  cena (o original fica ao lado). `origem.json` com fonte, página, autor, licença, entrada e saída na fonte,
  posição na timeline, revisor e nota.
- `registro-fontes.jsonl` do projeto; se o projeto estiver dentro da pasta de ativos, a mesma linha vai para o
  registro do banco público.
- `cobertura.edl` (CMX3600, para Premiere e DaVinci; abrir com a pasta `entrega/` ao lado e relinkar pelo
  nome do clipe se pedir), `cobertura.csv`, `cobertura-hyperframes.json` (cena, início, fim, arquivo,
  crédito) para a etapa de composição da `producao-de-video`, e `creditos.md`.
- O arquivo inteiro baixado não fica (`--manter-originais` guarda): a URL de origem está no registro.

## Regras

- Licença: as mesmas da skill (§ "Banco público — licença decide"). NC, ND, SA ou desconhecida não vira
  candidato; CC BY aparece marcada **crédito na peça** no painel, no `origem.json` e no `creditos.md`.
- Dois portões antes de qualquer download: escolha registrada no painel **e** `--confirmo` depois de o responsável
  aprovar a lista do passo 7. O painel mostra miniaturas e prévias direto das fontes no navegador de quem
  revisa; nada vai para a pasta do projeto antes do 7b.
- Avisos de fonte continuam: NASA sem logo e sem endosso; filmes de arquivo: conferir pessoas e marcas no filme.
- Pessoa de banco de imagem não vira cliente, aluno nem porta-voz da marca.
- Redes sociais (YouTube, Instagram, TikTok) ficam fora: ter a ferramenta de extração não dá direito de uso.
  Material de terceiro em notícia segue a captura editorial da `producao-de-video`, com fonte na tela.
- Trecho menor que a cena gera aviso; a decisão (segurar quadro, repetir, trocar) é da edição.

## Limites conhecidos

- Sem chaves do Pexels e do Pixabay (variável de ambiente ou Keychain), a busca padrão cai só no Commons,
  que traz mais ruído e mais CC BY. Para rotina, cadastrar as duas chaves (gratuitas) conforme
  `references/contexto-do-projeto.md`; NASA e filmes de arquivo entram por `fontes` quando o tema pede.
- Primeiro uso real (um vídeo explicativo com 9 cenas de escritório): no Commons, **vídeo** genérico
  de trabalho quase não existe (vieram discursos presidenciais, tutoriais longos, festas); **foto** rende
  mais. Antes de abrir o painel, faça a triagem: tire chefe de Estado e político, arquivo de processo
  judicial (títulos `EFTA0…`), guerra, diagrama técnico e evento identificável. Pessoa pública não vira
  figurante. Consulta curta (2–3 palavras) acha mais que frase descritiva.
- Prévia do Commons em `.ogv`/`.webm` pode não tocar em alguns navegadores (Safari); a miniatura aparece e
  a entrada/saída pode ser digitada.
- EDL não leva crédito nem efeito; CapCut não importa EDL (usar a pasta `entrega/` e o CSV).
- O painel salva o progresso no navegador (localStorage) por projeto; outro navegador começa do zero até
  importar as decisões.
- Rodar `baixar --refazer` acrescenta novas linhas ao registro (é um diário, não uma tabela).

## Conecta com

`producao-de-video` (etapa 3, mídia: `roteiro_para_brief.py` gera o `cenas.json`; a composição lê
`cobertura-hyperframes.json`) · [acervos em domínio público](acervos-dominio-publico.md) · `ganchos-de-video`
e `roteiro-video` (a coluna visual do roteiro vira a consulta) · `governanca-e-privacidade` (pessoa real).
