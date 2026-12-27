[Archive](../README.md) · [Português](LEARN.pt-BR.md)

# Learn by trying

Five short experiments, from the easiest to the hardest. Guess first, then try it and see whether you were right.
<!-- github -->

The interactive parts are on the [site](https://neckermen.github.io/Neckermen-Research/docs/en/learn.html).
<!-- /github -->

## 1. Two wrong moves, one right answer
A dial has four positions. You need to finish exactly where you started.

<div class="predict" data-right="3"><p>Which of these works?</p><ul><li>One forward</li><li>One back</li><li>One forward, then one back</li></ul></div>

<!-- widget: dial -->

**What you saw.** Each move undoes the other. Anyone who tested one move at a time would have thrown both away.

The study: [two wrong moves, one right answer](../studies/NKR-HYP-001/README.md).

## 2. What a clean record tells you
One hundred machines have the same hidden defect: each fails 1 time in 50. Every machine goes through 100 tests.

<div class="predict" data-right="2"><p>How many still look perfect after 100 tests?</p><ul><li>None</li><li>About 13</li><li>About 50</li></ul></div>

<!-- widget: bound -->

**What you saw.** Never having failed is not the same as never failing. The rarer the defect, the longer it stays hidden. The board shows the expected number, not a draw.

The study: [right on every test and still wrong](../studies/NKR-CEX-001/README.md).

## 3. A spring that explodes
The computer simulates a spring in small steps. It uses two almost identical recipes. The only difference is which speed moves the block: the old one or the one just updated.

<div class="predict" data-right="2"><p>Without friction, what happens to recipe 1?</p><ul><li>It swings the same forever</li><li>It swings wider and wider</li><li>It slows down until it stops</li></ul></div>

<!-- widget: spring -->

**What you saw.** A small error repeated many times becomes a big one. Changing the order of two calculations was enough to keep the energy under control.

The study: [the spring that gains energy by itself](../studies/NKR-PRP-007/README.md).

## 4. The price of a surprise
In a city, 18 out of 20 days are sunny. You keep a diary and choose beforehand how much space each kind of day gets.

<div class="predict" data-right="1"><p>To save space, how many sunny days should you expect?</p><ul><li>18, the real number</li><li>20, always sun</li><li>10, half and half</li></ul></div>

<!-- widget: coin -->

**What you saw.** The best guess is the true one. A wrong guess always costs more, and a very wrong one costs more than not guessing at all.

The study: [the price of a wrong guess](../studies/NKR-PRP-009/README.md).

## 5. A program that learns while reading
This small program starts out knowing nothing. It looks at your last keys, bets on the next one and learns from its mistakes.

<div class="predict" data-right="1"><p>Which sequence is easier to store in little space?</p><ul><li>AABAABAABAAB</li><li>ABBABAAABBAB</li><li>Both are the same</li></ul></div>

<!-- widget: guess -->

**What you saw.** What can be predicted almost does not need to be stored. BSL5 does this with every bit of a file, using many more clues.

The studies: [BSL5](../studies/NKR-EXP-007/README.md) and [why no compressor shortens everything](../studies/NKR-PRP-008/README.md).

## Reading a formula
A formula is a sentence written with signs. In the studies, press “Understand this formula” and then any part of it. A good order: [U(f, c) = 0](../studies/NKR-HYP-001/README.md), [a = q·b + r](../studies/NKR-PRP-005/README.md) and [the cost of a guess](../studies/NKR-PRP-009/README.md).

## Using this in a class
Each experiment takes about ten minutes. Ask for a prediction before anyone touches the control, write it on the board and compare. The programs that check the numbers need only Python and are next to each study.
