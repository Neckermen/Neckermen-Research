[Início](README.pt-BR.md) · [English](CHANGELOG.md)

## 27 de dezembro de 2026 · Visual novo e experimentos mais claros

- A [página de ensino](guides/LEARN.pt-BR.md) foi refeita. Os cinco experimentos agora mostram a própria coisa: um seletor, cem máquinas, duas molas, um diário e uma fileira de teclas. Cada um começa com um palpite e termina com o que foi visto.
- A mola aparecia como um gráfico de posição e velocidade, e o custo de um palpite, só como um número. Os dois eram difíceis de entender sem conhecer o assunto.
- O site tem um visual novo, construído com o quadrado do quadro de números. O topo de cada estudo assume a cor do seu tipo de evidência.
- As animações mostram uma causa ou uma mudança. Quem pede menos movimento no aparelho vê logo o estado final.

## 27 de dezembro de 2026 · Notação interativa

- Dezessete fórmulas em quinze estudos podem ser exploradas parte por parte, em palavras ou com rigor. Veja [U(f, c) = 0](studies/NKR-HYP-001/README.pt-BR.md#fundamentação) e [o salto de mil passos](studies/NKR-PRP-004/README.pt-BR.md#demonstração).
- Cada estudo explica as próprias letras, porque a mesma letra tem sentidos diferentes em estudos diferentes. A conta de cada exemplo é conferida por um programa.
- Correção no NKR-EXP-005: o piso é de cerca de 12.984 bytes. O texto dizia 12.983.

## 27 de dezembro de 2026 · BSL5, prova cega pública e áreas novas

- **O BSL5 entra no acervo**, com código, [relatório](compression/BSL5_RESEARCH.pt-BR.md) e [estudo](studies/NKR-EXP-007/README.pt-BR.md). O BSL4, que não tinha sido publicado, vem junto como parte do leitor. Os formatos antigos não mudaram.
- Um [estudo novo](studies/NKR-EXP-008/README.pt-BR.md) compara o BSL5 com PAQ, cmix e ferramentas especializadas, em coleções padrão e em uma [prova cega com arquivos públicos](compression/corpus/PROTOCOL.pt-BR.md). A regra foi publicada antes de os arquivos serem escolhidos.
- Duas correções no texto do BSL5: o perfil `rapido` guarda registros BSL4 dentro de um contêiner BSL5, e cada arquivo leva os primeiros 16 bytes do SHA-256, não o hash inteiro.
- O BSL5 agora também roda no Linux. Um dos testes só funcionava no Windows e foi corrigido. Os bytes gravados não mudaram.
- [Todos os programas de verificação rodaram de novo](guides/REPRODUCTIONS.pt-BR.md) em outros ambientes. Dois estudos deram tamanhos um pouco diferentes com outras versões de bibliotecas. O NKR-EXP-004 e o NKR-EXP-005 agora dizem isso, e os dois conjuntos de números estão salvos.
- As versões das bibliotecas estão fixadas, com o SHA-256 de cada pacote.
- Duas áreas novas: [física computacional](studies/NKR-PRP-007/README.pt-BR.md) e teoria da informação, com o [NKR-PRP-008](studies/NKR-PRP-008/README.pt-BR.md) e o [NKR-PRP-009](studies/NKR-PRP-009/README.pt-BR.md). Os resultados são conhecidos, e os estudos dizem isso.
- Páginas novas: [método](guides/METHOD.pt-BR.md), [aprenda mexendo](guides/LEARN.pt-BR.md), [andamento](guides/PROGRESS.pt-BR.md) e [reproduções](guides/REPRODUCTIONS.pt-BR.md).
- Páginas, links, privacidade, estudos e compressores são conferidos automaticamente a cada mudança.

## 26 de dezembro de 2026 · Segurança e estabilidade do site

- As páginas agora têm uma política de conteúdo: só carregam programas, estilos, fontes e imagens do próprio site, e não conseguem enviar dados para fora.
- A página não pula mais enquanto as partes interativas carregam.
- Menus e tabelas têm nomes claros para leitores de tela.

## 25 de dezembro de 2026 · O acervo vira laboratório

- Todo estudo agora tem um identificador, um tipo de evidência declarado e a mesma estrutura nos dois idiomas. Veja [studies/](studies/).
- Onze estudos novos em matemática, estatística, algoritmos, sistemas distribuídos e compressão, além de duas notas curtas. A maioria explica resultados conhecidos, e cada um diz isso.
- Todo estudo novo vem com um programa que recalcula seus números.
- Novo site em [docs/](docs/), com busca, filtros e demonstrações interativas.
- O NKR-HYP-001 saiu de `mathematics/contextual-utility/` e foi para [studies/NKR-HYP-001](studies/NKR-HYP-001/README.pt-BR.md). A hipótese, as provas e os limites são os mesmos.
- Dois resumos foram retirados porque seus dados não eram públicos e ninguém mais poderia conferi-los. O acervo agora publica só o que o leitor consegue verificar.
- Os relatórios originais de compressão, o código e as medições não mudaram.

## 24 de dezembro de 2026 · Catálogo por perguntas

Incluímos dois resumos de ensaios anteriores, exemplos sobre cobertura e dados ausentes e uma edição HTML bilíngue. As medições originais continuam intactas.

# Histórico do acervo

Em dezembro de 2026, a página inicial ganhou um índice bilíngue por área. Os estudos BSL e BSA continuam em uma seção própria; esta atualização não publicou novos experimentos nem medições.

Capa e navegação revisadas em dezembro de 2026. O guia e os três relatórios ganharam versões em português; código, medições e metadados de citação não mudaram.

Em dezembro de 2026, o repositório público passou de `bsl-v2-research` para `Neckermen-Research`. Os scripts agora ficam em [compression/](compression/). O conteúdo do README original está no [estudo BSL2](compression/BSL2_RESEARCH.pt-BR.md).

Se o clone local ainda aponta para o endereço anterior, confira `git remote get-url origin` antes de atualizar:

```bash
git remote set-url origin https://github.com/Neckermen/Neckermen-Research.git
```

| Versão | Contribuição |
|---|---|
| [BSL5](compression/BSL5_RESEARCH.pt-BR.md) | Modelo que aprende enquanto lê, inversão de deflate e JPEG, provas com arquivos inéditos |
| [BSL3](compression/BSL3_RESEARCH.pt-BR.md) | Blocos em múltiplas escalas, processamento em fluxo e controles sintéticos |
| [BSA2 e BSA3](compression/AUDIO_RESEARCH.pt-BR.md) | Previsão PCM16 e comparação com FLAC |
| [BSL2](compression/BSL2_RESEARCH.pt-BR.md) | Transformações adaptativas de blocos e medições exploratórias |
