from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from fixed_income_analytics_engine.analytics import (
    convexity,
    dv01,
    macaulay_duration,
    modified_duration,
    parallel_shift_analysis,
    yield_to_maturity_from_clean_price,
)
from fixed_income_analytics_engine.cashflows import accrued_interest, cashflow_schedule
from fixed_income_analytics_engine.curve import bootstrap_zero_curve
from fixed_income_analytics_engine.models import CouponBondSpec
from fixed_income_analytics_engine.pricing import (
    clean_price_from_ytm,
    dirty_price_from_ytm,
    price_from_zero_curve,
)
from fixed_income_analytics_engine.sample_data import load_sample_par_curve


st.set_page_config(page_title="Fixed Income Analytics Engine", layout="wide")
st.title("Fixed Income Analytics Engine")
st.caption("Bond pricing, duration, convexity, DV01, zero curve bootstrap, and rate scenario analysis.")


@st.cache_data
def load_curve() -> pd.Series:
    return load_sample_par_curve(ROOT / "data" / "sample_par_curve.csv")


with st.sidebar:
    st.header("Bond Inputs")
    face_value = st.number_input("Face Value", min_value=1.0, value=100.0, step=1.0)
    coupon_rate = st.number_input("Coupon Rate (%)", min_value=0.0, value=4.5, step=0.1)
    maturity_years = st.number_input("Maturity (Years)", min_value=0.5, value=5.0, step=0.5)
    coupon_frequency = st.selectbox("Coupon Frequency", options=[1, 2, 4], index=1)
    settlement_fraction = st.slider(
        "Fraction Since Last Coupon",
        min_value=0.0,
        max_value=0.99,
        value=0.30,
        step=0.01,
        help="Fraction of the current coupon period that has already accrued.",
    )
    ytm = st.number_input("Yield to Maturity (%)", min_value=-2.0, value=4.8, step=0.1)

bond = CouponBondSpec(
    face_value=float(face_value),
    coupon_rate=float(coupon_rate) / 100,
    maturity_years=float(maturity_years),
    coupon_frequency=int(coupon_frequency),
)

tabs = st.tabs(["Bond Pricing", "Zero Curve", "Rate Risk"])

with tabs[0]:
    st.subheader("Bond Pricing & Cash Flows")
    dirty = dirty_price_from_ytm(bond, ytm=float(ytm) / 100, settlement_fraction=float(settlement_fraction))
    clean = clean_price_from_ytm(bond, ytm=float(ytm) / 100, settlement_fraction=float(settlement_fraction))
    accrued = accrued_interest(bond, settlement_fraction=float(settlement_fraction))
    recovered_ytm = yield_to_maturity_from_clean_price(
        bond,
        clean_price=clean,
        settlement_fraction=float(settlement_fraction),
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Dirty Price", f"{dirty:.4f}")
    c2.metric("Clean Price", f"{clean:.4f}")
    c3.metric("Accrued Interest", f"{accrued:.4f}")
    c4.metric("Recovered YTM", f"{recovered_ytm * 100:.4f}%")

    schedule = cashflow_schedule(bond, settlement_fraction=float(settlement_fraction))
    st.dataframe(schedule, use_container_width=True)

with tabs[1]:
    st.subheader("Par Curve Bootstrap")
    par_curve = load_curve()
    zero_curve = bootstrap_zero_curve(par_curve, coupon_frequency=2)
    curve_price = price_from_zero_curve(bond, zero_curve=zero_curve, settlement_fraction=float(settlement_fraction))

    c1, c2 = st.columns(2)
    c1.metric("Price From Zero Curve", f"{curve_price:.4f}")
    c2.metric("Sample Curve Last Zero Rate", f"{zero_curve.iloc[-1] * 100:.3f}%")

    curve_frame = pd.DataFrame(
        {
            "par_yield": par_curve,
            "bootstrapped_zero_rate": zero_curve,
        }
    )
    st.dataframe(curve_frame.style.format("{:.4%}"), use_container_width=True)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=curve_frame.index, y=curve_frame["par_yield"], mode="lines+markers", name="Par Yield"))
    fig.add_trace(
        go.Scatter(
            x=curve_frame.index,
            y=curve_frame["bootstrapped_zero_rate"],
            mode="lines+markers",
            name="Zero Rate",
        )
    )
    fig.update_layout(height=420, margin={"l": 10, "r": 10, "t": 30, "b": 10})
    st.plotly_chart(fig, use_container_width=True)

with tabs[2]:
    st.subheader("Rate Risk")
    input_ytm = float(ytm) / 100
    mac_dur = macaulay_duration(bond, ytm=input_ytm, settlement_fraction=float(settlement_fraction))
    mod_dur = modified_duration(bond, ytm=input_ytm, settlement_fraction=float(settlement_fraction))
    conv = convexity(bond, ytm=input_ytm, settlement_fraction=float(settlement_fraction))
    dv01_value = dv01(bond, ytm=input_ytm, settlement_fraction=float(settlement_fraction))
    scenario_frame = parallel_shift_analysis(
        bond,
        ytm=input_ytm,
        settlement_fraction=float(settlement_fraction),
        shifts_bps=[-100, -50, -25, 25, 50, 100],
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Macaulay Duration", f"{mac_dur:.4f}")
    c2.metric("Modified Duration", f"{mod_dur:.4f}")
    c3.metric("Convexity", f"{conv:.4f}")
    c4.metric("DV01", f"{dv01_value:.4f}")

    st.dataframe(scenario_frame, use_container_width=True)
    fig = go.Figure()
    fig.add_trace(go.Bar(x=scenario_frame["shift_bps"], y=scenario_frame["pnl_vs_base"], name="PnL vs Base"))
    fig.update_layout(height=420, margin={"l": 10, "r": 10, "t": 30, "b": 10})
    st.plotly_chart(fig, use_container_width=True)
