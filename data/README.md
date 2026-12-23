# Data for FM_equity_research (week 2)

Seventeen data files, described one block each below. The real-market files are a snapshot
retrieved on 23 December 2026. The files whose names start with `kurrajong_` describe a fictional
company and were written for this course.

**Whether these files may be redistributed with the course is for the course owner to confirm.**
The Yahoo Finance files and the Wikipedia table come from sources with their own terms of use,
which are published on those sites. If you use any of this data in your own work, name the source
and the retrieval date.

```text
### prices_close.csv
What it is:        Daily closing prices of BHP Group, Commonwealth Bank and the S&P/ASX 200 index.
Source:            Yahoo Finance, through the yfinance library.
Retrieved:         23 December 2026.
How it was made:   python3 tools/build_data.py, which calls
                   yf.download(["BHP.AX", "CBA.AX", "^AXJO"], start="2016-12-01", end="2026-12-23",
                   auto_adjust=False, progress=False)["Close"] and rounds to 4 decimals.
Shape:             2,546 rows by 4 columns; first date 2016-12-01, last date 2026-12-22.
Columns and units: Date (ISO date); BHP.AX and CBA.AX (Australian dollars per share);
                   ^AXJO (index points).
Price basis:       unadjusted close
Missing values:    3, all in ^AXJO (2017-09-04, 2019-10-03 and 2026-12-22); left empty in the
                   file, never filled.
Caveats:           Yahoo's Close with auto_adjust=False, which Yahoo adjusts for share splits.
                   Data vendors can also adjust it for some capital events, so check anything that
                   matters against the company's or the exchange's record. Yahoo data is
                   unofficial.

### prices_adj_close.csv
What it is:        The same three series as prices_close.csv, adjusted for dividends as well.
Source:            Yahoo Finance, through the yfinance library.
Retrieved:         23 December 2026.
How it was made:   python3 tools/build_data.py: the same call as prices_close.csv, taking
                   ["Adj Close"], rounded to 4 decimals.
Shape:             2,546 rows by 4 columns; first date 2016-12-01, last date 2026-12-22.
Columns and units: Date (ISO date); BHP.AX, CBA.AX (Australian dollars per share, rescaled);
                   ^AXJO (index points).
Price basis:       adjusted close (dividends and splits; not the price that traded on the day)
Missing values:    3, all in ^AXJO, on the same dates as prices_close.csv; left empty in the
                   file, never filled.
Caveats:           Use it for percentage changes that include dividends, never as a price level.
                   For ^AXJO it equals prices_close.csv on every date. Yahoo data is unofficial,
                   and a later download can give different numbers for the same dates.

### audusd.csv
What it is:        The daily AUDUSD exchange rate.
Source:            Yahoo Finance, through the yfinance library.
Retrieved:         23 December 2026.
How it was made:   python3 tools/build_data.py, which calls
                   yf.download("AUDUSD=X", start="2016-12-01", end="2026-12-23", auto_adjust=False,
                   progress=False, multi_level_index=False)["Close"] and rounds to 5 decimals.
Shape:             2,616 rows by 2 columns; first date 2016-12-01, last date 2026-12-22.
Columns and units: Date (ISO date); AUDUSD (US dollars per one Australian dollar).
Price basis:       unadjusted close
Missing values:    None.
Caveats:           An exchange rate, US dollars per A$1: divide a US dollar amount by it to get
                   Australian dollars. Its dates are not the ASX trading days. Yahoo data is
                   unofficial.

### dividends.csv
What it is:        Dividends per share paid by BHP Group and Commonwealth Bank since December 2016.
Source:            Yahoo Finance, through the yfinance library.
Retrieved:         23 December 2026.
How it was made:   python3 tools/build_data.py, which reads yf.Ticker(t).dividends for BHP.AX and
                   CBA.AX, removes the time zone and keeps dates from 2016-12-01.
Shape:             41 rows by 3 columns (21 for BHP.AX, 20 for CBA.AX); first date 2017-02-22,
                   last date 2026-09-03.
Columns and units: Date (ISO date, as Yahoo reports it); ticker; dividend (Australian dollars per
                   share, as Yahoo reports it, 6 decimals).
Price basis:       not a price file
Missing values:    None.
Caveats:           Yahoo does not report franking; that comes from the company's dividend
                   announcement. Yahoo data is unofficial.

### BHP_AX_income.csv, BHP_AX_balance.csv, BHP_AX_cashflow.csv
What it is:        BHP Group's annual income statement, balance sheet and cash flow statement.
Source:            Yahoo Finance, through the yfinance library.
Retrieved:         23 December 2026.
How it was made:   python3 tools/build_data.py, which writes yf.Ticker("BHP.AX").financials,
                   .balance_sheet and .cashflow as returned.
Shape:             53, 89 and 56 rows by 6 columns: one row per line item, one column per
                   financial year end, newest first (2026-06-30 back to 2022-06-30).
Columns and units: item (line-item label); then five year-end columns in US dollars, which is
                   BHP's reporting currency (per-share rows in US dollars per share, share-count
                   rows in shares, rate rows as decimals).
Price basis:       not a price file
Missing values:    The 2022-06-30 column is mostly empty, as Yahoo returns it, and a few other
                   cells are empty; left empty in the file, never filled.
Caveats:           Statements are in the reporting currency, not the currency the shares trade in
                   (Australian dollars). Line-item labels are Yahoo's, not the company's. Yahoo
                   data is unofficial: check any figure that matters against the company's own
                   results announcement.

### CBA_AX_income.csv, CBA_AX_balance.csv, CBA_AX_cashflow.csv
What it is:        Commonwealth Bank's annual income statement, balance sheet and cash flow
                   statement.
Source:            Yahoo Finance, through the yfinance library.
Retrieved:         23 December 2026.
How it was made:   python3 tools/build_data.py, which writes yf.Ticker("CBA.AX").financials,
                   .balance_sheet and .cashflow as returned.
Shape:             42, 48 and 49 rows by 6 columns: one row per line item, one column per
                   financial year end, newest first (2026-06-30 back to 2022-06-30).
Columns and units: item (line-item label); then five year-end columns in Australian dollars
                   (per-share rows in dollars per share, share-count rows in shares, rate rows as
                   decimals).
Price basis:       not a price file
Missing values:    The 2022-06-30 column is mostly empty, as Yahoo returns it, and a few other
                   cells are empty; left empty in the file, never filled.
Caveats:           A bank's statements have no Total Revenue or EBIT row, so never assume a row
                   exists. Line-item labels are Yahoo's. Yahoo data is unofficial.

### company_info.json
What it is:        Selected company information fields for BHP Group and Commonwealth Bank.
Source:            Yahoo Finance, through the yfinance library.
Retrieved:         23 December 2026.
How it was made:   python3 tools/build_data.py, which keeps 26 keys of yf.Ticker(t).info.
Shape:             A dictionary with the keys retrieved, source, BHP.AX and CBA.AX; each ticker
                   holds 26 fields.
Columns and units: longName, sector, industry, currency (trading), financialCurrency (reporting),
                   sharesOutstanding (shares), marketCap and enterpriseValue (trading currency),
                   currentPrice, trailingEps, forwardEps, bookValue, targetMeanPrice,
                   fiftyTwoWeekLow, fiftyTwoWeekHigh, dividendRate, trailingAnnualDividendRate,
                   lastDividendValue (trading currency per share), trailingPE, forwardPE, beta,
                   dividendYield (a percentage number, 4.2 means 4.2%),
                   trailingAnnualDividendYield (a fraction), recommendationMean (1 to 5),
                   recommendationKey, numberOfAnalystOpinions.
Price basis:       not a price file
Missing values:    None.
Caveats:           currentPrice is the price when the file was retrieved, not the last close in
                   prices_close.csv. Field meanings and units are Yahoo's and have changed between
                   yfinance versions. Yahoo data is unofficial.

### asx200_constituents.csv
What it is:        A table of the companies in the S&P/ASX 200, as one web page listed them.
Source:            Wikipedia, the page https://en.wikipedia.org/wiki/S%26P/ASX_200.
Retrieved:         23 December 2026.
How it was made:   python3 tools/build_data.py: one requests.get with an identifying User-Agent,
                   then pandas.read_html(..., match="Company") and the first table whose columns
                   include Code and Company.
Shape:             200 rows by 5 columns.
Columns and units: Code (ASX code, without .AX); Company; Sector; Market Capitalisation (A$)
                   (Australian dollars, as the page showed it); Headquarters.
Price basis:       not a price file
Missing values:    None.
Caveats:           Wikipedia is not the index provider, so this is not an authoritative
                   constituent list and it can be out of date. The market capitalisation column is
                   whatever the page showed on the retrieval date. Reuse terms are on Wikipedia's
                   site; a report that uses the table names the source and the date.

### kurrajong_dcf.xlsx
What it is:        A discounted cash flow model of Kurrajong Logistics Limited, a fictional company.
Source:            Written for this course.
Retrieved:         Not downloaded. Built 23 December 2026.
How it was made:   python3 tools/build_data.py --fictional-only (needs xlsxwriter, which writes
                   each formula together with its calculated value).
Shape:             Four sheets: Inputs (18 rows), DCF (12 rows by 6 years), Valuation (11 rows),
                   Sensitivity (5 by 5). Title in row 1, a note in row 2, headings in row 4.
Columns and units: A$ million unless the label says otherwise; rates as decimals; valuation date
                   30 June 2026; cash flows on 30 June each year.
Price basis:       not a price file
Missing values:    The FY2026A column of the DCF sheet is empty for rows that need a prior year.
Caveats:           Fictional and illustrative: every number was invented for teaching, including
                   the tax rate. Formula cells hold cached values, which is what pandas reads. The
                   cached values were checked against a forced LibreOffice recalculation of the
                   same formulas (largest difference below 1e-11).

### kurrajong_company.json
What it is:        Facts about the fictional company used in notebooks 3 to 6.
Source:            Written for this course.
Retrieved:         Not downloaded. Built 23 December 2026.
How it was made:   python3 tools/build_data.py --fictional-only.
Shape:             One dictionary with 20 keys.
Columns and units: Keys ending _m are A$ million (shares_outstanding_m is millions of shares);
                   share_price, expected_dps_next_12m and each dividend are A$ per share; dates are
                   ISO strings.
Price basis:       not a price file
Missing values:    None.
Caveats:           Fictional. Every number is illustrative and was invented for teaching.

### kurrajong_prices.csv
What it is:        Simulated daily closing prices of the fictional company.
Source:            Written for this course.
Retrieved:         Not downloaded. Built 23 December 2026.
How it was made:   python3 tools/build_data.py --fictional-only: each daily return is 1.1 times the
                   ^AXJO return in prices_close.csv plus a random number from
                   np.random.default_rng(2027), scaled so the last close is exactly 3.300.
Shape:             759 rows by 2 columns; first date 2023-07-03, last date 2026-06-30.
Columns and units: Date (ISO date); KJL (Australian dollars per share, 3 decimals).
Price basis:       unadjusted close
Missing values:    None.
Caveats:           Simulated, fictional. Not market data. It depends on prices_close.csv, so it
                   changes if that file changes.

### kurrajong_price_targets.csv
What it is:        An invented history of six price targets for the fictional company.
Source:            Written for this course.
Retrieved:         Not downloaded. Built 23 December 2026.
How it was made:   python3 tools/build_data.py --fictional-only: the close in kurrajong_prices.csv
                   on each date times a fixed factor.
Shape:             6 rows by 3 columns; first date 2023-08-25, last date 2026-02-20.
Columns and units: date (ISO date); target_price (Australian dollars per share, 2 decimals);
                   rating (Buy, Hold or Sell on the illustrative scale of notebook 3).
Price basis:       not a price file
Missing values:    None.
Caveats:           Fictional and illustrative. No analyst issued these targets.

### kurrajong_commentary.txt
What it is:        A short analyst commentary on the fictional company, as at 30 June 2026.
Source:            Written for this course.
Retrieved:         Not downloaded. Written 23 December 2026.
How it was made:   By hand. The figures in it come from kurrajong_dcf.xlsx.
Shape:             Six paragraphs, one per line, plain ASCII.
Columns and units: Not a table. Money in Australian dollars.
Price basis:       not a price file
Missing values:    None.
Caveats:           Fictional and illustrative. Not about any real company.
```

The notebooks run from these files. Live downloads are optional (`USE_LIVE_DATA = True`) and give
different numbers. Rerunning the build script changes the numbers quoted in the notebooks, so the
real-market files are refreshed only together with the snapshots of the other weeks, and
`tools/check_expected_values.py` and the notebooks are updated at the same time.
