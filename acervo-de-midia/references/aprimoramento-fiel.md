# Aprimoramento fiel de imagem

Melhorar legibilidade e ampliar uma imagem existente exige preservar seu conteúdo. O objetivo é reduzir defeitos observáveis; detalhes ausentes não podem ser tratados como fatos recuperados. Um prompt orienta o executor, mas não garante identidade perfeita nem resolução nativa.

Se a mesma pessoa vai passar por mais de uma edição, ou se o rosto já mudou numa saída anterior, leia antes [preservação de identidade](preservacao-de-identidade.md): ordem dos pedidos, instrução persistente e recuperação de deriva.

## Escolher o modo

| Pedido | Decisão |
| --- | --- |
| Ampliação e limpeza com máxima fidelidade | Preferir processamento conservador sem síntese de conteúdo, quando disponível e autorizado. Redução de ruído e nitidez também podem apagar textura: usar intensidade baixa e comparar. |
| Reconstrução por IA | Usar somente quando compatível com a autorização; declarar que detalhes podem ser inferidos. Se o usuário exigir ausência de invenção, não apresentar reconstrução generativa como recuperação comprovada. |
| Foto antiga com novo cenário, luz ou aparência atual | É transformação editorial; usar os modelos de edição, com alterações explicitamente autorizadas. |
| Captura de tela, logo, rótulo, gráfico ou documento | Preferir reexportação da fonte ou ampliação conservadora. Não regenerar letras, números ou símbolos para parecerem mais nítidos. |

## Procedimento

1. Abra a imagem e registre arquivo, dimensões em pixels, proporção, orientação, formato, transparência e perfil de cor quando disponível. Identifique ruído, compressão, desfoque de movimento ou falta de foco; não confunda grão autoral, bokeh e textura com defeito.
2. Fixe invariantes: identidade, idade aparente, anatomia, expressão, olhar, mãos, pose, roupa, cabelo, objetos, textos, fundo, câmera, enquadramento, perspectiva, luz e cor. O pedido de melhoria não autoriza embelezamento, correção anatômica ou substituição de conteúdo.
3. Defina o tamanho final em largura × altura. Se vier apenas “4K” ou “8K”, explicite a interpretação: por exemplo, lado maior de 3840 ou 7680 pixels, mantendo a proporção; 3840×2160 e 7680×4320 só se a origem for 16:9. Não recorte, estique ou acrescente bordas para caber. Distinga resolução pedida, saída nativa e eventual ampliação posterior.
4. Escolha ferramenta que aceite a imagem original como entrada e suporte o tratamento autorizado. Consulte [executor e limites do projeto](contexto-do-projeto.md). Não prometa tamanho, preservação de perfil ou canal alpha sem conferir a capacidade e o arquivo final. Se a ferramenta não permitir cumprir o requisito, entregue a limitação e uma alternativa concreta.
5. Aplique somente limpeza, redução moderada de artefatos e nitidez controlada. Preserve transições, textura e profundidade de campo. Não aumente contraste, saturação, exposição ou alcance dinâmico por padrão; não relumine nem adicione aparência cinematográfica.
6. Salve uma nova versão, sem sobrescrever o original. Preserve o perfil e a transparência quando suportados; qualquer conversão deve ser registrada. Não use sucessivas regenerações para tentar reparar a deriva de outra geração: retome a fonte original.
7. Execute o gate abaixo e entregue original, resultado, comparação e ficha: dimensões de entrada/saída, método, ajustes, limitações e status de revisão humana.

## Prompt reutilizável

> Aprimore a imagem de referência fornecida com tratamento conservador. Preserve identidade facial, idade aparente, anatomia, proporções, expressão, direção do olhar, mãos, pose, cabelo, roupas, acessórios, objetos, textos e fundo. Mantenha posição dos elementos, ângulo da câmera, enquadramento, perspectiva e proporção da imagem. Preserve cores, balanço de branco, relações tonais, direção e qualidade da luz, contraste e sombras da referência. Reduza ruído digital e artefatos de compressão somente até o ponto em que a textura autêntica permaneça. Aplique nitidez moderada sem halos, contornos duplicados, pele plástica ou brilho artificial. Preserve desfoque intencional e grão autoral. Não invente poros, fios, letras ou padrões que não sejam discerníveis na fonte. Onde faltar informação, mantenha a ambiguidade em vez de fabricar detalhes. Não estilize, embeleze, relumine, recorte, distorça, adicione ou remova conteúdo. Tamanho solicitado: [LARGURA × ALTURA EM PIXELS], mantendo a proporção original. Informe se houver limitação de resolução ou reconstrução inferida.

O placeholder é preenchido antes de executar. Restrições vão no próprio prompt quando a ferramenta não tiver campo negativo. Pedir “preservação de 100%” não dispensa revisão nem transforma uma saída generativa em reprodução exata.

## Gate de verificação

- Abra original e resultado lado a lado, com enquadramento completo e mesma escala de exibição; confira composição, bordas, proporção, cores e luz.
- Inspecione regiões correspondentes a 100%: olhos, boca, dentes, cabelo, mãos, pele, tecidos, textos e fundo. Use apenas as regiões presentes. Compare também o resultado reduzido às dimensões originais para separar aumento de pixels de mudança de conteúdo.
- Reprove deriva de identidade, forma, pose ou expressão; elemento acrescentado/removido; texto alterado; halo, oversharpening, textura repetida, suavização plástica ou mudança de cor/luz. Detalhe inventado não conta como ganho de qualidade.
- Rode `uv run --with numpy --with pillow scripts/medir_fidelidade.py original resultado --mapa mapa.png` e abra o mapa: vermelho é textura que a original não tinha (inventada), azul é textura que sumiu (apagada). Os avisos (inventado > 0,2% da imagem, apagado > 2% da área com textura, imagem inteira alisada ou afiada demais) dizem **onde** olhar a 100%; é sinal, não veredito. Mede na escala da original: poro de 1 px da fonte só o olho confere (2026-12-02).
- Meça largura, altura e proporção do arquivo final, confira formato, abertura e canal alpha quando aplicável. Registrar 4K/8K no prompt ou no nome não comprova resolução. Métricas de semelhança sozinhas não provam fidelidade facial.
- Declare **aprovado tecnicamente**, **reprovado** ou **pendente**, com evidências e limitações. Revisão humana continua necessária antes de publicar; sem imagem de teste, o método permanece sem validação visual.

## Como interpretar os prompts de referência

Aproveitar: invariantes explícitos, redução de compressão, nitidez moderada e rejeição de pele plástica. Ajustar: remover todo ruído pode apagar textura; “recuperar poros” pode inventar detalhes; fidelidade absoluta é critério de revisão, não promessa do modelo. Rejeitar no modo conservador: iluminação cinematográfica, contraste dramático e expansão tonal, pois alteram a aparência pedida como invariante. “ProRes” é codec de vídeo, não parâmetro de qualidade de uma fotografia; use formato e dimensões reais.

Referência técnica: [Apple ProRes White Paper](https://www.apple.com/final-cut-pro/docs/Apple_ProRes.pdf). Prompts fornecidos pelo usuário em 2026-10-10, adaptados como método sem garantias de resolução ou reconstrução factual.
