# NKR-HYP-001 — Contextual utility and composition

[Português](README.pt-BR.md)

**Research hypothesis author:** Neckermen. **Recorded:** 2026-12-24. **Status:** open general hypothesis; elementary examples and propositions demonstrated below. No claim of scientific priority.

## Question
Can an operation discarded for one problem become useful in another context or in composition? Can whole-algorithm evaluation hide useful fragments?

## Formalization
Let U(f,c) denote the utility of operation f in context c, relative to an explicit metric, baseline and resource budget. Context includes the task, input distribution, objective and constraints.

For a tested subset S of a universe C, observing U(f,c)=0 for every c in S does not imply the same equality throughout C. Counterexample: C={0,1}, S={0}, U(f,c)=c. This establishes a logical limit on inference, not universal usefulness.

## Demonstrated composition example
Let X be uniform on {0,1,2,3}, the objective be exact recovery of X, the baseline accuracy be 1/4, and utility be accuracy minus baseline. Define A(x)=(x+1) mod 4 and B(x)=(x−1) mod 4. Each operation, interpreted directly as an answer, has zero accuracy; B(A(x))=x for every x, yielding accuracy 1. Thus U(A)=U(B)=−1/4 and U(B∘A)=3/4. Individually harmful operations can be useful in composition under a fixed metric.

For exactly zero informational utility, let X and Y be independent uniform bits and Z=X XOR Y. I(X;Z)=I(Y;Z)=0, yet I((X,Y);Z)=1 bit. This is a classical synergy example, not a novel discovery.

## Open hypotheses
- Fragments of low-performing algorithms may improve solutions in specific contexts.
- Combinations of discarded fragments may outperform conventional alternatives under equal budgets.
- Preserving negative results may help delimit validity contexts.

## Falsification protocol
Define tasks, metrics and budgets before testing; separate development and evaluation; compare with conventional search, isolated components and randomized controls; replicate across independent task families; report negative results and uncertainty. Do not infer generalization from constructed examples.

## Related knowledge
Function composition, mutual information, informational synergy and No Free Lunch theorems are relevant antecedents. See Shannon (1948), *A Mathematical Theory of Communication*; Wolpert and Macready (1997), *No Free Lunch Theorems for Optimization*; Williams and Beer (2010), *Nonnegative Decomposition of Multivariate Information* (arXiv:1004.2515).

## Limits
No general empirical superiority or mathematical novelty is established here. The examples are independent and verifiable by hand.