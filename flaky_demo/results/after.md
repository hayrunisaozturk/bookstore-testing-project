# Flaky-test demonstration: after

- file: `flaky_demo/after/demo_order_independent.py`
- date: 2026-12-15T02:31:48
- commit: 1756acd
- python: 3.12.10 (Windows)
- command per run: `SHUFFLE_SEED=<run> python -m pytest flaky_demo/after/demo_order_independent.py -p tools.shuffle_plugin -p no:cacheprovider -q`

**10 of 10 runs passed completely.**

| Run | Seed | Execution order | Passed | Failed | Failing tests | Result |
|---|---|---|---|---|---|---|
| 1 | 1 | cancel_restores_stock -> new_store_has_full_stock -> place_reduces_stock | 3 | 0 | - | PASS |
| 2 | 2 | cancel_restores_stock -> new_store_has_full_stock -> place_reduces_stock | 3 | 0 | - | PASS |
| 3 | 3 | cancel_restores_stock -> new_store_has_full_stock -> place_reduces_stock | 3 | 0 | - | PASS |
| 4 | 4 | new_store_has_full_stock -> cancel_restores_stock -> place_reduces_stock | 3 | 0 | - | PASS |
| 5 | 5 | place_reduces_stock -> cancel_restores_stock -> new_store_has_full_stock | 3 | 0 | - | PASS |
| 6 | 6 | cancel_restores_stock -> place_reduces_stock -> new_store_has_full_stock | 3 | 0 | - | PASS |
| 7 | 7 | new_store_has_full_stock -> place_reduces_stock -> cancel_restores_stock | 3 | 0 | - | PASS |
| 8 | 8 | new_store_has_full_stock -> cancel_restores_stock -> place_reduces_stock | 3 | 0 | - | PASS |
| 9 | 9 | place_reduces_stock -> new_store_has_full_stock -> cancel_restores_stock | 3 | 0 | - | PASS |
| 10 | 10 | cancel_restores_stock -> place_reduces_stock -> new_store_has_full_stock | 3 | 0 | - | PASS |
