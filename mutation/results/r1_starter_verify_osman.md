# Mutation results: round 1, starter suite (verify_osman)

- date: 2026-12-15T02:38:49
- commit: 1d8b4e0
- python: 3.12.10 (Windows)
- mutant list: `mutation/mutants.json`; equivalence decisions: `mutation/equivalent.json`
- tests: `tests/test_starter.py`; unmutated run: 2 passed in 0.15s

**Score = killed / (killed + non-equivalent survived) = 2 / 18 = 11.1%**  
Killed 2, survived (non-equivalent) 16, equivalent 1, invalid 0, timeout 0, total 19.

| ID | File:line | Op | Original | Mutated | Outcome | # killing tests | Killing tests / justification |
|---|---|---|---|---|---|---|---|
| M01 | bookstore/pricing.py:2 | ROR | `subtotal < 0` | `subtotal <= 0` | survived | 0 | - |
| M02 | bookstore/pricing.py:4 | ROR | `subtotal >= 10000` | `subtotal > 10000` | survived | 0 | - |
| M03 | bookstore/pricing.py:4 | LCR | `premium and subtotal` | `premium or subtotal` | survived | 0 | - |
| M04 | bookstore/pricing.py:5 | CRP | `return 15` | `return 16` | survived | 0 | - |
| M05 | bookstore/pricing.py:8 | BOOL | `if coupon:` | `if not coupon:` | survived | 0 | - |
| M06 | bookstore/pricing.py:14 | ROR | `subtotal < 0` | `subtotal <= 0` | survived | 0 | - |
| M07 | bookstore/pricing.py:16 | ROR | `subtotal >= 15000` | `subtotal > 15000` | survived | 0 | - |
| M08 | bookstore/pricing.py:19 | CRP | `return 500` | `return 600` | survived | 0 | - |
| M09 | bookstore/pricing.py:20 | BOOL | `if express:` | `if not express:` | killed | 1 | tests/test_starter.py::test_standard_shipping |
| M10 | bookstore/pricing.py:26 | AOR | `// 100` | `/ 100` | survived | 0 | - |
| M11 | bookstore/pricing.py:27 | AOR | `subtotal - discount` | `subtotal + discount` | survived | 0 | - |
| M12 | bookstore/orders.py:12 | ROR | `quantity <= 0` | `quantity < 0` | survived | 0 | - |
| M13 | bookstore/orders.py:12 | ROR | `unit_price <= 0` | `unit_price < 0` | survived | 0 | - |
| M14 | bookstore/orders.py:12 | CRP | `quantity <= 0` | `quantity < 1` | equivalent | 0 | orders.py line 12: `quantity <= 0` -> `quantity < 1`. The brief states 'Assume Boolean flags, integer quantities and prices' and that other input types are outside the required scope. For every integer q, `q <= 0` and `q < 1` have the same truth value, so the mutant cannot change any observable behaviour in the specified input domain. It differs only for a non-integer quantity such as 0.5, which is out of scope. M14 survived round 1 with all 95 tests passing (mutation/logs/r1_expanded_M14.txt); it is therefore classified as equivalent and excluded from the score. |
| M15 | bookstore/orders.py:14 | ROR | `quantity > self.stock[sku]` | `quantity >= self.stock[sku]` | survived | 0 | - |
| M16 | bookstore/orders.py:17 | AOR | `-= quantity` | `+= quantity` | killed | 1 | tests/test_starter.py::test_order_reduces_stock |
| M17 | bookstore/orders.py:24 | ROR | `!= 'PLACED'` | `== 'PLACED'` | survived | 0 | - |
| M18 | bookstore/orders.py:30 | ROR | `!= 'PLACED'` | `== 'PLACED'` | survived | 0 | - |
| M19 | bookstore/orders.py:32 | AOR | `+= order['quantity']` | `-= order['quantity']` | survived | 0 | - |
