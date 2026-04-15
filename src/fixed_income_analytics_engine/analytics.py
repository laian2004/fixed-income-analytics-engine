from __future__ import annotations

import pandas as pd
from scipy.optimize import brentq

from .pricing import clean_price_from_ytm, dirty_price_from_ytm
from .cashflows import cashflow_schedule
from .models import CouponBondSpec


def yield_to_maturity_from_clean_price(
    bond: CouponBondSpec,
    clean_price: float,
    settlement_fraction: float = 0.0,
    lower_bound: float = -0.05,
    upper_bound: float = 0.50,
) -> float:
    if clean_price <= 0:
        raise ValueError("clean_price must be positive.")

    def objective(ytm: float) -> float:
        return clean_price_from_ytm(bond, ytm=ytm, settlement_fraction=settlement_fraction) - clean_price

    low = objective(lower_bound)
    high = objective(upper_bound)
    if low == 0:
        return lower_bound
    if low * high > 0:
        raise ValueError("Could not bracket the YTM root.")

    return float(brentq(objective, lower_bound, upper_bound, maxiter=100))


def macaulay_duration(bond: CouponBondSpec, ytm: float, settlement_fraction: float = 0.0) -> float:
    schedule = cashflow_schedule(bond, settlement_fraction=settlement_fraction)
    dirty = dirty_price_from_ytm(bond, ytm=ytm, settlement_fraction=settlement_fraction)
    exponents = schedule["time_years"].to_numpy(dtype=float) * bond.coupon_frequency
    discount_factors = (1 + ytm / bond.coupon_frequency) ** (-exponents)
    pv_cashflows = schedule["total_cashflow"].to_numpy(dtype=float) * discount_factors
    return float((schedule["time_years"] * pv_cashflows).sum() / dirty)


def modified_duration(
    bond: CouponBondSpec,
    ytm: float,
    settlement_fraction: float = 0.0,
    bump: float = 1e-4,
) -> float:
    if bump <= 0:
        raise ValueError("bump must be positive.")
    base_dirty = dirty_price_from_ytm(bond, ytm=ytm, settlement_fraction=settlement_fraction)
    price_up = dirty_price_from_ytm(bond, ytm=ytm + bump, settlement_fraction=settlement_fraction)
    price_down = dirty_price_from_ytm(bond, ytm=ytm - bump, settlement_fraction=settlement_fraction)
    return float((price_down - price_up) / (2 * base_dirty * bump))


def convexity(
    bond: CouponBondSpec,
    ytm: float,
    settlement_fraction: float = 0.0,
    bump: float = 1e-4,
) -> float:
    if bump <= 0:
        raise ValueError("bump must be positive.")
    base_dirty = dirty_price_from_ytm(bond, ytm=ytm, settlement_fraction=settlement_fraction)
    price_up = dirty_price_from_ytm(bond, ytm=ytm + bump, settlement_fraction=settlement_fraction)
    price_down = dirty_price_from_ytm(bond, ytm=ytm - bump, settlement_fraction=settlement_fraction)
    return float((price_down + price_up - 2 * base_dirty) / (base_dirty * bump**2))


def dv01(bond: CouponBondSpec, ytm: float, settlement_fraction: float = 0.0) -> float:
    base_dirty = dirty_price_from_ytm(bond, ytm=ytm, settlement_fraction=settlement_fraction)
    mod_duration = modified_duration(bond, ytm=ytm, settlement_fraction=settlement_fraction)
    return float(mod_duration * base_dirty * 1e-4)


def parallel_shift_analysis(
    bond: CouponBondSpec,
    ytm: float,
    settlement_fraction: float = 0.0,
    shifts_bps: list[int] | tuple[int, ...] = (-100, -50, 50, 100),
) -> pd.DataFrame:
    if len(shifts_bps) == 0:
        raise ValueError("shifts_bps must not be empty.")
    base_dirty = dirty_price_from_ytm(bond, ytm=ytm, settlement_fraction=settlement_fraction)
    records = []
    for shift in shifts_bps:
        shifted_ytm = ytm + shift / 10_000
        shifted_dirty = dirty_price_from_ytm(bond, ytm=shifted_ytm, settlement_fraction=settlement_fraction)
        shifted_clean = clean_price_from_ytm(bond, ytm=shifted_ytm, settlement_fraction=settlement_fraction)
        records.append(
            {
                "shift_bps": shift,
                "shifted_ytm": shifted_ytm,
                "dirty_price": shifted_dirty,
                "clean_price": shifted_clean,
                "pnl_vs_base": shifted_dirty - base_dirty,
            }
        )
    return pd.DataFrame(records).sort_values("shift_bps").reset_index(drop=True)
