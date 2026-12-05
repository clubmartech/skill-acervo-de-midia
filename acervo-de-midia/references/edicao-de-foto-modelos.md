# Edição de foto de pessoa — sete modelos de instrução

Abra quando o pedido for **transformar uma foto que a pessoa enviou** (retrato, ensaio, restauração, troca de cenário). Os modelos vieram de uma coleção de prompts do usuário (2026-10-10); aqui estão traduzidos para o método da casa: o que **permanece**, o que **muda** e o que **nunca** se faz.

Para uma sequência de edições na mesma pessoa — pose, depois roupa, depois luz — e para o que fazer quando o rosto já mudou, use [preservação de identidade](preservacao-de-identidade.md).

Para apenas limpar, ampliar ou recuperar nitidez preservando luz, cor e composição, use [aprimoramento fiel](aprimoramento-fiel.md). O modelo 5 abaixo moderniza a foto e não equivale a restauração conservadora.

## Antes de qualquer modelo

- **O gerador do acervo não edita foto.** `gerar_imagem_codex.py` só cria imagem a partir de texto. Estes modelos valem para uma ferramenta que aceita a foto como entrada (o chat do modelo de imagem, com a foto anexada). Resultado volta ao acervo como arquivo novo; o original não se sobrescreve.
- **Quem pode ser editado:** o próprio usuário ou quem autorizou por escrito. Imagem de pessoa real exige autorização (`governanca-e-privacidade`). Foto de cliente, aluno ou paciente não entra sem isso.
- **Não vira prova.** Cena de viagem, evento, depoimento ou resultado fabricado não pode ser apresentado como real (regra editorial do seu projeto, se houver, e de transparência com o público). Serve para retrato institucional, ilustração e peça declarada. Se o contexto pede transparência, diga que é editada.
- **Invariantes** (fixe sempre, na primeira linha): rosto, estrutura facial, tom de pele, cabelo, idade aparente e proporções. Se a identidade mudou, o resultado reprova, qualquer que seja o realismo.
- **Marca da casa:** foto de pessoa da marca (fundador, porta-voz) segue o efeito por contexto de `identidade-de-marca`. Não prometa "parece que não foi gerada por IA": peça realismo de luz, pele e lente, e revise a cada saída.

## Estrutura de cada modelo

Foto de entrada + **o que fica** (identidade) + **o que muda** (cenário, luz, roupa) + **como a câmera vê** (lente, profundidade, textura). Placeholders em maiúsculas entre colchetes. Em ferramenta que responde melhor em inglês, traduza o miolo e mantenha o placeholder.

## Os sete modelos

| # | Modelo | Para quê | Placeholder |
| --- | --- | --- | --- |
| 1 | **Fotógrafo DSLR** | retrato que parece feito com câmera real | `[LOCAL]` |
| 2 | **Ensaio cinematográfico** | luz de cinema sem perder a identidade | `[CENA]` |
| 3 | **Ensaio de luxo para Instagram** | estilo de vida editorial | `[LOCAL DE LUXO]`, `[ROUPA]` |
| 4 | **Influenciador de viagens** | integrar a pessoa a um destino | `[DESTINO]` |
| 5 | **Restaurar foto antiga** | foto antiga com cara de câmera atual | nenhum |
| 6 | **Mudar a localização** | mesmo retrato em outro ambiente | `[LOCAL]` |
| 7 | **Capa de revista** | editorial de alta moda | `[ROUPA/ESTILO]` |

### 1. Fotógrafo DSLR
> Transforme a foto que enviei em um retrato profissional feito com uma câmera DSLR. Mantenha meu rosto, estrutura facial, tom de pele, penteado e identidade reconhecíveis e naturais. Coloque-me em [LOCAL] com iluminação realista, textura natural da pele, profundidade de campo reduzida, separação sutil do fundo, perspectiva de lente realista, composição profissional e detalhes fotográficos autênticos. Faça parecer que a foto foi tirada por um fotógrafo real.

### 2. Ensaio cinematográfico
> Transforme a foto que enviei em um ensaio fotográfico profissional e cinematográfico. Coloque-me em [CENA] com iluminação dramática, mas realista, sombras naturais, profundidade de campo reduzida, desfoque sutil do fundo, composição cinematográfica, textura realista da pele, roupas detalhadas e gradação de cor profissional. Mantenha minha identidade e meus traços faciais consistentes. A imagem final deve parecer uma fotografia real de um ensaio cinematográfico de alto nível.

### 3. Ensaio de luxo para Instagram
> Transforme a foto que enviei em uma fotografia de estilo de vida premium, adequada para um perfil de Instagram de alto nível. Coloque-me em [LOCAL DE LUXO], vestindo [ROUPA], com iluminação sofisticada, detalhes realistas do ambiente, uma pose natural, composição profissional, profundidade de campo reduzida e textura autêntica da pele. Faça a imagem parecer cara e com estilo editorial, sem parecer artificial ou editada demais.

### 4. Influenciador de viagens
> Transforme a foto que enviei em uma fotografia de viagem profissional e autêntica, tirada em [DESTINO]. Mantenha meu rosto e minha identidade consistentes enquanto me integra naturalmente ao local. Faça a iluminação, as sombras, a perspectiva, o clima, as roupas e o ambiente combinarem de forma realista. Use uma composição profissional de fotografia de viagem, com profundidade realista, cores naturais, ambiente detalhado e uma separação sutil do fundo.

*Atenção:* é o modelo que mais fabrica falsa prova. Uso declarado ou ilustrativo; nunca como se a pessoa tivesse estado lá.

### 5. Restaurar fotos antigas
> Restaure e transforme a foto que enviei em um retrato profissional moderno. Preserve minha identidade facial real e meus traços naturais enquanto melhora a iluminação, a composição, a nitidez, os detalhes da pele, a exposição, o fundo e a qualidade fotográfica geral. Faça parecer que a foto original foi tirada hoje, usando uma câmera profissional e uma lente de retrato de alta qualidade.

*Atenção:* em foto antiga de outra pessoa (família, terceiro), a autorização vale igual. Guarde o original ao lado.

### 6. Mudar sua localização
> Mantenha-me exatamente reconhecível a partir da foto enviada, mas mude completamente o ambiente para [LOCAL]. Faça a iluminação, as sombras, a perspectiva, os reflexos, a atmosfera, a interação das roupas e o fundo combinarem naturalmente com a nova localização. Fotografe-me como se eu realmente estivesse ali, com uma câmera DSLR profissional. Preserve uma textura realista da pele e detalhes faciais naturais.

### 7. Estilo capa de revista
> Transforme a foto que enviei em uma fotografia editorial de alta moda. Mantenha minha identidade reconhecível e natural. Dê-me uma pose sofisticada, [ROUPA/ESTILO], iluminação profissional de estúdio ou editorial, textura realista da pele, sombras cuidadosamente controladas, composição premium, profundidade de campo sutil e uma gradação de cor refinada, mas crível. Faça parecer que a imagem foi capturada por um fotógrafo de moda real para uma revista importante.

*Atenção:* sem logotipo ou nome de revista real na imagem.

## Conferência da saída

1. **Identidade:** compare com o original no mesmo recorte. Rosto, olhos, boca, tom de pele e idade iguais? Se não, refaça; não "melhore" o rosto.
2. **Pele e mãos:** textura natural, sem plástico; dedos e orelhas corretos.
3. **Luz coerente:** sombra e reflexo combinam com o cenário novo.
4. **Texto e logo:** nada legível inventado (placa, camiseta, revista).
5. **Fundo da marca:** peça pública da marca passa por `identidade-de-marca` (efeito por contexto, sem rosto gerado para papel de cliente ou aluno).
6. **Registro:** nome do modelo usado, ferramenta, data e o original guardados junto ao arquivo.

Camera, luz e pose em profundidade: `fotografia`, `iluminacao`, `acao`. Estética regional (ex.: `fotografia-brasileira`, se instalada) só quando pedida; o padrão é a estética do mercado do usuário (`mercado.paises`).
