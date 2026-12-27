[Acervo](../README.pt-BR.md) · [English](METHOD.md)

# Como trabalhamos

Um resultado só entra no acervo quando o leitor consegue conferir. Estas são as regras que seguimos, e os pontos em que elas ainda não bastam.

## A pergunta vem primeiro
Cada estudo responde a uma pergunta, escrita antes do método. A resposta é de um destes cinco tipos:

| Tipo | O que exige |
|:--|:--|
| Demonstrado | Um argumento completo, válido em todos os casos que abrange |
| Refutado | Um contraexemplo que qualquer pessoa consegue conferir |
| Medido | Dados, condições e limites. Descreve o que foi testado |
| Hipótese aberta | Um enunciado claro o bastante para poder falhar |
| Exemplo | Números ilustrativos. Não é evidência |

## Antes de medir
1. Escreva a regra que escolhe os dados.
2. Diga o que será comparado e a que pergunta cada número responde.
3. Congele o programa.
4. Publique tudo isso e só então abra os dados, uma vez.

A [prova cega do BSL5](../compression/corpus/PROTOCOL.pt-BR.md) segue esses quatro passos. A ordem dos arquivos depende do identificador do commit que publicou o protocolo, então ninguém podia conhecê-la antes.

Se os dados revelarem um defeito, a correção é bem-vinda, mas aqueles arquivos viram arquivos de desenvolvimento. Uma nova afirmação exige novos arquivos.

## Todo número tem um programa
Cada estudo com números tem um `verify.py` que os recalcula. Rodamos de novo em outras versões e outros sistemas e publicamos [todas as reproduções](REPRODUCTIONS.pt-BR.md), incluindo as que não bateram.

As versões das bibliotecas ficam fixadas nos arquivos de requisitos, com o SHA-256 de cada pacote. Uma verificação automática roda os programas, os testes e os links a cada mudança.

## O que é novo
Procuramos uma fonte anterior antes de escrever. O estudo diz então se o resultado é conhecido, elementar ou uma medição própria. A maioria é conhecida. Não achar uma fonte não prova novidade, por isso não reivindicamos prioridade.

## Quando erramos
- Uma ideia que falhou continua registrada, com o tamanho da falha.
- Um erro publicado é corrigido no texto e listado no [histórico](../CHANGELOG.pt-BR.md).
- Uma comparação inclui o rival mais forte que conseguimos rodar. Se não conseguimos, citamos o número publicado por ele e avisamos.
- Um resultado que depende de dados que ninguém mais pode ver não é publicado como evidência.

## O que este método não garante
Os estudos não foram revisados por especialistas de fora. Um programa que repete um número confirma a conta, não a interpretação. Uma reprodução feita pela mesma equipe vale menos do que a de um desconhecido, e a sua é [bem-vinda](../CONTRIBUTING.pt-BR.md).
