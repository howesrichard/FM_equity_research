"""The finished Kurrajong report content in one call. Used in notebook 6, section 3, and in the lab.

A research report needs about twenty pieces: a rating, a price target, tables, a chart, text,
sources. This module gathers them for the fictional company Kurrajong Logistics Limited and
returns them in one dictionary, which `report_tools.build_report` lays out as a two-page PDF:

    from kurrajong_report import build_kurrajong_content
    from report_tools import build_report

    content = build_kurrajong_content("output/kjl_price_chart.png")
    build_report(content, "output/KJL_report.pdf")

Part B of notebook 6 builds the same dictionary one step at a time and explains each step.
"""

import os

import pandas as pd

import dcf
import market_data
import ratios
import report_tools


def build_kurrajong_content(chart_path):
    """Return the report content for Kurrajong Logistics Limited, saving the chart on the way.

    chart_path: where to save the price chart, for example "output/kjl_price_chart.png". The
    folder must exist.

    Returns a dictionary of 21 pieces. The function works in three stages: it loads the files
    in `data/`, calculates with `dcf.py` and `ratios.py`, and only then turns the numbers into
    text tables. To change the report, change a copy of the dictionary: `content.copy()`.
    """
    company = market_data.load_fictional_company()
    prices = market_data.load_fictional_prices()
    index = market_data.load_prices(["^AXJO"], start="2023-07-03", end="2026-06-30")["^AXJO"]
    targets = market_data.load_price_targets()
    workbook = os.path.join(market_data.DATA_DIR, "kurrajong_dcf.xlsx")
    inputs_sheet = pd.read_excel(workbook, sheet_name="Inputs", header=3, index_col=0)
    dcf_sheet = pd.read_excel(workbook, sheet_name="DCF", header=3, index_col=0)
    valuation_sheet = pd.read_excel(workbook, sheet_name="Valuation", header=3, index_col=0)
    sensitivity_sheet = pd.read_excel(workbook, sheet_name="Sensitivity", header=3, index_col=0)

    price = company["share_price"]
    shares = company["shares_outstanding_m"]
    value_per_share = valuation_sheet.loc["Value per share (A$)", "Value"]
    cost_of_equity = inputs_sheet.loc["Cost of equity", "Value"]
    expected_dps = company["expected_dps_next_12m"]
    target = round(dcf.target_price(value_per_share, cost_of_equity, expected_dps), 2)
    total_return = dcf.implied_total_return(target, price, expected_dps)
    rating = dcf.rating_from_return(total_return)

    eps_trailing = ratios.calculate_eps(company["net_income_fy2026_m"], shares)
    eps_forward = ratios.calculate_eps(company["net_income_fy2027_forecast_m"], shares)
    market_cap = ratios.calculate_market_cap(price, shares)
    enterprise_value = ratios.calculate_enterprise_value(market_cap, company["net_debt_fy2026_m"])
    trailing_dividends = company["dividends"][0]["dividend"] + company["dividends"][1]["dividend"]
    last_year = prices.loc["2025-07-01":"2026-06-30"]
    return_on_equity = ratios.calculate_roe(company["net_income_fy2026_m"],
                                            company["equity_fy2026_m"])
    key_data = pd.DataFrame({"As at 30 June 2026": [
        f"A${price:.2f}",
        f"A${market_cap:,.0f}m",
        f"A${enterprise_value:,.0f}m",
        ratios.describe_pe(price, eps_trailing),
        ratios.describe_pe(price, eps_forward),
        f"{ratios.calculate_dividend_yield(trailing_dividends, price):.1%}",
        f"{return_on_equity:.1%}",
        f"A${last_year.min():.2f} to A${last_year.max():.2f}",
    ]}, index=["Share price", "Market capitalisation", "Enterprise value",
               "P/E, FY2026 (trailing)", "P/E, FY2027 forecast (forward)",
               "Dividend yield (trailing 12 months)", "Return on equity, FY2026",
               "52-week closing range"])

    forecast = report_tools.format_numbers(
        dcf_sheet.loc[["Revenue", "EBIT", "NOPAT", "Free cash flow to firm"]], decimals=1)
    forecast.index.name = "A$ million"
    valuation = report_tools.format_numbers(
        valuation_sheet.loc[["Sum of PV of FCFF", "PV of terminal value", "Enterprise value",
                             "Net debt", "Equity value"], ["Value"]], decimals=1)
    valuation.loc["Value per share (A$)", "Value"] = f"{value_per_share:.2f}"
    valuation.index.name = "A$ million unless stated"
    sensitivity = report_tools.format_numbers(sensitivity_sheet, decimals=2)
    sensitivity.index = [f"{value:.1%}" for value in sensitivity_sheet.index]
    sensitivity.columns = [f"{value:.1%}" for value in sensitivity_sheet.columns]
    sensitivity.index.name = "WACC \\ growth"

    constituents = market_data.load_asx200_constituents()
    sector_counts = constituents.groupby("Sector")["Code"].count().sort_values(ascending=False)
    sector_table = sector_counts.to_frame("Companies").astype(str)
    sector_table.index.name = "S&P/ASX 200 sector"

    with open(os.path.join(market_data.DATA_DIR, "kurrajong_commentary.txt")) as file:
        lines = [line.strip() for line in file.read().split("\n") if line.strip() != ""]
    investment_view = lines[2].replace("Investment view: ", "")
    thesis = lines[3].replace("Thesis. ", "").split(". ")
    valuation_text = lines[4].replace("Valuation. ", "")
    risks = lines[5].replace("Key risks. ", "").rstrip(".").split(", ")

    report_tools.save_price_chart(
        prices, index, targets=targets["target_price"], path=chart_path,
        title="Kurrajong Logistics (fictional): share price, S&P/ASX 200 rebased, "
              "and past price targets. Price return.")

    return {
        "company_name": company["name"],
        "code": company["code"],
        "company_note": "fictional company",
        "as_at": "30 June 2026",
        "rating": rating,
        "rating_definition": "Rating scale (illustrative): Buy if the implied 12-month total "
                             "return is above 15%, Sell if it is below 0%, otherwise Hold.",
        "share_price": price,
        "target_price": target,
        "implied_total_return": total_return,
        "thesis": thesis,
        "commentary": investment_view + "\n" + valuation_text,
        "risks": risks,
        "key_data": key_data,
        "forecast": forecast,
        "valuation": valuation,
        "sensitivity": sensitivity,
        "sector_table": sector_table,
        "sector_table_source": "Source: Wikipedia, \"S&P/ASX 200\", retrieved 23 December 2026. "
                               "Not the index provider's list.",
        "chart_path": chart_path,
        "sources": [
            "Company figures, share prices and price targets: fictional, written for this "
            "course (data/kurrajong_*).",
            "S&P/ASX 200 closes (^AXJO): Yahoo Finance through yfinance, retrieved "
            "23 December 2026.",
        ],
        "holdings_statement": "The authors do not hold securities in the company discussed.",
    }
