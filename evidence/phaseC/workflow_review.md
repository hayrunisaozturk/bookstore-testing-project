# CI workflow review (`.github/workflows/tests.yml`)

The workflow was reviewed as it is on `main` and as it behaved in CI runs 0-4 (see `ci_runs.md`).

## Current configuration

| Aspect | Current setting | Observation |
|---|---|---|
| Trigger | `on: [push, pull_request]` | Every push to any branch and every pull request runs the suite. Run 2 (fault on `ci-fault-demo`) was caught on push, before any PR existed. A push to a PR branch runs the workflow twice (push + pull_request); acceptable for a project this size. |
| Runner | `ubuntu-latest` | Linux runner while development is on Windows; the suite passed on both (95 passed locally and in CI runs 1 and 3; the final 102-test suite passed in run 4), which shows the tests are not platform-dependent. `ubuntu-latest` moves over time, so results are not fully reproducible years later. |
| Python | `actions/setup-python@v5`, `python-version: '3.12'` | Matches the local version (3.12). CI resolved 3.12.16, local is 3.12.10; only the patch level differs. |
| Dependency install | `pip install -r requirements.txt` (`pytest>=8,<9`, `pytest-cov>=5,<8`) | Ranges, not exact pins: a new pytest 8.x or pytest-cov release can change the run without any commit. No pip cache, so every run downloads the packages again. |
| Tests | `python -m pytest -v` (all of `tests/`, set by `testpaths = tests` in `pytest.ini`) | Runs the full suite verbosely (95 tests in CI runs 1-3, 102 tests in the final suite, run 4), so every test name and result appears in the log. The flaky demo files (`flaky_demo/demo_*.py`) are never collected. |
| Coverage | `--cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml` | Statement and branch coverage, terminal table with missed lines, and `coverage.xml` for the artifact. There is no threshold (`--cov-fail-under`), so a drop in coverage would not fail the build. |
| Artifact | `actions/upload-artifact@v4`, name `coverage`, `if: always()` | Because of `if: always()` the coverage report is uploaded even when tests fail: run 2 (failure) still produced the `coverage` artifact, which we kept as evidence (`artifacts/run2/run2_coverage.xml`; visible in `screenshots/run2_summary.png`). |
| Annotations | Node.js 20 deprecation warning for `checkout@v4`, `setup-python@v5`, `upload-artifact@v4` | Warning only; the actions still run. Should be addressed when newer major versions of the actions are available. |

## What the workflow showed in practice

- Run 2 injected a one-character boundary fault (`>= 15000` to `> 15000`, `pricing.py:16`). CI failed with 7 failed / 88 passed and named the failing boundary tests (DT-S-S1..S4, BVA-S-15000, TOT-15000-P, TOT-15000-CE).
- Coverage in run 2 was still 100% statement and 100% branch. Coverage alone did not reveal the fault; the assertions on the boundary values did.
- Run 3 (the revert) went back to green, 95 passed, which confirms that the failure was caused only by the injected change.
- Run 4 (final `main` after all pull requests, commit `c01010a`) passed the final suite of 102 tests, including the error-message tests added in mutation round 2, with 100% statement and branch coverage (`run4_final_main.log`, `screenshots/run4_summary.png`, `screenshots/run4_log.png`).

## Possible improvements

1. **pip cache**: add `cache: 'pip'` to `actions/setup-python` to speed up repeated runs.
2. **Coverage threshold**: add `--cov-fail-under=100` (or a chosen floor such as 95) so a coverage drop fails the build instead of passing silently.
3. **Version pinning**: pin exact versions (for example `pytest==8.4.2`, `pytest-cov==7.1.0`) or use a lock file, and consider pinning the runner image (`ubuntu-24.04`) for reproducible runs.
4. **JUnit report**: add `--junitxml=junit.xml` and upload it with the coverage artifact, so failing tests can be inspected without reading the raw log.
5. **Optional**: a small matrix (for example Python 3.11-3.13, or Ubuntu + Windows) to catch version- or OS-specific problems; and running the shuffle plugin with a fixed seed to detect order dependence in CI.

We did not change the workflow, as the brief asks only for an inspection.
