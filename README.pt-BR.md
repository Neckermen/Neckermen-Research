![Neckermen Research: um mapa de pesquisa independente](assets/research-pt.svg)

[English](README.md) · **Português** · [Fórum](https://github.com/Neckermen/Neckermen-Research/discussions) · [Como citar](AUTHORS.pt-BR.md)

# Neckermen Research Lab

Pesquisa independente em matemática e computação. Escolha uma pergunta para ver o resultado e até onde ele vale.

## Explore por área

<details>
<summary><strong>01 · Matemática</strong> — Duas operações ruins podem acertar juntas?</summary>

**Hipótese aberta** · Num relógio com quatro posições, avance uma casa e depois volte uma. Cada passo sozinho erra o alvo de manter a posição inicial. Juntos, acertam nas quatro posições.

NKR-HYP-001 demonstra essa possibilidade. Continua em aberto como reconhecer quais combinações serão úteis em problemas novos.

[Abrir estudo](mathematics/contextual-utility/README.pt-BR.md)

</details>

<details>
<summary><strong>02 · Algoritmos e estruturas de dados</strong> — O contexto reduziu o número de operações?</summary>

**Empate** · Em três famílias de tarefas reservadas para o teste, as duas abordagens empataram. Cada uma somou 17 operações nas soluções, com 36 avaliações.

A comparação foi entre uma abordagem sensível ao contexto e uma referência especializada. O empate vale para essa amostra e essa métrica. O tempo de execução pode diferir.

_Resumo de ensaio interno. Os dados completos para reprodução independente não estão publicados._

</details>

<details>
<summary><strong>03 · Estatística</strong> — Acertar todas as respostas dadas é suficiente?</summary>

**Exemplo calculado** · Imagine uma prova com 100 questões. Quem responde 10 e acerta as 10 tem 100% de acerto entre as respostas dadas e cobre 10% da prova.

Se outra pessoa responde 80 e acerta 72, as taxas passam a 90% e 80%. A escolha depende do custo de errar e de deixar uma questão em branco. Os números são ilustrativos.

</details>

<details>
<summary><strong>04 · Sistemas distribuídos</strong> — Uma taxa ausente vale zero?</summary>

**Exemplo calculado** · Três blocos registram taxas de 4, desconhecida e 6 unidades. O total observado é 10 e a cobertura é de 2 em 3 blocos.

Se o registro ausente for 0, o total será 10. Se for 5, será 15. Os dois cenários cabem nos mesmos dados observados. Informe a cobertura junto com a soma.

</details>

<details>
<summary><strong>05 · Inteligência artificial</strong> — Quantas regras inéditas foram resolvidas?</summary>

**Resultado observado** · Em 107 regras externas do conjunto DreamCoder, a cobertura passou de 9 para 18 regras resolvidas. Na segunda avaliação, 89 ficaram sem solução.

![Regras resolvidas em cada avaliação](assets/coverage.svg)

A cobertura subiu de 8,4% para 16,8%. As regras são relacionadas entre si. O ganho nesse conjunto não garante o mesmo desempenho em outras famílias.

_Resumo de ensaio interno. Os dados completos para reprodução independente não estão publicados._

</details>

<details>
<summary><strong>06 · Compressão de dados</strong> — O arquivo ficou menor em todos os casos?</summary>

**Medições públicas** · Nos 11 arquivos, o BSL3 economizou 280.527 bytes no total em relação ao BSL2. No PNG, o resultado ficou 49 bytes maior.

O XZ teve o menor total nessa comparação. Em outro teste, com seis WAVs, o FLAC ocupou 63.396 bytes a menos que o BSA3. Cada comparação usa seu próprio conjunto.

[Abrir estudo](compression/README.pt-BR.md) · [Reproduzir](guides/README.pt-BR.md)

</details>

<details>
<summary>Como ler o acervo</summary>

Em NKR-HYP-001, NKR identifica o acervo Neckermen Research, HYP indica hipótese e 001 é o número do registro. Um exemplo demonstra uma possibilidade. Uma medição descreve o conjunto testado.

</details>

## Participar

[Reproduzir](guides/README.pt-BR.md) · [Contribuir](CONTRIBUTING.pt-BR.md) · [Histórico](CHANGELOG.pt-BR.md) · [HTML ↓](https://raw.githubusercontent.com/Neckermen/Neckermen-Research/main/docs/index.html)

| Espaço | Finalidade |
| :--- | :--- |
| [Discussões](https://github.com/Neckermen/Neckermen-Research/discussions) | Perguntas, hipóteses, críticas e resultados negativos |
| [Issues](https://github.com/Neckermen/Neckermen-Research/issues) | Erros reproduzíveis e melhorias do acervo |
| [Pull requests](https://github.com/Neckermen/Neckermen-Research/pulls) | Revisões e propostas de contribuição |
