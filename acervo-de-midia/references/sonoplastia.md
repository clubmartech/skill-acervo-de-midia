# Sonoplastia — som de vídeo, do briefing à conferência

Abra quando for escolher trilha, desenhar efeitos, misturar ou conferir o áudio de um vídeo. Complementa `trilha-e-audio.md` (de `roteiro-motion-design`: bibliotecas, licenças, rodízio) e `receitas-de-video.md` (comandos de ffmpeg). Tudo aqui é conhecimento de método, escrito para a pilha HyperFrames + ffmpeg; as fontes públicas das ideias estão na documentação das skills externas de motion e vídeo, quando instaladas.

**Premissa que governa o resto:** quem produz não ouve o resultado como o público. Toda decisão de som se apoia em quatro pernas: estrutura que se sabe que funciona, níveis calibrados, **números medidos** (`scripts/checar_audio.py`) e uma imagem (espectrograma). Se o usuário puder ouvir, a escuta dele vale mais que qualquer métrica — peça.

## 1. Briefing de som (escreva antes de montar)

Seis linhas bastam. Sem elas a trilha vira o que o modelo faz por hábito.

| Campo | Pergunta |
| --- | --- |
| Sensação | que emoção o som dá, e por quê (marca, público, ritmo do corte) |
| Papel | a música **conduz** os cortes, ou a **interface/voz** conduz e a música fica por baixo? |
| Energia por cena | baixa, média ou alta em cada cena — vem do roteiro, não do gosto |
| Andamento | BPM escolhido (uma barra = 240 ÷ BPM s). Cortes caem nas batidas |
| Efeitos | mapa de eventos (§4) |
| Diferente do último porque | gênero, andamento ou timbre que mudaram (rodízio) |

## 2. Escolher a música

- **Combine com o cliente do cliente.** Trilha de lançamento de SaaS reprovada para filme de serviço doméstico: o público pede calor, não "epic".
- **Calma ainda precisa de pulso.** Trilha sem batida soa sonolenta contra cortes rápidos e exige ganho alto para ser ouvida.
- **O vício a evitar:** quatro-no-chão a 120–128 BPM para qualquer marca. Energia é nível, não gênero: "dinâmico" decide *quando* o ritmo entra, a marca decide o gênero. Famílias de groove para variar: quatro-no-chão (clube, direção), backbeat (quente, humano), meio-tempo (grande, moderno), quebrado (rápido, jovem), sem bumbo (calmo, premium).
- **Marca de tecnologia, educação ou serviço B2B** (adapte ao seu nicho) cabe em: pulso mínimo sem bumbo, meio-tempo a 90–110, breakbeat, UK garage, híbrido cinematográfico. Evite vocal, humming, ukulele/assobio corporativo, "trailer hit", drop de EDM e riser genérico em peça calma.
- **Tom (tonalidade):** não deixe cair em lá menor por hábito; escolha. Afine bumbo e baixo à tônica — soam como um só instrumento.
- **Biblioteca humana editada ao quadro costuma vencer trilha gerada por IA** que "soa de marca". Gerada serve para rascunho.
- **Entregue 2–3 opções** com a mesma loudness integrada, para o cliente comparar música e não volume. Sempre mande também a versão só-música.
- **O responsável ouve antes do portão do plano:** as 2–4 candidatas vão já cortadas na duração do vídeo, numa página local com um player por faixa e o nome/licença ao lado. Escolher trilha por link ou descrição não vale como aprovação.
- **Trilha sintetizada que segue o plano:** `scripts/trilha_sintetizada.py plano --plano plano.json --seed N`. O JSON leva `bpm`, `duracao`, `cta` e `secoes` com energia 1–4 (1 pad · 2 + arpejo · 3 + bumbo e chimbal · 4 + palma e baixo), copiadas da curva de energia do plano de edição. O script põe riser no compasso antes de cada subida, 1 tempo de pausa antes do CTA, resolve na tônica e termina em silêncio. Seeds diferentes geram versões (tom, progressão, arpejo); anote o seed escolhido na ficha para reproduzir. Ideia destilada de uma skill de terceiro sem licença; código próprio desta skill.

## 3. Editar a música ao quadro (como um editor de música)

- **Grade de batidas:** estime BPM e primeira batida; confira se o compasso não está uma batida deslocada olhando onde o grave entra, não só o detector.
- **Emenda por compassos inteiros** (múltiplos de 4 batidas) para manter a frase musical. Junta com crossfade de ~25 ms que **termina exatamente no tempo forte**. O primeiro trecho começa em 0 s, senão o `amix` do ffmpeg desloca tudo.
- **Parada seca:** 0,3–0,5 s de silêncio antes do maior impacto. O silêncio dobra o golpe seguinte. É também o lugar da fala-clímax.
- **Faça o drop pousar:** um passa-altos subindo (40→300 Hz) nos 2 s antes e uma queda de ~2,5 dB **depois** do compressor de barramento (antes dele o compressor achata). Se o clímax não mede mais alto que a cena anterior, o drop não existe.
- **Final:** use o último acorde da própria trilha ou uma cauda de reverb ≥ 1,5 s; nada novo depois do último golpe. Fade-in de 5 ms no primeiro sample (som cheio no primeiro sample estala).
- **Trilha longa ou gerada: um trecho contínuo, golpe no instante-chave.** Em vez de emendar, recorte um único trecho em que o maior golpe da música (primeiro ataque forte depois do buraco: bumbo, stab ou topo de um swell; em trilha de bumbo regular, qualquer tempo forte serve) caia na cena-chave do vídeo (a virada ou a promessa). `deslocamento = instante do golpe na trilha − instante da cena-chave`. Tem de ser **positivo**, para o vídeo não abrir em silêncio; se der negativo, escolha outro take. Comece o fade-out na primeira batida **depois** do cartão final e leve-o até o último quadro, para o corte não cair no meio de um fill. Comando: `ffmpeg -ss <deslocamento> -t <duração do vídeo> -i trilha.wav -af "afade=t=in:d=0.03,afade=t=out:st=<batida depois do cartão>:d=<resto>:curve=qsin" trilha-ajustada.wav`. **Confira medindo:** o maior ataque até 0,5 s da cena-chave deve ficar a ≤ 0,05 s dela (um swell pode pesar até 0,2 s depois); o `checar_audio.py` lê os pousos. Se a trilha for gerada por serviço pago, o gasto e a licença seguem o §8 e a decisão é do dono.
- **Mapa de energia:** gancho (filtrado ou seco) → construção (riser, rufo) → **buraco** (⅛–½ batida de silêncio) → drop na promessa → verso mais fino onde há texto para ler → quebra antes da prova → drop 2 com uma camada que o 1 não tinha → logo/CTA com cauda. Algo muda a cada 2–4 compassos; um loop de 1 compasso repetido por 8 soa como molde.

## 4. Mapa de efeitos (todo evento visível ganha uma decisão — ou um silêncio deliberado)

Para um efeito que disputa espaço com a voz, compare o mesmo trecho em duas versões com a **mesma voz, trilha e ganho de saída**: A sem o efeito e B com ele. Anote evento, quadro/timecode, origem/licença do som, nível no trecho e decisão. Use `scripts/checar_audio.py` e escute as duas; o pico ou a loudness sozinhos não provam inteligibilidade. Para uma **marca institucional ou de produto**, retenha o som se ajudar a localizar clique, transição ou estado. Para uma **voz pessoal** (criador, especialista), retenha se preservar a naturalidade e reforçar uma virada da fala; diante de empate, prefira silêncio. Não marque como ouvido o que só foi medido.

| Na tela | Som | Tempo |
| --- | --- | --- |
| Texto/logo que "bate" | impacto com sub na tônica; golpe maior = + prato | no quadro exato do pouso |
| Corte/transição | whoosh **curto e macio**, sem energia abaixo de 150 Hz, subida de 80–400 ms | começa **2–3 quadros antes** do pouso visual (cedo soa sincronizado, tarde soa quebrado) |
| Corte grande | riser **até** o corte + impacto **no** corte | impacto no quadro do corte |
| Itens que surgem (cartões, pills) | pop afinado na escala, um por item, pan pela posição x | em cada aparição |
| Número que sobe | tick a cada troca de dígito, tom subindo; mesma curva de easing da imagem | calculado da curva |
| Digitação | tecla por caractere, do mesmo cronograma do texto | por caractere |
| Clique/toggle | click curto; sucesso → "sucesso"; erro → buzz | no toque |
| Glitch | glitch ou ticks rápidos | sobre o efeito |
| Brilho/varredura de luz | shimmer agudo | junto da varredura |
| Revelação grande | riser antes + varredura reversa terminando nela + buraco + impacto | quadro da revelação |
| Cartão final | último golpe + cauda ≥ 1,5 s | no último golpe |

### Entrada de objeto (o que mais se ouve num vídeo de motion)

O kit tem uma família própria (`sfx_sintetizados.py`): `entrada-whoosh`, `pouso`, `pouso-leve`, `encaixe`, `zap`, `glitch`, `swish-agudo`, `boom-espacial`, `drone-cosmico`.

| O objeto… | Som | Onde começa o arquivo |
| --- | --- | --- |
| voa e pousa (cartão, bloco, pill) | `entrada-whoosh` + `pouso` (pesado) ou `pouso-leve` (pequeno) | o whoosh tem o pico no fim: comece **0,30 s antes** do quadro do pouso; o pouso cai **no** quadro |
| cai com gravidade e quica | `entrada-whoosh` + `pouso`; amasse o objeto 2 quadros no pouso (squash) | pouso no primeiro contato, não no fim do quique |
| encaixa no lugar / liga a outro | `encaixe` (dois cliques) ou `conexao` | no fim do movimento de encaixe |
| entra digital (dado, interface, holograma de UI) | `zap` | no primeiro quadro visível |
| atravessa a tela leve (texto, linha) | `swish-agudo` | junto do início do movimento |
| é revelado no espaço / corte grande | `boom-espacial` (grave longo) | no quadro do corte |

Tamanho manda no som: objeto grande = mais grave e mais alto; pequeno = mais agudo, curto e baixo. Vários objetos em sequência: alterne o volume ±10% para não soar colado.

Regras de mão:
- **Um whoosh por transição**, nunca dois no mesmo instante. Quanto menor o elemento, mais baixo e curto o som.
- Som repetido (tick, pop, passos) **varia um pouco** a cada vez (±1 semitom ou taxa 0,92–1,08), senão soa colado.
- **Micro-som em todo movimento mecânico pequeno** (encaixe, giro, pouso de painel) — usando gravação real ou sintetizada limpa — dá a sensação de produzido.
- **Sons da família da marca:** um a quatro sons que só o vídeo daquela marca teria. Exemplo para uma marca de tecnologia e dados: bip de dado afinado na escala, estalo de teclado, "conexão" (dois tons que se encontram) quando linhas se ligam, estalo suave quando um anel se fecha.
- **Logo sônico:** motivo de 2–4 notas, simples, tocado no logo e uma vez antes como aviso. Se a música já resolve no logo, não ponha outra assinatura por cima (tons brigam).

### Som padrão por uso e por tipo de vídeo (exemplo de mapa)
Escolha ouvindo lado a lado, com o efeito visual, numa página local de comparação (até 3 sons por uso, marcados por tipo: aula · vídeo · reels). **Fonte única:** um `sons-por-uso.json` na pasta de áudio do projeto (`$ATIVOS_DIR/marca/audio/sfx-padrao/`) — sons já tratados (48 kHz, pico −3 dBFS, ≤ 4 s) + o mapa por tipo. Os mixers dos três modelos usam `producao-de-video/scripts/sons_padrao.py`: o nome antigo do evento vira o **uso**, o uso vira a lista do **tipo** do vídeo (o 1º é o principal; o mesmo uso repetido faz **rodízio**, para nunca soarem duas iguais), e o som é alinhado pelo **pico** ao instante visual. Som marcado com um tipo vale só para ele; sem marca vale para todos. Para mudar: refaça a escolha na página e rode o padronizador da skill `producao-de-video`. A tabela abaixo é um **mapa de exemplo**; monte o seu com os sons do seu kit.

**Sincronia é das skills, não do usuário:** (1) o mixer alinha o pico do som ao instante da imagem; (2) depois do render, `scripts/sincronizar_efeitos.py video.mp4 SFX_MAP.json --aplicar` mede o desvio de cada golpe na imagem real e grava `SFX_AJUSTES.json` no projeto; (3) o mixer lê esse arquivo na mixagem seguinte — só o áudio é refeito. Medido num vídeo aprovado de 64 s: de 11 para 27 de 29 golpes a ±45 ms em uma passada.

| Uso | Aula | Vídeo | Reels |
| --- | --- | --- | --- |
| cama e ambiente | `drone-cosmico` | `drone-cosmico` | `drone-cosmico` |
| antes da revelação | `riser-curto` | `riser-curto`, `riser-tique-acelerando` | `riser-curto`, `riser-tique-acelerando` |
| golpe-assinatura (1 por vídeo) | `sub-drop` | `sub-drop` | `sub-drop` |
| luz e brilho | `brilho-sinos` | `brilho-sinos` | `brilho-sinos` |
| capítulo e cartão final | `longo-pad-que-sobe` | `longo-pad-que-sobe`, `sonniss-transition-frantic-sha` | `longo-pad-que-sobe` |
| cartão ou objeto pesado | `pouso-vidro-suave` | `pouso-vidro-suave` | `pouso-vidro-suave` |
| clique do cursor | `cc0-click-002` | `cc0-mouseclick1` | `cc0-mouseclick1` |
| CTA final (único tonal) | `cta-ding-curto` | `cta-ding-curto`, `cc0-confirmation-001` | `cta-ding-curto` |
| efeito 20 decodificação | `sonniss-readout-thin-long` | `tech-decodificacao`, `sonniss-readout-thin-long` | `tech-decodificacao` |
| digitação e terminal | `digitacao-teclas` | `digitacao-teclas` | `digitacao-teclas`, `tick` |
| revelação no espaço | `boom-espacial` | `espaco-whomp`, `boom-espacial` | `boom-espacial` |
| glitch | `sonniss-elecmisc-impact-electr`, `sonniss-uiglitch-designed-glit` | `sonniss-elecmisc-impact-electr`, `sonniss-uiglitch-designed-glit` | `sonniss-elecmisc-impact-electr`, `sonniss-uiglitch-designed-glit`, `glitch` |
| efeito 22 holograma | `cc0-forcefield-001` | `tech-holograma`, `cc0-forcefield-001` | `tech-holograma` |
| efeito 21 HUD | `sonniss-beepmed-thermometer-be`, `cc0-forcefield-000` | `sonniss-beepmed-thermometer-be`, `cc0-forcefield-000` | `tech-hud-trava`, `sonniss-beepmed-thermometer-be`, `cc0-forcefield-000` |
| item que surge | `pop-clique-duplo` | `pop` | `pop` |
| efeito 39 lâmpada | `tech-interruptor-filamento`, `sonniss-mechclik-usalightswitc` | `tech-interruptor-filamento`, `sonniss-mechclik-usalightswitc` | `tech-interruptor-filamento`, `sonniss-mechclik-usalightswitc` |
| linha que liga elementos | `tech-laser-varredura` | `tech-laser-varredura` | `tech-laser-varredura`, `conexao` |
| efeito 38 neon | `tech-neon-partida` | `tech-neon-partida` | `tech-neon-partida` |
| pill ou ícone pousando | `pouso-leve` | `pouso-leve` | `cc0-drop-002` |
| golpe de título | `golpe-tambor-seco`, `impacto-curto`, `golpe-estalo` | `golpe-tambor-seco`, `impacto-curto`, `golpe-estalo` | `golpe-tambor-seco`, `impacto-curto`, `golpe-estalo` |
| troca de cena | `whoosh-ar`, `whoosh-zip-digital` | `whoosh-zip-digital` | `swish-agudo`, `whoosh-zip-digital` |

## 5. Fonte do efeito
Fontes gratuitas com licença conferida (Sonniss, Mixkit, Pixabay, Freesound CC0…) e o que não serve: [`fontes-de-sfx-gratuitas.md`](fontes-de-sfx-gratuitas.md).
: gravado, de biblioteca, sintetizado ou gerado

| Fonte | Quando | Cuidado |
| --- | --- | --- |
| **Sintetizado por nós** (`scripts/sfx_sintetizados.py`) | whoosh, riser, impacto, pop, tick, click, brilho, sucesso, varredura reversa, pad | zero download, zero licença, determinístico. Limpa é bom; **tom puro de seno soa "de brinquedo" em batida mecânica** (thock, tecla): para isso use gravação real |
| **Biblioteca livre** (`buscar_audio.py`) | texturas reais (teclado, papel, passos) | CC0 / domínio público / CC BY; filtro passa-altos 150–220 Hz e passa-baixos 9–11 kHz, fades sem clique |
| **Gravação própria** | produto do cliente, som da interface | quem fornece responde pela licença |
| **IA que gera som/música** | rascunho, ideia de timbre | **ver §8** |

## 6. Misturar

- **Vozes calibradas:** voz a −16 LUFS (picos ≤ −1 dBFS); efeitos 3–6 dB abaixo da música, exceto golpes-herói; música ~5 dB abaixo da voz enquanto fala e perto do nível dela nas pausas.
- **Sidechain** (música sob a voz): `sidechaincompress` com limiar baixo, razão ~3, ataque ~15 ms, release ~350 ms, chave = barramento da voz. Cuidado em cima: no primeiro teste a música ficou 10 dB abaixo e o público disse "não tem música" — meça, não confie em número de cabeça.
- **Baixo tem um dono por vez:** bumbo e baixo/808 no mesmo golpe brigam; deixe um carregar ou abaixe o baixo sob o bumbo. Mantenha abaixo de ~120 Hz em mono.
- **Lama:** pads e teclas com passa-altos em 150–250 Hz.
- **Caixa de som pequena:** impacto só de grave **some no celular**. Ponha uma camada de 100–250 Hz nos impactos e confira sempre também com passa-altos em 200 Hz.
- **Nível de efeito por evento, na banda do próprio efeito**, contra uma renderização só-música: alvo ≈ +3–4 dB na banda, limite de ~4 dB na faixa de 2–8 kHz (a que o ouvido mais sente). Piso de nível sobre parada seca e intro esparsa, senão "+N dB sobre a música" fica inaudível. Teto: nenhum efeito mais de ~6 dB acima do pico local da música (8 dB para golpe-assinatura). Efeitos a menos de 0,15 s entre si: ×0,6.
- **Âncora do efeito é o pico, não o começo do arquivo**: `inicio_na_timeline = instante_visual − (pico_no_arquivo − corte_de_entrada)`. Use só o trecho útil do arquivo (sem a espera inicial nem cliques extras), com fade de 1–3 ms na entrada de um clique e 5–20 ms na saída, mais em caudas longas — sem dissolver o ataque. Se o pré-ataque cair antes do vídeo começar, reveja a escolha; não empurre o som em silêncio.
- **`volume=-18dB` é atenuar o arquivo em 18 dB**, não chegar a −18 dBFS. Ganho por arquivo e por evento; nunca normalize todos os efeitos ao mesmo pico. Com voz, misture com `amix=normalize=0` (senão o ffmpeg abaixa a fala) e, se a soma estourar, **baixe os efeitos antes** de recorrer ao limitador.
- **Som pontua informação:** não ponha efeito em todo corte nem alterne tipos mecanicamente. Silêncio também é escolha.
- **Guarde o mapa de efeitos usado** (arquivo, trecho, pico, instante, ganho, motivo) junto do projeto, para reajustar sem refazer.
- **Vídeo falado: a voz é a régua** (caso de um vídeo de apresentador com reclamação de "efeitos sobrepondo a voz"). (1) **Nivele a voz a −16 LUFS antes de misturar**: a fala tratada entrou a −34,9 LUFS, a compressão comandada por ela não disparava e a normalização final subiu os efeitos junto. (2) **Efeitos num grupo próprio**: corte de −6 dB em 3,2 kHz (onde mora a consoante) e `sidechaincompress` com a voz como chave (limiar 0,05, razão 6, ataque 5 ms, release 250 ms). (3) **Meça cada efeito contra a voz** na mesma janela de 400 ms: sob a fala, ≤ −10 dB; o golpe-assinatura, ≤ −6 dB; fora da fala (corte, cartão final), livre. Resultado: voz −16, efeitos −28,8 LUFS integrados. O aviso de "golpe não pousa" sob a fala é aceito: a fala vence.
- **Cama sob voz: −20 LU abaixo da fala, medido por trecho** (v3 do mesmo caso: "o som de fundo ainda está muito alto"). A v2 tinha subido a música junto com a voz e ela ficou **até 7 LU acima** da fala — só a medição separada (voz sozinha × música sozinha, por trecho de fala) mostrou. Regra: renderize `mus-solo` e `voz` à parte e confira cada trecho (alvo −18 a −23 LU); envelope **plano** durante a fala, variação só onde a fala para. Para vídeo narrado use `trilha_sintetizada.py fala --duracao N`: pad grave + brilho > 5 kHz, sem percussão e sem notas na faixa da voz.
- **Um ajuste por rodada e nomeado por tempo** ("0:12, whoosh −2 dB"). A janela entre "não ouço nada" e "quero quebrar o notebook" é de poucos dB.
- **Reclamação de "esse whoosh"?** Primeiro ouça a versão só-música naquele ponto: rufo de caixa e riser da própria trilha soam como whoosh.

## 7. Loudness e entrega

| Destino | Integrada | Pico real |
| --- | --- | --- |
| Instagram, TikTok, YouTube (normalizam por volta de −14) | −14 LUFS | ≤ −1 dBTP |
| Peça calma/premium | −16 a −15 LUFS | ≤ −1 dBTP |
| Plataforma que não normaliza | −12 a −11 LUFS (só gênero de clube) | ≤ −1 dBTP |

Saída em AAC 192 kbps, 48 kHz. Limitador puxando mais de 6 dB = algum barramento está pontudo (efeitos ou bateria): abaixe-o em vez de esmagar o mix. Entregue sempre uma **versão só-música** e guarde as anteriores.

## 8. Música e som gerados por IA: licença antes de qualidade

- **Meta AudioCraft (MusicGen, AudioGen):** o **código** é MIT, mas os **pesos dos modelos são CC-BY-NC 4.0** (conforme o README oficial; reconfira a licença vigente antes de usar): **uso comercial proibido**. Como a marca publica com fim comercial, **não use** música ou efeito saído desses pesos em peça publicada. Exige GPU e baixa gigabytes. Serve, no máximo, para rascunho interno que nunca vira entrega.
- **Serviços de geração de áudio** (ElevenLabs, Suno, Stable Audio etc.): os termos comerciais variam por plano e mudam; **leia os termos do plano antes** e arquive a licença junto da faixa, como se faz com Pixabay. Nada de gerar "no estilo de artista X".
- **Geração em partes:** serviços de plano de composição não respeitam a duração por seção; trate o arranjo (emenda por compasso, §3) e não regenere até acertar.
- **Imagem e voz seguem a mesma regra:** voz de teste nunca vai para o ar; voz final com licença comercial ou pessoa que consentiu.

## 9. Conferir (sem ouvir)

**Nunca declare escuta que não houve:** waveform, medição e retranscrição não provam que a mix é agradável. Escreva "medido, não ouvido".
 — `scripts/checar_audio.py`

1. **Números:** loudness integrada, faixa (LRA), pico real, e **balanço por banda** (sub, grave, médio-grave, médio, presença, ar). Faixas de referência da fonte (para mix conduzido por música; vídeo conduzido por voz fica mais baixo em sub e grave, e isso é normal): sub −8…−4, grave −7…−3, médio-grave −16…−10, médio −20…−14, presença −26…−18, ar −30…−18 dB (ambiente e lo-fi ficam mais baixos em sub e ar). Avisa de lama, som opaco, aspereza, arco de energia plano, final abrupto.
2. **Pousos:** com `--em 4,9,14,20.4` ele mede quanto a loudness sobe em cada instante (antes × depois). Impacto que não sobe ≥ 3 LU não é impacto.
3. **Espectrograma** (`--espectro`): toda batida é uma faixa vertical clara **sobre** a linha do seu tempo (nem antes, nem depois); drops mais densos e brilhantes que intros; o buraco antes do logo é uma coluna escura; risers são diagonais que terminam no corte; a cauda some até o preto antes do fim; sem faixa constante nos médio-graves (lama) nem no topo (chiado).
4. **Compare com a versão só-música** e diga honestamente se alguém ouviu: medida não julga gosto.

## 10. Nunca duas iguais

Quem reconhece a trilha primeiro é o **groove** (onde caem bumbo, caixa e chimbal) e o **timbre** (kit e instrumentos); depois andamento e tom; os acordes por último. Trocar só os acordes não faz uma trilha nova. O rodízio de `buscar_audio.py` evita repetir arquivo; **evite também repetir andamento, família de groove e kit** do vídeo anterior, e inclua pelo menos um som da família da marca (§4).
