# Order and inventory test design (orders.py)

Requirement IDs (O1-O7, T1-T5) are defined in the project plan, Section 3, and are taken from
the project brief. Order IDs and SKUs are strings, quantities and prices are integers, initial
stock values are non-negative integers. Other input types are out of scope.

All tests use a fresh store from the `shop` fixture: `Bookstore({"A": 5, "B": 20, "Z": 0})`
(A = 5 units for boundary tests, B = 20 units for larger orders, Z = 0 units, an out-of-stock SKU).
Every test that expects an error also checks, with the `snapshot` fixture, that stock and orders
did not change.

Design-row IDs used below are the pytest parameter IDs or test names in
`tests/test_inventory.py` and `tests/test_lifecycle.py`:

| Prefix | Meaning |
|--------|---------|
| `EP-...` | equivalence-partition representative |
| `BVA-...` | boundary value |
| `ST-<state>-<event>` | one cell of the state-transition table |
| `SEQ-...` | multi-step (1-switch) sequence |

## 1. Equivalence partitions for `place()`

| Input | Class | Range / value | Valid? | Representative | Expected | Req | Test ID |
|-------|-------|---------------|--------|----------------|----------|-----|---------|
| quantity | Q1 | quantity <= 0 | invalid | -1 | ValueError, no change | O3, O6 | EP-Q-NEG |
| quantity | Q2 | 1 .. stock | valid | 2 (of A = 5) | order PLACED, stock 3 | O5, O7 | EP-Q-VALID |
| quantity | Q3 | quantity > stock | invalid | 6 (of A = 5) | ValueError, no change | O5, O6 | EP-Q-OVER |
| unit_price | U1 | unit_price <= 0 | invalid | -1 | ValueError, no change | O4, O6 | EP-U-NEG |
| unit_price | U2 | unit_price >= 1 | valid | 1,000 | order PLACED | O4, O7 | EP-U-VALID |
| sku | K1 | SKU in stock with stock > 0 | valid | "A" | order PLACED | O2, O7 | EP-K-EXISTS |
| sku | K2 | SKU not in stock | invalid | "X" | ValueError, no change | O2, O6 | EP-K-UNKNOWN |
| sku | K3 | SKU in stock with stock = 0 | invalid (insufficient stock) | "Z", quantity 1 | ValueError, no change | O5, O6 | EP-K-ZERO |
| order_id | I1 | new ID | valid | "O1" | order PLACED | O1, O7 | EP-I-NEW |
| order_id | I2 | ID already used by a PLACED order | invalid | "O1" again | ValueError, no change | O1, O6 | EP-I-DUP-PLACED |
| order_id | I3 | ID already used by a SHIPPED order | invalid | "O1" again | ValueError, no change | O1, O6 | EP-I-DUP-SHIPPED |
| order_id | I4 | ID already used by a CANCELLED order | invalid (assumption A1) | "O1" again | ValueError, no change | O1, O6 | EP-I-DUP-CANCELLED |

Single-fault rule: in every invalid-input test only one input is invalid; all others are valid.

## 2. Boundary values for `place()` (store A = 5)

| Input | Value | Boundary tested | Expected | Req | Test ID |
|-------|-------|-----------------|----------|-----|---------|
| quantity | -1 | below 0 | ValueError, no change | O3, O6 | BVA-Q-MINUS1 |
| quantity | 0 | lowest invalid (must be positive) | ValueError, no change | O3, O6 | BVA-Q-0 |
| quantity | 1 | lowest valid | PLACED, stock 4 | O3, O7 | BVA-Q-1 |
| quantity | 4 | stock - 1 | PLACED, stock 1 | O5, O7 | BVA-Q-STOCK-1 |
| quantity | 5 | exactly the stock (allowed) | PLACED, stock 0, total 1,500 at unit price 100 | O5, O7 | BVA-Q-STOCK |
| quantity | 6 | stock + 1 | ValueError, no change | O5, O6 | BVA-Q-STOCK+1 |
| unit_price | -1 | below 0 | ValueError, no change | O4, O6 | BVA-U-MINUS1 |
| unit_price | 0 | lowest invalid (must be positive) | ValueError, no change | O4, O6 | BVA-U-0 |
| unit_price | 1 | lowest valid | PLACED (quantity 1), total 1,001 (1 + 1,000 shipping) | O4, O7 | BVA-U-1 |

Integration rows through `place()` (successful-order checks, O7): every successful order
checks the return value, `orders[id]["total"]`, `orders[id]["status"] == "PLACED"`, the stored
SKU and quantity, and the new stock.

| Call | Subtotal | Expected total | Expected stock | Req | Test ID |
|------|----------|----------------|----------------|-----|---------|
| place("O1", "A", 2, 1000) | 2,000 | 3,000 (2,000 + 1,000 shipping) | A = 3 | O7 | EP-ORDER-BASIC |
| place("O1", "A", 5, 100) | 500 | 1,500 (500 + 1,000 shipping) | A = 0 | O5, O7 | BVA-Q-STOCK |
| place("O1", "B", 2, 5000, premium=True) | 10,000 | 9,000 (15% discount, 500 shipping) | B = 18 | O7, P3 | EP-ORDER-PREMIUM-10000 |

## 3. State-transition table (order lifecycle)

States: NONE (ID not registered), PLACED, SHIPPED, CANCELLED. SHIPPED and CANCELLED are
terminal (T4). q = quantity of the order.

| Current state \ Event | place(id) valid | place(id) invalid or duplicate ID | ship(id) | cancel(id) |
|---|---|---|---|---|
| **NONE** | -> PLACED; stock -q; total stored (O7) `ST-NONE-place` | ValueError; no change (O6) `ST-NONE-place-invalid` | KeyError; no change (T5) `ST-NONE-ship` | KeyError; no change (T5) `ST-NONE-cancel` |
| **PLACED** | n/a: same ID is a duplicate | ValueError; no change (O1) `ST-PLACED-place` | -> SHIPPED; stock unchanged (T2) `ST-PLACED-ship` | -> CANCELLED; stock +q (T3) `ST-PLACED-cancel` |
| **SHIPPED** | n/a: same ID is a duplicate | ValueError; no change (O1) `ST-SHIPPED-place` | ValueError; no change (T1, T4) `ST-SHIPPED-ship` | ValueError; no change (T1, T4) `ST-SHIPPED-cancel` |
| **CANCELLED** | n/a: same ID is a duplicate | ValueError; no change (O1, assumption A1) `ST-CANCELLED-place` | ValueError; no change (T1, T4) `ST-CANCELLED-ship` | ValueError; stock not restored again (T3, T4) `ST-CANCELLED-cancel` |

"No change" means that status, stock and the orders dictionary are equal to a snapshot taken
just before the call.

Coverage of the table: every valid transition (0-switch), every invalid cell, and the unknown-ID
cells are tested. In addition, two 1-switch sequences are tested:

| Sequence | Expected | Req | Test ID |
|----------|----------|-----|---------|
| place -> ship -> cancel | last step raises ValueError; status stays SHIPPED; stock stays 3 (not back to 5) | T1, T4 | SEQ-PLACE-SHIP-CANCEL |
| place -> cancel -> cancel | second cancel raises ValueError; stock restored exactly once (A = 5, not 7) | T3, T4 | SEQ-PLACE-CANCEL-CANCEL |

## 4. State diagram

```mermaid
stateDiagram-v2
    [*] --> PLACED: place (valid) / stock -= q
    PLACED --> SHIPPED: ship / stock unchanged
    PLACED --> CANCELLED: cancel / stock += q (once)
    SHIPPED --> [*]
    CANCELLED --> [*]
    note right of SHIPPED: ship or cancel -> ValueError, no change
    note right of CANCELLED: ship or cancel -> ValueError, no change
```

Unknown order IDs are not a state of an order: `ship` and `cancel` on an unknown ID raise
KeyError (T5), shown as the NONE row in the table.

## 5. Assumptions

- **A1: a cancelled order's ID cannot be reused.** The brief requires a unique order ID, and a
  cancelled order stays in the orders record, so placing a new order with the same ID raises
  ValueError and changes nothing.
- **A2: input types.** Only the types given in the brief are tested (string IDs and SKUs, integer
  quantities and prices, non-negative integer initial stock). Other types are out of scope.
- **A3: error messages.** The brief defines only the exception types, so tests check the type
  with `pytest.raises` and not the message.
