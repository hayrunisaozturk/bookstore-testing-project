# Flaky-test demonstration (order dependence)

This folder is a separate demonstration. It is **not part of the final test suite** (see the last section).

## Cause

`before/demo_order_dependent.py` contains three tests that all use **one module-level `Bookstore` object** (`SHOP = Bookstore({"A": 5})`). This is shared, mutable state:

- `test_place_reduces_stock` places order `O1` and expects stock 3, which is only true if no other test changed `SHOP` before.
- `test_cancel_restores_stock` cancels `O1` but never creates it: it has a **hidden dependency** on `test_place_reduces_stock` having run first.
- `test_new_store_has_full_stock` expects stock 5, which fails if it runs after the place test and before the cancel test.

Each test is correct on its own logic, but the result depends on the execution order, so the file passes or fails depending on how the tests are ordered.

## Diagnosis

1. **Shuffled order, repeated runs.** `run_repeats.py` runs the file 10 times; run *N* uses `SHUFFLE_SEED=N` with `tools/shuffle_plugin.py`, which shuffles the tests reproducibly and prints the `execution order`. Every run is a fresh pytest process, so state never leaks between runs, only between tests inside one run.
2. **Result:** only **2 of 10** runs passed completely (seeds 5 and 7); in the other 8 runs, 1 or 2 tests failed, and which test failed changed with the order (`results/before.md`).
3. **Isolation check.** Running `test_cancel_restores_stock` alone fails with `KeyError: 'O1'` (`evidence/flaky/isolated_cancel_before.txt`). A test that fails alone but can pass inside the file depends on another test.
4. Example failing run (seed 1, order cancel -> new_store -> place): `1 failed, 2 passed`, `KeyError: 'O1'` (`evidence/flaky/flaky_fail_example.png`).

## Repair: isolation

`after/demo_order_independent.py` keeps the same three behaviours, but:

- every test creates **its own** `Bookstore` (no shared state), and
- the cancel test **arranges its own order** (`place("O1", ...)`) before cancelling, instead of relying on another test.

## Results

| Version | Runs (seeds 1-10) | Fully green runs | Runs with failures | Failing tests seen |
|---|---|---|---|---|
| before (`demo_order_dependent.py`) | 10 | 2 (seeds 5, 7) | 8 | `test_cancel_restores_stock` (7 runs), `test_new_store_has_full_stock` (3 runs) |
| after (`demo_order_independent.py`) | 10 | **10** | 0 | none |

The same 10 seeds produce the same 10 orders in both files, so the comparison is like for like. Full per-run tables (seed, execution order, passed, failed, failing tests): `results/before.md`, `results/after.md` (and `.csv`); raw output of every run: `results/logs/`.

## How to run (from the project root)

```powershell
python flaky_demo/run_repeats.py flaky_demo/before/demo_order_dependent.py
python flaky_demo/run_repeats.py flaky_demo/after/demo_order_independent.py
python tools/run_logged.py evidence/flaky/isolated_cancel_before.txt python -m pytest "flaky_demo/before/demo_order_dependent.py::test_cancel_restores_stock" -p no:cacheprovider
python tools/run_logged.py evidence/flaky/collect_final_suite.txt python -m pytest --collect-only -q
python tools/run_logged.py evidence/flaky/pytest_flaky_dir.txt python -m pytest flaky_demo -p no:cacheprovider
# one shuffled run by hand:
$env:SHUFFLE_SEED = "1"; python -m pytest flaky_demo/before/demo_order_dependent.py -p tools.shuffle_plugin -p no:cacheprovider -q -rf; Remove-Item Env:SHUFFLE_SEED
```

## Why it is not in the final suite

1. `pytest.ini` sets `testpaths = tests`, so `pytest` without arguments (and CI) only collects `tests/`: `evidence/flaky/collect_final_suite.txt` lists the final 102 tests and no demo file.
2. The demo files are named `demo_*.py`, not `test_*.py`, so even `pytest flaky_demo` collects nothing: `evidence/flaky/pytest_flaky_dir.txt` shows `collected 0 items` / `no tests ran`. The demo only runs when a file path is given explicitly.
