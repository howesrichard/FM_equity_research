"""Tests for market_data.py: the loaders' contract, their errors and the fallback rule."""

import os
import sys
import types

import pandas as pd
import pytest
import requests

import market_data


def test_constants():
    assert market_data.SNAPSHOT_TICKERS == ["BHP.AX", "CBA.AX", "^AXJO"]
    assert market_data.SNAPSHOT_RETRIEVED == "2026-12-23"
    assert market_data.ASX200_URL == "https://en.wikipedia.org/wiki/S%26P/ASX_200"
    assert market_data.USER_AGENT == "FM-equity-research-teaching/1.0 (university course notebook)"
    assert os.path.isdir(market_data.DATA_DIR)
    assert os.path.basename(market_data.DATA_DIR) == "data"


def test_load_prices_default_equals_the_csv():
    prices = pd.read_csv(os.path.join(market_data.DATA_DIR, "prices_close.csv"),
                         index_col="Date", parse_dates=True)
    loaded = market_data.load_prices()
    assert loaded.equals(prices)
    assert isinstance(loaded.index, pd.DatetimeIndex)
    assert loaded.index.name == "Date"
    assert list(loaded.columns) == ["BHP.AX", "CBA.AX", "^AXJO"]
    assert loaded.shape == (2546, 3)


def test_load_prices_never_fills_missing_values():
    assert market_data.load_prices().isna().sum().tolist() == [0, 0, 3]


def test_load_prices_order_dates_and_adjusted():
    table = market_data.load_prices(["^AXJO", "CBA.AX"], start="2026-06-01", end="2026-06-30")
    assert list(table.columns) == ["^AXJO", "CBA.AX"]
    assert len(table) == 21
    assert table.index[0] == pd.Timestamp("2026-06-01")
    assert table.index[-1] == pd.Timestamp("2026-06-30")
    adjusted = market_data.load_prices(["CBA.AX"], adjusted=True)
    assert adjusted.loc["2016-12-01", "CBA.AX"] == pytest.approx(52.2917)
    assert market_data.load_prices(["CBA.AX"]).loc["2016-12-01", "CBA.AX"] == pytest.approx(79.53)


def test_load_prices_accepts_one_ticker_as_a_string():
    assert list(market_data.load_prices("CBA.AX").columns) == ["CBA.AX"]


def test_load_prices_unknown_ticker():
    with pytest.raises(KeyError) as error:
        market_data.load_prices(["XYZ.AX"])
    assert "XYZ.AX is not in the snapshot; call load_prices(..., live=True)" in str(error.value)
    with pytest.raises(ValueError):
        market_data.load_prices([])


def fake_yfinance_that_fails():
    """A stand-in for the yfinance module in which every call raises."""
    module = types.ModuleType("yfinance")

    def download(*args, **kwargs):
        raise ConnectionError("no network in the tests")

    def ticker(*args, **kwargs):
        raise ConnectionError("no network in the tests")

    module.download = download
    module.Ticker = ticker
    return module


def test_live_failure_falls_back_to_the_snapshot(monkeypatch, capsys):
    monkeypatch.setitem(sys.modules, "yfinance", fake_yfinance_that_fails())
    expected_message = ("Live download failed (no network in the tests); "
                        "using the snapshot retrieved 2026-12-23.\n")

    prices = market_data.load_prices(["CBA.AX"], start="2026-06-01", end="2026-06-30", live=True)
    assert capsys.readouterr().out == expected_message
    assert prices.equals(market_data.load_prices(["CBA.AX"], start="2026-06-01",
                                                 end="2026-06-30"))

    assert market_data.load_dividends("CBA.AX", live=True).equals(
        market_data.load_dividends("CBA.AX"))
    assert market_data.load_fx(live=True).equals(market_data.load_fx())
    assert market_data.load_statement("BHP.AX", "income", live=True).equals(
        market_data.load_statement("BHP.AX", "income"))
    assert market_data.load_company_info("BHP.AX", live=True) == market_data.load_company_info(
        "BHP.AX")
    assert capsys.readouterr().out == expected_message * 4


def test_live_failure_without_a_snapshot_raises_runtime_error(monkeypatch):
    monkeypatch.setitem(sys.modules, "yfinance", fake_yfinance_that_fails())
    with pytest.raises(RuntimeError):
        market_data.load_prices(["XYZ.AX"], live=True)
    with pytest.raises(RuntimeError):
        market_data.load_dividends("XYZ.AX", live=True)
    with pytest.raises(RuntimeError):
        market_data.load_statement("XYZ.AX", "income", live=True)
    with pytest.raises(RuntimeError):
        market_data.load_company_info("XYZ.AX", live=True)


def test_live_prices_shape_and_inclusive_end(monkeypatch):
    calls = {}
    module = types.ModuleType("yfinance")

    def download(tickers, start=None, end=None, auto_adjust=None, progress=None):
        calls["arguments"] = (tickers, start, end, auto_adjust, progress)
        dates = pd.DatetimeIndex(["2026-06-29", "2026-06-30"], name="Date", tz="Australia/Sydney")
        columns = pd.MultiIndex.from_product([["Adj Close", "Close"], ["^AXJO", "CBA.AX"]],
                                             names=["Price", "Ticker"])
        return pd.DataFrame([[1.0, 2.0, 3.0, 4.0], [5.0, 6.0, 7.0, 8.0]], index=dates,
                            columns=columns)

    module.download = download
    monkeypatch.setitem(sys.modules, "yfinance", module)
    table = market_data.load_prices(["CBA.AX", "^AXJO"], start="2026-06-29", end="2026-06-30",
                                    live=True)
    assert calls["arguments"] == (["CBA.AX", "^AXJO"], "2026-06-29", "2026-07-01", False, False)
    assert list(table.columns) == ["CBA.AX", "^AXJO"]
    assert table.index.name == "Date"
    assert table.index.tz is None
    assert table.iloc[0].tolist() == [4.0, 3.0]
    adjusted = market_data.load_prices(["CBA.AX", "^AXJO"], adjusted=True, live=True)
    assert adjusted.iloc[0].tolist() == [2.0, 1.0]
    assert calls["arguments"][1] == "2016-12-01"
    assert calls["arguments"][2] is None


def test_load_dividends():
    dividends = market_data.load_dividends("CBA.AX")
    assert dividends.name == "dividend"
    assert dividends.index.name == "Date"
    assert isinstance(dividends.index, pd.DatetimeIndex)
    assert dividends.index.tz is None
    assert dividends.iloc[-2:].tolist() == [2.35, 2.70]
    with pytest.raises(KeyError):
        market_data.load_dividends("XYZ.AX")


def test_load_fx():
    audusd = market_data.load_fx()
    assert audusd.name == "AUDUSD"
    assert isinstance(audusd.index, pd.DatetimeIndex)
    assert audusd.loc["2026-12-22"] == pytest.approx(0.64937)


def test_load_statement():
    income = market_data.load_statement("BHP.AX", "income")
    assert income.index.name == "item"
    assert isinstance(income.columns, pd.DatetimeIndex)
    assert income.columns[0] == pd.Timestamp("2026-06-30")
    assert list(income.columns) == sorted(income.columns, reverse=True)
    assert income.loc["Net Income"].iloc[0] == 9833000000.0
    assert market_data.load_statement("CBA.AX", "balance").shape == (48, 5)
    assert market_data.load_statement("CBA.AX", "cashflow").shape == (49, 5)
    with pytest.raises(ValueError):
        market_data.load_statement("BHP.AX", "profit")
    with pytest.raises(KeyError):
        market_data.load_statement("XYZ.AX", "income")


def test_load_company_info():
    info = market_data.load_company_info("BHP.AX")
    assert isinstance(info, dict)
    assert len(info) == 26
    assert info.get("currency") == "AUD"
    assert info.get("financialCurrency") == "USD"
    assert info.get("noSuchField") is None
    with pytest.raises(KeyError):
        market_data.load_company_info("XYZ.AX")
    with pytest.raises(KeyError):
        market_data.load_company_info("retrieved")


def test_fictional_company_loaders():
    company = market_data.load_fictional_company()
    assert sorted(company) == sorted([
        "note", "name", "code", "sector", "currency", "financial_currency", "fiscal_year_end",
        "as_at", "share_price", "shares_outstanding_m", "revenue_fy2026_m", "ebit_fy2026_m",
        "net_income_fy2026_m", "net_income_fy2027_forecast_m", "total_assets_fy2025_m",
        "total_assets_fy2026_m", "equity_fy2026_m", "net_debt_fy2026_m", "dividends",
        "expected_dps_next_12m"])
    prices = market_data.load_fictional_prices()
    assert prices.name == "KJL"
    assert isinstance(prices.index, pd.DatetimeIndex)
    assert len(prices) == 759
    assert prices.iloc[-1] == pytest.approx(3.300)


def test_load_price_targets(tmp_path):
    targets = market_data.load_price_targets()
    assert targets.index.name == "date"
    assert isinstance(targets.index, pd.DatetimeIndex)
    assert list(targets.columns) == ["target_price", "rating"]
    assert targets["target_price"].dtype == float
    assert targets.loc["2026-02-20", "target_price"] == pytest.approx(3.87)
    assert targets.loc["2026-02-20", "rating"] == "Buy"
    bad_file = tmp_path / "targets.csv"
    bad_file.write_text("date,target_price\n2026-01-01,1.0\n")
    with pytest.raises(ValueError):
        market_data.load_price_targets(str(bad_file))


class FakeResponse:
    """The parts of a requests response that fetch_table uses."""

    def __init__(self, text, status_code=200):
        self.text = text
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code} Client Error")


PAGE = """
<html><body>
<table><tr><th>Company</th><th>Note</th></tr><tr><td>Not this one</td><td>x</td></tr></table>
<table><tr><th>Code</th><th>Company</th></tr><tr><td>AAA</td><td>Alpha</td></tr>
<tr><td>BBB</td><td>Beta</td></tr></table>
</body></html>
"""


def test_fetch_table_default_reads_the_cache_and_makes_no_request(monkeypatch, tmp_path):
    def no_request(*args, **kwargs):
        raise AssertionError("fetch_table made a request with live=False")

    monkeypatch.setattr(requests, "get", no_request)
    cache = tmp_path / "cache.csv"
    cache.write_text("Code,Company\nZZZ,Cached\n")
    table = market_data.fetch_table("https://example.com", "Company", ["Code", "Company"],
                                    str(cache))
    assert table["Code"].tolist() == ["ZZZ"]


def test_fetch_table_live_selects_by_content_and_identifies_itself(monkeypatch, tmp_path):
    seen = {}

    def fake_get(url, headers=None, timeout=None):
        seen["url"] = url
        seen["headers"] = headers
        seen["timeout"] = timeout
        return FakeResponse(PAGE)

    monkeypatch.setattr(requests, "get", fake_get)
    cache = tmp_path / "cache.csv"
    cache.write_text("Code,Company\nZZZ,Cached\n")
    table = market_data.fetch_table("https://example.com/page", "Company", ["Code", "Company"],
                                    str(cache), live=True)
    assert table["Code"].tolist() == ["AAA", "BBB"]
    assert seen["url"] == "https://example.com/page"
    assert seen["headers"] == {"User-Agent": market_data.USER_AGENT}
    assert seen["timeout"] == 30
    assert cache.read_text() == "Code,Company\nZZZ,Cached\n"


def test_fetch_table_live_falls_back(monkeypatch, tmp_path, capsys):
    cache = tmp_path / "cache.csv"
    cache.write_text("Code,Company\nZZZ,Cached\n")

    def refused(url, headers=None, timeout=None):
        return FakeResponse("", status_code=403)

    monkeypatch.setattr(requests, "get", refused)
    table = market_data.fetch_table("https://example.com", "Company", ["Code", "Company"],
                                    str(cache), live=True)
    assert table["Code"].tolist() == ["ZZZ"]
    assert capsys.readouterr().out == "Live download failed (403 Client Error); using the saved copy.\n"

    def no_such_table(url, headers=None, timeout=None):
        return FakeResponse(PAGE)

    monkeypatch.setattr(requests, "get", no_such_table)
    table = market_data.fetch_table("https://example.com", "Company", ["Code", "Sector"],
                                    str(cache), live=True)
    assert table["Code"].tolist() == ["ZZZ"]
    message = capsys.readouterr().out
    assert message.startswith("Live download failed (no table with the columns")
    assert message.endswith("; using the saved copy.\n")


def test_load_asx200_constituents():
    constituents = market_data.load_asx200_constituents()
    assert len(constituents) == 200
    assert list(constituents.columns) == ["Code", "Company", "Sector",
                                          "Market Capitalisation (A$)", "Headquarters"]
    assert "BHP" in constituents["Code"].tolist()


def test_rebase():
    aligned = market_data.load_prices().dropna()
    rebased = market_data.rebase(aligned)
    assert isinstance(rebased, pd.DataFrame)
    assert rebased.iloc[0].eq(100).all()
    assert rebased.shape == aligned.shape
    series = market_data.rebase(aligned["CBA.AX"], base=1.0)
    assert isinstance(series, pd.Series)
    assert series.iloc[0] == 1.0
    assert series.iloc[-1] == pytest.approx(aligned["CBA.AX"].iloc[-1] / aligned["CBA.AX"].iloc[0])


def test_rebase_refuses_a_missing_first_row():
    prices = market_data.load_prices()
    from_missing_row = prices.loc["2017-09-04":]
    with pytest.raises(ValueError) as error:
        market_data.rebase(from_missing_row)
    assert str(error.value) == ("first row has a missing value; align the series first, "
                                "for example with dropna()")
    with pytest.raises(ValueError):
        market_data.rebase(from_missing_row["^AXJO"])
    with pytest.raises(ValueError):
        market_data.rebase(prices.iloc[0:0])
