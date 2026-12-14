# Pricing test design (pricing.py)

Requirement IDs (P1-P6) are defined in the project plan, Section 3, and are taken from the
project brief. Money is in integer cents. Flags are Booleans. Other input types are out of scope.

Design-row IDs used below are the pytest parameter IDs in `tests/test_pricing.py`:

| Prefix | Meaning |
|--------|---------|
| `EP-...` | equivalence-partition representative |
| `BVA-...` | boundary value |
| `DT-D-Rn` | discount decision table, full rule n |
| `DT-S-Sn` | shipping decision table, full rule n |
| `TOT-...` | order_total expected-value rows (plan Appendix A) |

## 1. Equivalence partitions

| Input | Class | Range / value | Valid? | Representative | Expected | Req | Test ID |
|-------|-------|---------------|--------|----------------|----------|-----|---------|
| subtotal | E1 | subtotal < 0 | invalid | -1 | ValueError in discount_rate, shipping_fee, order_total | P1 | EP-NEG-discount, EP-NEG-shipping, EP-NEG-total |
| subtotal (discount) | E2 | 0 .. 9,999 | valid | 5,000 | premium 10%, coupon 5%, none 0% | P2, P3 | EP-D-E2 |
| subtotal (discount) | E3 | >= 10,000 | valid | 12,000 | premium 15%, coupon 5%, none 0% | P3 | EP-D-E3 |
| subtotal (shipping) | E4 | 0 .. 14,999 | valid | 5,000 | premium 500, non-premium express 1,500, other 1,000 | P2, P5 | EP-S-E4 |
| subtotal (shipping) | E5 | >= 15,000 | valid | 20,000 | 0 (free) | P5 | EP-S-E5 |
| premium | - | True / False | valid | both | see decision tables | P3, P4, P5 | DT-D-*, DT-S-* |
| coupon | - | True / False | valid | both | see discount table | P3, P4 | DT-D-* |
| express | - | True / False | valid | both | see shipping table | P5 | DT-S-* |
| discount rounding | R1 | subtotal x rate divisible by 100 | valid | 10,000 x 15% = 1,500 | discount 1,500 | P6 | TOT-10000-P |
| discount rounding | R2 | subtotal x rate not divisible by 100 | valid | 1,999 x 5% = 99.95 | discount rounded down to 99 | P6 | TOT-1999-C |

Single-fault rule: in every invalid-input test only one input is invalid; all others are valid.

## 2. Boundary values

| Value | Boundary tested | Function(s) | Expected | Req | Test ID |
|-------|-----------------|-------------|----------|-----|---------|
| -1 | just below the valid range (0) | all three | ValueError | P1 | EP-NEG-* |
| 0 | lowest valid subtotal | all three | discount_rate(0,F,F)=0; discount_rate(0,T,F)=10; shipping_fee(0,F,F)=1000; order_total(0,F,F,F)=1000 | P2 | BVA-ZERO-* |
| 1 | just above 0 | discount_rate, shipping_fee | discount_rate(1,T,F)=10; shipping_fee(1,F,F)=1000 | P2, P3, P5 | BVA-ONE-* |
| 9,999 | just below the premium threshold | discount_rate | premium: 10 | P3 | BVA-D-9999 |
| 10,000 | premium threshold (>= 10,000) | discount_rate | premium: 15 | P3 | BVA-D-10000 |
| 10,001 | just above the premium threshold | discount_rate | premium: 15 | P3 | BVA-D-10001 |
| 14,999 | just below the free-shipping threshold | shipping_fee | non-premium, no express: 1000 | P5 | BVA-S-14999 |
| 15,000 | free-shipping threshold (>= 15,000) | shipping_fee | 0 | P5 | BVA-S-15000 |
| 15,001 | just above the free-shipping threshold | shipping_fee | 0 | P5 | BVA-S-15001 |

## 3. Decision table: discount (`discount_rate`)

Conditions: C1 = subtotal >= 10,000; C2 = premium; C3 = coupon.
Negative subtotals are not part of this table: they raise ValueError before any rule applies,
so they are tested separately (P1, rows EP-NEG-*).

### 3.1 Full table (8 rules)

| | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 |
|---|---|---|---|---|---|---|---|---|
| C1 subtotal >= 10,000 | Y | Y | Y | Y | N | N | N | N |
| C2 premium | Y | Y | N | N | Y | Y | N | N |
| C3 coupon | Y | N | Y | N | Y | N | Y | N |
| **Rate %** | 15 | 15 | 5 | 0 | 10 | 10 | 5 | 0 |
| Test input (subtotal) | 10,000 | 10,000 | 10,000 | 10,000 | 9,999 | 9,999 | 9,999 | 9,999 |
| Test ID | DT-D-R1 | DT-D-R2 | DT-D-R3 | DT-D-R4 | DT-D-R5 | DT-D-R6 | DT-D-R7 | DT-D-R8 |

Y is tested at exactly 10,000 and N at 9,999, so the decision-table tests also cover the
boundary of C1.

### 3.2 Reduced table (4 rules)

| | DR1 (R1, R2) | DR2 (R5, R6) | DR3 (R3, R7) | DR4 (R4, R8) |
|---|---|---|---|---|
| C1 subtotal >= 10,000 | Y | N | - | - |
| C2 premium | Y | Y | N | N |
| C3 coupon | - | - | Y | N |
| **Rate %** | 15 | 10 | 5 | 0 |

"-" = don't care.

### 3.3 Justification of the reduction

- **DR1, DR2 (C3 don't care):** premium and coupon discounts do not stack (P4). For a premium
  customer the coupon never changes the result, so R1 = R2 and R5 = R6.
- **DR3, DR4 (C1 don't care):** for a non-premium customer the rate depends only on the coupon,
  not on the subtotal threshold (P3), so R3 = R7 and R4 = R8.
- **Test strategy:** all 8 full-table rules are tested, not only the 4 reduced rules. This also
  checks that the don't-care assumptions hold in the implementation.

## 4. Decision table: shipping (`shipping_fee`)

Conditions: C1 = subtotal >= 15,000; C2 = premium; C3 = express.
Negative subtotals are handled separately (P1).

### 4.1 Full table (8 rules)

| | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 |
|---|---|---|---|---|---|---|---|---|
| C1 subtotal >= 15,000 | Y | Y | Y | Y | N | N | N | N |
| C2 premium | Y | Y | N | N | Y | Y | N | N |
| C3 express | Y | N | Y | N | Y | N | Y | N |
| **Fee (cents)** | 0 | 0 | 0 | 0 | 500 | 500 | 1,500 | 1,000 |
| Test input (subtotal) | 15,000 | 15,000 | 15,000 | 15,000 | 14,999 | 14,999 | 14,999 | 14,999 |
| Test ID | DT-S-S1 | DT-S-S2 | DT-S-S3 | DT-S-S4 | DT-S-S5 | DT-S-S6 | DT-S-S7 | DT-S-S8 |

### 4.2 Reduced table (4 rules)

| | SR1 (S1-S4) | SR2 (S5, S6) | SR3 (S7) | SR4 (S8) |
|---|---|---|---|---|
| C1 subtotal >= 15,000 | Y | N | N | N |
| C2 premium | - | Y | N | N |
| C3 express | - | - | Y | N |
| **Fee (cents)** | 0 | 500 | 1,500 | 1,000 |

### 4.3 Justification of the reduction

- **SR1:** at or above 15,000 shipping is free for everyone, so premium and express do not matter.
- **SR2:** below the threshold a premium customer always pays 500; the brief defines the express
  fee only for non-premium customers, so express does not matter for premium customers.
- **SR3, SR4:** cannot be reduced; for a non-premium customer below the threshold, express
  decides between 1,500 and 1,000.
- **Test strategy:** all 8 full-table rules are tested (Y = 15,000, N = 14,999).

### 4.4 Interaction with the discount (P6)

Shipping eligibility uses the **original** subtotal, not the discounted amount. Example: premium,
subtotal 15,000: the discount is 2,250, the discounted amount 12,750 is below 15,000, but
shipping must still be 0, so order_total(15000, True, False, False) = 12,750 (row TOT-15000-P).
A wrong implementation that used the discounted amount would charge 500 and fail this test.

## 5. order_total expected values (P6)

Computed by hand from the requirements (plan Appendix A), never from the code:
discount = floor(subtotal x rate / 100); total = subtotal - discount + shipping.

| Test ID | subtotal | premium | coupon | express | rate % | discount | shipping | total | What it checks |
|---------|----------|---------|--------|---------|--------|----------|----------|-------|----------------|
| TOT-0 | 0 | F | F | F | 0 | 0 | 1,000 | 1,000 | zero is valid (P2) |
| TOT-1999-C | 1,999 | F | T | F | 5 | 99 | 1,000 | 2,900 | rounding down 99.95 -> 99 |
| TOT-9999-P | 9,999 | T | F | F | 10 | 999 | 500 | 9,500 | just below premium threshold |
| TOT-10000-P | 10,000 | T | F | F | 15 | 1,500 | 500 | 9,000 | premium threshold |
| TOT-10001-PC | 10,001 | T | T | F | 15 | 1,500 | 500 | 9,001 | above threshold; no stacking |
| TOT-10000-C | 10,000 | F | T | F | 5 | 500 | 1,000 | 10,500 | threshold irrelevant for non-premium |
| TOT-10000 | 10,000 | F | F | F | 0 | 0 | 1,000 | 11,000 | no discount |
| TOT-14999-E | 14,999 | F | F | T | 0 | 0 | 1,500 | 16,499 | express shipping |
| TOT-14999-PE | 14,999 | T | F | T | 15 | 2,249 | 500 | 13,250 | premium rule before express |
| TOT-15000-P | 15,000 | T | F | F | 15 | 2,250 | 0 | 12,750 | shipping uses original subtotal |
| TOT-15000-CE | 15,000 | F | T | T | 5 | 750 | 0 | 14,250 | free-shipping threshold |
| EP-NEG-total | -1 | * | * | * | - | - | - | ValueError | P1 |