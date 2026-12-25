# US Macro Indicators

A small ChartBook pipeline that downloads US GDP, unemployment, consumer prices and the federal funds rate from FRED, and draws them.

## Quickstart

You need git and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/backofficedev/us-macro-indicators.git
cd us-macro-indicators
uv run chartbook run
uv run pytest
```

The first run asks once whether to trust the folder. To see what was built, open `docs/index.html` in a browser.

## What it builds

| | |
|---|---|
| Dataframe | `fred`: GDP, unemployment rate, CPI and federal funds rate, 2000 to 2025 |
| Charts | GDP, unemployment, CPI inflation, federal funds rate, GDP with unemployment, inflation against GDP growth |
| Notebooks | `01_us_gdp_trends` and `02_unemployment_trends` |

## Compared with published numbers

| Series | Date | Published | This repo (Dec 2026) | Source |
|---|---|---|---|---|
| GDP, billions of dollars | 2024 Q4 | 29,723.9 | 29,929.6 | [BEA, March 27, 2025](https://www.bea.gov/sites/default/files/2025-03/gdp4q24-3rd.pdf), Table 3 |
| GDP, billions of dollars | 2025 Q2 | 30,485.7 | 30,630.2 | [BEA, September 25, 2025](https://www.bea.gov/sites/default/files/2025-09/gdp2q25-3rd.pdf), Table 3 |
| Unemployment rate, % | Apr 2020 | 14.7 | 14.8 | [BLS, May 8, 2020](https://www.bls.gov/news.release/archives/empsit_05082020.htm), Table A |
| Unemployment rate, % | Dec 2025 | 4.4 | 4.4 | [BLS, January 9, 2026](https://www.bls.gov/news.release/archives/empsit_01092026.htm), Table A-1 |
| CPI, change over 12 months, % | Jun 2022 | 9.1 | 9.0 | [BLS, July 13, 2022](https://www.bls.gov/news.release/archives/cpi_07132022.htm), Table 1 |
| CPI, change over 12 months, % | Dec 2025 | 2.7 | 2.7 | [BLS, January 13, 2026](https://www.bls.gov/news.release/archives/cpi_01132026.htm), Table 1 |
| Federal funds rate, % | Dec 2007 | 4.24 | 4.24 | [Federal Reserve H.15, January 7, 2008](https://www.federalreserve.gov/releases/h15/20080107/) |
| Federal funds rate, % | Dec 2008 | 0.16 | 0.16 | [Federal Reserve H.15, January 5, 2009](https://www.federalreserve.gov/releases/h15/20090105/) |

GDP and unemployment differ because they were revised after the release. CPI differs because the releases headline the unadjusted index and this repo uses the seasonally adjusted one. [`src/test_pull_fred.py`](src/test_pull_fred.py) checks every row.

## Where the data comes from

All four series come from [FRED](https://fred.stlouisfed.org/). The build tries, in order:

1. **Your FRED API key, if you set one.** You can, but you do not need to. Get a [free key](https://fred.stlouisfed.org/docs/api/api_key.html), then set `FRED_API_KEY` in your environment, or copy `.env.example` to `.env` and put it there.
2. **FRED's public download,** which needs no key. A failed download is tried three times.
3. **Built-in data.** If the download still fails, the build warns `USING BUILT-IN DATA` and reads the copy in `builtin_data/`. It may be out of date, but the tutorial always works.

To try the download again later:

```bash
uv run doit forget pull
uv run chartbook run
uv run chartbook lock outputs --update
```

The last command accepts numbers that were revised since the first build. Without it, `chartbook` reports that the data changed.

## The tutorial

Four small repositories that show how ChartBook projects fit together:

- [us-macro-indicators](https://github.com/backofficedev/us-macro-indicators) (this repo): charts and notebooks from FRED. It stands alone.
- [us-treasury-curve](https://github.com/backofficedev/us-treasury-curve): the Treasury yield curve and short-term funding rates.
- [treasury-rate-forecasts](https://github.com/backofficedev/treasury-rate-forecasts): forecasts of the 10-year yield, made from the snapshot of `us-treasury-curve`.
- [us-rates-outlook](https://github.com/backofficedev/us-rates-outlook): a paper that cites the committed results of `us-treasury-curve` and `treasury-rate-forecasts`.

To go through all four, see [Explore a Catalog](https://backofficedev.github.io/chartbook/tutorials/explore-a-catalog.html).
