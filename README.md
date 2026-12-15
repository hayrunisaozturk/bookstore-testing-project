# Online Bookstore testing project

Team: Hayrunisa Öztürk (220316017), Osman Melih Karadağ (220316013).
Repository: https://github.com/hayrunisaozturk/bookstore-testing-project

The implementation was not treated as the specification. Tests were derived from the requirements in the
project brief; three defects (D1-D3) were found, reproduced and fixed in separate commits. The final report
is `Report.pdf`.

## Setup (Python 3.12, from this directory)

    python -m venv .venv
    .venv\Scripts\activate            (Linux/macOS: source .venv/bin/activate)
    python -m pip install -r requirements.txt

## Running the final tests

    python -m pytest -v                                                   # 102 tests
    python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml
    python tools/coverage_summary.py coverage.xml                         # statement and branch coverage separately
    python -m tools.traceability                                          # requirement <-> test matrix

Order independence: `$env:SHUFFLE_SEED = "3"; python -m pytest -p tools.shuffle_plugin`
(Linux/macOS: `SHUFFLE_SEED=3 python -m pytest -p tools.shuffle_plugin`).

## Mutation experiment

    python mutation/run_mutants.py --suite starter  --round 1
    python mutation/run_mutants.py --suite expanded --round 1
    python mutation/run_mutants.py --suite starter  --round 2 --mutants mutation/mutants_round2.json
    python mutation/run_mutants.py --suite expanded --round 2 --mutants mutation/mutants_round2.json

One mutant is applied at a time and the file is restored after every run. Results: `mutation/results/`
(summary: `mutation/results/summary.md`), logs: `mutation/logs/`, diffs: `mutation/diffs/`,
equivalence decisions: `mutation/equivalent.json`.

Note: the tool uses `git diff` to make sure no mutant is left in `bookstore/`.
When running from the submitted ZIP (no `.git` folder), first create a local snapshot:

    git init
    git add -A
    git -c user.name=snapshot -c user.email=snapshot@example.com commit -m "snapshot"

## Flaky-test demonstration (not part of the final suite)

    python flaky_demo/run_repeats.py flaky_demo/before/demo_order_dependent.py
    python flaky_demo/run_repeats.py flaky_demo/after/demo_order_independent.py

See `flaky_demo/README.md`. The demo files are named `demo_*.py` and `pytest.ini` sets `testpaths = tests`,
so neither CI nor `python -m pytest` collects them.

## Repository structure

| Path | Content |
|---|---|
| `bookstore/` | application (corrected) |
| `tests/` | starter tests (unchanged) and the expanded suite; `conftest.py` provides fresh fixtures |
| `docs/` | test designs (EP/BVA, decision tables, state-transition table and diagram), defect reports `docs/defects/D1-D3.md` |
| `tools/` | `run_logged.py` (evidence with header), `traceability.py`, `coverage_summary.py`, `shuffle_plugin.py` |
| `mutation/` | mutation tool, frozen mutant lists, results, logs, diffs |
| `flaky_demo/` | order-dependent test, its repair, 10-run results |
| `evidence/phase0` | baseline on the original code |
| `evidence/phaseA` | traceability matrix and collected tests |
| `evidence/phaseB` | failures before the fixes, runs after each fix, coverage measurements, technique effectiveness |
| `evidence/phaseC` | CI runs 0-3 (logs, artifacts, screenshots, `ci_runs.md`) and `workflow_review.md` |
| `evidence/mutation`, `evidence/flaky`, `evidence/final` | console outputs of the experiments and the final run |
| `evidence/troubleshooting.md` | tool problems and how they were solved |

Every evidence file starts with the command, date, Python version and commit it was produced with.

## Git tags

`baseline-original` (starter code), `tests-expanded` (original code + new tests), `fix-D1`, `fix-D2`, `fix-D3`,
`corrected-baseline` (all tests passing, mutation baseline). Branch `ci-fault-demo` holds the temporary CI fault
and its revert and is intentionally not merged.