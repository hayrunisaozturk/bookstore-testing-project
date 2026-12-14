# Mutation round 1: analysis

Baseline: corrected code (tag `corrected-baseline`), all 95 tests passing.
Mutants: `mutation/mutants.json` (M01-M19), one mutation at a time, file restored after every run.
Score = killed / (killed + non-equivalent survived) x 100. Equivalent, invalid and timeout mutants are excluded and counted separately.

## 1. Starter suite vs expanded suite (same 19 mutants, same baseline)

| Suite | Killed | Survived (non-equivalent) | Equivalent | Invalid | Timeout | Score |
|---|---|---|---|---|---|---|
| Starter (2 tests) | 2 | 17 | 0 | 0 | 0 | 2 / 19 = 10.5% |
| Expanded (95 tests), before equivalence analysis | 18 | 1 | 0 | 0 | 0 | 18 / 19 = 94.7% |
| Expanded (95 tests), M14 judged equivalent | 18 | 0 | 1 | 0 | 0 | 18 / 18 = 100.0% |

Full tables with the killing tests of every mutant: `mutation/results/r1_starter.md`,
`mutation/results/r1_expanded.md`, `mutation/results/r1_expanded_with_equivalence.md`.

## 2. Starter suite

The starter suite killed only M09 (`if express:` -> `if not express:`, killed by `test_standard_shipping`)
and M16 (`-= quantity` -> `+= quantity`, killed by `test_order_reduces_stock`). All 17 other mutants
survived, including M02 and M15, which re-introduce defects D1 and D2. This matches the coverage
result: the starter suite executes only one default path (60.0% statements, 42.3% branches).

## 3. Expanded suite

Every non-equivalent mutant was killed. Mutants on boundaries were killed by the boundary-value and
decision-table tests at exactly 10,000, 15,000 and the stock level (M02, M07, M15); the state-transition
tests killed the inverted guards of ship() and cancel() (M17, M18).

## 4. Equivalent mutant M14

M14 changes `quantity <= 0` to `quantity < 1`. Because the brief restricts quantities to integers,
the two conditions are true for exactly the same values, so no test inside the specified input domain
can distinguish them. The justification is recorded in `mutation/equivalent.json`.

## 5. Coverage vs mutation score

On the same corrected code the starter suite has 60.0% statement coverage but a mutation score of
10.5%, and the expanded suite reaches 100% coverage and 100% mutation score (after excluding M14).
Coverage only shows that a line was executed; the mutation score shows whether the assertions notice
a wrong result on that line.

## 6. Next step

Round 1 left no non-equivalent survivor, so there was nothing to design new tests for. Round 2 uses the
frozen, rule-based list `mutation/mutants_round2.json` (M20-M54) to probe the remaining operator sites.