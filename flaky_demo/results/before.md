# Flaky-test demonstration: before

- file: `flaky_demo/before/demo_order_dependent.py`
- date: 2026-12-15T02:31:46
- commit: 1756acd
- python: 3.12.10 (Windows)
- command per run: `SHUFFLE_SEED=<run> python -m pytest flaky_demo/before/demo_order_dependent.py -p tools.shuffle_plugin -p no:cacheprovider -q`

**2 of 10 runs passed completely.**

| Run | Seed | Execution order | Passed | Failed | Failing tests | Result |
|---|---|---|---|---|---|---|
| 1 | 1 | cancel_restores_stock -> new_store_has_full_stock -> place_reduces_stock | 2 | 1 | cancel_restores_stock | FAIL |
| 2 | 2 | cancel_restores_stock -> new_store_has_full_stock -> place_reduces_stock | 2 | 1 | cancel_restores_stock | FAIL |
| 3 | 3 | cancel_restores_stock -> new_store_has_full_stock -> place_reduces_stock | 2 | 1 | cancel_restores_stock | FAIL |
| 4 | 4 | new_store_has_full_stock -> cancel_restores_stock -> place_reduces_stock | 2 | 1 | cancel_restores_stock | FAIL |
| 5 | 5 | place_reduces_stock -> cancel_restores_stock -> new_store_has_full_stock | 3 | 0 | - | PASS |
| 6 | 6 | cancel_restores_stock -> place_reduces_stock -> new_store_has_full_stock | 1 | 2 | cancel_restores_stock, new_store_has_full_stock | FAIL |
| 7 | 7 | new_store_has_full_stock -> place_reduces_stock -> cancel_restores_stock | 3 | 0 | - | PASS |
| 8 | 8 | new_store_has_full_stock -> cancel_restores_stock -> place_reduces_stock | 2 | 1 | cancel_restores_stock | FAIL |
| 9 | 9 | place_reduces_stock -> new_store_has_full_stock -> cancel_restores_stock | 2 | 1 | new_store_has_full_stock | FAIL |
| 10 | 10 | cancel_restores_stock -> place_reduces_stock -> new_store_has_full_stock | 1 | 2 | cancel_restores_stock, new_store_has_full_stock | FAIL |
