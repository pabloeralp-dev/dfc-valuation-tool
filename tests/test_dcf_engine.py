"""Unit tests for dcf_engine.py — covers all spec test cases."""

import math
import pytest
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dcf_engine import (
    compute_fcff,
    compute_wacc,
    compute_ev,
    compute_equity_value,
    compute_implied_price,
    terminal_value_perpetuity,
    terminal_value_exit,
    project_financials,
)


# ── compute_fcff ─────────────────────────────────────────────────────────────

def test_fcff_basic():
    """Revenue=1000, margin=20%, tax=25%, DA=5%, CapEx=8%, NWC=2% → expected FCFF."""
    # EBITDA=200, DA=50, EBIT=150, NOPAT=112.5, FCFF = 112.5+50-80-20 = 62.5
    result = compute_fcff(
        revenue=1000,
        ebitda_margin=0.20,
        tax_rate=0.25,
        da_pct=0.05,
        capex_pct=0.08,
        nwc_pct=0.02,
    )
    assert abs(result - 62.5) < 0.01


def test_fcff_negative_margin():
    """Negative EBITDA margin produces negative FCFF — valid, no exception."""
    result = compute_fcff(
        revenue=1000,
        ebitda_margin=-0.10,
        tax_rate=0.25,
        da_pct=0.05,
        capex_pct=0.08,
        nwc_pct=0.02,
    )
    assert result < 0


def test_fcff_zero_tax():
    """Zero tax rate means NOPAT = EBIT."""
    result = compute_fcff(
        revenue=1000,
        ebitda_margin=0.20,
        tax_rate=0.0,
        da_pct=0.05,
        capex_pct=0.08,
        nwc_pct=0.02,
    )
    # EBIT=150, NOPAT=150, FCFF = 150+50-80-20 = 100
    assert abs(result - 100.0) < 0.01


# ── compute_wacc ─────────────────────────────────────────────────────────────

def test_wacc_basic():
    """Rf=4.5%, β=1.0, ERP=6.5%, Cd=5%, t=25%, D/V=30% → 8.825%."""
    wacc = compute_wacc(
        rf=0.045,
        beta=1.0,
        erp=0.065,
        cost_of_debt=0.05,
        tax_rate=0.25,
        debt_weight=0.30,
    )
    assert abs(wacc - 0.08825) < 0.00001


def test_wacc_all_equity():
    """100% equity firm: WACC = cost of equity."""
    ce = 0.045 + 1.2 * 0.065
    wacc = compute_wacc(
        rf=0.045,
        beta=1.2,
        erp=0.065,
        cost_of_debt=0.06,
        tax_rate=0.25,
        debt_weight=0.0,
    )
    assert abs(wacc - ce) < 0.00001


# ── terminal_value_perpetuity ─────────────────────────────────────────────────

def test_tv_perpetuity_basic():
    """FCF_n=100, g=2.5%, WACC=10% → TV = 100×1.025/0.075 = 1366.67."""
    tv = terminal_value_perpetuity(fcf_n=100.0, growth=0.025, wacc=0.10)
    assert abs(tv - 1366.67) < 0.01


def test_tv_perpetuity_raises_when_g_equals_wacc():
    """g = WACC → ValueError."""
    with pytest.raises(ValueError):
        terminal_value_perpetuity(fcf_n=100.0, growth=0.05, wacc=0.05)


def test_tv_perpetuity_raises_when_g_exceeds_wacc():
    """g > WACC → ValueError."""
    with pytest.raises(ValueError):
        terminal_value_perpetuity(fcf_n=100.0, growth=0.08, wacc=0.06)


# ── terminal_value_exit ───────────────────────────────────────────────────────

def test_tv_exit_basic():
    """EBITDA_n=200, multiple=10x → TV=2000."""
    tv = terminal_value_exit(ebitda_n=200.0, multiple=10.0)
    assert tv == 2000.0


# ── compute_ev ────────────────────────────────────────────────────────────────

def test_compute_ev():
    """5-year FCFs discounted at 10% plus discounted TV."""
    fcfs = [100, 105, 110, 115, 120]
    wacc = 0.10
    tv = 1500.0
    ev = compute_ev(fcfs=fcfs, wacc=wacc, terminal_value=tv)

    expected_pv_fcfs = sum(cf / (1.10 ** t) for t, cf in enumerate(fcfs, 1))
    expected_pv_tv = 1500.0 / (1.10 ** 5)
    expected_ev = expected_pv_fcfs + expected_pv_tv
    assert abs(ev - expected_ev) < 0.01


# ── compute_equity_value ──────────────────────────────────────────────────────

def test_equity_value():
    """EV=5000, net_debt=1000 → equity=4000."""
    assert compute_equity_value(5000.0, 1000.0) == 4000.0


def test_equity_value_negative():
    """Net cash company: negative net_debt increases equity value."""
    assert compute_equity_value(5000.0, -500.0) == 5500.0


# ── compute_implied_price ─────────────────────────────────────────────────────

def test_implied_price():
    """equity=4000, shares=100 → price=40."""
    assert compute_implied_price(4000.0, 100.0) == 40.0


def test_implied_price_zero_shares_raises():
    """shares=0 → ValueError."""
    with pytest.raises(ValueError):
        compute_implied_price(4000.0, 0)
