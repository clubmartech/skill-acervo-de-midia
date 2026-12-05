# Interface — acervo-de-midia

**Quando entra:** Acha, gera, edita e aprimora imagens, fotos e outras mídias. Busca primeiro no acervo; geração e edição seguem o executor autorizado. Usa bancos públicos com licença e confirmação. Use para "melhorar qualidade da imagem", "aumentar resolução", "upscale", "tirar ruído", "recuperar nitidez", "restaurar sem alterar", "editar foto", "tem foto de X?", "gera uma imagem", "ícone", "emoji", "bandeira" ou "b-roll". NÃO use para capa de artigo em lote (`imagens-de-destaque`) nem para cor e logo (`identidade-de-marca`).

**Recebe:** tipo de mídia, função, licença, referência original, dimensões finais, invariantes e alterações autorizadas

**Entrega:** assets ou imagem aprimorada em arquivo novo, com origem, dimensões, método, comparação de fidelidade e pendências de revisão

**Fronteira:** Aplica o método transferível. Contexto específico vem das referências; uma peça de canal usa a skill de produção do canal, quando houver. Não reabre decisões nem amplia a autorização.

## Componentes de contexto

Os caminhos abaixo são relativos à pasta desta skill (as skills da suíte ficam lado a lado na pasta de skills); se a skill citada não estiver instalada, siga sem ela. Abra somente o componente necessário ao pedido. A instrução atual do usuário e as permissões do ambiente prevalecem sobre estes contratos.

- **Contrato comum** — `../roteador-de-skills/references/interfaces/contrato.md`. Para preservar objetivo, autorização, fontes e passagem de trabalho.
- **Interlocutor** — `../roteador-de-skills/references/interfaces/interlocutor.md`. Ao conversar com o usuário ou distinguir interlocutor de autor da peça.
- **Negócio** — `../roteador-de-skills/references/interfaces/negocio.md`. Quando produto, público, promessa, números ou decisão da empresa importarem.
- **Escrita e linguagem** — `../roteador-de-skills/references/interfaces/linguagem.md`. Quando houver texto destinado a um público ou pessoa que assina.
- **Imagem e componentes visuais** — `../roteador-de-skills/references/interfaces/imagens.md`. Quando houver capa, fotografia, infográfico, carrossel ou visual de apoio.
- **Formatos e documentos** — `../roteador-de-skills/references/interfaces/formatos.md`. Ao escolher o artefato, o canal e o executor de documento ou peça.
- **Evidência de mercado e decisão** — `../roteador-de-skills/references/interfaces/mercado.md`. Quando conteúdo, planejamento, análise ou sistema depender de mercado, comportamento, oferta ou delegação de tarefas; dispensar pesquisa em tarefa simples.

## Relações

- **Se for necessário obter capa validada e, quando autorizado, associação ao conteúdo conferida → imagens-de-destaque** (`propria:imagens-de-destaque`). Entregue: seleção de assets com origem, licença, caminho e uso previsto; decisões, fontes, restrições e pendências preservadas. Localização: `../imagens-de-destaque/SKILL.md`.
- **Se for necessário obter peça única legível com proporção e composição verificadas → infograficos** (`propria:infograficos`). Entregue: seleção de assets com origem, licença, caminho e uso previsto; decisões, fontes, restrições e pendências preservadas. Localização: `../infograficos/SKILL.md`.
- **Se o próximo passo for renderizar vídeo → producao-de-video** (`propria:producao-de-video`). Entregue: seleção de assets com origem, licença, caminho e uso previsto; decisões, fontes, restrições e pendências preservadas. Localização: `../producao-de-video/SKILL.md`.
- **Quando precisar sintetizar efeito retrô local → sfx** (`externa:sfx`). Entregue: ação, textura, duração, evento e autorização. Localização: `../sfx/SKILL.md`.
- **Quando precisar gerar efeito realista por API com escopo autorizado → sound-effects** (`externa:sound-effects`). Entregue: ação, textura, duração, evento e autorização. Localização: `../sound-effects/SKILL.md`.

## Passagem e verificação

Passe objetivo, fatos com fonte, decisões já tomadas, artefatos, restrições e pendências. Reutilize o briefing; pergunte somente o que ainda muda materialmente a execução. Encaminhamento não é autorização para delegar a outro agente, publicar, enviar, gastar ou alterar outro sistema.

Conferir dimensões, proporção, legibilidade, identidade, integridade do arquivo e relação entre visual e mensagem.

A skill seguinte preserva a distinção entre fato, hipótese, exemplo e proposta. Memória pessoal, voz assinada e fatos do negócio permanecem nas respectivas fontes.
