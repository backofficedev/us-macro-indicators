"""Generate interactive Plotly charts from FRED data.

This script creates several charts from FRED data using Plotly. Each chart is
saved as HTML matching the paths declared in chartbook.toml.
"""

from pathlib import Path

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

import pull_fred
from chartbook.env import get_project_root

BASE_DIR = get_project_root()
DATA_DIR = BASE_DIR / "_data"
OUTPUT_DIR = BASE_DIR / "_output"


def create_cpi_chart():
    """Create a CPI inflation line chart."""
    df = pull_fred.load_fred(data_dir=DATA_DIR)
    # Keep the empty months (BLS has no CPI for October 2025), so that 12 rows are 12 months
    df = df[["CPIAUCSL"]].copy()
    df["cpi_yoy"] = 100 * df["CPIAUCSL"].pct_change(12, fill_method=None)
    df = df.dropna()

    fig = go.Figure(
        go.Scatter(x=df.index, y=df["cpi_yoy"], mode="lines", name="CPI YoY (%)")
    )
    fig.add_hline(y=2, line_dash="dash", line_color="red", annotation_text="2% Target", annotation_position="bottom right")
    fig.update_layout(
        title="Consumer Price Index Inflation",
        yaxis_title="Percent Change (Year-over-Year)",
    )
    out = OUTPUT_DIR / "cpi_inflation_chart.html"
    fig.write_html(out, div_id="cpi_inflation_chart")
    print(f"Saved CPI chart to {out}")


def create_fedfunds_chart():
    """Create a Federal Funds Rate area chart."""
    df = pull_fred.load_fred(data_dir=DATA_DIR)
    df = df[["FEDFUNDS"]].dropna().copy()

    fig = go.Figure(
        go.Scatter(
            x=df.index,
            y=df["FEDFUNDS"],
            mode="lines",
            fill="tozeroy",
            name="Federal Funds Rate",
        )
    )
    fig.update_layout(title="Federal Funds Effective Rate", yaxis_title="Percent")
    out = OUTPUT_DIR / "fedfunds_chart.html"
    fig.write_html(out, div_id="fedfunds_chart")
    print(f"Saved Fed Funds chart to {out}")


def create_gdp_unemployment_dual_chart():
    """Create a dual-axis chart showing GDP and Unemployment Rate."""
    df = pull_fred.load_fred(data_dir=DATA_DIR)
    df = df[["GDP", "UNRATE"]].copy()
    df["GDP"] = df["GDP"].ffill()
    df = df.dropna()

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=df.index, y=df["GDP"], name="GDP"), secondary_y=False)
    fig.add_trace(
        go.Scatter(x=df.index, y=df["UNRATE"], mode="lines", name="Unemployment Rate"),
        secondary_y=True,
    )
    fig.update_layout(title="GDP and Unemployment Rate")
    fig.update_yaxes(title_text="GDP (Billions of Dollars)", secondary_y=False)
    fig.update_yaxes(
        title_text="Unemployment Rate (%)", rangemode="tozero", tickmode="auto", showgrid=False, secondary_y=True
    )
    out = OUTPUT_DIR / "gdp_unemployment_dual_chart.html"
    fig.write_html(out, div_id="gdp_unemployment_dual_chart")
    print(f"Saved dual-axis chart to {out}")


def create_inflation_gdp_scatter():
    """Create a scatter plot of inflation vs GDP growth."""
    df = pull_fred.load_fred(data_dir=DATA_DIR)
    # The rows are months and GDP is on the first month of each quarter, so 12 rows are a year for both
    df = df[["GDP", "CPIAUCSL"]].copy()
    df["gdp_growth"] = 100 * df["GDP"].pct_change(12, fill_method=None)
    df["cpi_inflation"] = 100 * df["CPIAUCSL"].pct_change(12, fill_method=None)
    df = df.dropna()

    x = df["gdp_growth"].to_numpy()
    y = df["cpi_inflation"].to_numpy()
    slope, intercept = np.polyfit(x, y, 1)
    x_line = np.linspace(x.min(), x.max(), 50)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=y, mode="markers", name="Observations"))
    fig.add_trace(
        go.Scatter(x=x_line, y=slope * x_line + intercept, mode="lines", name="Trend")
    )
    fig.update_layout(
        title="GDP Growth vs. Inflation",
        xaxis_title="GDP Growth (%)",
        yaxis_title="CPI Inflation (%)",
    )
    out = OUTPUT_DIR / "inflation_gdp_scatter.html"
    fig.write_html(out, div_id="inflation_gdp_scatter")
    print(f"Saved scatter chart to {out}")


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    create_cpi_chart()
    create_fedfunds_chart()
    create_gdp_unemployment_dual_chart()
    create_inflation_gdp_scatter()

    print("\nAll charts generated successfully!")
