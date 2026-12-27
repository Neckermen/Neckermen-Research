[Archive](../README.md) · [Português](METHOD.pt-BR.md)

# How we work

A result enters the archive only when a reader can check it. These are the rules we follow, and the points where they are still not enough.

## The question comes first
Each study answers one question, written before the method. The answer is one of five kinds:

| Kind | What it needs |
|:--|:--|
| Proved | A complete argument, valid in every case it covers |
| Refuted | One counterexample that anyone can check |
| Measured | Data, conditions and limits. It describes what was tested |
| Open hypothesis | A statement clear enough to fail |
| Worked example | Illustrative numbers. It is not evidence |

## Before measuring
1. Write the rule that chooses the data.
2. Say what will be compared and which question each number answers.
3. Freeze the program.
4. Publish all this, then open the data once.

The [blind test of BSL5](../compression/corpus/PROTOCOL.md) follows these four steps. The order of its files depends on the identifier of the commit that published the protocol, so nobody could know it beforehand.

If the data shows a defect, the correction is welcome, but those files become development files. A new claim needs new files.

## Every number has a program
Each study with numbers has a `verify.py` that recalculates them. We run it again on other versions and other systems and publish [every reproduction](REPRODUCTIONS.md), including the ones that did not match.

Versions of the libraries are fixed in the requirements files, with the SHA-256 of each package. An automatic check runs the programs, the tests and the links at every change.

## What is new
We look for an earlier source before writing. The study then says whether the result is known, elementary or a measurement of our own. Most are known. Not finding a source is not proof of novelty, so we claim no priority.

## Being wrong
- A failed idea stays recorded, with the size of the failure.
- A published mistake is corrected in the text and listed in the [change log](../CHANGELOG.md).
- A comparison includes the strongest rival we can run. If we cannot run it, we quote its published number and say so.
- A result that depends on data nobody else can see is not published as evidence.

## What this method does not guarantee
The studies have not been reviewed by outside experts. A program that repeats a number confirms the calculation, not the interpretation. A reproduction by the same team is weaker than one by a stranger, and yours is [welcome](../CONTRIBUTING.md).
