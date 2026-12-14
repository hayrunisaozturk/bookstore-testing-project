# Mutation round 2: analysis

Mutants: `mutation/mutants_round2.json` (M20-M54), frozen before any round-2 run. Selection rule: every operator
site of the corrected code that round 1 did not mutate (CRP: integer constant c -> c+1, Boolean default False -> True,
string constant -> ''; BOOL/LCR: negate a condition, swap and/or; AOR: swap * with +, + with -).

## 1. Results

| Run | Tests | Killed | Survived (non-equivalent) | Equivalent | Invalid | Timeout | Score |
|---|---|---|---|---|---|---|---|
| Starter suite | 2 | 4 | 31 | 0 | 0 | 0 | 4 / 35 = 11.4% |
| Expanded suite, before new tests | 95 | 28 | 7 | 0 | 0 | 0 | 28 / 35 = 80.0% |
| Expanded suite + error-message tests | 102 | 35 | 0 | 0 | 0 | 0 | 35 / 35 = 100.0% |

Tables with killing tests: `mutation/results/r2_starter.md`, `r2_expanded.md`, `r2_expanded_after_tests.md`.

## 2. Surviving mutants and why they are not equivalent

M39-M45 replace an error message with an empty string, e.g. `raise ValueError('duplicate order')` ->
`raise ValueError('')`. The exception type is unchanged, and the expanded suite only checked the type with
`pytest.raises`, so all 95 tests still passed. The mutants are not equivalent: the message is observable
behaviour (`str(exc)` differs), and an empty message makes an error impossible to diagnose. Following the
brief, we did not assume that a surviving mutant is equivalent.

## 3. Additional tests

`tests/test_error_messages.py` (7 tests, commit "Add error-message tests for surviving round-2 mutants M39-M45")
checks every error path: the specified exception type is raised and its message is not empty. The tests do not
compare the message text, because the brief does not define it; checking the exact text would over-specify the
requirement. After adding them, every round-2 mutant was killed (35 / 35), and each of M39-M45 is killed by
exactly the test written for its error path.

## 4. Limitation

A mutant that replaced a message with a different non-empty text would still survive. This is intended:
the message content is not part of the specification.