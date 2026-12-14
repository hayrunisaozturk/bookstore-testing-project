# Mutation experiment: summary

Baseline: corrected code (tag `corrected-baseline`); unmutated suites pass. One mutation at a time, file restored
after every run and checked with `git diff --quiet -- bookstore/`. Operators: ROR, AOR, LCR, BOOL, CRP.
Score = killed / (killed + non-equivalent survived) x 100; equivalent, invalid and timeout mutants are excluded
and counted separately. Equivalence decisions with justification: `mutation/equivalent.json` (M14 only).

| Round | Mutants | Suite | Killed | Survived (non-eq.) | Equivalent | Invalid | Timeout | Score |
|---|---|---|---|---|---|---|---|---|
| 1 | M01-M19 (19) | starter (2 tests) | 2 | 16 | 1 (M14) | 0 | 0 | 2 / 18 = 11.1% |
| 1 | M01-M19 (19) | expanded (95 tests) | 18 | 0 | 1 (M14) | 0 | 0 | 18 / 18 = 100.0% |
| 2 | M20-M54 (35) | starter (2 tests) | 4 | 31 | 0 | 0 | 0 | 4 / 35 = 11.4% |
| 2 | M20-M54 (35) | expanded (95 tests) | 28 | 7 (M39-M45) | 0 | 0 | 0 | 28 / 35 = 80.0% |
| 2 | M20-M54 (35) | expanded + error-message tests (102) | 35 | 0 | 0 | 0 | 0 | 35 / 35 = 100.0% |
| **All** | **54** | **starter** | **6** | **47** | **1** | **0** | **0** | **6 / 53 = 11.3%** |
| **All** | **54** | **final suite (102 tests)** | **53** | **0** | **1** | **0** | **0** | **53 / 53 = 100.0%** |

Note: the raw tool output for round 1 (`r1_starter.md`, `r1_expanded.md`) was produced before the equivalence
analysis and therefore lists M14 as survived (2 / 19 = 10.5% and 18 / 19 = 94.7%). The table above applies the
justified decision for M14 to both suites.

Coverage vs mutation score: on the same corrected code the starter suite reaches 60.0% statement and 42.3% branch
coverage but kills only 11.3% of the non-equivalent mutants. The expanded suite reached 100% coverage, yet 7
mutants still survived round 2 until assertions on the error messages were added. Coverage shows that code was
executed; the mutation score shows whether the tests check the result of that code.

Reproduce: `python mutation/run_mutants.py --suite <starter|expanded> --round <1|2> [--mutants mutation/mutants_round2.json] [--label ...]`