# Mutation rounds 1 and 2: independent verification (Osman)

Hayrunisa's round 1 results (PR #17) and round 2 results (PR #19) were re-run on a second machine after the merge, with the same
tool, mutant list and equivalence file, and compared mutant by mutant.

- verifier: Osman Melih Karadağ, Windows, Python 3.12.10, commit `1d8b4e0` (main after PR #17, code = corrected-baseline)
- commands:
  `python mutation/run_mutants.py --suite starter --round 1 --label verify_osman`
  `python mutation/run_mutants.py --suite expanded --round 1 --label verify_osman`
- results: `r1_starter_verify_osman.md/.csv`, `r1_expanded_verify_osman.md/.csv`; logs under `mutation/logs/*verify_osman*`

## Summary

Independent re-run on my machine: round 1 18/18 (M14 equivalent), round 2 35/35; **all 54 mutants have the same
classification and the same killing tests as Hayrunisa's runs.**

## Round 1

**Starter suite: 19/19 mutants same outcome. Expanded suite: 19/19 mutants same classification.**
For every killed mutant the set of killing tests is also identical (19/19 in both suites).

| Suite | Hayrunisa | Osman (verify) | Same outcome | Same killing tests |
|---|---|---|---|---|
| Starter | killed 2 (M09, M16), survived 17 -> 2/19 = 10.5% | killed 2 (M09, M16), survived 16, equivalent 1 (M14) -> 2/18 = 11.1% | 19/19 | 19/19 |
| Expanded (with M14 equivalent) | killed 18, equivalent 1 (M14) -> 18/18 = 100.0% | killed 18, equivalent 1 (M14) -> 18/18 = 100.0% | 19/19 | 19/19 |

## Note on the starter score (10.5% vs 11.1%)

The only label difference is M14 in the starter run: Hayrunisa ran the starter suite **before** M14 was
added to `mutation/equivalent.json`, so it was labelled *survived* (score 2/19). The verification ran
**after** the merge, so the same surviving mutant is labelled *equivalent* and excluded (score 2/18).
In both runs M14 has the same raw outcome: all starter tests passed. No mutant changed between killed and survived.
For the report, the consistent figure with M14 excluded is **2/18 = 11.1%** for the starter suite and
**18/18 = 100%** for the expanded suite.

## Round 2

- same Windows machine; after-tests run on this branch after PR #19 was merged (final suite: 102 tests, `102 passed`)
- command (after tests): `python mutation/run_mutants.py --suite expanded --round 2 --mutants mutation/mutants_round2.json --label after_tests_verify_osman`
- results: `r2_expanded_before_tests_verify_osman.md/.csv`, `r2_expanded_after_tests_verify_osman.md/.csv`

| Suite | Hayrunisa | Osman (verify) | Same outcome | Same killing tests |
|---|---|---|---|---|
| Expanded, before new tests (95), commit `12be238` (`r2_expanded`) | killed 28, survived 7 (M39-M45) -> 28/35 = 80.0% | killed 28, survived 7 (M39-M45) -> 28/35 = 80.0% | 35/35 | 35/35 |
| Expanded + error-message tests (102) (`r2_expanded_after_tests`) | killed 35 -> 35/35 = 100.0% | killed 35 -> 35/35 = 100.0% | 35/35 | 35/35 |

The "before new tests" run was reproduced at commit `12be238` (the round-2 commit before
`tests/test_error_messages.py` was added; unmutated suite 95 passed) in a temporary git worktree:
`git worktree add ..\wt-r2 12be238`, then
`python mutation/run_mutants.py --suite expanded --round 2 --mutants mutation/mutants_round2.json --label before_tests_verify_osman`.
Result files: `r2_expanded_before_tests_verify_osman.md/.csv` and the matching logs; the worktree was removed afterwards.
