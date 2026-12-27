[Início](README.pt-BR.md) · [English](CHANGELOG.md)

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
| [BSL3](compression/BSL3_RESEARCH.pt-BR.md) | Blocos em múltiplas escalas, processamento em fluxo e controles sintéticos |
| [BSA2 e BSA3](compression/AUDIO_RESEARCH.pt-BR.md) | Previsão PCM16 e comparação com FLAC |
| [BSL2](compression/BSL2_RESEARCH.pt-BR.md) | Transformações adaptativas de blocos e medições exploratórias |
