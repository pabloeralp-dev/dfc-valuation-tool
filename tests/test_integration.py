"""Integration tests — full DCF pipeline."""

import pytest
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dcf_engine import DCFInputs, run_dcf, sensitivity_table


BASE = DCFInputs(
    base_revenue=383_000_000_000,  # ~AAPL FY revenue
    growth_rates=[0.05] * 5,
    ebitda_margin=0.33,
    da_pct=0.04,
    capex_pct=0.03,
    nwc_pct=0.01,
    tax_rate=0.16,
    wacc=0.09,
    terminal_growth=0.025,
    exit_multiple=20.0,
    use_perpetuity=True,
    net_debt=-50_000_000_000,  # net cash
    shares=15_500_000_000,
    current_price=175.0,
)


def test_full_pipeline_sanity():
    """End-to-end DCF with AAPL-like inputs produces a sensible share price."""
    result = run_dcf(BASE)
    price = result["implied_price"]
    assert 50 < price < 5000, f"Implied price {price:.2f} outside sanity range"


def test_higher_wacc_lowers_ev():
    """Increasing WACC must decrease enterprise value."""
    import dataclasses
    low_wacc = dataclasses.replace(BASE, wacc=0.07)
    high_wacc = dataclasses.replace(BASE, wacc=0.12)
    res_low = run_dcf(low_wacc)
    res_high = run_dcf(high_wacc)
    assert res_low["ev"] > res_high["ev"]


def test_sensitivity_table_wacc_monotone():
    """Implied price must decrease as WACC increases (column-wise)."""
    wacc_range = [0.07, 0.09, 0.11, 0.13]
    tg_range = [0.015, 0.020, 0.025]
    table = sensitivity_table(BASE, wacc_range, tg_range)
    for row_idx in table.index:
        prices = table.loc[row_idx].tolist()
        assert prices == sorted(prices, reverse=True), (
            f"Row {row_idx}: prices not decreasing with WACC: {prices}"
        )


def test_football_field_dcf_range_valid():
    """DCF range endpoints must be finite and low < high."""
    import dataclasses
    low = dataclasses.replace(BASE, wacc=max(0.03, BASE.wacc - 0.01))
    high = dataclasses.replace(BASE, wacc=BASE.wacc + 0.01)
    res_low = run_dcf(low)
    res_high = run_dcf(high)
    price_low = min(res_low["implied_price"], res_high["implied_price"])
    price_high = max(res_low["implied_price"], res_high["implied_price"])
    import math
    assert math.isfinite(price_low)
    assert math.isfinite(price_high)
    assert price_low < price_high
