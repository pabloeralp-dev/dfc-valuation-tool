"""Tests for input validation — checks ValidationError and ValueError boundaries."""

import pytest
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dcf_engine import (
    compute_fcff,
    compute_implied_price,
    terminal_value_perpetuity,
)
from data_fetcher import fetch_ticker_data, _clean_ticker


def test_zero_shares_raises():
    with pytest.raises(ValueError, match="zero"):
        compute_implied_price(4000.0, 0)


def test_terminal_g_equals_wacc_raises():
    with pytest.raises(ValueError):
        terminal_value_perpetuity(100.0, 0.10, 0.10)


def test_terminal_g_gt_wacc_raises():
    with pytest.raises(ValueError):
        terminal_value_perpetuity(100.0, 0.12, 0.08)


def test_invalid_ticker_empty():
    with pytest.raises(ValueError):
        _clean_ticker("")


def test_invalid_ticker_special_chars():
    with pytest.raises(ValueError):
        _clean_ticker("AAPL!")


def test_invalid_ticker_fetch_returns_error():
    """A clearly fake ticker returns a dict with error field, does not crash."""
    result = fetch_ticker_data("ZZZZZZ999")
    # Either finds no data or returns error — must not raise
    assert isinstance(result, dict)
    assert "error" in result or result.get("current_price") is None


def test_wacc_positive():
    """WACC must be > 0 for terminal value; zero WACC raises."""
    with pytest.raises(ValueError):
        terminal_value_perpetuity(100.0, 0.0, 0.0)
