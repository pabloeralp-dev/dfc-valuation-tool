# CLAUDE.md — DCF Valuation Tool

## Project overview

A professional-grade Discounted Cash Flow (DCF) valuation tool built with Python and Streamlit. Designed to replicate the workflow of an M&A analyst — from projecting free cash flows to building sensitivity tables and football field charts. This is the second tool in a two-project quantitative finance portfolio (the first being a Black-Scholes Option Pricer at black-scholes-eralp-pricer.streamlit.app).

## Tech stack

- **Language**: Python 3.10+
- **Framework**: Streamlit
- **Charts**: Plotly
- **Data**: yfinance (for fetching real company financials and beta)
- **Math**: NumPy, SciPy
- **Styling**: Custom CSS injected via `st.markdown` — dark terminal aesthetic matching the BS Pricer

## Design & UI guidelines

- **Dark mode terminal aesthetic** — match the BS Pricer visual identity exactly
- **Monospace font** for all data displays and labels (use `font-family: 'Source Code Pro', monospace`)
- **Color palette**: dark navy/charcoal background (#0E1117 or Streamlit dark theme), blue accent for sliders and highlights, red for negative values, green for positive values
- **Sidebar**: all input parameters go in the sidebar (spot price, growth rates, margins, WACC inputs)
- **Main area**: tabbed layout for each module
- **No default Streamlit styling** — override with custom CSS to maintain the terminal look
- **Numbers**: always formatted with proper separators ($1,234,567), percentages to 2 decimal places, ratios to 4 decimal places

## Architecture — 6 tabs

### Tab 1: DCF Model (core)
- Sidebar inputs: base revenue, revenue growth rates (year by year for 5-10 years), EBITDA margin, D&A as % of revenue, CapEx as % of revenue, change in NWC as % of revenue, tax rate
- Computes the full waterfall: Revenue → EBITDA → EBIT → NOPAT → FCFF
- Displays projected financials in a clean table
- Shows total enterprise value, equity value, and implied share price

### Tab 2: WACC Calculator
- Risk-free rate input (default: 10Y US Treasury)
- Beta input (with auto-fetch from yfinance by ticker)
- Equity risk premium input
- Cost of equity = Rf + β × ERP (CAPM)
- Cost of debt input
- Tax rate (shared with Tab 1)
- Debt/Equity ratio or weights
- Final WACC output prominently displayed
- WACC auto-feeds into DCF model

### Tab 3: Terminal Value
- Two methods side by side:
  1. **Perpetuity Growth Method** (Gordon Growth): TV = FCF_n × (1 + g) / (WACC - g)
  2. **Exit Multiple Method**: TV = EBITDA_n × Exit Multiple
- Toggle which method flows into the valuation
- Show terminal value as % of total enterprise value (this is a key insight)

### Tab 4: Sensitivity Table
- Classic 2D matrix
- Default axes: WACC (columns) vs Terminal Growth Rate (rows)
- Option to switch to WACC vs Exit Multiple
- Color-coded: green = undervalued (above current price), red = overvalued (below current price)
- Highlight the cell matching current assumptions
- This is the table that goes on slide 12 of every M&A pitch deck

### Tab 5: Football Field
- Horizontal bar chart showing valuation ranges
- Methodologies to include:
  - DCF range (vary WACC ±1%)
  - Comparable companies (user inputs EV/EBITDA range)
  - Precedent transactions (user inputs EV/EBITDA range)
  - 52-week high/low (from yfinance)
- Current share price shown as a vertical dashed line
- This is the signature chart of investment banking

### Tab 6: Monte Carlo Simulation
- Vary key inputs: revenue growth, EBITDA margin, WACC, terminal growth
- Run 10,000 simulations by default (adjustable)
- Display:
  - Histogram of implied share prices
  - Percentile bands (10th, 25th, 50th, 75th, 90th)
  - Probability of being undervalued vs current price

## File structure

```
dcf-valuation-tool/
├── CLAUDE.md              # This file
├── app.py                 # Main Streamlit app (entry point)
├── dcf_engine.py          # DCF calculation logic (FCFF, WACC, terminal value)
├── monte_carlo.py         # Monte Carlo simulation engine
├── visualization.py       # All Plotly chart functions
├── data_fetcher.py        # yfinance data fetching (financials, beta, price)
├── styles.py              # Custom CSS and Streamlit theming
├── utils.py               # Formatting helpers, number formatting
├── .streamlit/
│   └── config.toml        # Streamlit theme config (dark mode)
├── requirements.txt       # Python dependencies
└── README.md              # Project documentation
```

## Key formulas

### Free Cash Flow to Firm (FCFF)
```
FCFF = EBIT × (1 - Tax Rate) + D&A - CapEx - ΔNWC
```

### WACC
```
WACC = (E/V) × Ce + (D/V) × Cd × (1 - t)
Ce = Rf + β × (Rm - Rf)
```

### Terminal Value (Perpetuity Growth)
```
TV = FCF_n × (1 + g) / (WACC - g)
```

### Terminal Value (Exit Multiple)
```
TV = EBITDA_n × EV/EBITDA multiple
```

### Enterprise Value
```
EV = Σ [FCFt / (1 + WACC)^t] + TV / (1 + WACC)^n
```

### Equity Value
```
Equity Value = EV - Net Debt
Implied Share Price = Equity Value / Shares Outstanding
```

## Coding conventions

- Use type hints everywhere
- Docstrings for all functions (Google style)
- Keep calculation logic separate from UI logic
- All monetary values stored as floats, formatted only at display time
- Use `st.session_state` for sharing values between tabs (especially WACC)
- Cache expensive computations with `@st.cache_data`
- Error handling: never let the app crash — use `st.warning()` for bad inputs

## Deployment

- Deploy to Streamlit Community Cloud
- App URL target: `dcf-eralp-valuation.streamlit.app` (or similar)
- GitHub repo must be public for Streamlit Cloud deployment

## Dependencies (requirements.txt)

```
streamlit>=1.30.0
plotly>=5.18.0
numpy>=1.24.0
scipy>=1.11.0
yfinance>=0.2.31
pandas>=2.0.0
```

## Input validation rules

Every sidebar input must be validated before it touches the calculation engine. Never let bad data propagate — catch it at the boundary.

### Numeric bounds

| Parameter | Min | Max | Default | Type | Validation rule |
|---|---|---|---|---|---|
| Revenue (base year) | > 0 | 1e12 | 1,000,000 | float | Must be strictly positive. If ≤ 0, show `st.error("Revenue must be positive")` and halt calculation. |
| Revenue growth rate | -50% | 100% | 5% | float | Warn if > 30% ("unusually high growth — verify assumption"). Block if > 100% or < -50%. |
| EBITDA margin | -100% | 90% | 20% | float | Warn if negative ("company is unprofitable — FCF may be negative"). Block if > 90% (unrealistic). |
| D&A (% of revenue) | 0% | 50% | 5% | float | Block if > 50%. Warn if 0% ("no depreciation is unusual"). |
| CapEx (% of revenue) | 0% | 80% | 8% | float | Block if > 80%. Warn if CapEx < D&A ("unusual — company may be underinvesting"). |
| ΔNWC (% of revenue) | -30% | 30% | 2% | float | Block if outside range. Warn if negative ("releasing working capital — is this sustainable?"). |
| Tax rate | 0% | 60% | 25% | float | Block if > 60% or < 0%. Warn if 0% ("no tax — verify jurisdiction"). |
| Risk-free rate | 0% | 20% | 4.5% | float | Block if > 20%. Warn if > 10% ("unusually high — verify"). |
| Beta | -1.0 | 5.0 | 1.0 | float | Block if negative or > 5. Warn if > 2.5 ("very high systematic risk"). |
| Equity risk premium | 1% | 15% | 6.5% | float | Block if outside range. |
| Cost of debt | 0% | 25% | 5% | float | Block if > 25%. Warn if > 15% ("distressed-level cost of debt"). |
| Debt weight (D/V) | 0% | 95% | 30% | float | Block if > 95% ("nearly 100% debt — equity is nearly wiped out"). |
| Terminal growth rate | 0% | 5% | 2.5% | float | **CRITICAL**: must be strictly < WACC. Block if ≥ WACC with `st.error("Terminal growth must be less than WACC")`. Block if > 5% (exceeds long-term GDP growth). |
| Exit multiple (EV/EBITDA) | 1x | 50x | 10x | float | Block if outside range. Warn if > 25x ("very aggressive multiple"). |
| Shares outstanding | > 0 | 1e12 | 100,000,000 | int | Must be strictly positive integer. |
| Current share price | > 0 | 1e6 | 50.0 | float | Must be strictly positive. |
| Net debt | any | any | 0 | float | Can be negative (net cash position). No bounds needed. |
| Projection years | 3 | 10 | 5 | int | Integer only. Block if outside range. |
| Monte Carlo simulations | 1,000 | 50,000 | 10,000 | int | Block if outside range. Warn if > 25,000 ("may be slow"). |

### Cross-field validation rules

These checks run after individual field validation, before any calculation:

1. **WACC > Terminal growth**: if `terminal_growth_rate >= wacc`, block with `st.error("Terminal growth rate must be strictly less than WACC, otherwise terminal value is infinite or negative.")`. This is the #1 most common DCF error.
2. **WACC sanity**: if computed `wacc < 3%` or `wacc > 25%`, show `st.warning("WACC of X% is unusual — double-check inputs.")`.
3. **Negative FCFF**: if any projected year has negative FCFF, show `st.warning("Year X has negative free cash flow. This is valid but increases valuation risk.")`. Do NOT block — negative FCF is real.
4. **Terminal value dominance**: if terminal value > 85% of total enterprise value, show `st.warning("Terminal value represents X% of EV — valuation is heavily dependent on long-term assumptions.")`.
5. **Implied share price negative**: if `equity_value < 0` (debt exceeds EV), show `st.error("Implied equity value is negative — the company's debt exceeds its enterprise value.")`.
6. **Beta fetch failure**: if yfinance returns no beta, fall back to user manual input with `st.warning("Could not fetch beta — using manual input.")`.

### String / ticker validation

- Ticker symbol: strip whitespace, convert to uppercase, max 10 characters, alphanumeric + dots only
- If yfinance returns no data for a ticker, show `st.error("Ticker not found. Check the symbol and try again.")` — do NOT crash

---

## Monte Carlo — distribution assumptions

Each variable in the Monte Carlo simulation is drawn from a specific distribution. These choices reflect how real uncertainty behaves in corporate finance.

### Variable distributions

| Variable | Distribution | Parameters | Rationale |
|---|---|---|---|
| Revenue growth rate | **Triangular** | min = growth - 5%, mode = growth, max = growth + 5% | Growth is bounded and slightly asymmetric. Triangular avoids extreme tails that Normal would produce. Analyst estimates cluster around a "most likely" value. |
| EBITDA margin | **Triangular** | min = margin - 5%, mode = margin, max = margin + 3% | Margins are bounded (can't exceed 100%, rarely go far negative). Slight downward skew — margins are easier to lose than gain. |
| WACC | **Normal (truncated)** | μ = base WACC, σ = 1.0%, truncated at ±3σ | WACC components (Rf, β, ERP) are market-driven and approximately normal. Truncation prevents extreme values. |
| Terminal growth rate | **Uniform** | min = g - 1%, max = g + 1% | Terminal growth is fundamentally uncertain with no "most likely" value. Uniform reflects genuine ignorance about the long-run growth rate. Clamp max at min(g + 1%, WACC - 0.5%) to ensure WACC > g always holds. |
| Exit multiple | **Normal (truncated)** | μ = base multiple, σ = 2.0x, truncated at [max(1, μ-6), μ+6] | Multiples are driven by market comps and tend to cluster normally. Truncation prevents absurd values. |

### Correlation structure

- Revenue growth and EBITDA margin: **ρ = +0.3** (mild positive — faster-growing companies often have operating leverage)
- WACC and terminal growth: **ρ = +0.2** (mild positive — both correlate with macro environment)
- All other pairs: **independent**

To implement correlated draws, use Cholesky decomposition on the correlation matrix, then transform to the target marginal distributions via inverse CDF (Iman-Conover method or copula approach).

### Implementation notes

```python
# Pseudocode for correlated Monte Carlo draws
import numpy as np
from scipy import stats

n_sims = 10_000
# 1. Draw correlated standard normals
corr_matrix = np.array([
    [1.0, 0.3, 0.0, 0.0],   # growth
    [0.3, 1.0, 0.0, 0.0],   # margin
    [0.0, 0.0, 1.0, 0.2],   # wacc
    [0.0, 0.0, 0.2, 1.0],   # terminal_g
])
L = np.linalg.cholesky(corr_matrix)
Z = np.random.standard_normal((n_sims, 4))
correlated = Z @ L.T

# 2. Transform each column to target distribution via CDF → inverse CDF
uniform_draws = stats.norm.cdf(correlated)
growth_draws = stats.triang.ppf(uniform_draws[:, 0], c=0.5, loc=g_min, scale=g_max-g_min)
margin_draws = stats.triang.ppf(uniform_draws[:, 1], c=0.6, loc=m_min, scale=m_max-m_min)
wacc_draws = stats.truncnorm.ppf(uniform_draws[:, 2], a=-3, b=3, loc=wacc_base, scale=0.01)
tg_draws = stats.uniform.ppf(uniform_draws[:, 3], loc=tg_min, scale=tg_max-tg_min)

# 3. Enforce WACC > terminal growth in every simulation
tg_draws = np.minimum(tg_draws, wacc_draws - 0.005)
```

### Output metrics from Monte Carlo

- **Mean implied share price** — the probability-weighted average
- **Median implied share price** — more robust to outliers
- **Standard deviation** — measure of valuation uncertainty
- **Percentiles**: P10, P25, P50, P75, P90
- **Probability of upside**: `P(implied price > current price)`
- **Value at Risk (5%)**: the 5th percentile — worst-case valuation
- **Coefficient of variation**: σ / μ — normalized measure of uncertainty

---

## Testing strategy

### Unit tests (`tests/test_dcf_engine.py`)

Test every calculation function in isolation with known inputs and expected outputs.

| Test | Function | Input | Expected output | Tolerance |
|---|---|---|---|---|
| FCFF basic | `compute_fcff()` | Revenue=1000, EBITDA_margin=20%, Tax=25%, DA=5%, CapEx=8%, NWC=2% | FCFF = 1000×20%×(1-0)−1000×20%×25% + 1000×5% − 1000×8% − 1000×2% = 100 | ±0.01 |
| WACC basic | `compute_wacc()` | Rf=4.5%, β=1.0, ERP=6.5%, Cd=5%, t=25%, D/V=30% | Ce=11%, WACC=0.7×11%+0.3×5%×0.75=8.825% | ±0.001% |
| Terminal value (perpetuity) | `terminal_value_perpetuity()` | FCF_n=100, g=2.5%, WACC=10% | TV = 100×1.025/0.075 = 1366.67 | ±0.01 |
| Terminal value (exit multiple) | `terminal_value_exit()` | EBITDA_n=200, multiple=10x | TV = 2000 | exact |
| Enterprise value | `compute_ev()` | 5 years FCF=[100,105,110,115,120], WACC=10%, TV=1500 | Sum of discounted FCFs + discounted TV | ±0.01 |
| Equity value | `compute_equity_value()` | EV=5000, net_debt=1000 | 4000 | exact |
| Implied price | `compute_implied_price()` | Equity=4000, shares=100 | 40.0 | exact |
| Edge: WACC = g | `terminal_value_perpetuity()` | WACC=5%, g=5% | Should raise `ValueError` | exception |
| Edge: negative FCF | `compute_fcff()` | margin=-10% | Returns negative FCFF (valid) | ±0.01 |
| Edge: zero shares | `compute_implied_price()` | shares=0 | Should raise `ValueError` | exception |

### Unit tests (`tests/test_monte_carlo.py`)

| Test | What | Assertion |
|---|---|---|
| Distribution shape | Run 50,000 sims of revenue growth (triangular) | Kolmogorov-Smirnov test p-value > 0.05 against expected distribution |
| Correlation check | Run 50,000 sims, compute Pearson correlation between growth and margin draws | ρ ∈ [0.25, 0.35] (target is 0.30) |
| WACC > g enforcement | Run 10,000 sims | Assert `all(wacc_draws > tg_draws)` — zero violations |
| Deterministic seed | Run with `np.random.seed(42)`, 1000 sims | Mean implied price matches stored expected value ±0.01 |
| Percentile ordering | Any run | Assert P10 < P25 < P50 < P75 < P90 |

### Unit tests (`tests/test_validation.py`)

| Test | Input | Expected behavior |
|---|---|---|
| Negative revenue | revenue = -100 | Raises `ValidationError` with message containing "positive" |
| Growth > 100% | growth = 150% | Raises `ValidationError` |
| Tax > 60% | tax = 75% | Raises `ValidationError` |
| Terminal g ≥ WACC | g = 10%, WACC = 8% | Raises `ValidationError` with message containing "less than WACC" |
| Invalid ticker | ticker = "ZZZZZZ999" | Returns None / empty, does not crash |
| Beta out of range | beta = -2.0 | Raises `ValidationError` |
| Empty string ticker | ticker = "" | Raises `ValidationError` |

### Integration tests (`tests/test_integration.py`)

| Test | What | How |
|---|---|---|
| Full pipeline | End-to-end: inputs → FCFF → WACC → TV → EV → equity → price | Run with Apple (AAPL) defaults, assert implied price is within 50-500 range (sanity) |
| WACC feeds into DCF | Change WACC inputs in session_state, verify EV changes | Assert EV_high_wacc < EV_low_wacc |
| Sensitivity table symmetry | Generate 5×5 table | Assert table[i][j] values decrease as WACC increases (column-wise) |
| Football field ordering | Generate all ranges | Assert DCF range endpoints are finite and min < max |

### Running tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=. --cov-report=term-missing

# Run specific test file
pytest tests/test_dcf_engine.py -v
```

Target: **90%+ code coverage** on `dcf_engine.py` and `monte_carlo.py`. UI code (`app.py`, `styles.py`) is excluded from coverage targets.

---

## Error-handling matrix

Every error the app can encounter, what causes it, and exactly how to handle it.

### Calculation errors

| Error | Trigger | Severity | Handling | User message |
|---|---|---|---|---|
| Division by zero (WACC = g) | Terminal growth ≥ WACC | **CRITICAL** | Block calculation entirely | `st.error("❌ Terminal growth rate must be less than WACC. Current: g={g}%, WACC={wacc}%")` |
| Division by zero (shares = 0) | Shares outstanding = 0 | **CRITICAL** | Block calculation | `st.error("❌ Shares outstanding must be greater than zero.")` |
| Negative equity value | Net debt > enterprise value | **WARNING** | Allow calculation, flag result | `st.warning("⚠️ Equity value is negative (${ev - debt:,.0f}). Debt exceeds enterprise value.")` |
| Negative FCFF in projection | Low/negative margins or high CapEx | **INFO** | Allow calculation, flag years | `st.info("ℹ️ Negative free cash flow in years: {years}. This increases valuation uncertainty.")` |
| Overflow / very large EV | Extreme inputs (very low WACC, high growth) | **WARNING** | Cap display at 1e15, flag | `st.warning("⚠️ Enterprise value exceeds $1 quadrillion — inputs may be unrealistic.")` |
| NaN in calculation | Edge case math (0/0, inf-inf) | **CRITICAL** | Catch with `np.isnan()`, block display | `st.error("❌ Calculation produced invalid results. Check your inputs.")` |

### Data fetching errors

| Error | Trigger | Severity | Handling | User message |
|---|---|---|---|---|
| yfinance timeout | Network issues, API rate limit | **WARNING** | Retry once after 2s, then fall back to manual | `st.warning("⚠️ Could not fetch data for {ticker}. Using manual inputs.")` |
| Ticker not found | Invalid ticker symbol | **WARNING** | Clear fetched fields, prompt user | `st.warning("⚠️ Ticker '{ticker}' not found. Check the symbol.")` |
| Incomplete financials | Company has partial data on yfinance | **WARNING** | Use available data, flag missing fields | `st.warning("⚠️ Partial data available. Missing: {fields}. Enter manually.")` |
| Beta fetch failure | No beta data available | **INFO** | Fall back to beta = 1.0 with user override | `st.info("ℹ️ Beta not available — defaulting to 1.0. Adjust in sidebar if needed.")` |
| 52-week price fetch failure | Delisted or no price history | **INFO** | Omit from football field chart | `st.info("ℹ️ 52-week price range not available for this ticker.")` |

### UI / state errors

| Error | Trigger | Severity | Handling | User message |
|---|---|---|---|---|
| Session state missing | Tab accessed before inputs entered | **WARNING** | Show placeholder with instructions | `st.info("ℹ️ Configure parameters in the sidebar and click 'Run Valuation' to see results.")` |
| Monte Carlo timeout | > 50,000 simulations on slow hardware | **WARNING** | Show progress bar, allow cancellation | `st.warning("⚠️ Simulation is taking longer than expected. Consider reducing simulation count.")` |
| Chart rendering failure | Plotly error on extreme data | **WARNING** | Catch exception, show data in table fallback | `st.warning("⚠️ Chart could not render. Displaying data as table instead.")` |

### Error handling implementation pattern

```python
# Standard pattern for all calculation functions
def compute_terminal_value(fcf_n: float, growth: float, wacc: float) -> float:
    """Compute terminal value using perpetuity growth method.

    Args:
        fcf_n: Final year free cash flow
        growth: Terminal growth rate (decimal)
        wacc: Weighted average cost of capital (decimal)

    Returns:
        Terminal value

    Raises:
        ValueError: If growth >= wacc or wacc <= 0
    """
    if wacc <= 0:
        raise ValueError("WACC must be positive")
    if growth >= wacc:
        raise ValueError(
            f"Terminal growth ({growth:.2%}) must be less than WACC ({wacc:.2%})"
        )
    return fcf_n * (1 + growth) / (wacc - growth)


# Standard pattern for UI-level error catching
def render_dcf_tab():
    try:
        results = compute_dcf_model(st.session_state.inputs)
        if np.isnan(results.ev) or np.isinf(results.ev):
            st.error("❌ Calculation produced invalid results. Check your inputs.")
            return
        if results.equity_value < 0:
            st.warning(f"⚠️ Equity value is negative (${results.equity_value:,.0f}).")
        display_results(results)
    except ValueError as e:
        st.error(f"❌ {str(e)}")
    except Exception as e:
        st.error(f"❌ Unexpected error: {str(e)}")
        st.info("Please report this issue on GitHub.")
```

---

## What NOT to do

- Don't use matplotlib — use Plotly for all charts (interactive, better looking)
- Don't use default Streamlit light theme — always dark
- Don't hardcode financial data — make everything adjustable via sidebar
- Don't use st.dataframe for the sensitivity table — build a custom colored HTML table
- Don't forget to handle edge cases: WACC ≤ terminal growth rate, negative FCF, division by zero
- Don't use generic variable names — use financial terminology (wacc, fcff, ebitda, not x, y, z)
