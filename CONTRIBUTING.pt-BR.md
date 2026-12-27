[Acervo](README.pt-BR.md) / [English](CONTRIBUTING.md)

# Contribua com o acervo

Use as [Discussions](https://github.com/Neckermen/Neckermen-Research/discussions) para perguntas, ideias, reproduções e resultados negativos. Abra uma [issue](https://github.com/Neckermen/Neckermen-Research/issues/new/choose) para apontar um erro em um estudo publicado.

## Relate uma reprodução

1. Informe o estudo e o commit exato.
2. Descreva o ambiente, as entradas e os comandos que você executou.
3. Dê o seu resultado e diga onde ele difere. Para tempos, informe quantas repetições fez.
4. Separe o que você mediu de como interpreta. Um resultado que contradiz o original também é útil.

## Proponha um estudo

Um estudo é uma pasta em [studies/](studies/):

| Arquivo | Conteúdo |
|:--|:--|
| `study.json` | Identificador, área, tipo de evidência, título, pergunta e resposta curta nos dois idiomas |
| `README.md` e `README.pt-BR.md` | O texto, com as mesmas seções nos dois idiomas |
| `formulas.json` | O significado de cada parte de uma fórmula, em palavras e com rigor, quando houver fórmula |
| `verify.py` | Um programa que recalcula todos os números citados, quando houver |

As seções são Resumo, Problema, Fundamentação, Hipótese quando houver, Demonstração ou Evidência, Resultados, Limitações, Questões abertas e Referências. Deixe de fora a seção que não tiver o que dizer.

Uma letra não tem sentido fixo: p é uma chance em um estudo e uma velocidade em outro. Por isso cada estudo explica as próprias letras, e só sinais como = são comuns a todos, em `studies/_signs.json`. A fórmula entra onde o texto diz `<!-- formula: nome -->`. A conferência recusa uma parte sem explicação, um idioma faltando, uma fórmula que não está no texto e um exemplo com a conta errada.

O identificador é `NKR`, um tipo e um número: HYP para hipótese, PRP para proposição, CEX para contraexemplo, EXP para experimento e NTE para nota. Números nunca são reaproveitados.

Escolha a evidência com honestidade: `proved` (demonstrado), `refuted` (refutado), `measured` (medido), `open` (em aberto) ou `example` (exemplo). Escolha a novidade depois de pesquisar a literatura: `known` (conhecido), `elementary` (elementar), `own` (medição própria) ou `conjecture` (hipótese). Anunciar um resultado novo exige uma busca documentada e uma revisão independente.

Depois, gere e confira:

```bash
python -m pip install --require-hashes -r tools/requirements.txt
python tools/build.py
python tools/check.py
```

O gerador escreve o cabeçalho de cada estudo, as figuras, a página inicial e o site. Edite o texto entre os blocos gerados e nunca dentro deles. Uma área ou subárea nova pede uma linha em `tools/build.py`.

Antes de enviar, retire credenciais, caminhos pessoais, dados privados e material não publicado.
