![Neckermen Research: a map of independent research](assets/research-en.svg)

**English** · [Português](README.pt-BR.md) · [Discussions](https://github.com/Neckermen/Neckermen-Research/discussions) · [How to cite](AUTHORS.md)

# Neckermen Research Lab

Independent research in mathematics and computing. Choose a question to see the result and where it holds.

## Browse by field

<details>
<summary><strong>01 · Mathematics</strong> — Can two wrong moves give the right answer?</summary>

**Open hypothesis** · On a four-position dial, move forward one step and then back one. Each step alone misses the goal of keeping the starting position. Together they succeed at all four positions.

NKR-HYP-001 demonstrates this possibility. How to identify useful combinations on new problems remains open.

[Read study](mathematics/contextual-utility/README.md)

</details>

<details>
<summary><strong>02 · Algorithms and data structures</strong> — Did context reduce the operation count?</summary>

**Tie** · Across three families of tasks held out for testing, the two approaches tied. Each used 17 operations in the resulting solutions, with 36 evaluations.

The comparison used a context-aware approach and a specialist baseline. The tie applies to this sample and metric. Runtime may differ.

_Internal trial summary. Full data for independent replication are unpublished._

</details>

<details>
<summary><strong>03 · Statistics</strong> — Is getting every attempted answer right enough?</summary>

**Worked example** · Imagine a test with 100 questions. Answering 10 correctly and skipping the rest gives 100% accuracy on attempted questions and 10% coverage.

If someone else answers 80 and gets 72 right, those rates become 90% and 80%. The choice depends on the costs of mistakes and omissions. These numbers are illustrative.

</details>

<details>
<summary><strong>04 · Distributed systems</strong> — Does a missing fee count as zero?</summary>

**Worked example** · Three blocks report fees of 4, unknown and 6 units. The observed sum is 10 and coverage is 2 out of 3 blocks.

If the missing value is 0, the total is 10. If it is 5, the total is 15. Both scenarios fit the observations. Report coverage alongside the sum.

</details>

<details>
<summary><strong>05 · Artificial intelligence</strong> — How many unseen rules were solved?</summary>

**Observed result** · On 107 unseen rules from DreamCoder, coverage rose from 9 to 18 solved rules. The second evaluation left 89 unsolved.

![Rules solved in each evaluation](assets/coverage.svg)

Coverage rose from 8.4% to 16.8%. The rules are related to one another. This gain may not carry over to other families.

_Internal trial summary. Full data for independent replication are unpublished._

</details>

<details>
<summary><strong>06 · Data compression</strong> — Did every file get smaller?</summary>

**Public measurements** · Across 11 files, BSL3 saved 280,527 bytes overall compared with BSL2. On the PNG, the output grew by 49 bytes.

XZ had the smallest total in this comparison. In a separate test of six WAV files, FLAC used 63,396 fewer bytes than BSA3. Each comparison has its own dataset.

[Read study](compression/README.md) · [Replicate](guides/README.md)

</details>

<details>
<summary>Reading the archive</summary>

In NKR-HYP-001, NKR identifies Neckermen Research, HYP means hypothesis and 001 is the record number. An example demonstrates a possibility. A measurement describes the tested sample.

</details>

## Get involved

[Replicate](guides/README.md) · [Contribute](CONTRIBUTING.md) · [History](CHANGELOG.md) · [HTML ↓](https://raw.githubusercontent.com/Neckermen/Neckermen-Research/main/docs/index.html)

| Space | Purpose |
| :--- | :--- |
| [Discussions](https://github.com/Neckermen/Neckermen-Research/discussions) | Questions, hypotheses, criticism and negative results |
| [Issues](https://github.com/Neckermen/Neckermen-Research/issues) | Reproducible bugs and archive improvements |
| [Pull requests](https://github.com/Neckermen/Neckermen-Research/pulls) | Reviews and proposed contributions |
