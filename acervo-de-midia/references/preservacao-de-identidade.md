# Preservação de identidade entre edições

Abra quando a **mesma pessoa** passar por mais de uma edição: pose, roupa, luz, fundo, e no fim
um conjunto de fotos para usos diferentes. Os invariantes e os modelos de instrução estão em
[edição de foto de pessoa](edicao-de-foto-modelos.md); o tratamento conservador está em
[aprimoramento fiel](aprimoramento-fiel.md). Esta referência cobre o que falta nos dois: **como
não perder o rosto ao longo de uma sequência de pedidos**, e o que fazer quando ele já mudou.

Origem: avaliação de um guia externo trazido pelo usuário em 2026-10-12, reescrito no método da
casa. O fato que o sustenta é da própria OpenAI: o modelo de imagem do ChatGPT desenha uma imagem
nova a cada edição em vez de ajustar os pixels da foto, e preservar o sujeito é afirmação de
melhoria do modelo, não garantia. Prompt não trava identidade; o que trava é o procedimento.

## 1. Instrução persistente em vez de repetir o bloco

Ferramenta com projeto, pasta ou instrução de sistema (o Projeto do ChatGPT é o caso usado aqui)
guarda as regras uma vez e aplica em toda conversa dentro dela. Monte assim:

1. **Fotos de referência do rosto** nos arquivos do projeto — duas ou três, de frente e de três
   quartos, luz uniforme, sem óculos escuros e sem filtro. Mais de um ângulo dá ao modelo com o
   que conferir os traços.
2. **Instrução do projeto** com, nesta ordem: o que o projeto é; os invariantes de
   [edição de foto de pessoa](edicao-de-foto-modelos.md) §"Antes de qualquer modelo"; uma mudança
   por pedido, perguntando antes de seguir para a próxima; proibição explícita de embelezar,
   afinar, rejuvenescer, clarear dentes e alisar pele; nada de texto, logo, marca d'água ou
   acessório que não estava na foto; e **uma linha ao fim de cada imagem dizendo o que mudou**.
3. **Repetir o bloco no pedido não atrapalha.** A própria OpenAI recomenda repetir a restrição em
   cada edição, porque "igual ao anterior" carrega contexto mas perde regra no caminho.

A linha "o que mudou" é o que torna a conferência barata: sem ela, cada saída exige comparar tudo.

## 2. Uma mudança por vez, e nesta ordem

Pedir pose, luz e fundo juntos faz o modelo mexer nas três coisas — e o rosto vai junto.
Sequência: **pose → aprova → roupa → aprova → luz → aprova → fundo**. Cada aprovação é a foto
que serve de entrada da etapa seguinte.

Pose é a etapa de maior risco e não é óbvio por quê: a pose nova revela partes do corpo que não
existiam na foto original — a mão inteira, o antebraço, o caimento da roupa — e essas partes são
inventadas. Confira dedos, orelhas e emenda da roupa em toda troca de pose, mesmo quando o rosto
passou.

## 3. Quando o rosto já mudou

Não continue editando a versão errada: cada edição nova parte dela e a deriva se acumula.

1. **Volte à última versão boa.** Guarde-a com nome próprio no acervo antes de seguir editando.
2. **Peça o diagnóstico antes da correção.** Com a original e a editada lado a lado, pedir
   primeiro a lista do que mudou — formato do rosto, olhos, nariz, boca, sobrancelhas, pele,
   sinais, cabelo, idade aparente, expressão — e só depois uma versão corrigindo **apenas** esses
   pontos, preservando o que a edição acertou (pose, roupa, luz, fundo).
3. **Três tentativas é o limite.** Se o rosto continuar mudando, comece uma conversa nova com a
   foto original. Conversa longa acumula pequenas mudanças a cada turno.

Se uma região precisa ficar idêntica ao pixel, nenhuma instrução resolve: monte a edição aprovada
por cima da foto original em editor, ou entregue a limitação.

## 4. Dois pedidos que não são para o modelo generativo

| Pedido | Por que sai do modelo | Para onde vai |
| --- | --- | --- |
| Ampliar resolução | é o pedido em que o modelo mais redesenha o rosto, porque gera uma imagem nova | ampliador local, sem síntese de conteúdo — [executor do projeto](contexto-do-projeto.md) |
| Recortar o fundo | cabelo solto é onde o redesenho aparece primeiro | recorte local ou nativo do sistema — [executor do projeto](contexto-do-projeto.md) |

O método dos dois continua sendo o de [aprimoramento fiel](aprimoramento-fiel.md): invariantes
primeiro, original preservado, antes/depois conferido. Quando não houver ferramenta local à mão,
o pedido ao modelo entrega **melhora de nitidez e ruído do que já existe**, nunca detalhe novo —
e o rosto se compara com a original de todo modo.

## 5. Conferências que os outros gates não cobrem

Somar ao gate de [aprimoramento fiel](aprimoramento-fiel.md) e à conferência de
[edição de foto de pessoa](edicao-de-foto-modelos.md):

- **Transparência de verdade:** fundo vazio no canal alpha. Xadrez desenhado na imagem não é
  transparência; abra o arquivo sobre um fundo colorido para conferir.
- **Deriva acumulada:** compare sempre com a **foto original**, não com a etapa anterior. Duas
  etapas aceitáveis em sequência podem somar uma pessoa diferente.
- **Partes reveladas pela pose:** dedos, mãos, orelhas, emendas de roupa (§2).
- **Procedência declarada:** imagem de modelo de imagem sai com metadado de procedência e marca
  d'água invisível. Não apresente como foto sem edição onde isso importa — regra em
  `governanca-e-privacidade`.

Nada aqui cria gate novo: valem os dois existentes, com estes itens acrescentados.

## Histórico

2026-10-12: criado a partir da avaliação de um guia externo de edição de foto; sequência de
edições, instrução persistente, recuperação de deriva e rota para fora do modelo generativo.
Fatos voláteis do guia (preço e limite de plano) deliberadamente não registrados.
