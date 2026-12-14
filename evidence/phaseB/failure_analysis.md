# Failures of the expanded suite on the original code

Recorded before any defect was fixed.
Source: `evidence/phaseB/10_expanded_vs_original.txt` (commit 425a9ca, tag `tests-expanded`).
Result: 95 collected, 87 passed, 8 failed.

| # | Failing test (node ID) | Requirement | Expected | Actual | Defect |
|---|---|---|---|---|---|
| 1 | tests/test_pricing.py::test_discount_rate_decision_table[DT-D-R1] | P3, P4 | 15 | 10 | D1 |
| 2 | tests/test_pricing.py::test_discount_rate_decision_table[DT-D-R2] | P3, P4 | 15 | 10 | D1 |
| 3 | tests/test_pricing.py::test_premium_discount_threshold[BVA-D-10000] | P3 | 15 | 10 | D1 |
| 4 | tests/test_pricing.py::test_order_total_expected_values[TOT-10000-P] | P6 | 9000 | 9500 | D1 |
| 5 | tests/test_inventory.py::test_valid_order_is_placed_and_recorded[EP-ORDER-PREMIUM-10000] | O7, P3 | 9000 | 9500 | D1 |
| 6 | tests/test_inventory.py::test_valid_order_is_placed_and_recorded[BVA-Q-STOCK] | O5 | order placed, stock 0 | ValueError: insufficient stock | D2 |
| 7 | tests/test_lifecycle.py::test_transition_from_terminal_state_is_rejected_and_changes_nothing[ST-SHIPPED-cancel] | T1, T4 | ValueError, no change | DID NOT RAISE ValueError | D3 |
| 8 | tests/test_lifecycle.py::test_sequence_place_ship_cancel | T1, T4 | ValueError, status SHIPPED, stock 3 | DID NOT RAISE ValueError | D3 |

## Defects confirmed

| Defect | Requirement | Failing tests | Root cause (suspected) |
|---|---|---|---|
| D1 | P3 | 1-5 | pricing.py line 4 uses `>` instead of `>=` |
| D2 | O5 | 6 | orders.py line 14 uses `>=` instead of `>` |
| D3 | T1, T4 | 7-8 | orders.py line 30 only rejects CANCELLED, not SHIPPED |

No unexpected failures: every failing test maps to one of the three defects.
All 87 other tests (including both starter tests) passed.