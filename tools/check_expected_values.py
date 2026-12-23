"""Check every number the week 2 notebooks quote against the data files and the four modules.

For maintainers; students do not need to run this.

Run from the repository root:   python3 tools/check_expected_values.py

Each check compares a value computed from `data/` through `market_data.py`, `ratios.py` and
`dcf.py` with the value written in the notebooks (the reference values of the design document
`REWRITE_BLUEPRINT.md`, section 3.6, and a few figures from the notebook exercises in its section 4). The script prints one line per failed check
and ends with an AssertionError if any check fails. If the snapshot in `data/` is rebuilt, the
real-market numbers change: recompute them and update the notebooks and this script together.
"""

import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

import numpy as np
import openpyxl
import pandas as pd

import dcf
import market_data
import ratios

failures = []
check_count = 0


def check_equal(name, actual, expected):
    """Record a failure unless two values are exactly equal."""
    global check_count
    check_count = check_count + 1
    if actual != expected:
        failures.append(f"{name}: expected {expected!r}, got {actual!r}")


def check_close(name, actual, expected, tolerance):
    """Record a failure unless `actual` is within `tolerance` of `expected` (absolute)."""
    global check_count
    check_count = check_count + 1
    if actual is None or not abs(actual - expected) <= tolerance:
        failures.append(f"{name}: expected {expected} (within {tolerance}), got {actual}")


def check_list(name, actual, expected, tolerance):
    """Apply `check_close` to two lists of the same length, element by element."""
    check_equal(name + " (length)", len(actual), len(expected))
    for position in range(min(len(actual), len(expected))):
        check_close(f"{name} [{position}]", actual[position], expected[position], tolerance)


def day(timestamp):
    """A timestamp as an ISO date string."""
    return pd.Timestamp(timestamp).strftime("%Y-%m-%d")


def check_real_data():
    """Section 3.6, first table: the snapshot of 23 December 2026."""
    prices = market_data.load_prices()
    adjusted = market_data.load_prices(adjusted=True)
    aligned = prices.dropna()

    check_equal("prices_close rows", len(prices), 2546)
    check_equal("first date", day(prices.index[0]), "2016-12-01")
    check_equal("last date", day(prices.index[-1]), "2026-12-22")
    check_equal("rows after dropna", len(aligned), 2543)
    check_equal("aligned first date", day(aligned.index[0]), "2016-12-01")
    check_equal("aligned last date", day(aligned.index[-1]), "2026-12-21")
    missing_dates = [day(date) for date in prices.index[prices["^AXJO"].isna()]]
    check_equal("^AXJO missing dates", missing_dates, ["2017-09-04", "2019-10-03", "2026-12-22"])
    check_equal("missing values by column", prices.isna().sum().tolist(), [0, 0, 3])
    check_equal("adjusted table shape", adjusted.shape, prices.shape)

    check_close("CBA close 2016-12-01", prices.loc["2016-12-01", "CBA.AX"], 79.53, 1e-9)
    check_close("CBA adj close 2016-12-01", adjusted.loc["2016-12-01", "CBA.AX"], 52.2917, 1e-9)
    check_close("BHP last close", prices.loc["2026-12-22", "BHP.AX"], 57.55, 1e-9)
    check_close("CBA last close", prices.loc["2026-12-22", "CBA.AX"], 158.74, 1e-9)
    check_close("CBA close equals adj close on the last day",
                adjusted.loc["2026-12-22", "CBA.AX"], prices.loc["2026-12-22", "CBA.AX"], 1e-9)
    check_equal("^AXJO adj close equals close on every day",
                bool(adjusted["^AXJO"].dropna().equals(prices["^AXJO"].dropna())), True)
    check_equal("rows in June 2026", len(prices.loc["2026-06"]), 21)
    check_equal("rows 23 to 27 March 2020", len(prices.loc["2020-03-23":"2020-03-27"]), 5)
    check_equal("CBA highest close date", day(prices["CBA.AX"].idxmax()), "2025-06-25")
    check_close("CBA highest close", prices["CBA.AX"].max(), 191.40, 1e-9)

    price_change = (aligned.iloc[-1] / aligned.iloc[0] - 1) * 100
    check_list("price change %", price_change.tolist(), [153.2, 100.4, 61.4], 0.05)
    adjusted_aligned = adjusted.loc[aligned.index]
    total_change = (adjusted_aligned.iloc[-1] / adjusted_aligned.iloc[0] - 1) * 100
    check_list("adj close change %", total_change.tolist(), [396.2, 204.8, 61.4], 0.05)
    rebased = market_data.rebase(aligned)
    check_list("rebased last row", rebased.iloc[-1].tolist(), [253.2, 200.4, 161.4], 0.05)
    check_close("CBA adj close rebased, last",
                market_data.rebase(adjusted_aligned)["CBA.AX"].iloc[-1], 304.8, 0.05)

    returns = aligned.pct_change().dropna()
    volatility = returns.std() * np.sqrt(252) * 100
    check_list("annualised volatility %", volatility.tolist(), [27.2, 22.2, 14.7], 0.05)
    correlation = returns.corr()["^AXJO"]
    check_close("correlation BHP with index", correlation["BHP.AX"], 0.63, 0.005)
    check_close("correlation CBA with index", correlation["CBA.AX"], 0.73, 0.005)
    compounded = (1 + returns).prod() - 1
    check_list("two cumulative-return methods", compounded.tolist(),
               (aligned.iloc[-1] / aligned.iloc[0] - 1).tolist(), 1e-9)

    monthly = aligned.resample("ME").last()
    check_equal("month-end rows", len(monthly), 121)
    check_equal("first month end", day(monthly.index[0]), "2016-12-31")
    check_equal("last month end", day(monthly.index[-1]), "2026-12-31")
    monthly_returns = monthly.pct_change().dropna()
    check_equal("CBA best month", day(monthly_returns["CBA.AX"].idxmax()), "2026-02-28")
    check_close("CBA best month %", monthly_returns["CBA.AX"].max() * 100, 16.9, 0.05)
    check_equal("CBA worst month", day(monthly_returns["CBA.AX"].idxmin()), "2020-03-31")
    check_close("CBA worst month %", monthly_returns["CBA.AX"].min() * 100, -24.4, 0.05)
    yearly = aligned.resample("YE").last().pct_change()["^AXJO"] * 100
    check_list("^AXJO calendar-year returns 2017 to 2025 %", yearly.loc["2017":"2025"].tolist(),
               [7.0, -6.9, 18.4, -1.5, 13.0, -5.5, 7.8, 7.5, 6.8], 0.05)

    moving_average = aligned["CBA.AX"].rolling(200).mean()
    check_equal("CBA 200-day average first valid", day(moving_average.first_valid_index()),
                "2017-09-19")
    check_close("CBA 200-day average last", moving_average.iloc[-1], 166.01, 0.005)
    rolling_vol = returns["CBA.AX"].rolling(21).std() * np.sqrt(252) * 100
    check_equal("CBA 21-day volatility peak date", day(rolling_vol.idxmax()), "2020-04-06")
    check_close("CBA 21-day volatility peak %", rolling_vol.max(), 110, 0.5)
    check_close("CBA 21-day volatility last %", rolling_vol.iloc[-1], 26.4, 0.05)

    # Fundamentals
    bhp_info = market_data.load_company_info("BHP.AX")
    cba_info = market_data.load_company_info("CBA.AX")
    check_equal("BHP currency", bhp_info["currency"], "AUD")
    check_equal("BHP financialCurrency", bhp_info["financialCurrency"], "USD")
    check_equal("BHP shares outstanding", bhp_info["sharesOutstanding"], 5082953802)
    check_equal("CBA shares outstanding", cba_info["sharesOutstanding"], 1671830607)
    bhp_income = market_data.load_statement("BHP.AX", "income")
    bhp_balance = market_data.load_statement("BHP.AX", "balance")
    cba_income = market_data.load_statement("CBA.AX", "income")
    cba_balance = market_data.load_statement("CBA.AX", "balance")
    check_equal("BHP income shape", bhp_income.shape, (53, 5))
    check_equal("BHP balance rows", len(bhp_balance), 89)
    check_equal("BHP cashflow rows", len(market_data.load_statement("BHP.AX", "cashflow")), 56)
    check_equal("CBA statement rows", [len(cba_income), len(cba_balance),
                                       len(market_data.load_statement("CBA.AX", "cashflow"))],
                [42, 48, 49])
    check_equal("newest financial year end", day(bhp_income.columns[0]), "2026-06-30")
    check_equal("CBA has no Total Revenue value",
                bool("Total Revenue" not in cba_income.index
                     or cba_income.loc["Total Revenue"].isna().all()), True)
    check_close("BHP net income FY2026", bhp_income.loc["Net Income"].iloc[0], 9.833e9, 0.5)
    check_close("BHP diluted EPS (USD)", bhp_income.loc["Diluted EPS"].iloc[0], 1.932, 1e-9)
    check_close("BHP EBIT FY2026", bhp_income.loc["EBIT"].iloc[0], 24.522e9, 0.5)
    check_close("BHP total assets", bhp_balance.loc["Total Assets"].iloc[0], 121.387e9, 0.5)
    check_close("BHP equity", bhp_balance.loc["Stockholders Equity"].iloc[0], 49.42e9, 0.5)
    check_close("BHP net debt", bhp_balance.loc["Net Debt"].iloc[0], 4.29e9, 0.5)
    check_close("CBA net income FY2026", cba_income.loc["Net Income"].iloc[0], 10.866e9, 0.5)
    check_close("CBA diluted EPS", cba_income.loc["Diluted EPS"].iloc[0], 6.49, 1e-9)

    audusd = market_data.load_fx()
    average_rate = audusd.loc["2025-07-01":"2026-06-30"].mean()
    balance_date_rate = audusd.loc["2026-06-30"]
    check_close("AUDUSD FY2026 average", average_rate, 0.6787, 0.00005)
    check_close("AUDUSD 30 June 2026", balance_date_rate, 0.68824, 1e-9)
    check_close("AUDUSD 22 December 2026", audusd.loc["2026-12-22"], 0.64937, 1e-9)

    bhp_price = prices.loc["2026-12-22", "BHP.AX"]
    cba_price = prices.loc["2026-12-22", "CBA.AX"]
    bhp_eps_usd = bhp_income.loc["Diluted EPS"].iloc[0]
    check_close("BHP P/E mixing currencies (wrong)",
                ratios.calculate_pe_ratio(bhp_price, bhp_eps_usd), 29.79, 0.005)
    bhp_eps_aud = ratios.usd_to_aud(bhp_eps_usd, average_rate)
    check_close("BHP diluted EPS in AUD", bhp_eps_aud, 2.847, 0.0005)
    check_close("BHP P/E", ratios.calculate_pe_ratio(bhp_price, bhp_eps_aud), 20.2, 0.05)
    check_equal("BHP P/E as text", ratios.describe_pe(bhp_price, bhp_eps_aud), "20.2x")
    check_close("Yahoo BHP trailingEps", bhp_info["trailingEps"], 2.85, 1e-9)
    check_close("Yahoo BHP trailingPE", bhp_info["trailingPE"], 20.28, 0.005)
    check_close("Yahoo BHP currentPrice", bhp_info["currentPrice"], 57.81, 1e-9)
    check_close("Yahoo BHP forwardEps", bhp_info["forwardEps"], 3.58, 0.005)
    check_close("BHP forward P/E",
                ratios.calculate_pe_ratio(bhp_price, bhp_info["forwardEps"]), 16.1, 0.05)
    cba_simple_eps = ratios.calculate_eps(cba_income.loc["Net Income"].iloc[0],
                                          cba_info["sharesOutstanding"])
    check_close("CBA simple EPS", cba_simple_eps, 6.4995, 0.00005)
    check_close("CBA P/E on diluted EPS", ratios.calculate_pe_ratio(cba_price, 6.49), 24.5, 0.05)
    check_close("Yahoo CBA forwardEps", cba_info["forwardEps"], 6.734, 0.0005)
    check_close("CBA forward P/E",
                ratios.calculate_pe_ratio(cba_price, cba_info["forwardEps"]), 23.6, 0.05)

    cba_dividends = market_data.load_dividends("CBA.AX")
    bhp_dividends = market_data.load_dividends("BHP.AX")
    check_equal("dividend rows", len(cba_dividends) + len(bhp_dividends), 41)
    check_list("CBA last two dividends", cba_dividends.iloc[-2:].tolist(), [2.35, 2.70], 1e-9)
    check_list("BHP last two dividends", bhp_dividends.iloc[-2:].tolist(),
               [1.038469, 1.379887], 1e-9)
    cba_trailing = ratios.calculate_trailing_dividends(cba_dividends, "2026-12-22")
    bhp_trailing = ratios.calculate_trailing_dividends(bhp_dividends, "2026-12-22")
    check_close("CBA trailing dividends", cba_trailing, 5.05, 1e-9)
    check_close("BHP trailing dividends", bhp_trailing, 2.4184, 0.00005)
    check_close("CBA trailing yield %",
                ratios.calculate_dividend_yield(cba_trailing, cba_price) * 100, 3.18, 0.005)
    check_close("BHP trailing yield %",
                ratios.calculate_dividend_yield(bhp_trailing, bhp_price) * 100, 4.20, 0.005)
    check_close("CBA last payment over price % (wrong)",
                cba_dividends.iloc[-1] / cba_price * 100, 1.70, 0.005)
    check_close("BHP last payment over price % (wrong)",
                bhp_dividends.iloc[-1] / bhp_price * 100, 2.40, 0.005)

    bhp_average_assets = bhp_balance.loc["Total Assets"].iloc[:2].mean()
    cba_average_assets = cba_balance.loc["Total Assets"].iloc[:2].mean()
    check_close("BHP ROA %", ratios.calculate_roa(bhp_income.loc["Net Income"].iloc[0],
                                                  bhp_average_assets) * 100, 8.5, 0.05)
    check_close("CBA ROA %", ratios.calculate_roa(cba_income.loc["Net Income"].iloc[0],
                                                  cba_average_assets) * 100, 0.77, 0.005)
    check_close("BHP ROE %",
                ratios.calculate_roe(bhp_income.loc["Net Income"].iloc[0],
                                     bhp_balance.loc["Stockholders Equity"].iloc[0]) * 100,
                19.9, 0.05)
    check_close("CBA ROE %",
                ratios.calculate_roe(cba_income.loc["Net Income"].iloc[0],
                                     cba_balance.loc["Stockholders Equity"].iloc[0]) * 100,
                13.8, 0.05)
    bhp_market_cap = ratios.calculate_market_cap(bhp_price, bhp_info["sharesOutstanding"])
    check_close("BHP market capitalisation, A$bn", bhp_market_cap / 1e9, 292.5, 0.05)
    check_close("grossed-up 4% yield", ratios.calculate_grossed_up_yield(0.04), 0.05714, 0.000005)

    # Figures quoted in the notebook 2 exercises (section 4.2)
    check_close("CBA payout ratio %", cba_trailing / 6.49 * 100, 77.8, 0.05)
    net_debt_aud = ratios.usd_to_aud(bhp_balance.loc["Net Debt"].iloc[0], balance_date_rate)
    ebit_aud = ratios.usd_to_aud(bhp_income.loc["EBIT"].iloc[0], average_rate)
    check_close("BHP EV / EBIT",
                ratios.calculate_enterprise_value(bhp_market_cap, net_debt_aud) / ebit_aud,
                8.3, 0.05)

    constituents = market_data.load_asx200_constituents()
    check_equal("constituents rows", len(constituents), 200)
    check_equal("constituents columns", list(constituents.columns),
                ["Code", "Company", "Sector", "Market Capitalisation (A$)", "Headquarters"])


def check_fictional_company():
    """Section 3.6, second table: Kurrajong Logistics Limited (fictional)."""
    growth_rates = [0.08, 0.07, 0.06, 0.05, 0.04]
    forecast = dcf.project_free_cash_flows(800.0, growth_rates, 0.12, 0.30, 0.04, 0.05, 0.10)
    check_list("revenue", forecast["revenue"].tolist(),
               [864.0, 924.48, 979.949, 1028.946, 1070.104], 0.0005)
    check_list("EBIT", forecast["ebit"].tolist(),
               [103.680, 110.938, 117.594, 123.474, 128.412], 0.0006)
    check_list("NOPAT", forecast["nopat"].tolist(),
               [72.576, 77.656, 82.316, 86.431, 89.889], 0.0006)
    check_list("D&A", forecast["da"].tolist(), [34.560, 36.979, 39.198, 41.158, 42.804], 0.0006)
    check_list("capex", forecast["capex"].tolist(),
               [43.200, 46.224, 48.997, 51.447, 53.505], 0.0006)
    check_list("change in NWC", forecast["change_in_nwc"].tolist(),
               [6.400, 6.048, 5.547, 4.900, 4.116], 0.0006)
    check_list("FCFF", forecast["fcff"].tolist(),
               [57.536, 62.364, 66.969, 71.242, 75.072], 0.0006)

    cost_of_equity = dcf.cost_of_equity(0.04, 1.1, 0.06)
    wacc_value = dcf.wacc(cost_of_equity, 0.06, 0.30, 0.75)
    check_close("cost of equity", cost_of_equity, 0.106, 1e-12)
    check_close("after-tax cost of debt", 0.06 * (1 - 0.30), 0.042, 1e-12)
    check_close("WACC", wacc_value, 0.09, 1e-12)
    years = np.arange(1, 6)
    discount_factors = 1 / (1 + wacc_value) ** years
    check_list("discount factors", discount_factors.tolist(),
               [0.917431, 0.841680, 0.772183, 0.708425, 0.649931], 0.0000006)
    check_list("PV of FCFF", (forecast["fcff"].to_numpy() * discount_factors).tolist(),
               [52.785, 52.490, 51.713, 50.470, 48.792], 0.0006)

    result = dcf.dcf_valuation(forecast["fcff"], wacc_value, 0.025, 300.0, 200.0)
    check_close("sum of PV", result["pv_cash_flows"], 256.249, 0.0006)
    check_close("present_value agrees", dcf.present_value(forecast["fcff"], wacc_value),
                result["pv_cash_flows"], 1e-9)
    check_close("terminal value", result["terminal_value"], 1183.826, 0.0006)
    check_close("PV of terminal value", result["pv_terminal_value"], 769.406, 0.0006)
    check_close("terminal share %", result["terminal_share"] * 100, 75.0, 0.05)
    check_close("enterprise value", result["enterprise_value"], 1025.655, 0.0006)
    check_close("equity value", result["equity_value"], 725.655, 0.0006)
    check_close("value per share", result["value_per_share"], 3.6283, 0.00005)
    check_close("value / price - 1, %", (result["value_per_share"] / 3.30 - 1) * 100, 9.9, 0.05)

    wacc_values = [0.080, 0.085, 0.090, 0.095, 0.100]
    growth_values = [0.015, 0.020, 0.025, 0.030, 0.035]
    table = dcf.sensitivity_table(forecast["fcff"], wacc_values, growth_values, 300.0, 200.0)
    expected_rows = [
        [3.81, 4.16, 4.58, 5.08, 5.69],
        [3.42, 3.72, 4.06, 4.47, 4.97],
        [3.08, 3.34, 3.63, 3.97, 4.37],
        [2.79, 3.01, 3.26, 3.54, 3.88],
        [2.53, 2.72, 2.93, 3.18, 3.46],
    ]
    for row in range(5):
        check_list(f"sensitivity row WACC {wacc_values[row]}", table.iloc[row].tolist(),
                   expected_rows[row], 0.005)
    check_close("sensitivity corner (8.0%, 1.5%)", table.iloc[0, 0], 3.8060, 0.00005)
    check_close("sensitivity corner (10.0%, 3.5%)", table.iloc[4, 4], 3.4583, 0.00005)
    check_close("level perpetuity",
                dcf.sensitivity_table([100.0] * 5, [0.10], [0.0], 0.0, 1.0).iloc[0, 0],
                1000.0, 1e-9)

    growth_grid = np.linspace(0.01, 0.03, 201)
    values = []
    for growth in growth_grid:
        values.append(dcf.dcf_valuation(forecast["fcff"], wacc_value, growth, 300.0,
                                        200.0)["value_per_share"])
    implied_growth = growth_grid[np.abs(np.array(values) - 3.30).argmin()]
    check_close("terminal growth implied by the price, %", implied_growth * 100, 1.93, 0.005)
    higher_growth_value = dcf.terminal_value(forecast["fcff"].iloc[-1], wacc_value, 0.035)
    check_close("terminal value at g = 3.5%", higher_growth_value, 1412.72, 0.005)
    check_close("its rise on the base case, %",
                (higher_growth_value / result["terminal_value"] - 1) * 100, 19, 0.5)

    company = market_data.load_fictional_company()
    check_equal("company name", company["name"], "Kurrajong Logistics Limited")
    check_equal("company code", company["code"], "KJL")
    check_close("net income FY2026", company["net_income_fy2026_m"], 54.6, 1e-9)
    check_close("net income FY2027 forecast", company["net_income_fy2027_forecast_m"],
                59.976, 1e-9)
    check_close("net income FY2027 from EBIT",
                (forecast["ebit"].iloc[0] - 18.0) * (1 - 0.30), 59.976, 1e-9)
    shares = company["shares_outstanding_m"]
    price = company["share_price"]
    eps_trailing = ratios.calculate_eps(company["net_income_fy2026_m"], shares)
    eps_forward = ratios.calculate_eps(company["net_income_fy2027_forecast_m"], shares)
    check_close("EPS FY2026", eps_trailing, 0.273, 1e-9)
    check_close("EPS FY2027 forecast", eps_forward, 0.2999, 0.00005)
    check_equal("trailing P/E", ratios.describe_pe(price, eps_trailing), "12.1x")
    check_equal("forward P/E", ratios.describe_pe(price, eps_forward), "11.0x")
    dividend_dates = []
    dividend_amounts = []
    for payment in company["dividends"]:
        dividend_dates.append(pd.Timestamp(payment["date"]))
        dividend_amounts.append(payment["dividend"])
    dividends = pd.Series(dividend_amounts, index=pd.DatetimeIndex(dividend_dates))
    trailing = ratios.calculate_trailing_dividends(dividends, company["as_at"])
    check_close("trailing dividends", trailing, 0.15, 1e-9)
    check_close("trailing yield %", ratios.calculate_dividend_yield(trailing, price) * 100,
                4.55, 0.005)
    check_close("expected dividends", company["expected_dps_next_12m"], 0.16, 1e-9)
    average_assets = (company["total_assets_fy2025_m"] + company["total_assets_fy2026_m"]) / 2
    check_close("average assets", average_assets, 1200.0, 1e-9)
    check_close("ROA %", ratios.calculate_roa(company["net_income_fy2026_m"],
                                              average_assets) * 100, 4.55, 0.005)
    check_close("ROE %", ratios.calculate_roe(company["net_income_fy2026_m"],
                                              company["equity_fy2026_m"]) * 100, 8.81, 0.005)
    market_cap = ratios.calculate_market_cap(price, shares)
    enterprise_value = ratios.calculate_enterprise_value(market_cap,
                                                         company["net_debt_fy2026_m"])
    check_close("market capitalisation", market_cap, 660.0, 1e-9)
    check_close("enterprise value on market value", enterprise_value, 960.0, 1e-9)
    check_close("EV / EBIT", enterprise_value / company["ebit_fy2026_m"], 10.0, 1e-9)

    unrounded_target = dcf.target_price(result["value_per_share"], cost_of_equity, 0.16)
    check_close("12-month target before rounding", unrounded_target, 3.8529, 0.00005)
    # A price target is published to the cent, and the returns quoted in the notebooks are
    # computed from the rounded target (unrounded they would be 16.8% and 21.6%).
    target = round(unrounded_target, 2)
    check_close("12-month target", target, 3.85, 1e-9)
    check_close("implied price return %", (target / price - 1) * 100, 16.7, 0.05)
    check_close("expected dividend yield %", 0.16 / price * 100, 4.8, 0.05)
    total_return = dcf.implied_total_return(target, price, 0.16)
    check_close("implied total return %", total_return * 100, 21.5, 0.05)
    check_equal("rating", dcf.rating_from_return(total_return), "Buy")

    kurrajong = market_data.load_fictional_prices()
    check_equal("Kurrajong price rows", len(kurrajong), 759)
    check_equal("Kurrajong first date", day(kurrajong.index[0]), "2023-07-03")
    check_equal("Kurrajong last date", day(kurrajong.index[-1]), "2026-06-30")
    check_close("Kurrajong first close", kurrajong.iloc[0], 1.792, 1e-9)
    check_close("Kurrajong last close", kurrajong.iloc[-1], 3.300, 1e-9)
    check_close("Kurrajong price change %", (kurrajong.iloc[-1] / kurrajong.iloc[0] - 1) * 100,
                84.2, 0.05)
    index = market_data.load_prices(["^AXJO"], start="2023-07-03", end="2026-06-30")["^AXJO"]
    index = index.dropna()
    check_equal("index dates equal Kurrajong dates", bool(index.index.equals(kurrajong.index)),
                True)
    check_close("index change over the same dates, %", (index.iloc[-1] / index.iloc[0] - 1) * 100,
                21.2, 0.05)
    check_close("index rebased to the first share price, last value",
                index.iloc[-1] / index.iloc[0] * kurrajong.iloc[0], 2.171, 0.0005)
    last_year = kurrajong.loc["2025-07-01":"2026-06-30"]
    check_close("52-week low", last_year.min(), 2.559, 1e-9)
    check_close("52-week high", last_year.max(), 3.413, 1e-9)

    targets = market_data.load_price_targets()
    check_equal("target dates", [day(date) for date in targets.index],
                ["2023-08-25", "2024-02-23", "2024-08-23", "2025-02-21", "2025-08-22",
                 "2026-02-20"])
    check_list("target prices", targets["target_price"].tolist(),
               [2.12, 2.10, 2.94, 2.44, 3.20, 3.87], 1e-9)
    check_equal("target ratings", targets["rating"].tolist(),
                ["Buy", "Hold", "Buy", "Hold", "Buy", "Buy"])

    # Figures quoted in the notebook 3 exercises (section 4.3)
    with_lease = dcf.dcf_valuation(forecast["fcff"], wacc_value, 0.025, 360.0, 200.0)
    check_close("value per share with a A$60m lease liability", with_lease["value_per_share"],
                3.33, 0.005)
    mid_year_value = ((forecast["fcff"].to_numpy() / (1 + wacc_value) ** (years - 0.5)).sum()
                      + result["terminal_value"] / (1 + wacc_value) ** 4.5)
    check_close("mid-year enterprise value", mid_year_value, 1070.82, 0.005)
    check_close("mid-year value is the base case times 1.09 ** 0.5", mid_year_value,
                result["enterprise_value"] * (1 + wacc_value) ** 0.5, 1e-9)


def check_workbook():
    """The cached values in data/kurrajong_dcf.xlsx agree with dcf.py (sections 3.5 and 3.6)."""
    path = os.path.join(market_data.DATA_DIR, "kurrajong_dcf.xlsx")
    check_equal("sheet names", pd.ExcelFile(path).sheet_names,
                ["Inputs", "DCF", "Valuation", "Sensitivity"])
    inputs_sheet = pd.read_excel(path, sheet_name="Inputs", header=3, index_col=0)
    dcf_sheet = pd.read_excel(path, sheet_name="DCF", header=3, index_col=0)
    valuation_sheet = pd.read_excel(path, sheet_name="Valuation", header=3, index_col=0)
    sensitivity_sheet = pd.read_excel(path, sheet_name="Sensitivity", header=3, index_col=0)

    expected_inputs = {
        "Revenue FY2026": 800.0, "EBIT margin": 0.12, "Tax rate": 0.30,
        "D&A (% of revenue)": 0.04, "Capex (% of revenue)": 0.05,
        "NWC (% of change in revenue)": 0.10, "Risk-free rate": 0.04, "Equity beta": 1.1,
        "Equity risk premium": 0.06, "Cost of equity": 0.106, "Pre-tax cost of debt": 0.06,
        "Weight of equity": 0.75, "Weight of debt": 0.25, "WACC": 0.09,
        "Terminal growth": 0.025, "Net debt": 300.0, "Shares outstanding (millions)": 200.0,
        "Share price (A$)": 3.30,
    }
    check_equal("Inputs labels", list(inputs_sheet.index), list(expected_inputs))
    for label in expected_inputs:
        check_close(f"Inputs: {label}", inputs_sheet.loc[label, "Value"],
                    expected_inputs[label], 1e-12)

    check_equal("DCF columns", list(dcf_sheet.columns),
                ["FY2026A", "FY2027F", "FY2028F", "FY2029F", "FY2030F", "FY2031F"])
    check_equal("DCF rows", list(dcf_sheet.index),
                ["Revenue growth", "Revenue", "EBIT", "Tax on EBIT", "NOPAT",
                 "Depreciation and amortisation", "Capital expenditure",
                 "Change in net working capital", "Free cash flow to firm", "Year (t)",
                 "Discount factor", "PV of FCFF"])
    growth_rates = dcf_sheet.loc["Revenue growth"].iloc[1:].astype(float).tolist()
    forecast = dcf.project_free_cash_flows(
        inputs_sheet.loc["Revenue FY2026", "Value"], growth_rates,
        inputs_sheet.loc["EBIT margin", "Value"], inputs_sheet.loc["Tax rate", "Value"],
        inputs_sheet.loc["D&A (% of revenue)", "Value"],
        inputs_sheet.loc["Capex (% of revenue)", "Value"],
        inputs_sheet.loc["NWC (% of change in revenue)", "Value"])
    check_equal("FCFF is empty for FY2026A",
                bool(pd.isna(dcf_sheet.loc["Free cash flow to firm", "FY2026A"])), True)
    check_list("workbook FCFF against dcf.py",
               dcf_sheet.loc["Free cash flow to firm"].iloc[1:].astype(float).tolist(),
               forecast["fcff"].tolist(), 1e-9)
    check_list("workbook EBIT / revenue",
               (dcf_sheet.loc["EBIT"].iloc[1:].astype(float)
                / dcf_sheet.loc["Revenue"].iloc[1:].astype(float)).tolist(), [0.12] * 5, 1e-12)

    result = dcf.dcf_valuation(forecast["fcff"], inputs_sheet.loc["WACC", "Value"],
                               inputs_sheet.loc["Terminal growth", "Value"],
                               inputs_sheet.loc["Net debt", "Value"],
                               inputs_sheet.loc["Shares outstanding (millions)", "Value"])
    check_equal("Valuation rows", list(valuation_sheet.index),
                ["Sum of PV of FCFF", "Terminal value at FY2031", "PV of terminal value",
                 "Enterprise value", "Net debt", "Equity value",
                 "Shares outstanding (millions)", "Value per share (A$)",
                 "Terminal value share of enterprise value", "Share price (A$)",
                 "Value per share / share price - 1"])
    check_close("workbook value per share is 3.6283",
                valuation_sheet.loc["Value per share (A$)", "Value"], 3.6283, 0.00005)
    pairs = [
        ("Sum of PV of FCFF", "pv_cash_flows"),
        ("Terminal value at FY2031", "terminal_value"),
        ("PV of terminal value", "pv_terminal_value"),
        ("Enterprise value", "enterprise_value"),
        ("Equity value", "equity_value"),
        ("Value per share (A$)", "value_per_share"),
        ("Terminal value share of enterprise value", "terminal_share"),
    ]
    for pair in pairs:
        check_close(f"workbook {pair[0]} against dcf.py", valuation_sheet.loc[pair[0], "Value"],
                    result[pair[1]], 1e-9)

    check_equal("Sensitivity heading", sensitivity_sheet.index.name, "WACC \\ terminal growth")
    wacc_values = [float(value) for value in sensitivity_sheet.index]
    growth_values = [float(value) for value in sensitivity_sheet.columns]
    check_list("Sensitivity WACC values", wacc_values, [0.080, 0.085, 0.090, 0.095, 0.100], 1e-12)
    check_list("Sensitivity growth values", growth_values,
               [0.015, 0.020, 0.025, 0.030, 0.035], 1e-12)
    table = dcf.sensitivity_table(forecast["fcff"], wacc_values, growth_values, 300.0, 200.0)
    check_close("workbook sensitivity grid against dcf.py",
                float(np.abs(sensitivity_sheet.to_numpy(dtype=float) - table.to_numpy()).max()),
                0.0, 1e-9)

    formulas = openpyxl.load_workbook(path)["Valuation"]["B6"].value
    cached = openpyxl.load_workbook(path, data_only=True)["Valuation"]["B6"].value
    check_equal("Valuation!B6 holds a formula", str(formulas).startswith("="), True)
    check_close("Valuation!B6 cached value", cached, 1183.83, 0.005)


def check_commentary():
    """The commentary file quotes the same figures as the valuation."""
    path = os.path.join(market_data.DATA_DIR, "kurrajong_commentary.txt")
    with open(path) as file:
        text = file.read()
    check_equal("commentary is plain ASCII", text.isascii(), True)
    for phrase in ["A$3.85", "A$3.63", "9.0% WACC", "2.5% terminal growth", "75%",
                   "A$2.53 to A$5.69", "fictional company"]:
        check_equal(f"commentary mentions {phrase}", phrase in text, True)


def main():
    """Run every check and raise AssertionError if any failed."""
    check_real_data()
    check_fictional_company()
    check_workbook()
    check_commentary()
    for failure in failures:
        print("FAILED  " + failure)
    assert len(failures) == 0, f"{len(failures)} of {check_count} checks failed"
    print(f"All {check_count} checks passed.")


if __name__ == "__main__":
    main()
