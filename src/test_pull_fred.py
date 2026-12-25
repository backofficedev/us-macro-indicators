"""Compare the data with numbers read from the original releases.

Nothing is downloaded: the tests read what the build wrote, and also the copy in
builtin_data/ that a build uses when the download fails.

FRED serves today's vintage of each series, and a release shows what was known on its day,
so the tolerances below allow for later revisions.

Sources
-------
GDP       BEA, "Gross Domestic Product, 4th Quarter and Year 2024 (Third Estimate)",
          March 27, 2025, Table 3, line 1, current dollars, 2024 Q4
          https://www.bea.gov/sites/default/files/2025-03/gdp4q24-3rd.pdf
          BEA, "Gross Domestic Product, 2nd Quarter 2025 (Third Estimate)",
          September 25, 2025, Table 3, line 1, current dollars, 2025 Q2
          https://www.bea.gov/sites/default/files/2025-09/gdp2q25-3rd.pdf
UNRATE    BLS, The Employment Situation, April 2020, Summary table A
          https://www.bls.gov/news.release/archives/empsit_05082020.htm
          BLS, The Employment Situation, December 2025, Table A-1
          https://www.bls.gov/news.release/archives/empsit_01092026.htm
CPIAUCSL  BLS, Consumer Price Index, June 2022, Table 1, all items
          https://www.bls.gov/news.release/archives/cpi_07132022.htm
          BLS, Consumer Price Index, December 2025, Table 1, all items
          https://www.bls.gov/news.release/archives/cpi_01132026.htm
FEDFUNDS  Federal Reserve, H.15 Selected Interest Rates, January 7, 2008, December 2007 column
          https://www.federalreserve.gov/releases/h15/20080107/
          Federal Reserve, H.15 Selected Interest Rates, January 5, 2009, December 2008 column
          https://www.federalreserve.gov/releases/h15/20090105/
"""

import pandas as pd
import pull_fred
import pytest
from chartbook.env import get_project_root

ROOT = get_project_root()


@pytest.fixture(params=["_data", "builtin_data"])
def df(request):
    path = ROOT / request.param / "fred.parquet"
    if not path.exists():
        pytest.fail(f"{path} is missing. Build the project first: uv run chartbook run")
    return pd.read_parquet(path)


def test_columns_and_dates(df):
    assert list(df.columns) == list(pull_fred.series_to_pull)
    months = pd.date_range(pull_fred.START_DATE, pull_fred.END_DATE, freq="MS")
    assert df.index.tolist() == months.tolist()


def test_only_known_gaps(df):
    # GDP is on the first month of each quarter.
    assert df.index[df["GDP"].notna()].month.unique().tolist() == [1, 4, 7, 10]
    assert df["GDP"].notna().sum() == len(df) / 3
    # BLS has no October 2025 figures: the government shutdown stopped the surveys.
    for name in ("UNRATE", "CPIAUCSL"):
        assert df.index[df[name].isna()].tolist() == [pd.Timestamp("2025-10-01")]
    assert df["FEDFUNDS"].notna().all()


@pytest.mark.parametrize("quarter, published", [("2024-10-01", 29_723.9), ("2025-04-01", 30_485.7)])
def test_gdp(df, quarter, published):
    # Billions of dollars, annual rate. BEA revises past quarters every September: its 2024 update
    # moved 2023 Q4 from 27,957.0 to 28,297.0, or 1.2%. 2% leaves room for more than one update.
    assert df.loc[quarter, "GDP"] == pytest.approx(published, rel=0.02)


@pytest.mark.parametrize("month, published", [("2020-04-01", 14.7), ("2025-12-01", 4.4)])
def test_unemployment_rate(df, month, published):
    # Percent, seasonally adjusted. New seasonal factors each January can move a month by about 0.1
    # (April 2020 is now 14.8), so allow 0.2.
    assert df.loc[month, "UNRATE"] == pytest.approx(published, abs=0.2 + 1e-9)


@pytest.mark.parametrize(
    "month, index, change", [("2022-06-01", 296.311, 9.1), ("2025-12-01", 324.054, 2.7)]
)
def test_cpi(df, month, index, change):
    # The releases headline the index without seasonal adjustment (1982-84=100) and FRED's CPIAUCSL
    # is adjusted. The adjustment is under 1% of the index, and nearly cancels over 12 months.
    cpi = df["CPIAUCSL"]
    assert cpi[month] == pytest.approx(index, rel=0.01)
    assert (100 * cpi.pct_change(12, fill_method=None))[month] == pytest.approx(change, abs=0.2)


@pytest.mark.parametrize("month, published", [("2007-12-01", 4.24), ("2008-12-01", 0.16)])
def test_federal_funds_rate(df, month, published):
    # Percent, average of the days in the month. Not seasonally adjusted and not revised.
    assert df.loc[month, "FEDFUNDS"] == pytest.approx(published, abs=0.005)
