# Receitas de vídeo — o que funcionou num teste de 30 s

Resultado de referência: um vídeo curto de apresentação do produto, em 9:16 e 16:9, montado com a HyperFrames (roteiro, fonte, MP4s). Os valores abaixo são pontos de partida: meça no seu material.

## Fala de gravação: nunca corte no meio da frase
- A VTT dá o tempo por linha, não por palavra. Ache o fim natural com `silencedetect` na janela do trecho e corte **dentro da pausa**: `ffmpeg -ss <ini> -t <dur> -i gravacao.mp4 -af silencedetect=noise=-38dB:d=0.12 -vn -f null -`. Num caso real, a frase longa terminava em ~17,0 s e a pausa ia até ~17,46 s; o corte antigo, em 10,95 s, parou no meio.
- Tratar a voz: `highpass=f=75, equalizer=f=3000:t=q:w=1.2:g=2.2, acompressor=threshold=-20dB:ratio=3:attack=8:release=140:makeup=3, loudnorm=I=-16:TP=-1.5:LRA=7`, mais `afade` de 40 ms na entrada e 250 ms na saída.
- Legenda por frases de até 6 palavras: divida cada linha da VTT por número de caracteres.

## Correção de cor
- Webcam de baixa resolução (ex.: 325×432 px): `crop → hqdn3d=2:1.5:3:3 → scale 2x lanczos → eq=contrast=1.07:brightness=0.015:saturation=1.12:gamma=0.97 → colorbalance=rs=0.02:bs=0.07:rm=0.015:bm=0.03:rh=0.03:bh=-0.01 → curves → unsharp=5:5:0.7`. Pele mais quente e sombra puxada para a cor secundária da marca (ajuste `colorbalance` à paleta).
- **Tom de pele de referência (uma decisão por projeto):** escolha um quadro aprovado como referência e guarde-o junto das receitas de vídeo; ele passa a valer para todos os frames gravados por câmera. Registre a medida dele (pele em L·a·b, matiz e saturação) e prefira referência dourada a rosada: uma versão anterior mais rosada costuma ser rejeitada como "mais quente" ou "fria" demais. Depois das curvas, uma **2ª passada** aplica o filtro em 3 quadros de cada trecho, mede e corrige o resíduo de canal (±8%) e de saturação; sem ela a saturação fica ~10% baixa. A correção mede só os pixels de pele de cada trecho, monta curvas R/G/B que levam os quantis da pele aos da referência (suavizadas entre trechos vizinhos) e, em trecho > 25 s, um gama por canal que acompanha a luz ao longo do tempo (`geq` em RGB, interpolado a cada ~10 s). Conferência: ΔE ≤ 3 = mesmo tom a olho; num trecho de 5 min esperam-se ΔE entre 1 e 2 na maioria dos quadros, com pico perto de 5 em momento mais claro. Executor: o script de tom de pele da skill `producao-de-video` (`--conferir recorte.png`). Esta correção **substitui a cor viva fixa e o equilíbrio por referência fixa** abaixo, que ficam como histórico: medidos contra a referência, eles erravam 6–14 ΔE em gravações com iluminação diferente.
- *(histórico)* **Equilíbrio entre filmagens:** gravações com iluminação diferente saem com calor diferente (ex.: razão R/B do rosto de 1,86 no começo contra 1,44 no resto). A mesma correção em tudo **não** basta: antes da cor viva, **equalize cada trecho a uma referência fixa** (um rosto aprovado, em valores RGB e contraste), com ganho por canal (`colorchannelmixer`) e contraste (`eq`) medidos no miolo do rosto de cada trecho, limitados a 0,8–1,25 e 0,9–1,15. Depois da cor viva, meça cada trecho pronto e corrija quem destoa da média mais de 3% em calor ou luz. Resultado medido: 29% de diferença de calor → 2%. Meça o trecho inteiro, não 3 s (mão e gesto distorcem a média).
- *(histórico)* **Cor "viva":** quando a luz colorida do cenário deixa a pele pálida e rosada, `eq=contrast=1.12:brightness=0.025:gamma=0.97, colortemperature=temperature=5200:mix=0.6, colorbalance=rs=0.02:bs=0.06:rm=0.06:bm=-0.04:rh=0.05:bh=-0.04, vibrance=intensity=0.3, curves=master='0/0 0.25/0.22 0.5/0.52 0.8/0.84 1/1', unsharp=5:5:0.8` deixa a pele dourada e preserva a cor do fundo. A variante só com `colorbalance` quente puxou para o amarelado. Compare sempre lado a lado com o original.
- Gravação de tela: `eq=contrast=1.1:saturation=1.2:gamma=0.95, colorbalance=bs=0.05:bh=0.04, unsharp=5:5:0.9`.

## Trilha com crescendo e impacto (tudo sintetizado, sem arquivo de terceiros)
- Riser: `aevalsrc='0.30*sin(2*PI*(180*t+(2200-180)*t*t/(2*1.55)))*pow(t/1.55,2)'` + ruído branco com `highpass=f=2500` e `afade=curve=exp`.
- Impacto: `0.9*sin(2*PI*52*t)*exp(-2.2*t)+0.35*sin(2*PI*104*t)*exp(-4*t)` + ruído rosa 0,6 s + `aecho`.
- Whoosh: ruído rosa 0,7 s, `highpass=f=500, lowpass=f=7000`, fade-in 0,28 s e fade-out exponencial.
- Música com **envelope de volume por expressão** (`volume='…':eval=frame`): sobe no gancho (com `lowpass` na janela do gancho), cai 0,4 s antes da voz, fica a ~0,14, volta cheia 0,5 s antes do clímax. Voz e música a ~6 dB de diferença no clímax. `loudnorm=I=-14` no final.

## Mídia nativa
- Slide: `scripts/slide_de_pdf.py` (PDF → PNG 2000×1125). Os PDFs de `$ATIVOS_DIR/apresentacoes` são o export nativo das apresentações.
- B-roll de tela cheia pronto em `$ATIVOS_DIR/midia/videos` e `$ATIVOS_DIR/marca/animacoes` (ver `pastas.json`): letreiros animados, gravações de fluxo de ferramentas, animações de produto.

## Imagem pelo Codex
- O Codex usa a ferramenta de imagem embutida e **não deixa escolher o modelo de imagem**; só o modelo do agente (`-m`). Nome de versão de modelo de imagem não é controlável daqui.
- Para fundo abstrato: `--estilo livre` com a paleta no prompt. Gerou 1536×1024 e 1024×1536.

## Duotom na cor da marca para vídeo público (marca sobre material de terceiros)

Exemplo para uma marca de cor primária violeta (ajuste os multiplicadores de R, G e B à sua `cores.primaria`): `eq=contrast=1.25:gamma=1.18:brightness=0.02,format=gray,format=rgb24,lutrgb=r='min(255,val*0.50+val*val/255*0.55)':g='min(255,val*0.32+val*val/255*0.72)':b='min(255,val*1.65)'` — sombras na cor da marca, luzes brancas. Uma primeira tentativa com o canal dominante a 1,15 saiu lavada e escura; a 1,65 com gamma 1,18 funcionou em imagens de galáxia e de luzes noturnas da Terra.

## Texto sobre vídeo e acabamento

- **Dois contrastes, dois problemas:** o *interno* (letra × caixa dela) decide se dá para LER; o *externo* (caixa × imagem atrás) decide se dá para NOTAR. Mudar a cor da letra não resolve o segundo. Sobre vídeo, sombra de texto não basta: escureça a borda inferior da própria imagem (vinheta assimétrica, ~0,6 de força, ~30% da altura) — em teste, o contraste externo foi de 1,0 para 7,0.
- **Bloco de cor saturada se nota pelo matiz, não só pelo brilho:** um bloco colorido sobre vídeo de matiz oposto pode "reprovar" na razão de luminância e ainda assim saltar aos olhos. Para o texto ser lido, vale luminância; para o bloco ser notado, luminância **ou** croma.
- **A cor da legenda troca no instante certo da saída**, não pela janela inteira da cena: durante a saída a imagem já mudou.
- **Grão animado:** ruído novo por pixel e por quadro é incompressível (medido: 120 Mbps contra 4 Mbps do resto). Borre o grão (σ ≈ 0,9) e segure cada campo por 2 quadros; um `#grain` que anda em `steps()` passa. O verificador avisa quando um segundo tem 3× o bitrate da mediana.
- **Aberração cromática só radial**, nula no centro: deslocamento uniforme franja toda letra e parece erro de render.
- **Teto do pan:** com zoom `s`, a folga lateral é `(s − 1) × largura / 2`. Zoom 1,06 em 1080 px = 32 px; pedir 70 px puxa borda preta para dentro.
- **Punch-in:** 1,05–1,15 de escala, segurado ≥ 1,2 s, só em número, confissão, virada ou prova; nunca em toda frase.

## X de bloqueio em diagrama de ligação
Quando uma ligação "não existe" (sem suporte, sem integração, bloqueado), o X vai **no centro geométrico da ligação**: na metade horizontal entre a origem e o destino e na metade vertical entre as linhas que ele corta — **cobrindo todas elas**, não só uma. **Grande** (~130 px num cartão de 1180 px), **traço de pincel vermelho** (a cor de alerta da marca, ex.: `#FF4040`) (dois `path` levemente curvos, 22–24 px, ponta redonda, `feTurbulence` + `feDisplacementMap` com semente fixa para a borda irregular), **contorno branco** de ~40 px por baixo para separar das linhas tracejadas, **desenhado em dois traços** (0,16 s cada, o segundo 0,14 s depois) e um impacto de escala 1,25 → 1. As linhas cortadas ficam vermelhas e tracejadas; a etiqueta ("Sem suporte técnico") fica abaixo, sem encostar. Componente pronto no modelo de apresentador da skill `producao-de-video`, se instalado.

## Ícone que muda de estado
- **Troque o desenho, não gire a peça:** o cadeado que "abre" girando a alça entortou e pareceu quebrado. Desenhe os dois estados (fechado e aberto, com uma perna mais longa escondida atrás do corpo) e troque com `set` de opacidade + um quique curto.
- **Elemento decorativo pequeno vira ícone sem querer:** quatro tracinhos coloridos na borda leram como menu quebrado. Padrão de marca (listras) vai em altura inteira, ou não vai.

## Sobreposição e corte (v3 do apresentador-colagem)
- **SVG de ícone com folga para o estado mais alto:** a alça aberta do cadeado passava do `viewBox` e era cortada. Dê margem no `viewBox` e `overflow:visible`.
- **Nada some com o clipe:** todo elemento de cena tem saída animada (0,28 s, `power2.in`) que termina antes do fim do clipe; vídeo de fundo escurece por uma camada preta por cima (nunca animar a opacidade do próprio clipe).
- **Troca de frase é em sequência:** a que sai some em 0,14 s **antes** de a próxima entrar; com as duas ao mesmo tempo o check acusa sobreposição e o olho lê duas frases.
- **Cartão de rosto que já está no destino aparece por baixo da tela cheia que encolhe** (dois rostos): tire-o de quadro (`x: -2400`) até o encolhimento terminar. Mudança de posição do cartão é sempre animada (0,5 s), nunca `set`.

## Mix: o que errou e como medir

- **`loudnorm` em duas passadas com `linear=true` subiu o mix 2,4 dB** em vez de levá-lo a −14 (raw −14,9 → −12,5 LUFS) e deixou pico real em −0,5. Não confie: **ganho + limitador + medição, em laço** (`mix_v21.py` do projeto de teste): ganho = alvo − medido, aplique, meça de novo, repita até |I − alvo| ≤ 0,3 e pico real ≤ −1,2.
- **`alimiter` renormaliza a saída por padrão** (`level` ligado) e anula o limite: use `level=0`. Limite 0,8 (−1,9 dBFS) deixa o pico real em ~−1,8 dBFS.
- **Golpe que não sobe a loudness** não é golpe: abra um *buraco* de 0,25 s na música logo antes (volume → ~0,02) e ponha o impacto no fim do buraco. Resultado medido: +9,7, +11,6 e +3,6 LU contra −2,7, +5,1 e +0,9 sem o buraco.
- Meça sempre no **arquivo final** (MP4 em AAC): o mesmo mix mede 0,5–0,7 LU diferente depois da compressão.

## Armadilhas do HyperFrames
- `random()` em tween reprova no lint (não determinístico): use arrays por índice.
- `<video data-start>` não pode ficar dentro de elemento que também tem `data-start`: tire o tempo do wrapper e esconda por opacidade.
- Animar `left` trava na captura: use `xPercent`/`x`.
- Zoom com `transformOrigin` mudando causa salto: fixe a origem em 0 0 e anime `x`, `y` e `scale` com limite de borda `x ∈ [L−L·s, 0]`, senão aparece faixa preta.
- Elementos em `.stage` de 1920×1080 escalado servem aos dois formatos: em 16:9 é tela cheia; em 9:16 é cartão 1080×607.
