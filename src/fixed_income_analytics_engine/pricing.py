from __future__ import annotations

import numpy as np
import pandas as pd

from .cashflows import accrued_interest, cashflow_schedule
from .curve import interpolate_zero_rate
from .models import CouponBondSpec


def dirty_price_from_ytm(bond: CouponBondSpec, ytm: float, settlement_fraction: float = 0.0) -> float:
    schedule = cashflow_schedule(bond, settlement_fraction=settlement_fraction)
    exponents = schedule["time_years"].to_numpy(dtype=float) * bond.coupon_frequency
    discount_factors = (1 + ytm / bond.coupon_frequency) ** (-exponents)
    return float(np.dot(schedule["total_cashflow"].to_numpy(dtype=float), discount_factors))


def clean_price_from_ytm(bond: CouponBondSpec, ytm: float, settlement_fraction: float = 0.0) -> float:
    dirty = dirty_price_from_ytm(bond, ytm=ytm, settlement_fraction=settlement_fraction)
    return float(dirty - accrued_interest(bond, settlement_fraction=settlement_fraction))


def price_from_zero_curve(
    bond: CouponBondSpec,
    zero_curve: dict[float, float] | pd.Series,
    settlement_fraction: float = 0.0,
) -> float:
    schedule = cashflow_schedule(bond, settlement_fraction=settlement_fraction)
    times = schedule["time_years"].to_numpy(dtype=float)
    spot_rates = np.array([interpolate_zero_rate(zero_curve, maturity=time) for time in times], dtype=float)
    exponents = times * bond.coupon_frequency
    discount_factors = (1 + spot_rates / bond.coupon_frequency) ** (-exponents)
    return float(np.dot(schedule["total_cashflow"].to_numpy(dtype=float), discount_factors))
