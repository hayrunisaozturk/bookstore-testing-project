# CI runs

| Run | Purpose | Commit | Result | Link |
|-----|---------|--------|--------|------|
| 0 | Baseline (original starter code) | bfc98d7 | success (2 passed) | https://github.com/hayrunisaozturk/bookstore-testing-project/actions/runs/49282991285 |
| 1 | Corrected code, all tests (corrected-baseline) | dca9b48 | success (95 passed, statement 50/50, branch 26/26) | https://github.com/hayrunisaozturk/bookstore-testing-project/actions/runs/49413357087 |
| 2 | CI fault demo: free-shipping boundary >= 15000 -> > 15000 (pricing.py:16) | 9a1c6ac | failure (7 failed, 88 passed: DT-S-S1..S4, BVA-S-15000, TOT-15000-P, TOT-15000-CE) | https://github.com/hayrunisaozturk/bookstore-testing-project/actions/runs/49417910507 |
| 3 | Revert of the fault (git revert, code identical to main) | 2bc9826 | success (95 passed, statement 50/50, branch 26/26) | https://github.com/hayrunisaozturk/bookstore-testing-project/actions/runs/49418815417 |
| 4 | Final main after all PRs (final suite of 102 tests) | c01010a | success (102 passed, statement 50/50, branch 26/26) | https://github.com/hayrunisaozturk/bookstore-testing-project/actions/runs/49424227293 |
