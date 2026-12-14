"""Pricing tests derived from docs/design_pricing.md (requirements P1-P6).

Expected values come from the project brief and the hand-computed table in the
design document (plan Appendix A), never from running the code.
Parameter IDs are the design-row IDs in docs/design_pricing.md.
"""
import pytest

from bookstore.pricing import discount_rate, order_total, shipping_fee

T, F = True, False


# --- P1: negative subtotal (equivalence class E1) -------------------------

@pytest.mark.req("P1")
@pytest.mark.parametrize("premium,coupon", [
    pytest.param(F, F, id="EP-NEG-discount-none"),
    pytest.param(T, F, id="EP-NEG-discount-premium"),
    pytest.param(F, T, id="EP-NEG-discount-coupon"),
])
def test_discount_rate_rejects_negative_subtotal(premium, coupon):
    with pytest.raises(ValueError):
        discount_rate(-1, premium, coupon)


@pytest.mark.req("P1")
@pytest.mark.parametrize("premium,express", [
    pytest.param(F, F, id="EP-NEG-shipping-none"),
    pytest.param(T, F, id="EP-NEG-shipping-premium"),
    pytest.param(F, T, id="EP-NEG-shipping-express"),
])
def test_shipping_fee_rejects_negative_subtotal(premium, express):
    with pytest.raises(ValueError):
        shipping_fee(-1, premium, express)


@pytest.mark.req("P1")
@pytest.mark.parametrize("premium,coupon,express", [
    pytest.param(F, F, F, id="EP-NEG-total-none"),
    pytest.param(T, T, T, id="EP-NEG-total-all"),
])
def test_order_total_rejects_negative_subtotal(premium, coupon, express):
    with pytest.raises(ValueError):
        order_total(-1, premium, coupon, express)


# --- P2: zero and one are valid subtotals (boundary values) ----------------

@pytest.mark.req("P2", "P3")
@pytest.mark.parametrize("subtotal,premium,coupon,expected", [
    pytest.param(0, F, F, 0, id="BVA-ZERO-discount-none"),
    pytest.param(0, T, F, 10, id="BVA-ZERO-discount-premium"),
    pytest.param(1, T, F, 10, id="BVA-ONE-discount-premium"),
])
def test_discount_rate_accepts_zero_and_one(subtotal, premium, coupon, expected):
    assert discount_rate(subtotal, premium, coupon) == expected


@pytest.mark.req("P2", "P5")
@pytest.mark.parametrize("subtotal,premium,express,expected", [
    pytest.param(0, F, F, 1000, id="BVA-ZERO-shipping"),
    pytest.param(1, F, F, 1000, id="BVA-ONE-shipping"),
])
def test_shipping_fee_accepts_zero_and_one(subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected


@pytest.mark.req("P2", "P6")
def test_order_total_of_zero_subtotal_is_shipping_only():
    # BVA-ZERO-total: 0 - 0 + 1000
    assert order_total(0, F, F, F) == 1000


# --- P3: equivalence-class representatives for the discount -----------------

@pytest.mark.req("P3")
@pytest.mark.parametrize("subtotal,premium,coupon,expected", [
    pytest.param(5000, T, F, 10, id="EP-D-E2-premium"),
    pytest.param(5000, F, T, 5, id="EP-D-E2-coupon"),
    pytest.param(5000, F, F, 0, id="EP-D-E2-none"),
    pytest.param(12000, T, F, 15, id="EP-D-E3-premium"),
    pytest.param(12000, F, T, 5, id="EP-D-E3-coupon"),
    pytest.param(12000, F, F, 0, id="EP-D-E3-none"),
])
def test_discount_rate_partitions(subtotal, premium, coupon, expected):
    assert discount_rate(subtotal, premium, coupon) == expected


# --- P3, P4: discount decision table (full, 8 rules) ------------------------
# Y for C1 is tested at exactly 10,000 and N at 9,999.

@pytest.mark.req("P3", "P4")
@pytest.mark.parametrize("subtotal,premium,coupon,expected", [
    pytest.param(10000, T, T, 15, id="DT-D-R1"),
    pytest.param(10000, T, F, 15, id="DT-D-R2"),
    pytest.param(10000, F, T, 5, id="DT-D-R3"),
    pytest.param(10000, F, F, 0, id="DT-D-R4"),
    pytest.param(9999, T, T, 10, id="DT-D-R5"),
    pytest.param(9999, T, F, 10, id="DT-D-R6"),
    pytest.param(9999, F, T, 5, id="DT-D-R7"),
    pytest.param(9999, F, F, 0, id="DT-D-R8"),
])
def test_discount_rate_decision_table(subtotal, premium, coupon, expected):
    assert discount_rate(subtotal, premium, coupon) == expected


# --- P3: boundary values around the premium threshold -----------------------

@pytest.mark.req("P3")
@pytest.mark.parametrize("subtotal,expected", [
    pytest.param(9999, 10, id="BVA-D-9999"),
    pytest.param(10000, 15, id="BVA-D-10000"),
    pytest.param(10001, 15, id="BVA-D-10001"),
])
def test_premium_discount_threshold(subtotal, expected):
    assert discount_rate(subtotal, True, False) == expected


# --- P5: equivalence-class representatives for shipping ---------------------

@pytest.mark.req("P5")
@pytest.mark.parametrize("subtotal,premium,express,expected", [
    pytest.param(5000, T, F, 500, id="EP-S-E4-premium"),
    pytest.param(5000, F, T, 1500, id="EP-S-E4-express"),
    pytest.param(5000, F, F, 1000, id="EP-S-E4-standard"),
    pytest.param(20000, T, T, 0, id="EP-S-E5-premium-express"),
    pytest.param(20000, F, F, 0, id="EP-S-E5-standard"),
])
def test_shipping_fee_partitions(subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected


# --- P5: shipping decision table (full, 8 rules) ----------------------------
# Y for C1 is tested at exactly 15,000 and N at 14,999.

@pytest.mark.req("P5")
@pytest.mark.parametrize("subtotal,premium,express,expected", [
    pytest.param(15000, T, T, 0, id="DT-S-S1"),
    pytest.param(15000, T, F, 0, id="DT-S-S2"),
    pytest.param(15000, F, T, 0, id="DT-S-S3"),
    pytest.param(15000, F, F, 0, id="DT-S-S4"),
    pytest.param(14999, T, T, 500, id="DT-S-S5"),
    pytest.param(14999, T, F, 500, id="DT-S-S6"),
    pytest.param(14999, F, T, 1500, id="DT-S-S7"),
    pytest.param(14999, F, F, 1000, id="DT-S-S8"),
])
def test_shipping_fee_decision_table(subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected


# --- P5: boundary values around the free-shipping threshold -----------------

@pytest.mark.req("P5")
@pytest.mark.parametrize("subtotal,expected", [
    pytest.param(14999, 1000, id="BVA-S-14999"),
    pytest.param(15000, 0, id="BVA-S-15000"),
    pytest.param(15001, 0, id="BVA-S-15001"),
])
def test_free_shipping_threshold(subtotal, expected):
    assert shipping_fee(subtotal, False, False) == expected


# --- P6: order_total expected values (plan Appendix A) ----------------------
# total = subtotal - floor(subtotal * rate / 100) + shipping(original subtotal)

@pytest.mark.req("P6")
@pytest.mark.parametrize("subtotal,premium,coupon,express,expected", [
    pytest.param(0, F, F, F, 1000, id="TOT-0"),
    pytest.param(1999, F, T, F, 2900, id="TOT-1999-C"),
    pytest.param(9999, T, F, F, 9500, id="TOT-9999-P"),
    pytest.param(10000, T, F, F, 9000, id="TOT-10000-P"),
    pytest.param(10001, T, T, F, 9001, id="TOT-10001-PC"),
    pytest.param(10000, F, T, F, 10500, id="TOT-10000-C"),
    pytest.param(10000, F, F, F, 11000, id="TOT-10000"),
    pytest.param(14999, F, F, T, 16499, id="TOT-14999-E"),
    pytest.param(14999, T, F, T, 13250, id="TOT-14999-PE"),
    pytest.param(15000, T, F, F, 12750, id="TOT-15000-P"),
    pytest.param(15000, F, T, T, 14250, id="TOT-15000-CE"),
])
def test_order_total_expected_values(subtotal, premium, coupon, express, expected):
    assert order_total(subtotal, premium, coupon, express) == expected