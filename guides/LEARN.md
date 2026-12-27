[Archive](../README.md) · [Português](LEARN.pt-BR.md)

# Learn by trying

Five short experiments, from the easiest to the hardest. Play first, answer the question, then read the study.
<!-- github -->

The interactive parts are on the [site](https://neckermen.github.io/Neckermen-Research/docs/en/learn.html).
<!-- /github -->

## 1. Two wrong moves, one right answer
A dial has four positions. The goal is to end where you started. Neither button does it alone.

<!-- widget: dial -->

<details class="quiz"><summary>If each move fails alone, why does the pair always work?</summary><p>Each move undoes the other. Testing one move at a time would have thrown away both.</p></details>

The study: [two wrong moves, one right answer](../studies/NKR-HYP-001/README.md).

## 2. What a clean record tells you
A machine passed every test so far. How often can it still fail?

<!-- widget: bound -->

<details class="quiz"><summary>After 100 tests with no failure, is the machine safe?</summary><p>Not necessarily. A failure rate of up to 2.95% would still be compatible with that record, at 95% confidence.</p></details>

The study: [right on every test and still wrong](../studies/NKR-CEX-001/README.md).

## 3. A spring that explodes
A spring without friction should trace the same circle forever. One recipe creates energy from nothing.

<!-- widget: spring -->

<details class="quiz"><summary>Does a smaller step cure the first recipe?</summary><p>No, it only delays the problem. The energy is multiplied by 1 + h² at every step, and that is always more than 1.</p></details>

The study: [the spring that gains energy by itself](../studies/NKR-PRP-007/README.md).

## 4. The price of a surprise
Expected news is short to tell. Surprising news is long. Move the second slider and see what a wrong belief costs.

<!-- widget: coin -->

<details class="quiz"><summary>Where is the lowest cost, and can it be zero?</summary><p>It is where your belief equals the real chance. It only gets near zero when the event is almost certain.</p></details>

The study: [the price of a wrong guess](../studies/NKR-PRP-009/README.md).

## 5. A program that learns while reading
This small program predicts your next key from the last three. It then pays for its mistakes and adjusts. BSL5 does the same with every bit of a file, using many more clues.

<!-- widget: guess -->

<details class="quiz"><summary>Why does the pattern AAB become almost free?</summary><p>After a few repetitions, the last two keys already say which one comes next. The surprise disappears, and with it the cost.</p></details>

The studies: [BSL5](../studies/NKR-EXP-007/README.md) and [why no compressor shortens everything](../studies/NKR-PRP-008/README.md).

## Reading a formula
A formula is a sentence written with signs. In the studies, press “Understand this formula” and then any part of it. A good order: [U(f, c) = 0](../studies/NKR-HYP-001/README.md), [a = q·b + r](../studies/NKR-PRP-005/README.md) and [the cost of a guess](../studies/NKR-PRP-009/README.md).

## Using this in a class
Each experiment takes about ten minutes. Ask for a prediction before anyone touches the control, write it on the board and compare. The programs that check the numbers need only Python and are next to each study.
