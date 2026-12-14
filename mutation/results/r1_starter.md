# Mutation results: round 1, starter suite

- date: 2026-12-15T02:29:47
- commit: 1756acd
- python: 3.12.10 (Windows)
- mutant list: `mutation/mutants.json`; equivalence decisions: `mutation/equivalent.json`
- tests: `tests/test_starter.py`; unmutated run: 2 passed in 0.08s

**Score = killed / (killed + non-equivalent survived) = 2 / 19 = 10.5%**  
Killed 2, survived (non-equivalent) 17, equivalent 0, invalid 0, timeout 0, total 19.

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
| M14 | bookstore/orders.py:12 | CRP | `quantity <= 0` | `quantity < 1` | survived | 0 | - |
| M15 | bookstore/orders.py:14 | ROR | `quantity > self.stock[sku]` | `quantity >= self.stock[sku]` | survived | 0 | - |
| M16 | bookstore/orders.py:17 | AOR | `-= quantity` | `+= quantity` | killed | 1 | tests/test_starter.py::test_order_reduces_stock |
| M17 | bookstore/orders.py:24 | ROR | `!= 'PLACED'` | `== 'PLACED'` | survived | 0 | - |
| M18 | bookstore/orders.py:30 | ROR | `!= 'PLACED'` | `== 'PLACED'` | survived | 0 | - |
| M19 | bookstore/orders.py:32 | AOR | `+= order['quantity']` | `-= order['quantity']` | survived | 0 | - |
