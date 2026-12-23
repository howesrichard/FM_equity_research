"""Loaders for the week 2 data: prices, dividends, exchange rate, statements and tables.

Taught in notebook 1 (prices, `rebase`), notebook 2 (dividends, exchange rate, statements,
company information) and notebook 4 (price targets, `fetch_table`, the constituents table).

Every loader reads the dated snapshot committed in `data/` unless you pass `live=True`. A live
call needs a network connection and can be refused or rate-limited; when it fails, the loader
prints one line and returns the snapshot instead. Missing values are returned as they are and
are never filled.

Conventions: tickers are Yahoo tickers (`BHP.AX`); dates are ISO strings (`"2026-06-30"`);
prices are in the trading currency per share; `AUDUSD` is US dollars per one Australian dollar.
"""

import io
import json
import os

import pandas as pd

# This finds the folder the module file lives in, so the loaders work whatever your working
# directory is.
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

SNAPSHOT_TICKERS = ["BHP.AX", "CBA.AX", "^AXJO"]
SNAPSHOT_RETRIEVED = "2026-12-23"
SNAPSHOT_START = "2016-12-01"
ASX200_URL = "https://en.wikipedia.org/wiki/S%26P/ASX_200"
USER_AGENT = "FM-equity-research-teaching/1.0 (university course notebook)"

STATEMENT_ATTRIBUTES = {
    "income": "financials",
    "balance": "balance_sheet",
    "cashflow": "cashflow",
}


def _print_fallback(reason):
    """Print the one-line message used whenever a live call fails."""
    print(f"Live download failed ({reason}); using the snapshot retrieved {SNAPSHOT_RETRIEVED}.")


def _not_in_snapshot(ticker, function_name):
    """Build the KeyError raised when the snapshot does not hold a ticker."""
    return KeyError(f"{ticker} is not in the snapshot; call {function_name}(..., live=True)")


def _as_ticker_list(tickers):
    """Return `tickers` as a list, accepting None (the snapshot tickers) or one string."""
    if tickers is None:
        return list(SNAPSHOT_TICKERS)
    if isinstance(tickers, str):
        return [tickers]
    tickers = list(tickers)
    if len(tickers) == 0:
        raise ValueError("tickers is empty; pass at least one ticker")
    return tickers


def _snapshot_prices(tickers, start, end, adjusted):
    """Read closing prices for `tickers` from the snapshot, between two inclusive dates."""
    file_name = "prices_adj_close.csv" if adjusted else "prices_close.csv"
    table = pd.read_csv(os.path.join(DATA_DIR, file_name), index_col="Date", parse_dates=True)
    for ticker in tickers:
        if ticker not in table.columns:
            raise _not_in_snapshot(ticker, "load_prices")
    return table.loc[start:end, tickers]


def _live_prices(tickers, start, end, adjusted):
    """Download closing prices for `tickers` from Yahoo Finance through yfinance."""
    import yfinance as yf

    first_day = SNAPSHOT_START if start is None else start
    day_after_end = None
    if end is not None:
        # Yahoo treats `end` as exclusive, so ask for one more day to include it.
        day_after_end = (pd.Timestamp(end) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    raw = yf.download(tickers, start=first_day, end=day_after_end, auto_adjust=False,
                      progress=False)
    if len(raw) == 0:
        raise ValueError("no rows returned")
    field = "Adj Close" if adjusted else "Close"
    table = raw[field]
    if isinstance(table, pd.Series):
        table = table.to_frame(tickers[0])
    table = table[tickers]
    if table.index.tz is not None:
        table.index = table.index.tz_localize(None)
    table.index.name = "Date"
    table.columns.name = None
    return table


def load_prices(tickers=None, start=None, end=None, adjusted=False, live=False):
    """Week 2 loader: closing prices from the committed snapshot, missing values left as they are.

    Parameters
    ----------
    tickers : list of str, optional
        Yahoo tickers, for example `["CBA.AX", "^AXJO"]`. The default is every ticker in the
        snapshot (`SNAPSHOT_TICKERS`). One ticker may be given as a plain string.
    start, end : str, optional
        ISO dates such as `"2025-07-01"`. Both ends are included. The default is the whole
        snapshot (1 December 2016 to 22 December 2026).
    adjusted : bool
        `False` (default) gives Yahoo's `Close` with `auto_adjust=False`: adjusted for share
        splits, not for dividends. Use it for price charts, price targets and price returns.
        `True` gives `Adj Close`, which is also adjusted for dividends. Use it for total
        returns. It is not the price that traded on the day.
    live : bool
        `False` (default) reads `data/prices_close.csv` or `data/prices_adj_close.csv`.
        `True` downloads from Yahoo Finance with yfinance (from 1 December 2016 when `start`
        is not given).

    Returns
    -------
    pandas.DataFrame
        One float column per ticker, in the order asked, in the trading currency per share
        (index points for an index). The index is a `DatetimeIndex` named `Date`. Missing
        values are never filled.

    Raises
    ------
    KeyError
        With `live=False`, if a ticker is not in the snapshot.
    RuntimeError
        With `live=True`, if the download fails and the snapshot cannot supply the tickers.

    Notes
    -----
    If the live download raises or returns no rows, the function prints
    `Live download failed (...); using the snapshot retrieved 2026-12-23.` and returns the
    snapshot rows.
    """
    tickers = _as_ticker_list(tickers)
    if not live:
        return _snapshot_prices(tickers, start, end, adjusted)
    try:
        return _live_prices(tickers, start, end, adjusted)
    # yfinance raises its own error types, and the handler does something useful:
    # it says what happened and falls back to the snapshot.
    except Exception as error:
        _print_fallback(error)
    try:
        return _snapshot_prices(tickers, start, end, adjusted)
    except KeyError:
        raise RuntimeError(
            f"the live download failed and the snapshot does not hold all of {tickers}"
        ) from None


def _snapshot_dividends(ticker):
    """Read one ticker's dividends from the snapshot."""
    table = pd.read_csv(os.path.join(DATA_DIR, "dividends.csv"), parse_dates=["Date"])
    rows = table[table["ticker"] == ticker]
    if len(rows) == 0:
        raise _not_in_snapshot(ticker, "load_dividends")
    dividends = rows.set_index("Date")["dividend"]
    dividends.name = "dividend"
    return dividends


def load_dividends(ticker, live=False):
    """Dividends per share for one ticker, by date.

    Parameters
    ----------
    ticker : str
        Yahoo ticker, for example `"CBA.AX"`.
    live : bool
        `False` (default) reads `data/dividends.csv` (payments from 1 December 2016).
        `True` calls `yf.Ticker(ticker).dividends` and removes the time zone from its index.

    Returns
    -------
    pandas.Series
        Named `dividend`: the amount per share in the trading currency, as Yahoo reports it.
        The index is a `DatetimeIndex` named `Date` with no time zone. Yahoo does not report
        franking.

    Raises
    ------
    KeyError
        With `live=False`, if the ticker is not in the snapshot.
    RuntimeError
        With `live=True`, if the call fails and the snapshot does not hold the ticker.
    """
    if not live:
        return _snapshot_dividends(ticker)
    try:
        import yfinance as yf

        dividends = yf.Ticker(ticker).dividends
        if len(dividends) == 0:
            raise ValueError("no rows returned")
        dividends.index = dividends.index.tz_localize(None).normalize()
        dividends.index.name = "Date"
        dividends.name = "dividend"
        return dividends
    except Exception as error:
        _print_fallback(error)
    try:
        return _snapshot_dividends(ticker)
    except KeyError:
        raise RuntimeError(
            f"the live call failed and the snapshot does not hold {ticker}"
        ) from None


def _snapshot_fx():
    """Read the AUDUSD exchange rate from the snapshot."""
    table = pd.read_csv(os.path.join(DATA_DIR, "audusd.csv"), index_col="Date", parse_dates=True)
    return table["AUDUSD"]


def load_fx(live=False):
    """Daily AUDUSD exchange rate: US dollars per one Australian dollar.

    Parameters
    ----------
    live : bool
        `False` (default) reads `data/audusd.csv`. `True` downloads the closes of `AUDUSD=X`
        from Yahoo Finance from 1 December 2016.

    Returns
    -------
    pandas.Series
        Named `AUDUSD`, with a `DatetimeIndex` named `Date`. A value of 0.68 means A$1 buys
        US$0.68, so an amount in US dollars is divided by the rate to give Australian dollars.
    """
    if not live:
        return _snapshot_fx()
    try:
        import yfinance as yf

        raw = yf.download("AUDUSD=X", start=SNAPSHOT_START, auto_adjust=False, progress=False,
                          multi_level_index=False)
        if len(raw) == 0:
            raise ValueError("no rows returned")
        rate = raw["Close"]
        if rate.index.tz is not None:
            rate.index = rate.index.tz_localize(None)
        rate.index.name = "Date"
        rate.name = "AUDUSD"
        return rate
    except Exception as error:
        _print_fallback(error)
    return _snapshot_fx()


def _snapshot_statement(ticker, statement):
    """Read one statement table from the snapshot."""
    file_name = ticker.replace(".", "_") + "_" + statement + ".csv"
    path = os.path.join(DATA_DIR, file_name)
    if not os.path.exists(path):
        raise _not_in_snapshot(ticker, "load_statement")
    table = pd.read_csv(path, index_col="item")
    table.columns = pd.to_datetime(table.columns)
    return table


def load_statement(ticker, statement, live=False):
    """One annual financial statement for one company, as Yahoo Finance reports it.

    Parameters
    ----------
    ticker : str
        Yahoo ticker, for example `"BHP.AX"`.
    statement : str
        `"income"`, `"balance"` or `"cashflow"`.
    live : bool
        `False` (default) reads the snapshot file, for example `data/BHP_AX_income.csv`.
        `True` calls `yf.Ticker(ticker).financials`, `.balance_sheet` or `.cashflow`.

    Returns
    -------
    pandas.DataFrame
        The index is named `item` and holds the line-item labels (`"Net Income"`). The columns
        are a `DatetimeIndex` of financial year ends, newest first. Values are in the company's
        reporting currency, which is not always the currency the shares trade in (BHP reports
        in US dollars). A line item can be missing or empty: never assume a row exists.

    Raises
    ------
    ValueError
        If `statement` is not one of the three names.
    KeyError
        With `live=False`, if the ticker is not in the snapshot.
    RuntimeError
        With `live=True`, if the call fails and the snapshot does not hold the ticker.
    """
    if statement not in STATEMENT_ATTRIBUTES:
        raise ValueError(
            f"statement must be \"income\", \"balance\" or \"cashflow\", not {statement!r}"
        )
    if not live:
        return _snapshot_statement(ticker, statement)
    try:
        import yfinance as yf

        table = getattr(yf.Ticker(ticker), STATEMENT_ATTRIBUTES[statement])
        if table is None or len(table) == 0:
            raise ValueError("no rows returned")
        table = table.copy()
        table.columns = pd.to_datetime(table.columns)
        table.index.name = "item"
        return table
    except Exception as error:
        _print_fallback(error)
    try:
        return _snapshot_statement(ticker, statement)
    except KeyError:
        raise RuntimeError(
            f"the live call failed and the snapshot does not hold {ticker}"
        ) from None


def _snapshot_company_info(ticker):
    """Read one ticker's entry from the company information snapshot."""
    with open(os.path.join(DATA_DIR, "company_info.json")) as file:
        everything = json.load(file)
    if ticker not in everything or ticker in ("retrieved", "source"):
        raise _not_in_snapshot(ticker, "load_company_info")
    return everything[ticker]


def load_company_info(ticker, live=False):
    """Company information fields for one ticker, as a dictionary.

    Parameters
    ----------
    ticker : str
        Yahoo ticker, for example `"BHP.AX"`.
    live : bool
        `False` (default) reads that ticker's entry in `data/company_info.json` (26 selected
        fields, retrieved 23 December 2026). `True` calls `yf.Ticker(ticker).info`, which
        returns many more fields and is the call Yahoo most often refuses.

    Returns
    -------
    dict
        Field name to value. Read a field with `.get("fieldName")`, because a field can be
        absent. Units differ between fields: `currency` is the trading currency and
        `financialCurrency` the reporting currency; `dividendYield` is a percentage number
        while `trailingAnnualDividendYield` is a fraction; `trailingEps` is in the trading
        currency.

    Raises
    ------
    KeyError
        With `live=False`, if the ticker is not in the snapshot.
    RuntimeError
        With `live=True`, if the call fails and the snapshot does not hold the ticker.
    """
    if not live:
        return _snapshot_company_info(ticker)
    try:
        import yfinance as yf

        info = yf.Ticker(ticker).info
        # When Yahoo refuses the request, yfinance can return a nearly empty dictionary
        # instead of raising, so check for two fields every listed company has.
        if not info or (info.get("currency") is None and info.get("longName") is None):
            raise ValueError("no company information returned")
        return info
    except Exception as error:
        _print_fallback(error)
    try:
        return _snapshot_company_info(ticker)
    except KeyError:
        raise RuntimeError(
            f"the live call failed and the snapshot does not hold {ticker}"
        ) from None


def load_fictional_company():
    """Facts about the fictional company, Kurrajong Logistics Limited (code KJL).

    Returns
    -------
    dict
        The contents of `data/kurrajong_company.json`. Money is in A$ million (keys ending
        `_m`), `share_price` and dividends are in A$ per share, `shares_outstanding_m` is in
        millions of shares, and dates are ISO strings. `dividends` is a list of
        `{"date": ..., "dividend": ...}`. Every number is illustrative.
    """
    with open(os.path.join(DATA_DIR, "kurrajong_company.json")) as file:
        return json.load(file)


def load_fictional_prices():
    """Daily closing prices of the fictional company, 3 July 2023 to 30 June 2026.

    Returns
    -------
    pandas.Series
        Named `KJL`, in A$ per share, with a `DatetimeIndex` named `Date`. The prices are
        simulated (see `data/README.md`); they are not market data.
    """
    table = pd.read_csv(os.path.join(DATA_DIR, "kurrajong_prices.csv"), index_col="Date",
                        parse_dates=True)
    return table["KJL"]


def load_price_targets(path=None):
    """A history of dated price targets from a CSV file.

    Parameters
    ----------
    path : str, optional
        A CSV file with the columns `date`, `target_price` and `rating`. The default is the
        fictional company's illustrative history, `data/kurrajong_price_targets.csv`.

    Returns
    -------
    pandas.DataFrame
        The index is a `DatetimeIndex` named `date`. Columns: `target_price` (float, currency
        per share, on the same basis as an unadjusted close) and `rating` (str).

    Raises
    ------
    ValueError
        If the file has no `date`, `target_price` or `rating` column.
    """
    if path is None:
        path = os.path.join(DATA_DIR, "kurrajong_price_targets.csv")
    table = pd.read_csv(path)
    for column in ["date", "target_price", "rating"]:
        if column not in table.columns:
            raise ValueError(f"{path} has no column called {column}")
    table["date"] = pd.to_datetime(table["date"])
    table = table.set_index("date")
    table["target_price"] = table["target_price"].astype(float)
    table["rating"] = table["rating"].astype(str)
    return table[["target_price", "rating"]]


def fetch_table(url, match, required_columns, cache_path, live=False, user_agent=USER_AGENT):
    """One table from a web page, chosen by its content, with a saved copy as the fallback.

    Parameters
    ----------
    url : str
        The page to request.
    match : str
        Text that the table must contain (passed to `pandas.read_html`).
    required_columns : list of str
        Column names the table must have. The first table on the page that has all of them is
        returned. A table is never chosen by its position on the page.
    cache_path : str
        A CSV copy of the table, saved earlier. It is read when `live=False` and when the
        request fails.
    live : bool
        `False` (default) reads `cache_path` and makes no request. `True` makes one request.
    user_agent : str
        The line sent to the website to say who is asking. The default identifies this course.

    Returns
    -------
    pandas.DataFrame
        The table as the page (or the saved copy) holds it.

    Notes
    -----
    With `live=True` the function makes one `requests.get` with a 30 second timeout and calls
    `raise_for_status()`. If the request fails (`requests.RequestException`) or no table
    matches (`ValueError`), it prints `Live download failed (...); using the saved copy.` and
    returns the saved copy. It never writes `cache_path`: save your own copy with `to_csv`.
    """
    if not live:
        return pd.read_csv(cache_path)
    import requests

    try:
        response = requests.get(url, headers={"User-Agent": user_agent}, timeout=30)
        response.raise_for_status()
        tables = pd.read_html(io.StringIO(response.text), match=match)
        for table in tables:
            has_all = True
            for column in required_columns:
                if column not in table.columns:
                    has_all = False
            if has_all:
                return table
        raise ValueError(f"no table with the columns {required_columns}")
    except (requests.RequestException, ValueError) as error:
        print(f"Live download failed ({error}); using the saved copy.")
    return pd.read_csv(cache_path)


def load_asx200_constituents(live=False):
    """The S&P/ASX 200 constituents table from Wikipedia.

    Parameters
    ----------
    live : bool
        `False` (default) reads `data/asx200_constituents.csv`, retrieved 23 December 2026.
        `True` requests the page once (see `fetch_table`).

    Returns
    -------
    pandas.DataFrame
        Columns `Code`, `Company`, `Sector`, `Market Capitalisation (A$)`, `Headquarters`.
        `Code` is the ASX code without `.AX`. Wikipedia is not the index provider, the list
        can be out of date, and the market capitalisation column is whatever the page showed
        on the retrieval date.
    """
    cache_path = os.path.join(DATA_DIR, "asx200_constituents.csv")
    return fetch_table(ASX200_URL, "Company", ["Code", "Company"], cache_path, live=live)


def rebase(prices, base=100.0):
    """Divide a price series or table by its first row and multiply by `base`.

    Parameters
    ----------
    prices : pandas.Series or pandas.DataFrame
        Prices in date order.
    base : float
        The value every column starts at (default 100.0).

    Returns
    -------
    pandas.Series or pandas.DataFrame
        The same type and shape as `prices`: `prices / prices.iloc[0] * base`. The result is a
        rebased price, which shows percentage change since the first date.

    Raises
    ------
    ValueError
        If `prices` is empty, or if its first row has a missing value.
    """
    if len(prices) == 0:
        raise ValueError("prices is empty")
    first_row = prices.iloc[0]
    if isinstance(prices, pd.DataFrame):
        first_is_missing = bool(first_row.isna().any())
    else:
        first_is_missing = bool(pd.isna(first_row))
    if first_is_missing:
        raise ValueError(
            "first row has a missing value; align the series first, for example with dropna()"
        )
    return prices / first_row * base
