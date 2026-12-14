# Coverage measurements and interpretation

All measurements use one command line:
`python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml`
Percentages are calculated from `coverage.xml` with `tools/coverage_summary.py`
(full output: `evidence/phaseB/coverage/summary_all.txt`):
statement coverage = lines-covered / lines-valid, branch coverage = branches-covered / branches-valid.

## 1. Results

| ID | Code (tag) | Tests | Test result | Statement | Branch | Combined ("Cover") | Evidence |
|---|---|---|---|---|---|---|---|
| (a) | original (`baseline-original`) | starter (2) | 2 passed | 30/50 = 60.0% | 11/26 = 42.3% | 41/76 = 53.9% | `evidence/phase0/02_baseline_*` |
| (b) | original (`tests-expanded`) | expanded (95) | 87 passed, 8 failed | 50/50 = 100.0% | 26/26 = 100.0% | 76/76 = 100.0% | `coverage/b_expanded_original.*` |
| (c) | corrected (`fix-D3`) | starter (2) | 2 passed | 30/50 = 60.0% | 11/26 = 42.3% | 41/76 = 53.9% | `coverage/c_starter_corrected.*` |
| (d) | corrected (`fix-D3`) | expanded (95) | 95 passed | 50/50 = 100.0% | 26/26 = 100.0% | 76/76 = 100.0% | `coverage/d_expanded_corrected.*` |

Per file, before extending the suite (a):
orders.py statement 15/27 = 55.6%, branch 3/10 = 30.0%;
pricing.py statement 15/23 = 65.2%, branch 8/16 = 50.0%.

## 2. Missed statements and branch outcomes before extending the suite (a)

| File | Missed lines | Behaviour that was never executed |
|---|---|---|
| orders.py | 11 | duplicate order ID rejected (O1) |
| orders.py | 13 | unknown SKU / non-positive quantity or price rejected (O2-O4) |
| orders.py | 15 | insufficient stock rejected (O5) |
| orders.py | 23-26 | ship(): the whole method (T1, T2) |
| orders.py | 29-33 | cancel(): the whole method (T1, T3, T4) |
| pricing.py | 3, 15 | negative subtotal rejected (P1) |
| pricing.py | 5, 7, 9 | premium 15%, premium 10%, coupon 5% (P3) |
| pricing.py | 17, 19, 21 | free shipping, premium 500, express 1,500 (P5) |

Missing branch outcomes: in orders.py the True outcome of the checks on lines 10, 12 and 14, and both
outcomes of the status checks on lines 24 and 30; in pricing.py the True outcome of every condition
on lines 2, 4, 6, 8, 14, 16, 18 and 20. The starter tests only exercise one default path.

## 3. After extending the suite (d)

No statement and no branch outcome is missed. No targeted tests were needed, and there are no
remaining gaps to explain. Coverage of the original and the corrected code is identical ((a) = (c),
(b) = (d)) because the three fixes only changed comparison operators, not the number of lines or branches.

## 4. Interpretation

- The terminal "Cover" column is a combined value, (covered lines + covered branch outcomes) /
  (lines + branch outcomes), e.g. 41/76 = 53.9% in (a). It is neither the statement (60.0%) nor
  the branch (42.3%) percentage, so both are reported separately.
- High coverage did not guarantee fault detection. In (b) the expanded suite already executed 100% of
  the statements and branch outcomes of the defective code, and the defects were found only because
  specific assertions at the boundaries and in the state table failed (8 failures, 3 defects).
  Conversely, the starter suite reached 60% statement coverage and detected none of the defects.
- Coverage shows which code was executed, not whether its behaviour was checked. How well the
  assertions detect faults is measured separately by the mutation experiment (Step 7).