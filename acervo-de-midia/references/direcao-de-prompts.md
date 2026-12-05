# Direção de prompts de imagem

Vale para tudo o que vai ao gerador de imagem (Codex ou outro): a fila do acervo visual, as imagens avulsas (`gerar_imagem_codex.py`) e as séries de carrossel. As capas de blog seguem o template próprio de `imagens-de-destaque` (consistência do acervo já publicado); a seção 8 mostra o que dá para somar a ele sem quebrar a coerência.

**Variáveis.** Os blocos abaixo usam marcadores entre colchetes, preenchidos do contexto e do `marca.json`: `[MARCA]` = `marca.nome`; `[DESCRIÇÃO DA MARCA]` = `marca.descricao` traduzida para o inglês, em poucas palavras (ex.: "a B2B accounting software company"); `[COR_PRIMARIA]` = `cores.primaria` com nome e hex (ex.: "deep blue (#2563EB)"); `[PÚBLICO]` = região e perfil das pessoas retratadas, vindos de `mercado.paises` e `publico.principal`. O estilo de luz (baixa chave, sombras pretas, uma só cor saturada) é o padrão do método: se a sua marca é clara e solar, troque "true-black shadows" por "soft white fill" e mantenha a regra de **uma única cor saturada, vinda de uma fonte de luz nomeada**.

**Texto dentro da imagem (régua de pesos):** peça sempre `semi-bold geometric sans-serif with clean, even strokes, not extra-black`. Evite `heavy`, `black`, `chunky`, `bold` solto e `huge`; o modelo engrossa o traço e o título perde harmonia com o resto. Em peça composta em HTML, título em 600.

## 1. O que estava fraco nos prompts antigos

| Problema | Onde aparecia | Efeito |
| --- | --- | --- |
| "Ultra-realistic 8K" como estilo | metáfora e capas | o modelo não usa resolução como instrução; o termo puxa o visual plástico e supernítido de banco de imagem |
| Lista longa de proibições repetida em todo prompt | metáfora ("no chess pieces, no digital brain, no robot hands") | nomear o objeto às vezes o coloca na cena; a lista não variava pelo registro |
| Sem composição | todos | título sem lugar, sujeito no centro, corte 4:5 e 1:1 cortando o que importa |
| Cor como "predominant colors" seguida da lista da paleta | todos | o modelo tinge a cena inteira com a cor da marca; não diz **de onde** vem a luz colorida |
| Cenas duplicadas no mesmo lote | 3 cenas de mulher com caixas, 2 crianças de óculos coloridos, 5 portais quase iguais, variações do mascote idênticas nas duas referências | regra: nenhuma metáfora repetida por lote |
| Logo pedido na camiseta do mascote | mascotes 3D e realista | o modelo inventa um logo errado; logo entra depois, no design |
| "Pixar-quality" | mascotes | nome de estúdio no prompt; o estilo se descreve, não se nomeia |
| Paleta corporativa genérica, fundo branco, flat | primeiros infográficos feitos sem consultar a marca | fora da marca. Não reutilizar |
| Capitalização do título fixada no prompt sem ver o idioma | infográficos verticais | siga a capitalização do idioma e do estilo da marca (em português, por frase) |

## 2. Anatomia do prompt (nesta ordem)

O modelo pesa mais o começo. Cada prompt sai assim, em inglês:

1. **Propósito e registro.** Uma linha: o que é a imagem e para quem.
2. **Cena.** Sujeito físico, ação e materiais. É a única parte que muda de imagem para imagem.
3. **Luz e cor.** Fontes de luz com nome ("um tubo de LED na cor primária visto de lado"). `[COR_PRIMARIA]` é a **única cor saturada**; preto de verdade nas sombras, nunca cinza ou azul-marinho.
4. **Câmera.** Lente, abertura, altura e textura dos materiais.
5. **Composição.** Formato, onde fica o sujeito, onde fica o título e qual corte precisa funcionar (seção 4).
6. **Referência.** Se houver imagem anexada: o que manter e o que trocar.
7. **Evitar.** Curto e próprio do registro.

## 3. Registros: quando usar cada um

| Registro | Para quê | Formato | Bloco (texto abaixo ou variação do mesmo formato) |
| --- | --- | --- | --- |
| Metáfora física | capa, verbete, notícia, fundo de slide de abertura | 3:2 ou 2:3 | `metafora` |
| Bastidor | produto ou serviço, LP, comunidade, "como é na prática" | 3:2 ou 2:3 | `bastidor` |
| Cor chapada | aviso, lançamento, peça de humor leve | 3:2 ou 1:1 | `papel` (ver ressalva abaixo) |
| Sistema | fundo de carrossel, hero, banner, gancho | 2:3 ou 3:2 | `sistema` |
| Portal | abertura de série, manifesto | 3:2 ou 2:3 | `portal` |
| Mascote (se a marca tiver) | assinatura afetiva (abertura e fechamento, nunca peça de dado) | 1:1 ou 2:3 | `mascote_foto`, `mascote_3d`, `mascote_real` |
| Personagens | ilustração de público, acessibilidade, diversidade | 2:3 | `personagem` |

**Ressalva do registro cor chapada:** é uma foto com fundo cheio na cor primária. O layout da peça segue a base neutra definida pela identidade da marca; a cor cheia fica dentro da foto. Se o responsável decidir que nem dentro da foto vale, troque o fundo por branco puro.

### Textos dos blocos (para colar fora do script)

**Metáfora.** `Editorial still-life photograph for [MARCA], [DESCRIÇÃO DA MARCA]: one real, physical object or small scene stands in for an idea. Scene: [CENA]. Low-key lighting: one soft key light from the side (outdoors, the scene's own single light source), deep true-black shadows (pure black, never gray or navy) and one [COR_PRIMARIA] light as the only saturated color, used as a rim light, a practical lamp or a reflection on the object. Whites stay clean and neutral. Medium-format camera, 90mm lens, f/5.6. Real materials with visible texture (paper fiber, brushed metal, wood grain, fine dust in the light). Quiet, precise and premium, like an editorial magazine photograph: photographed, not rendered. [COMPOSIÇÃO] Avoid: text, letters, numbers or logos; screens showing content; holograms or floating interfaces; glowing digital brains, robots, chess pieces, light bulbs, puzzle pieces, rockets, handshakes; cyan, teal or multicolor neon; rainbow or iridescent effects; lens flares; plastic CGI look.`

**Bastidor.** `Candid documentary photograph for [MARCA], [DESCRIÇÃO DA MARCA]: a real working moment at night. Scene: [PESSOA: idade, aparência, coerente com o [PÚBLICO]] [TAREFA CONCRETA]. Available light only. A [COR_PRIMARIA] LED strip or a monitor glow seen at an angle is the cool light; a small warm desk lamp adds an orange rim, the only warm accent. The scene is mostly black. 35mm lens, f/1.8, eye level or over the shoulder, shallow depth of field. Real skin texture, natural asymmetry, flyaway hair, relaxed hands with five fingers. Mid-action, not posing. Screens face the person: we see their back or edge, never their content. [COMPOSIÇÃO] Avoid: looking into the camera with a stock smile; suits in a glass corporate office; readable text, logos on devices or clothing; holograms, VR headsets, robots; cyan or magenta neon; watermark; extra or fused fingers.`

**Sistema.** `Abstract background for [MARCA] typography, photographed for real rather than rendered. Scene: [MEIO FÍSICO: fibras de vidro, contas de vidro, light painting, longa exposição]. Lit only by [COR_PRIMARIA] light on pure black (#000000). One hue plus white highlights; deep black covers at least 60% of the frame. Shallow depth of field turns the far parts into soft bokeh. Macro or long-exposure photography. Sparse, quiet and elegant: fewer, finer lines rather than more. [COMPOSIÇÃO] Avoid: cyan, magenta or rainbow colors; iridescent chrome; lens flares; text, numbers or symbols; busy sci-fi detail; CGI look.`

Os demais blocos (papel, portal, mascote e personagens) seguem o mesmo formato: propósito e registro, cena, luz e cor, câmera, composição, evitar.

## 4. Composição por uso

| Uso final | Gere em | Instrução de composição |
| --- | --- | --- |
| Capa de artigo | 3:2 (1536×1024) | sujeito no terço direito; 40% da esquerda vazio e calmo para o título; sujeito dentro dos dois terços centrais, para o corte 1:1 |
| Slide de carrossel (4:5) | 2:3 (1024×1536) e corte 4:5 | sujeito nos 60% de baixo, fora dos 10% de cima e de baixo; terço de cima vazio para o título |
| Story e Reels (9:16) | 2:3 e corte 9:16 | sujeito no centro, nada importante nas faixas de 200 px de cima e 380 px de baixo (interface da rede) |
| Thumbnail do YouTube (16:9) | 3:2 e corte 16:9 | sujeito grande no terço direito, rosto ou objeto cortando a borda; espaço para no máximo 4 palavras à esquerda |
| Banner de perfil profissional (ex.: LinkedIn, 1584×396) | 3:2 e corte 4:1 | sujeito numa faixa horizontal entre 35% e 65% da altura, do lado direito; o avatar cobre o canto inferior esquerdo |
| Mascote e personagem | 1:1 ou 2:3 | corpo inteiro, três quartos, câmera na altura do peito, figura com 80% da altura, centrada e **igual em toda a família** |

## 5. Variações por tema

**Regra do acento:** a cor primária continua sendo a luz principal. Se a marca organiza o conteúdo em áreas ou temas com cor própria, a cor do tema entra como **um único detalhe físico** (fio, etiqueta, pequena luz, borda pintada) de no máximo 5% do quadro; tema cuja cor é a própria cor primária não ganha acento. Nunca dois temas com a mesma cor no mesmo quadro. Sem cores por tema, ignore o acento e troque "accent-colored" por "primary-colored" nas cenas.

A tabela abaixo é uma **biblioteca de exemplo para marketing e tecnologia**; para outro nicho (saúde, direito, varejo, indústria), refaça as linhas com o mesmo molde: cada tema ganha três metáforas físicas (cenas prontas para o campo `Scene:`, cada uma com um objeto concreto e uma relação observável), uma tarefa de bastidor e um meio para o fundo de sistema. Tudo em inglês, pronto para colar.

| Tema (exemplo) | Metáforas físicas | Bastidor | Sistema |
| --- | --- | --- | --- |
| 1 Fundamentos de MarTech | (a) an architect's drafting table with a large blank sheet, one drawn grid, a steel ruler and a pencil in the primary color · (b) a toolbox opened flat, every tool in its own fitted slot, one slot empty · (c) a transit map pinned to a dark wall, one route traced in primary-colored thread | drawing a system map on a whiteboard seen at a steep angle, marks unreadable | thin primary-colored threads connecting brass pins on a black board |
| 2 Operações de Marketing | (a) a row of identical glass jars filled to different levels, each with a blank tag · (b) a restaurant kitchen pass at night, plates lined up in order under one heat lamp · (c) a clipboard checklist of blank lines, every box ticked but one, a pencil resting on it | moving blank sticky notes across columns on a glass wall | a long-exposure trail of light moving through evenly spaced rings |
| 3 Lógica e Pensamento Crítico | (a) a balance scale weighing two unequal stacks of paper · (b) a magnifying glass on a page of fine print with one line in focus · (c) a fork in a gravel path at night, one branch lit by a lamp post glowing in the primary color | a person thinking over an open notebook, pen paused above the page | a single bright point splitting into two thin diverging lines |
| 4 Desenvolvimento e Infraestrutura | (a) the back of a server rack with neatly combed cables, one cable with a small accent-colored tag · (b) a manifold of copper pipes and valves, one valve open · (c) a wall of perfectly fitted wooden drawers with blank brass plates | a developer at a terminal seen from behind, the screen a soft unreadable glow | a grid of tiny glass beads on black, one row lit |
| 5 UX, Produto e Persona | (a) a worn footpath cutting across a manicured lawn beside an unused paved walkway · (b) a brass door handle polished bright by use while the rest of the door is dull · (c) a single footprint in fresh sand beside a tailor's measuring tape | a user interview across a small table, a notebook between them | a soft path of light bending around an obstacle |
| 6 SEO, Conteúdo e Busca | (a) a library card-catalog drawer pulled open, one card raised above the rest · (b) a lighthouse beam crossing a dark sea and touching one small boat · (c) a compass needle pointing at a single book on a dark shelf | an editor marking up a printed draft with a pencil, marks unreadable | a beam of primary-colored light sweeping across a field of tiny reflective points |
| 7 Dados, Métricas e Performance | (a) glass test tubes in a rack with liquid levels rising like a curve · (b) a surveyor's tripod and level on a hillside at dawn · (c) an analog gauge with no numbers, its needle resting just short of the red zone | an analyst studying a printed chart with no numbers, pen in hand | rising columns of primary-colored light of different heights |
| 8 Governança, Acesso e Risco | (a) a ring of brass keys on a hook, one with a small accent-colored tag · (b) a vault door slightly ajar, light slipping through the gap · (c) a folded document sealed with intact wax | locking a filing cabinet at the end of the day | a grid of locked brass lockers, one door outlined in light |
| 9 CRM, Segmentação e Automações | (a) a wooden card index box with dividers, one accent-colored divider tab · (b) a postal sorting rack of pigeonholes with letters sorted by size · (c) a florist sorting stems into separate buckets by kind | a sales rep with a headset taking notes during a call | points of light grouping themselves into distinct clusters |
| 10 Legislação e Privacidade | (a) a frosted-glass partition with a blurred silhouette behind it · (b) an envelope sealed with primary-colored wax beside a letter opener · (c) a heavy curtain closed, a thin line of light at its edge | signing a printed agreement, the text out of focus | a soft glow in the primary color behind frosted glass |
| 11 Canais, Publicidade e Mercado | (a) rooftop antennas at dusk, one pointing in a different direction · (b) a fishing net cast over dark water, one float painted in the accent color · (c) paper boats leaving a dock into different canal channels | a media buyer reviewing printed ad proofs spread on a desk | radiating arcs of light from one source, unequal in reach |
| 12 CRO, Pesquisa e Experimentação | (a) two nearly identical paper cups side by side, one with a small accent-colored mark · (b) a row of petri dishes under one lab lamp · (c) footprints in dust leading to only one of two doors | two prototype phones side by side on a desk, screens dark | two parallel light trails, one slightly brighter |
| 13 Marketing Conversacional | (a) two tin-can telephones joined by a taut string across a dark table · (b) a café table for two at night, two cups, one chair pulled out · (c) the brass mouthpiece of an old ship's speaking tube | a person smiling while typing a reply on a phone | two points of light trading a thin pulse along a line |
| 14 Fundamentos de IA | (a) a player-piano roll punched with holes, keys pressed by no one · (b) a Jacquard loom weaving a pattern from a chain of punched cards · (c) a conductor's baton resting on a closed score | a person comparing two printouts beside a laptop, thoughtful | a dense pattern of tiny points resolving into a clear shape |
| 15 Integrações e Automações | (a) a railway switch where two tracks merge into one · (b) a chain of travel plug adapters linking plugs of different countries · (c) a small gear driving two larger gears on a shared shaft | patching cables into a panel with care | thin lines converging into a single node of light |

Para uma peça de um tema: cole a metáfora escolhida (a, b ou c) no campo `Scene:` do bloco do registro e gere no formato do uso (seção 4); use a linha de bastidor ou de sistema para os outros registros. Não repita a mesma letra (a, b, c) de um tema dentro do mesmo lote.

## 6. Sequências: séries que parecem uma sessão de fotos

Um carrossel com imagem pede **continuidade**: mesmo cenário, mesma luz, mesma câmera, e só uma coisa muda por quadro. Funciona assim:

1. **Bíblia da cena** (uma frase fixa em todos os prompts da série): cenário, móveis, luz, lente e altura de câmera.
2. **Gere o primeiro quadro** e confira.
3. **Passe o quadro anterior como referência** (`-i`) nos seguintes, com a frase `Same set, same light, same camera position as the attached image; only change: [MUDANÇA].`
4. Gere 2:3 e corte 4:5. Título sempre no terço de cima.

### S1 · Do caos ao sistema (metáfora, 5 quadros)
Bíblia: `a dark wooden operations desk seen from a fixed 45-degree high angle, one LED strip in the primary color along the back edge, a small warm lamp on the left, 50mm lens.`
1. a tangle of black cables, adapters and loose notes covering the desk
2. two hands separating the cables into a few neat bundles
3. the bundles routed into one small patch panel at the back of the desk
4. one single cable glowing in the primary color, connecting the panel to a closed laptop
5. the desk clean and empty except the panel and the laptop; the warm lamp off, only light in the primary color (fundo do CTA)

### S2 · O mapa do território (metáfora, 5 quadros)
Bíblia: `a large folded paper map on a black table, top-down view, one desk light in the primary color from the top right, fine paper texture, 50mm lens.`
1. the map closed, a brass compass resting on it
2. the map half unfolded, creases visible
3. the map fully open, a few brass pins placed at scattered points
4. thread in the primary color stretched between the pins, forming one route
5. wide shot: the finished map with the route, the compass beside it, empty table space on top for the title

### S3 · Peças soltas, depois estrutura (objeto monocromático, 4 quadros)
Bíblia: `matte white blocks on a pure black stage, one soft top light, a thin primary-colored rim from behind, 85mm lens at table height.`
1. a dozen matte white blocks dropped in a crooked pile
2. one block sliding off the pile in mid-air
3. the blocks assembled into a neat stepped structure
4. the structure glowing in the primary color from the bottom row upward

### S4 · Uma noite de operação (bastidor, 5 quadros, mesma pessoa)
Bíblia: `a marketing operator in her thirties (match the region and profile of the audience), dark hair tied up, plain dark t-shirt, in a small dark office at night, primary-colored LED strip on the wall, warm desk lamp, 35mm lens.`
1. arriving and switching on the desk lamp
2. sticking blank notes in columns on the wall
3. working on the laptop, seen over the shoulder, screen unreadable
4. a short call on the phone, looking at the wall of notes
5. switching the lamp off, the primary-colored strip still on

Pessoa gerada pode ilustrar o **papel** (operadora, analista). Nunca pode fazer o papel de cliente, aluna, paciente ou depoimento.

### S5 · Luz cósmica (sistema, 5 quadros)
Bíblia: `pure black space, light in the primary color only, macro long-exposure look, 100mm lens.`
1. one tiny point of light in the primary color
2. the point opening into a thin ring
3. a few points joined by hair-thin threads
4. a sparse network filling the lower half of the frame
5. a tunnel of thin rings receding to the center

## 7. Gerar ou desenhar?

Antes de gastar uma geração, confira se a peça não sai melhor desenhada (HTML e SVG, sem Codex):

| O pedido é… | Faça |
| --- | --- |
| dado, número, comparação, processo, lista, framework | desenhe (`infograficos`, `carrossel`); imagem gerada não carrega dado |
| relação entre áreas ou ferramentas | grafo desenhado (nós em círculo com a cor do tema e rótulos nas arestas) |
| gancho visual de capa sem dado | metáfora ou sistema gerado, ou um fundo vetorial oficial da marca (se houver) |
| pessoa real (fundador, porta-voz) | foto do acervo, nunca rosto gerado |
| atmosfera de abertura e fechamento | sistema, portal ou mascote |

## 8. Capas de blog: o que somar ao template sem quebrar o acervo

O template de `imagens-de-destaque` fica como está (consistência das capas já publicadas). Duas linhas podem entrar **no fim** dele sem mudar o visual:

- `Composition: put the subject in the right third and keep the left 40% calm and empty; keep the key subject inside the central two thirds.`
- `Avoid: light bulbs, puzzle pieces, rockets, handshakes, chess pieces, glowing digital brains; lens flares.`

E troque "ultra-realistic 8K" por "editorial still-life photograph, medium-format camera, 90mm lens" **só em lote novo, depois de um teste A/B de 4 capas** com o responsável, porque muda a textura do acervo.

## 9. Conferir antes de usar

Mãos e dedos · olhos e simetria do rosto · texto ou letra que escapou · escala entre objetos · tela virada para a pessoa · marca d'água e logo de terceiro · cor dominante (a cor primária sem ciano espúrio, preto sem cinza) · espaço do título livre no corte final. Imagem de IA passa por revisão humana antes de publicar.

## Como rodar

- **Fila do acervo (opcional):** se o seu projeto mantém uma fila de geração em lote, aplique as cenas e os blocos acima antes de gravar os pedidos e não rode a reescrita no meio de um job em andamento.
- **Imagem avulsa:** monte o prompt pelos blocos e chame `gerar_imagem_codex.py "<prompt>" --estilo livre`. O padrão `--estilo foto` antepõe o estilo-base das capas (cores do `marca.json`) e pode conflitar com estes blocos.
