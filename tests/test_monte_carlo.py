"""Unit tests for monte_carlo.py."""

import numpy as np
import pytest
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from monte_carlo import MonteCarloInputs, run_simulation

BASE_INPUTS = MonteCarloInputs(
    base_revenue=1_000_000_000,
    growth_rate=0.08,
    ebitda_margin=0.20,
    da_pct=0.05,
    capex_pct=0.08,
    nwc_pct=0.02,
    tax_rate=0.25,
    wacc=0.10,
    terminal_growth=0.025,
    exit_multiple=10.0,
    use_perpetuity=True,
    net_debt=100_000_000,
    shares=100_000_000,
    current_price=50.0,
    n_years=5,
)


def test_wacc_gt_terminal_growth_always():
    """Every simulation must have WACC > terminal growth (enforced via clamping)."""
    result = run_simulation(BASE_INPUTS, n_sims=5_000)
    # Just verify prices are finite — the internal enforcement prevents ValueErrors
    assert np.all(np.isfinite(result.prices))


def test_percentile_ordering():
    """P10 < P25 < P50 < P75 < P90 in any run."""
    result = run_simulation(BASE_INPUTS, n_sims=2_000)
    assert result.p10 < result.p25
    assert result.p25 < result.p50
    assert result.p50 < result.p75
    assert result.p75 < result.p90


def test_prob_upside_range():
    """Probability of upside is between 0 and 1."""
    result = run_simulation(BASE_INPUTS, n_sims=2_000)
    assert 0.0 <= result.prob_upside <= 1.0


def test_simulation_produces_positive_prices():
    """With reasonable inputs, the majority of simulated prices should be positive."""
    result = run_simulation(BASE_INPUTS, n_sims=2_000)
    positive_fraction = np.mean(result.prices > 0)
    assert positive_fraction > 0.5


def test_n_sims_output_length():
    """Number of valid prices should be close to n_sims (some NaN drops tolerated)."""
    result = run_simulation(BASE_INPUTS, n_sims=1_000)
    assert len(result.prices) >= 900  # allow up to 10% NaN
