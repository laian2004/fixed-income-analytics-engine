from __future__ import annotations

import numpy as np
import pandas as pd


def _sorted_curve(curve: dict[float, float] | pd.Series) -> pd.Series:
    series = pd.Series(curve, dtype=float).sort_index()
    if series.empty:
        raise ValueError("curve cannot be empty.")
    return series


def bootstrap_zero_curve(
    par_yields: dict[float, float] | pd.Series,
    face_value: float = 100.0,
    coupon_frequency: int = 2,
) -> pd.Series:
    curve = _sorted_curve(par_yields)
    if coupon_frequency < 1:
        raise ValueError("coupon_frequency must be at least 1.")

    discount_factors: dict[float, float] = {}
    zero_rates: dict[float, float] = {}

    for maturity, par_yield in curve.items():
        periods = maturity * coupon_frequency
        if not np.isclose(periods, round(periods)):
            raise ValueError("Maturities must align with coupon frequency.")
        periods = int(round(periods))
        coupon_payment = face_value * par_yield / coupon_frequency

        pv_prior_coupons = 0.0
        for step in range(1, periods):
            coupon_time = step / coupon_frequency
            if coupon_time not in discount_factors:
                raise ValueError("Curve bootstrap requires intermediate maturities on the coupon grid.")
            pv_prior_coupons += coupon_payment * discount_factors[coupon_time]

        final_discount_factor = (face_value - pv_prior_coupons) / (face_value + coupon_payment)
        if final_discount_factor <= 0:
            raise ValueError("Bootstrapped discount factor must be positive.")

        zero_rate = coupon_frequency * ((1 / final_discount_factor) ** (1 / periods) - 1)
        discount_factors[float(maturity)] = float(final_discount_factor)
        zero_rates[float(maturity)] = float(zero_rate)

    return pd.Series(zero_rates, dtype=float).sort_index()


def interpolate_zero_rate(curve: dict[float, float] | pd.Series, maturity: float) -> float:
    if maturity <= 0:
        raise ValueError("maturity must be positive.")
    series = _sorted_curve(curve)
    if maturity in series.index:
        return float(series.loc[maturity])
    return float(np.interp(maturity, series.index.to_numpy(dtype=float), series.to_numpy(dtype=float)))


def shift_zero_curve(curve: dict[float, float] | pd.Series, shift_bps: float) -> pd.Series:
    series = _sorted_curve(curve)
    return series + shift_bps / 10_000
