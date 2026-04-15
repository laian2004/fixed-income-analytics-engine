from __future__ import annotations

import pandas as pd

from fixed_income_analytics_engine.models import CouponBondSpec
from fixed_income_analytics_engine.pricing import (
    clean_price_from_ytm,
    dirty_price_from_ytm,
    price_from_zero_curve,
)


def sample_bond() -> CouponBondSpec:
    return CouponBondSpec(face_value=100, coupon_rate=0.05, maturity_years=5.0, coupon_frequency=2)


def test_par_bond_prices_near_par_when_coupon_equals_ytm() -> None:
    bond = sample_bond()
    price = dirty_price_from_ytm(bond, ytm=0.05, settlement_fraction=0.0)
    assert abs(price - 100) < 1e-8


def test_clean_price_plus_accrued_equals_dirty_price() -> None:
    bond = sample_bond()
    dirty = dirty_price_from_ytm(bond, ytm=0.048, settlement_fraction=0.25)
    clean = clean_price_from_ytm(bond, ytm=0.048, settlement_fraction=0.25)
    assert abs(dirty - clean - 0.625) < 1e-10


def test_price_from_flat_zero_curve_matches_flat_ytm_price() -> None:
    bond = sample_bond()
    flat_curve = pd.Series({step / 2: 0.05 for step in range(1, 11)})
    curve_price = price_from_zero_curve(bond, zero_curve=flat_curve, settlement_fraction=0.0)
    ytm_price = dirty_price_from_ytm(bond, ytm=0.05, settlement_fraction=0.0)
    assert abs(curve_price - ytm_price) < 1e-8
