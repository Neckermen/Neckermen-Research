[Archive](README.md) / [Português](CONTRIBUTING.pt-BR.md)

# Contribute to the archive

Use [Discussions](https://github.com/Neckermen/Neckermen-Research/discussions) for questions, ideas, replications and negative results. Open an [issue](https://github.com/Neckermen/Neckermen-Research/issues/new/choose) to report an error in a published study.

## Report a replication

1. Name the study and the exact commit.
2. Describe the environment, the inputs and the commands you ran.
3. Give your result and say where it differs. For timings, state how many repetitions you ran.
4. Separate what you measured from how you interpret it. A result that contradicts the original is useful too.

## Propose a study

A study is one folder in [studies/](studies/):

| File | Contents |
|:--|:--|
| `study.json` | Identifier, field, kind of evidence, title, question and short answer in both languages |
| `README.md` and `README.pt-BR.md` | The text, with the same sections in both languages |
| `formulas.json` | The meaning of every part of a formula, in words and with rigour, when there is a formula |
| `verify.py` | A program that recomputes every number quoted, when there are any |

The sections are Summary, Problem, Foundation, Hypothesis when there is one, Proof or Evidence, Results, Limits, Open questions and References. Leave out a section that has nothing to say.

A letter has no fixed meaning: p is a chance in one study and a speed in another. So each study explains its own letters, and only signs such as = are shared, in `studies/_signs.json`. The formula goes where the text says `<!-- formula: name -->`. The check refuses a part without an explanation, a language missing, a formula that is not in the text and an example whose arithmetic is wrong.

The identifier is `NKR`, a type and a number: HYP for a hypothesis, PRP for a proposition, CEX for a counterexample, EXP for an experiment and NTE for a note. Numbers are never reused.

Choose the evidence honestly: `proved`, `refuted`, `measured`, `open` or `example`. Choose the novelty after searching the literature: `known`, `elementary`, `own` (measurements) or `conjecture`. Claiming a new result needs a documented search and an independent review.

Then build and check:

```bash
python -m pip install --require-hashes -r tools/requirements.txt
python tools/build.py
python tools/check.py
```

The build writes the header of each study, the figures, the home page and the website. Edit the text between those generated blocks and never inside them. A new field or subfield needs one line in `tools/build.py`.

Before submitting, remove credentials, personal paths, private data and unpublished material.
