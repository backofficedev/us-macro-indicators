# US Macro Indicators

Core US macroeconomic time series (GDP, unemployment, CPI inflation, and the Federal Funds rate) pulled from FRED, with interactive Plotly charts and Jupyter notebooks built via `uv run doit`.

## What it builds

- **Dataframe:** `fred` (`_data/fred.parquet`) — quarterly/monthly macroeconomic series from FRED.
- **Notebooks:** `01_us_gdp_trends` and `02_unemployment_trends` (jupytext `.py` notebooks executed to HTML).
- **Charts:** 6 interactive Plotly HTML charts (`gdp_chart`, `unemployment_chart`, `cpi_inflation_chart`, `fedfunds_chart`, `gdp_unemployment_dual_chart`, `inflation_gdp_scatter`).

## Quick Start

This project uses [uv](https://docs.astral.sh/uv/) (`uv run` automatically creates and syncs `.venv`). On the first run, `chartbook run` prompts once to trust the folder:

```bash
uv run chartbook run
uv run chartbook snapshot
```

If `chartbook` is already installed in your shell, you can omit `uv run` (`chartbook run` runs `uv run doit` under the hood).
