# Which test-design techniques found the defects

Source: `evidence/phaseB/failure_analysis.md` and `evidence/phaseB/10_expanded_vs_original.txt`.
Technique = prefix of the test ID. Two tests without a parameter ID are counted by their design row:
`test_second_order_with_new_id_is_accepted` (EP, new ID) and
`test_order_total_of_zero_subtotal_is_shipping_only` (BVA, zero).

| Technique | Tests in suite | Defects found | Failing tests on original code |
|---|---|---|---|
| Boundary value analysis (BVA-) | 21 | D1, D2 | BVA-D-10000, BVA-Q-STOCK |
| Decision tables (DT-) | 16 | D1 | DT-D-R1, DT-D-R2 |
| State-transition table (ST-, SEQ, test_lifecycle.py) | 12 | D3 | ST-SHIPPED-cancel, test_sequence_place_ship_cancel |
| Expected-value rows (TOT-) | 11 | D1 | TOT-10000-P |
| Equivalence partitions (EP-) | 33 | D1 (integration row) | EP-ORDER-PREMIUM-10000 |
| Starter tests | 2 | none | - |
| **Total** | **95** | **D1, D2, D3** | **8** |

Observations:
- Every defect lies exactly on a boundary or on an invalid state transition. The tests that found them
  were designed for those points: BVA and decision-table rules at exactly 10,000 and at exactly the
  stock level, and the SHIPPED -> cancel cell of the state-transition table.
- The 2 starter tests passed on the defective code and detected none of the three defects.

Mutation-killing results will be added in Step 7.