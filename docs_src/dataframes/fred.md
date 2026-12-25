
## Description

Four monthly and quarterly US macroeconomic series from FRED, the database of the Federal Reserve Bank of St. Louis, from January 2000 to December 2025.

The build downloads them with your `FRED_API_KEY` if you set one, and otherwise with FRED's public download, which needs no key. If the download fails, the build warns that it is using built-in data: the copy in `builtin_data/fred.parquet`, which may be older than what FRED has today.


## Data Dictionary

- **DATE**: First day of the month (the index)
- **GDP**: `float64` US nominal gross domestic product (billions of dollars, annual rate). Quarterly, on the first month of each quarter and empty in the others
- **UNRATE**: `float64` Unemployment rate (percent). Empty for October 2025, which BLS did not publish
- **CPIAUCSL**: `float64` Consumer Price Index for All Urban Consumers: All Items (index, 1982-1984=100). Empty for October 2025, which BLS did not publish
- **FEDFUNDS**: `float64` Effective federal funds rate (percent), average of the month

