<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-NTE-001 / [English](README.md)

# Acerto sem cobertura

**Acertar tudo o que se tentou é suficiente?**

Não. Diga quanto foi tentado e depois pese o custo de um erro.

Exemplo. Resultado conhecido, deduzido de novo ou explicado aqui. Registrado em 24 de dezembro de 2026.
<!-- /head -->

## Resumo
Uma pessoa responde 10 de 100 perguntas e acerta todas. Outra responde 80 e acerta 72. Quem foi melhor? “100% de acerto” esconde 90 respostas em branco. Esta nota mostra por que os dois números precisam andar juntos e como escolher entre eles.

## Problema
Uma pessoa ou um programa pode deixar perguntas em branco. Como comparar seus resultados com os de outro que deixa menos?

## Fundamentação
Informe duas taxas. **Acerto** é o número de respostas certas dividido pelo de tentativas. **Cobertura** é o número de tentativas dividido pelo total de perguntas.

## Resultados
| Estratégia | Tentativas | Certas | Erradas | Acerto | Cobertura |
|:--|--:|--:|--:|--:|--:|
| Cautelosa | 10 | 10 | 0 | 100% | 10% |
| Ousada | 80 | 72 | 8 | 90% | 80% |

A escolha depende do custo de um erro. Se uma resposta certa vale 1 ponto, uma em branco vale 0 e um erro tira c pontos, a cautelosa faz 10 e a ousada faz 72 − 8c. Elas empatam em c = 7,75. Abaixo disso, tentar mais compensa. Acima, a cautela vence.

## Limitações
Os números são ilustrativos e não vêm de um experimento. A conta supõe que todas as perguntas valem o mesmo e que todo erro custa o mesmo.

## Referências
- [Chow (1970). On optimum recognition error and reject tradeoff](https://doi.org/10.1109/TIT.1970.1054406)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-NTE-001/verify.py
```
<!-- /foot -->
