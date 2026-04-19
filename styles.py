"""Custom CSS injection for the dark terminal aesthetic."""

from __future__ import annotations

import streamlit as st


def inject_css() -> None:
    """Inject custom CSS to enforce the dark terminal aesthetic."""
    st.markdown(
        """
        <style>
        /* ── Base font & background ── */
        @import url('https://fonts.googleapis.com/css2?family=Source+Code+Pro:wght@300;400;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Source Code Pro', 'Courier New', monospace !important;
        }

        /* ── Main container ── */
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
        }

        /* ── Sidebar ── */
        section[data-testid="stSidebar"] {
            background-color: #0A0D14;
            border-right: 1px solid #1E2435;
        }
        section[data-testid="stSidebar"] .block-container {
            padding-top: 1rem;
        }

        /* ── Headers ── */
        h1 { color: #4A90D9; font-weight: 700; letter-spacing: 0.05em; font-size: 1.6rem !important; }
        h2 { color: #7BB3E8; font-weight: 600; letter-spacing: 0.03em; font-size: 1.2rem !important; }
        h3 { color: #A8C8F0; font-weight: 400; font-size: 1rem !important; }

        /* ── Metric cards ── */
        [data-testid="metric-container"] {
            background-color: #1A1F2E;
            border: 1px solid #2A3550;
            border-radius: 4px;
            padding: 0.75rem 1rem;
        }
        [data-testid="metric-container"] label {
            color: #7BB3E8 !important;
            font-size: 0.75rem !important;
            text-transform: uppercase;
            letter-spacing: 0.08em;
        }
        [data-testid="metric-container"] [data-testid="stMetricValue"] {
            color: #E8EAF0 !important;
            font-size: 1.4rem !important;
            font-weight: 600;
        }

        /* ── Tabs ── */
        button[data-baseweb="tab"] {
            font-family: 'Source Code Pro', monospace !important;
            font-size: 0.8rem !important;
            letter-spacing: 0.05em;
            color: #7BB3E8 !important;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            color: #4A90D9 !important;
            border-bottom: 2px solid #4A90D9 !important;
        }

        /* ── Buttons ── */
        .stButton > button {
            background-color: #1A2A45;
            color: #4A90D9;
            border: 1px solid #4A90D9;
            border-radius: 3px;
            font-family: 'Source Code Pro', monospace !important;
            font-size: 0.85rem;
            letter-spacing: 0.08em;
            font-weight: 600;
            padding: 0.5rem 1.5rem;
            transition: all 0.15s ease;
        }
        .stButton > button:hover {
            background-color: #4A90D9;
            color: #0E1117;
        }

        /* ── Input widgets ── */
        .stNumberInput input, .stTextInput input, .stSelectbox select {
            background-color: #1A1F2E !important;
            color: #E8EAF0 !important;
            border: 1px solid #2A3550 !important;
            border-radius: 3px;
            font-family: 'Source Code Pro', monospace !important;
        }

        /* ── Sliders ── */
        .stSlider [data-baseweb="slider"] div[role="slider"] {
            background-color: #4A90D9 !important;
        }

        /* ── Expanders ── */
        details summary {
            color: #7BB3E8 !important;
            font-size: 0.85rem;
            letter-spacing: 0.04em;
        }

        /* ── Info / warning / error boxes ── */
        .stAlert {
            border-radius: 3px;
            font-family: 'Source Code Pro', monospace !important;
            font-size: 0.82rem;
        }

        /* ── Dividers ── */
        hr { border-color: #1E2435; }

        /* ── Custom sensitivity table ── */
        .sensitivity-table {
            font-family: 'Source Code Pro', monospace;
            font-size: 0.78rem;
            border-collapse: collapse;
            width: 100%;
        }
        .sensitivity-table th {
            background-color: #1A2A45;
            color: #7BB3E8;
            padding: 6px 10px;
            text-align: center;
            border: 1px solid #2A3550;
            letter-spacing: 0.06em;
        }
        .sensitivity-table td {
            padding: 5px 10px;
            text-align: center;
            border: 1px solid #1E2435;
            font-weight: 400;
        }
        .sensitivity-table td.highlight {
            border: 2px solid #4A90D9 !important;
            font-weight: 700;
        }
        .sensitivity-table tr:hover td {
            filter: brightness(1.1);
        }

        /* ── Scrollbar ── */
        ::-webkit-scrollbar { width: 6px; height: 6px; }
        ::-webkit-scrollbar-track { background: #0E1117; }
        ::-webkit-scrollbar-thumb { background: #2A3550; border-radius: 3px; }
        ::-webkit-scrollbar-thumb:hover { background: #4A90D9; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def section_header(title: str, subtitle: str = "") -> None:
    """Render a styled section header.

    Args:
        title: Main header text.
        subtitle: Optional subtitle in smaller text.
    """
    st.markdown(f"### {title}")
    if subtitle:
        st.markdown(
            f"<p style='color:#7BB3E8;font-size:0.8rem;margin-top:-0.5rem;"
            f"font-family:Source Code Pro,monospace;letter-spacing:0.04em'>{subtitle}</p>",
            unsafe_allow_html=True,
        )


def build_sensitivity_html(
    df,
    current_price: float,
    base_wacc: float,
    base_tg: float,
    row_label: str = "Terminal Growth",
    col_label: str = "WACC",
) -> str:
    """Build a color-coded HTML sensitivity table.

    Args:
        df: DataFrame with implied share prices (rows = tg, cols = wacc).
        current_price: Current share price for coloring.
        base_wacc: Current WACC to highlight the matching cell.
        base_tg: Current terminal growth to highlight the matching cell.
        row_label: Index label.
        col_label: Column label.

    Returns:
        HTML string.
    """
    import math

    def cell_color(price: float) -> tuple[str, str]:
        if math.isnan(price):
            return "#1A1F2E", "#666"
        if current_price <= 0:
            return "#1A2230", "#E8EAF0"
        ratio = price / current_price
        if ratio >= 1.2:
            bg = "#0D3320"
            fg = "#4AE88A"
        elif ratio >= 1.05:
            bg = "#0D2818"
            fg = "#2ECC71"
        elif ratio >= 0.95:
            bg = "#1A1F2E"
            fg = "#E8EAF0"
        elif ratio >= 0.8:
            bg = "#2E1010"
            fg = "#E05555"
        else:
            bg = "#3A0A0A"
            fg = "#FF4444"
        return bg, fg

    rows = list(df.index)
    cols = list(df.columns)

    html = ['<table class="sensitivity-table">']

    # Header row
    html.append("<thead><tr>")
    html.append(f"<th>{row_label} \\ {col_label}</th>")
    for c in cols:
        html.append(f"<th>{c:.1%}</th>")
    html.append("</tr></thead>")

    html.append("<tbody>")
    for r in rows:
        html.append("<tr>")
        html.append(f"<th>{r:.1%}</th>")
        for c in cols:
            price = df.loc[r, c]
            bg, fg = cell_color(price)
            is_highlight = abs(r - base_tg) < 1e-6 and abs(c - base_wacc) < 1e-6
            cls = ' class="highlight"' if is_highlight else ""
            if math.isnan(price):
                cell_text = "N/A"
            else:
                cell_text = f"${price:,.2f}"
            html.append(
                f'<td{cls} style="background-color:{bg};color:{fg}">{cell_text}</td>'
            )
        html.append("</tr>")
    html.append("</tbody></table>")

    return "\n".join(html)
