# Mutation results: round 2, starter suite

- date: 2026-12-15T02:34:49
- commit: 31ac587
- python: 3.12.10 (Windows)
- mutant list: `mutation/mutants_round2.json`; equivalence decisions: `mutation/equivalent.json`
- tests: `tests/test_starter.py`; unmutated run: 2 passed in 0.05s

**Score = killed / (killed + non-equivalent survived) = 4 / 35 = 11.4%**  
Killed 4, survived (non-equivalent) 31, equivalent 0, invalid 0, timeout 0, total 35.

| ID | File:line | Op | Original | Mutated | Outcome | # killing tests | Killing tests / justification |
|---|---|---|---|---|---|---|---|
| M20 | bookstore/pricing.py:2 | CRP | `subtotal < 0` | `subtotal < 1` | survived | 0 | - |
| M21 | bookstore/pricing.py:4 | CRP | `>= 10000` | `>= 10001` | survived | 0 | - |
| M22 | bookstore/pricing.py:7 | CRP | `return 10` | `return 11` | survived | 0 | - |
| M23 | bookstore/pricing.py:9 | CRP | `return 5` | `return 6` | survived | 0 | - |
| M24 | bookstore/pricing.py:10 | CRP | `return 0` | `return 1` | survived | 0 | - |
| M25 | bookstore/pricing.py:14 | CRP | `subtotal < 0` | `subtotal < 1` | survived | 0 | - |
| M26 | bookstore/pricing.py:16 | CRP | `>= 15000` | `>= 15001` | survived | 0 | - |
| M27 | bookstore/pricing.py:17 | CRP | `return 0` | `return 1` | survived | 0 | - |
| M28 | bookstore/pricing.py:21 | CRP | `return 1500` | `return 1501` | survived | 0 | - |
| M29 | bookstore/pricing.py:22 | CRP | `return 1000` | `return 1001` | killed | 1 | tests/test_starter.py::test_standard_shipping |
| M30 | bookstore/pricing.py:26 | CRP | `// 100` | `// 101` | survived | 0 | - |
| M31 | bookstore/orders.py:12 | CRP | `quantity <= 0` | `quantity <= 1` | survived | 0 | - |
| M32 | bookstore/orders.py:12 | CRP | `unit_price <= 0` | `unit_price <= 1` | survived | 0 | - |
| M33 | bookstore/orders.py:8 | CRP | `premium=False` | `premium=True` | survived | 0 | - |
| M34 | bookstore/orders.py:9 | CRP | `coupon=False` | `coupon=True` | survived | 0 | - |
| M35 | bookstore/orders.py:9 | CRP | `express=False` | `express=True` | survived | 0 | - |
| M36 | bookstore/orders.py:19 | CRP | `'status': 'PLACED'` | `'status': ''` | survived | 0 | - |
| M37 | bookstore/orders.py:26 | CRP | `'SHIPPED'` | `''` | survived | 0 | - |
| M38 | bookstore/orders.py:33 | CRP | `'CANCELLED'` | `''` | survived | 0 | - |
| M39 | bookstore/pricing.py:3 | CRP | `'negative subtotal'` | `''` | survived | 0 | - |
| M40 | bookstore/pricing.py:15 | CRP | `'negative subtotal'` | `''` | survived | 0 | - |
| M41 | bookstore/orders.py:11 | CRP | `'duplicate order'` | `''` | survived | 0 | - |
| M42 | bookstore/orders.py:13 | CRP | `'invalid order'` | `''` | survived | 0 | - |
| M43 | bookstore/orders.py:15 | CRP | `'insufficient stock'` | `''` | survived | 0 | - |
| M44 | bookstore/orders.py:25 | CRP | `'invalid transition'` | `''` | survived | 0 | - |
| M45 | bookstore/orders.py:31 | CRP | `'invalid transition'` | `''` | survived | 0 | - |
| M46 | bookstore/pricing.py:6 | BOOL | `if premium:` | `if not premium:` | survived | 0 | - |
| M47 | bookstore/pricing.py:18 | BOOL | `if premium:` | `if not premium:` | killed | 1 | tests/test_starter.py::test_standard_shipping |
| M48 | bookstore/orders.py:10 | BOOL | `order_id in self.orders` | `order_id not in self.orders` | killed | 1 | tests/test_starter.py::test_order_reduces_stock |
| M49 | bookstore/orders.py:12 | BOOL | `sku not in self.stock` | `sku in self.stock` | killed | 1 | tests/test_starter.py::test_order_reduces_stock |
| M50 | bookstore/orders.py:12 | LCR | `or quantity` | `and quantity` | survived | 0 | - |
| M51 | bookstore/orders.py:12 | LCR | `or unit_price` | `and unit_price` | survived | 0 | - |
| M52 | bookstore/pricing.py:26 | AOR | `subtotal * discount_rate` | `subtotal + discount_rate` | survived | 0 | - |
| M53 | bookstore/pricing.py:27 | AOR | `+ shipping_fee` | `- shipping_fee` | survived | 0 | - |
| M54 | bookstore/orders.py:16 | AOR | `quantity * unit_price` | `quantity + unit_price` | survived | 0 | - |
