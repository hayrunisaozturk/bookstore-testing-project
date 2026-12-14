# Which test-design techniques were most effective

Sources: `evidence/phaseB/failure_analysis.md` (defects, original code, 95 tests) and
`mutation/results/r1_expanded_with_equivalence.csv`, `mutation/results/r2_expanded_after_tests.csv`
(53 non-equivalent mutants, final suite of 102 tests). Technique = prefix of the test ID; the two tests
without a parameter ID are counted by their design row (`test_second_order_with_new_id_is_accepted`: EP,
`test_order_total_of_zero_subtotal_is_shipping_only`: BVA). A mutant can be killed by several techniques.

| Technique | Tests | Defects found (original code) | Mutants killed (of 53) | Mutants killed only by this technique |
|---|---|---|---|---|
| Boundary value analysis (BVA-) | 21 | D1, D2 | 34 | 3 (M13, M15, M32) |
| Equivalence partitions (EP-) | 33 | D1 (integration row) | 31 | 0 |
| Expected-value rows for order_total (TOT-) | 11 | D1 | 26 | 1 (M10) |
| State-transition table (ST-, SEQ, test_lifecycle.py) | 12 | D3 | 24 | 3 (M19, M37, M38) |
| Decision tables (DT-) | 16 | D1 | 17 | 0 |
| Error-message tests (MSG-, added in mutation round 2) | 7 | - | 12 | 7 (M39-M45) |
| Starter tests | 2 | none | 6 | 0 |
| **Total** | **102** | **D1, D2, D3** | **53** | |

When the starter suite ran alone it killed 6 of 53 non-equivalent mutants (M09, M16, M29, M47, M48, M49),
11.3%, and none of the three defects.

Observations:
- Boundary value analysis was the most effective technique: it found two of the three defects (D1 at exactly
  10,000, D2 at exactly the stock level) and killed the most mutants, including three that no other test
  detected (M15 re-introduces D2; M13 and M32 move the lower bound of the unit price).
- The state-transition tests were the only ones that found D3 (SHIPPED -> cancel) and the only ones that killed
  the mutants on the status values and on stock restoration (M19, M37, M38).
- The TOT expected-value rows were the only tests that detected M10 (`// 100` -> `/ 100`), because only exact
  totals with a non-divisible discount (e.g. 1,999 x 5%) reveal missing rounding.
- Decision tables and equivalence partitions killed many mutants but none on their own: their mutants were
  also caught by boundary or expected-value tests. They remain necessary to show that every rule and every
  class is covered (traceability), but they were not the decisive tests.
- The error-message tests were added after mutation round 2 and are the only tests that detect M39-M45.