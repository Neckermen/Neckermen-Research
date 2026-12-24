# NKR-HYP-001 — Utilidade contextual e composição

[English](README.md)

**Autor da hipótese de pesquisa:** Neckermen. **Registro:** 24/12/2026. **Estado:** hipótese geral aberta; exemplos e proposições elementares demonstrados abaixo. Não se reivindica prioridade científica.

## Pergunta
Uma operação descartada em um problema pode ser útil em outro contexto ou em composição com outras operações? A avaliação de um algoritmo completo pode ocultar a contribuição de seus fragmentos?

## Formalização
Seja U(f,c) a utilidade de uma operação f no contexto c, definida por uma métrica explícita, referência de comparação e orçamento de recursos. O contexto inclui tarefa, distribuição de entradas, objetivo e restrições.

Para um conjunto testado S contido no universo C, observar U(f,c)=0 para todo c em S não implica a mesma igualdade em C. Contraexemplo: C={0,1}, S={0}, U(f,c)=c. Isso estabelece um limite lógico da inferência, não a existência de utilidade para toda operação.

## Exemplo demonstrado de composição
Considere X uniforme em {0,1,2,3}, objetivo de recuperar X exatamente, referência de acerto 1/4 e utilidade igual à diferença entre a probabilidade de acerto e essa referência. Sejam A(x)=(x+1) mod 4 e B(x)=(x−1) mod 4. Cada operação, interpretada diretamente como resposta, tem acerto zero; B(A(x))=x para todo x, com acerto 1. Logo, U(A)=U(B)=−1/4 e U(B∘A)=3/4. Duas operações individualmente prejudiciais podem ser úteis em composição sob uma métrica fixa.

Para utilidade informacional exatamente nula, sejam X e Y bits independentes e uniformes e Z=X XOR Y. I(X;Z)=I(Y;Z)=0, mas I((X,Y);Z)=1 bit. Isso é um exemplo clássico de sinergia, não uma descoberta inédita.

## Hipóteses abertas
- Fragmentos de algoritmos de baixo desempenho podem melhorar soluções em contextos específicos.
- Combinações de fragmentos descartados podem superar alternativas convencionais sob orçamento equivalente.
- Preservar resultados negativos pode ajudar a delimitar contextos de validade.

## Protocolo de refutação
Definir tarefas, métricas e orçamento antes do teste; separar desenvolvimento e avaliação; comparar com busca convencional, componentes isolados e controles aleatórios; repetir em famílias independentes; publicar resultados negativos e incerteza. Não inferir generalização de exemplos construídos.

## Relação com conhecimento existente
Composição de funções, informação mútua, sinergia informacional e teoremas No Free Lunch são antecedentes relevantes. Ver Shannon (1948), *A Mathematical Theory of Communication*; Wolpert e Macready (1997), *No Free Lunch Theorems for Optimization*; Williams e Beer (2010), *Nonnegative Decomposition of Multivariate Information* (arXiv:1004.2515).

## Limites
Nenhuma superioridade empírica geral ou novidade matemática foi estabelecida nesta nota. Os exemplos são independentes e verificáveis à mão.