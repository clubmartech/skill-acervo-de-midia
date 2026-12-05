# Fila do acervo visual — como processar os pedidos

Fluxo **opcional**, para quem mantém uma página ou painel de acervo visual (galeria de imagens de IA, fotos, thumbnails, marca, logos de ferramentas, carrosséis, bandeiras, screenshots e pastas a criar) em que uma pessoa marca itens e escolhe uma ação. A página não gera nada: ela grava o pedido num armazenamento (um banco do próprio artefato/painel, uma planilha, um arquivo `pedidos.jsonl`) e a execução acontece quando o responsável pede **"processa a fila do acervo visual"**. Sem esse painel, use a tabela de ações abaixo como checklist para pedidos avulsos.

## Estrutura do armazenamento (adapte os nomes ao seu painel)

| Coleção | Quem escreve | Conteúdo |
| --- | --- | --- |
| `pedidos` | a página | `item`, `acao` (`apagar` · `regerar` · `expandir` · `revisar` · `variacao`), `prompt`, `estado` (`pendente` · `feito` · `recusado`), `criadoEm`, `nome`, `cat`, `rel`, `pasta`, `local`, `sub` |
| `extras` | o agente | item novo que aparece na galeria com selo "novo": `cat`, `sub`, `nome`, `rel`, `t` (miniatura WebP em data URI, 240 px), `w`, `h`, `fmt`, `kb`, `desc`, `pai`, `prompt`, `origem`, `dt` |

O agente, ao processar, escreve de volta no pedido: `estado`, `resposta` (texto curto que a página mostra), `resultados` (lista de ids de `extras` criados) e `atualizadoEm`. Toda escrita leva controle de versão (`if_version` ou equivalente) para não sobrescrever o trabalho de outra sessão.

## Caminho do arquivo

`rel` é relativo a `ATIVOS_DIR` (ou à raiz do projeto, se o painel assim definir). Se `local` apontar para um disco externo, `rel` é relativo à pasta cadastrada para ele. Logos de ferramentas: `<pasta de logos>/<categoria>/<arquivo>` (ver `pastas.json`).

## Passos

1. Consulte `pedidos` com `estado == pendente`. Agrupe por ação e **resuma no chat** o que vai fazer (quantos itens, quais pastas) antes de mover ou gerar.
2. Execute por ação, um item de cada vez:

| Ação | O que fazer | Guarda |
| --- | --- | --- |
| `apagar` | criar `_descartar/` na pasta do arquivo e **mover** para lá (`mv`, ou a lixeira do sistema). Nunca apagar em definitivo. Registrar o caminho novo na `resposta` | reversível; só nos ativos do próprio projeto |
| `regerar` | Codex CLI com o arquivo como referência (`-i`) + direção da marca (`marca.json`, `imagens-de-destaque`) + o `prompt` do pedido. Salvar ao lado como `<nome>-regerada-AAAAMMDD.png` | rosto de pessoa real: preservar a semelhança; sem marca d'água, sem texto inventado |
| `expandir` | Codex CLI com o arquivo como referência e a instrução de ampliar o cenário em volta mantendo o sujeito e a luz; salvar como `<nome>-expandida-AAAAMMDD.png` | idem |
| `revisar` | abrir a imagem e conferir mãos e dedos, olhos e simetria do rosto, texto e grafia, escala entre objetos, perspectiva de mesa e tela (a tela fica virada para a pessoa), marca d'água e logo de terceiro. Responder em `resposta` com achados e nota (ok / ajustar / refazer) | não gera arquivo |
| `variacao` | Codex CLI com o arquivo como referência e o `prompt` do pedido; salvar como `<nome>-variacao-AAAAMMDD.png` (um número se houver mais de uma) | idem |
| `criar` (item da categoria **A criar**, pasta sem imagem) | ler o `README.md` da pasta (`rel` do item): ele traz o brief e os prompts prontos; montar um job por cena na fila de geração, com destino dentro da própria pasta, e deixar a fila rodar; ao terminar, o item vira pasta com imagens | uma pasta por pedido; sem referência de rosto de pessoa real |

3. **Codex:** chamar `codex exec -m <modelo> --skip-git-repo-check --sandbox workspace-write -i <arquivo> -- "<instrução>"` (modelo padrão de imagem: `CODEX_MODELO`; ver `contexto-do-projeto.md`), uma conta, sequencial. Na instrução diga que ele já é o Codex e deve usar a ferramenta nativa de imagem, sem executar `codex`. Se bater o limite de uso, pare, deixe o resto `pendente` e avise o horário.
4. **Depois de gerar:** conferir o PNG (assinatura, dimensão, olhar a imagem), criar o registro em `extras` com a miniatura (`PIL`, WebP 240 px) e atualizar o pedido.
5. **Recusar** (`estado: recusado`, com motivo) quando: a ação pedir redesenhar logo de terceiros (a página deve bloquear, mas confira); o arquivo não existir; o prompt pedir rosto gerado como cliente, aluno ou paciente.
6. Fechar com o resumo no chat: feitos, recusados, pendentes e onde estão os arquivos novos.

## O que não entra

Capas de blog em volume, modelos e templates costumam ficar fora do painel. Para incluí-los, amplie o inventário que alimenta a página e republique.

## Execução em lote sem o agente aberto (opcional)

A geração em lote não precisa do agente aberto: um runner agendado (LaunchAgent, cron, timer do sistema) pode ler a fila a cada poucos minutos. Ao bater o limite do Codex, ele lê o horário liberado na mensagem, grava `bloqueado_ate` no estado e dorme; passou do horário, retoma do job seguinte. **O agente só entra em dois momentos:** montar os jobs a partir dos pedidos e **sincronizar** o que ficou pronto (copiar para a pasta de ativos, criar `extras` e marcar os `pedidos` como `feito`). Sincronizar é do agente porque o agendador pode não ter acesso garantido à pasta sincronizada do projeto. O código desse runner não faz parte desta skill: se o seu ambiente não o tiver, mantenha os pedidos pendentes e informe a dependência; não crie pastas vazias para simular o serviço.
