# Acervos públicos de foto e vídeo — onde buscar e o que cada licença permite

Referência da skill `acervo-de-midia`. Abra quando o banco comercial (Pexels, Pixabay) não tiver o que a peça pede: imagem histórica, filme de arquivo, ciência, espaço, oceano, indústria antiga, propaganda de época. Também quando alguém sugerir uma fonte nova e for preciso saber se ela serve.

A regra de licença continua a da skill: domínio público, CC0 e licenças próprias sem atribuição passam; CC BY passa com crédito na peça; SA, NC, ND e licença desconhecida não passam sem decisão explícita do usuário. Cada download é aprovado arquivo por arquivo e vira linha no registro de fontes.

## As fontes

| Fonte | O que tem | Acesso | Licença típica | No acervo |
| --- | --- | --- | --- | --- |
| **NASA** (images.nasa.gov) | foto e vídeo de espaço, Terra, aviação, ciência | API sem chave; no script: `--fonte nasa` | obra do governo dos EUA, livre pelas diretrizes da NASA | **passa**, sem logo ou insígnia na peça e sem sugerir endosso. Crédito de empresa ou parceiro (ex.: lançamento de foguete privado) **não** é domínio público: o script marca como bloqueado |
| **Filmes de arquivo** (coleção curada do Archive.org) | filmes institucionais, educativos e publicitários dos EUA, 1910–1980 | API sem chave; no script: `--fonte filmes-arquivo --video` | domínio público, declarado pela coleção | **passa**. Confira a página do item; pessoa identificável ou marca no filme não vira endosso |
| **Archive.org** (fora da coleção curada) | de tudo: filme, TV, gravação amadora | API sem chave | **declarada por quem subiu o arquivo** | **não passa** só pela marca. Há filme recente marcado como domínio público pelo próprio usuário; só com prova de direitos na origem |
| **Wikimedia Commons** | foto histórica, mapa, diagrama, vídeo curto | API sem chave; no script: `--fonte commons` | varia por arquivo; muito BY-SA | por arquivo, pelo classificador |
| **Openverse** | índice de Flickr, museus, Commons e outros; imagem e áudio | API sem chave (oscila: 500/504 acontecem); no script: `--fonte openverse` | varia; o filtro de uso comercial ainda traz BY-SA | por arquivo, pelo classificador |
| **Library of Congress** (loc.gov) | foto histórica, cartaz, cinema antigo (antes de 1928) | só navegando: a API recusa acesso automatizado (403) | "domínio público" passa; "no known restrictions" **não** é o mesmo que domínio público | por item, lendo o campo de direitos |
| **NARA** (Arquivo Nacional dos EUA) | filme e foto do governo americano | API com chave gratuita, pedida por e-mail ao órgão | obra federal, em geral domínio público | passa quando o item é obra federal; confira o item |
| **NOAA** | oceano, clima, meteorologia, exploração submarina | só pelo site, sem API | obra federal, domínio público | passa; confira se o crédito é de terceiro |
| **ESA** (Agência Espacial Europeia) | espaço e Terra | só pelo site | CC BY-SA 3.0 IGO | **não passa** (SA obriga a licenciar o vídeo inteiro igual) |
| **JAXA** (Agência Espacial Japonesa) | espaço | só pelo site | uso educativo e informativo; comercial a conferir item a item | **não passa** para peça de marca sem confirmação |
| **Pexels** | foto e vídeo contemporâneos | API com chave gratuita; `--fonte pexels` | Pexels License, sem atribuição | passa |
| **Pixabay** | foto e vídeo contemporâneos | API com chave gratuita; `--fonte pixabay` | Pixabay Content License, sem atribuição | passa |
| **Unsplash** | foto contemporânea de alta qualidade | API com chave gratuita | Unsplash License, sem atribuição; proíbe montar banco concorrente | passa |
| **Coverr** | vídeo contemporâneo curado, HD e 4K | API (chave opcional) | licença própria, uso comercial sem atribuição | passa, lendo os termos vigentes |
| **Mixkit** | vídeo contemporâneo curado | só pelo site | licença própria, uso comercial sem atribuição; não redistribuir o arquivo solto | passa, lendo os termos vigentes |
| **Videvo** | vídeo contemporâneo | API com chave | mistura licença própria com atribuição e CC BY 3.0 | passa **com crédito**; confira o tipo de cada clipe (há clipes pagos) |
| **Dareful** | vídeo de natureza em 4K, de um autor | só pelo site | CC BY 4.0 | passa **com crédito** |
| **Pond5 (coleção de domínio público)** | cerca de 10 mil clipes antigos | API com chave | domínio público | passa; o resto da Pond5 é pago |

## Quando usar cada uma

- **Tema histórico ou "como era antes"** (fábrica, escritório, comércio, propaganda antiga): coleção de filmes de arquivo primeiro, depois Commons e Library of Congress.
- **Espaço, Terra, clima, oceano:** NASA e NOAA. Para a ESA e a JAXA, sirva-se da referência visual, não do arquivo.
- **B-roll contemporâneo** (pessoas, cidade, tecnologia): Pexels e Pixabay, depois Coverr, Mixkit e Unsplash. Imagem de arquivo antiga num tema atual soa deslocada.
- **Imagem rara ou de museu:** Openverse, que indexa muitas coleções de uma vez.

## Cuidados que valem para todas

1. **A marca de licença numa página não prova direitos.** Vale a declaração de quem detém a obra ou de uma coleção curada. Upload de usuário marcado como domínio público é indício, não prova.
2. **Obra de governo dos EUA é livre por política, não por todo o conteúdo.** Material de empresa, fotógrafo contratado, música ou logotipo dentro do item continuam com o dono.
3. **Domínio público libera a obra, não as pessoas nem as marcas que aparecem nela.** Pessoa identificável não vira porta-voz, aluno ou cliente; marca antiga não vira endosso.
4. **Filme de arquivo traz texto e símbolo de época.** Confira cartela, letreiro e cena antes de usar: nada que a marca não assinaria hoje.
5. **Baixe o necessário.** Prefira o corte do trecho (`--ss/--t`) ao filme inteiro, e a versão média à original, quando a peça não pede 4K.
6. **Fonte que exige navegar no site** entra pelo navegador, com o mesmo registro: URL do arquivo, página do item, autor, licença e data.
