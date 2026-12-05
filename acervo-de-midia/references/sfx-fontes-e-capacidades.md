# Efeitos sonoros: fontes e capacidades

SFX significa sound effects; buscar “FSX” ou “skill” em bancos costuma trazer resultados pouco pertinentes. Use whoosh, transition, UI click, notification, riser, impact, foley ou ambience, conforme a ação.

## Disponível no projeto

- Padrão aprovado: `sons-por-uso.json` na pasta de áudio do projeto (`$ATIVOS_DIR/marca/audio/sfx-padrao/`), se existir; continua prevalecendo para aula, vídeo e reels.
- Complementos: uma pasta de sons candidatos (ex.: 100 sons de interface CC0 e quatro WAVs retrô sintetizados: coin, jump, laser, explosion) com licença original, LEIA-ME e manifesto SHA-256 ao lado; a escolha é por audição.
- `media-use`: 19 MP3s já incluídos na externa; créditos indicam Pixabay. Consulte manifest e CREDITS, sem presumir que a licença do código substitui a do áudio.
- Duas skills relacionadas, se instaladas: `../sfx/SKILL.md` e `../sound-effects/SKILL.md`, com licenças e adaptações declaradas na ficha de origem de cada uma. `sound-effects` gera por prompt e imagem via API (exige chave, saldo e termos atuais); `sfx` sintetiza localmente sem API, testado nos quatro presets. Não executar instaladores nem alterar originais. A adaptação de runtime declara name: sfx e resolve os scripts relativos à pasta da skill, preservando o original.

## Fontes consultadas e outras opções

| Fonte | Possibilidade | Estado e licença |
| --- | --- | --- |
| Pacote CC0 de interface (OpenGameArt) | cliques, botões e interface | 100 arquivos baixados do [OpenGameArt](https://opengameart.org/), CC0 incluída |
| [Mixkit](https://mixkit.co/free-sound-effects/) | transições, impactos e ambientes | [licença SFX](https://mixkit.co/license/modal/sfxFree/) permite projetos comerciais; conferir restrições; não baixado |
| [Freesound](https://freesound.org/help/faq/) | foley e ambientes específicos | licença por arquivo: preferir CC0; CC BY pede crédito; excluir NC da operação comercial; não baixado |
| [ZapSplat](https://www.zapsplat.com/how-to-credit-us/) | catálogo amplo | licença Standard exige crédito; verificar conta e licença do item; não baixado |
| [Pixabay](https://pixabay.com/pt/sound-effects/search/fsx/) | banco de SFX | busca fornecida inacessível no leitor; usar termos por função e guardar licença por item; nenhum download novo |
| [SFX Engine](https://sfxengine.com/) | geração por descrição, UI, whoosh, sci-fi | página inicial consultada; página ability inacessível; licença e acesso do download não homologados |
| [Soundsnap](https://www.soundsnap.com/tags/skill) | biblioteca profissional | página exige upgrade para acesso completo; não contratado nem baixado |
| [ElevenLabs](https://elevenlabs.io/sound-effects/skill) | geração personalizada | página aberta; FAQ da categoria cita atribuição no gratuito, mas confirmar termos e plano para uso comercial antes de gerar; sem API testada ou download |
| [500audio](https://500audio.com/sfx/tag/skill) | catálogo por tags | HTTP 403; licença e download não verificados |

## Uso e passagem

Selecionar pela função: click para interação, ping para aviso, chime/coin para conclusão, whoosh para deslocamento, impacto para peso, riser para antecipação, ambiente para espaço e foley para materialidade. Não sonorizar cada elemento por obrigação.

Para geração, especificar ação + material/textura + ambiente/distância + duração + seco/reverb + ausência de fala/música quando pertinente. Pedir camadas separadas para cenas complexas; não esperar reprodução exata de som proprietário.

Entregar arquivo, origem, licença, crédito exigido, duração e beat/evento. Preservar original e normalizar cópia para o projeto; mono retrô não precisa virar estéreo artificial. Conferir arquivo por decodificação e audição; alinhar ataque ou pico ao evento e reduzir ganho para preservar fala, sem clipping. No render final conferir sincronia e loudness com os verificadores existentes. Uma geração sintaticamente válida não prova qualidade sonora.

Não comprar assinatura nem gastar créditos sem escopo autorizado. Login Google foi autorizado para downloads quando necessário; os downloads concluídos dispensaram login. Segredos somente via cofre. Não confundir licença do código, licença do som e permissão de redistribuir banco bruto.
