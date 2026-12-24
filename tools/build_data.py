"""Build every file in data/ for FM_equity_research (maintainers only; students never run this).

Run from the repository root:   python3 tools/build_data.py [--fictional-only]
Needs: pandas, numpy, yfinance, requests, lxml, xlsxwriter (xlsxwriter is a maintainer-only dependency).
Real-market files are a dated snapshot from Yahoo Finance and Wikipedia; rerunning changes them,
and then every number quoted in the notebooks must be re-checked (see data/README.md).
"""
import io
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path("data")
START, END = "2016-12-01", "2026-12-23"          # END is exclusive
TICKERS = ["BHP.AX", "CBA.AX", "^AXJO"]
USER_AGENT = "FM-equity-research-teaching/1.0 (university course notebook; one request)"
INFO_KEYS = ["longName", "sector", "industry", "currency", "financialCurrency", "sharesOutstanding",
             "marketCap", "currentPrice", "trailingEps", "forwardEps", "trailingPE", "forwardPE",
             "dividendRate", "dividendYield", "trailingAnnualDividendRate", "trailingAnnualDividendYield",
             "lastDividendValue", "beta", "fiftyTwoWeekLow", "fiftyTwoWeekHigh", "bookValue",
             "enterpriseValue", "targetMeanPrice", "recommendationMean", "recommendationKey",
             "numberOfAnalystOpinions"]

# ---- fictional company: every number here is illustrative -------------------------------------
K = dict(name="Kurrajong Logistics Limited", code="KJL", currency="AUD", fiscal_year_end="2026-06-30",
         revenue_fy2026=800.0, growth=[0.08, 0.07, 0.06, 0.05, 0.04], ebit_margin=0.12, tax_rate=0.30,
         da_pct=0.04, capex_pct=0.05, nwc_pct=0.10, risk_free_rate=0.04, beta=1.1, equity_risk_premium=0.06,
         pre_tax_cost_of_debt=0.06, weight_equity=0.75, terminal_growth=0.025, net_debt=300.0,
         shares_outstanding=200.0, share_price=3.30)
WACC_GRID = [0.080, 0.085, 0.090, 0.095, 0.100]
G_GRID = [0.015, 0.020, 0.025, 0.030, 0.035]


def real_market_files():
    import requests
    import yfinance as yf
    raw = yf.download(TICKERS, start=START, end=END, auto_adjust=False, progress=False)
    for field, name in [("Close", "prices_close.csv"), ("Adj Close", "prices_adj_close.csv")]:
        out = raw[field][TICKERS].round(4)
        out.index.name = "Date"
        out.to_csv(DATA / name)
    fx = yf.download("AUDUSD=X", start=START, end=END, auto_adjust=False, progress=False, multi_level_index=False)
    fx[["Close"]].rename(columns={"Close": "AUDUSD"}).round(5).rename_axis("Date").to_csv(DATA / "audusd.csv")
    rows, info_out = [], {"retrieved": str(pd.Timestamp.today().date()), "source": "Yahoo Finance via yfinance"}
    for ticker in ["BHP.AX", "CBA.AX"]:
        t = yf.Ticker(ticker)
        div = t.dividends
        div.index = div.index.tz_localize(None).normalize()
        div = div[div.index >= START]
        rows += [{"Date": d.date(), "ticker": ticker, "dividend": round(v, 6)} for d, v in div.items()]
        stem = ticker.replace(".", "_")
        for attr, label in [("financials", "income"), ("balance_sheet", "balance"), ("cashflow", "cashflow")]:
            frame = getattr(t, attr).copy()
            frame.columns = [c.strftime("%Y-%m-%d") for c in frame.columns]
            frame.index.name = "item"
            frame.to_csv(DATA / f"{stem}_{label}.csv")
        info = t.info
        info_out[ticker] = {k: info.get(k) for k in INFO_KEYS}
    pd.DataFrame(rows).to_csv(DATA / "dividends.csv", index=False)
    (DATA / "company_info.json").write_text(json.dumps(info_out, indent=2) + "\n")
    url = "https://en.wikipedia.org/wiki/S%26P/ASX_200"
    html = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=30)
    html.raise_for_status()
    table = [t for t in pd.read_html(io.StringIO(html.text), match="Company") if {"Code", "Company"} <= set(t.columns)][0]
    table.to_csv(DATA / "asx200_constituents.csv", index=False)


def dcf_numbers():
    rev = [K["revenue_fy2026"]]
    for g in K["growth"]:
        rev.append(rev[-1] * (1 + g))
    rev = np.array(rev)
    ebit = rev * K["ebit_margin"]
    tax = ebit * K["tax_rate"]
    nopat = ebit - tax
    da = rev * K["da_pct"]
    capex = rev * K["capex_pct"]
    dnwc = np.r_[np.nan, np.diff(rev) * K["nwc_pct"]]
    fcff = nopat + da - capex - dnwc
    ke = K["risk_free_rate"] + K["beta"] * K["equity_risk_premium"]
    wd = 1 - K["weight_equity"]
    wacc = K["weight_equity"] * ke + wd * K["pre_tax_cost_of_debt"] * (1 - K["tax_rate"])
    t = np.arange(0, 6)
    df = 1 / (1 + wacc) ** t
    pv = fcff * df
    sum_pv = np.nansum(pv[1:])
    tv = fcff[-1] * (1 + K["terminal_growth"]) / (wacc - K["terminal_growth"])
    pv_tv = tv * df[-1]
    ev = sum_pv + pv_tv
    equity = ev - K["net_debt"]
    per_share = equity / K["shares_outstanding"]

    def ps(w, g):
        d = 1 / (1 + w) ** t[1:]
        return ((fcff[1:] * d).sum() + fcff[-1] * (1 + g) / (w - g) * d[-1] - K["net_debt"]) / K["shares_outstanding"]
    sens = [[ps(w, g) for g in G_GRID] for w in WACC_GRID]
    return dict(rev=rev, ebit=ebit, tax=tax, nopat=nopat, da=da, capex=capex, dnwc=dnwc, fcff=fcff, ke=ke, wd=wd,
                wacc=wacc, t=t, df=df, pv=pv, sum_pv=sum_pv, tv=tv, pv_tv=pv_tv, ev=ev, equity=equity,
                per_share=per_share, sens=sens)


def workbook(n):
    import xlsxwriter
    wb = xlsxwriter.Workbook(DATA / "kurrajong_dcf.xlsx")
    bold = wb.add_format({"bold": True}); pct = wb.add_format({"num_format": "0.0%"})
    num = wb.add_format({"num_format": "#,##0.0"}); dec = wb.add_format({"num_format": "0.0000"})
    money = wb.add_format({"num_format": "0.00"})
    title = "Kurrajong Logistics Limited (fictional company): discounted cash flow valuation"
    note = ("Illustrative numbers for teaching. A$ million unless stated. Valuation date 30 June 2026; "
            "cash flows fall on 30 June each year (end-of-year convention).")

    def head(ws, cols):
        ws.write("A1", title, bold); ws.write("A2", note)
        for j, c in enumerate(cols):
            ws.write(3, j, c, bold)
        ws.set_column(0, 0, 38); ws.set_column(1, 7, 13)

    ws = wb.add_worksheet("Inputs"); head(ws, ["Input", "Value", "Note"])
    inputs = [("Revenue FY2026", K["revenue_fy2026"], num, "A$ million, last reported year"),
              ("EBIT margin", K["ebit_margin"], pct, "EBIT / revenue, held constant"),
              ("Tax rate", K["tax_rate"], pct, "Australian company tax rate"),
              ("D&A (% of revenue)", K["da_pct"], pct, ""),
              ("Capex (% of revenue)", K["capex_pct"], pct, ""),
              ("NWC (% of change in revenue)", K["nwc_pct"], pct, "increase in net working capital"),
              ("Risk-free rate", K["risk_free_rate"], pct, "illustrative"),
              ("Equity beta", K["beta"], money, "illustrative"),
              ("Equity risk premium", K["equity_risk_premium"], pct, "illustrative"),
              ("Cost of equity", ("=B11+B12*B13", n["ke"]), pct, "risk-free rate + beta x equity risk premium"),
              ("Pre-tax cost of debt", K["pre_tax_cost_of_debt"], pct, "illustrative"),
              ("Weight of equity", K["weight_equity"], pct, "target E / (D + E)"),
              ("Weight of debt", ("=1-B16", n["wd"]), pct, ""),
              ("WACC", ("=B16*B14+B17*B15*(1-B7)", n["wacc"]), pct, "after-tax weighted average cost of capital"),
              ("Terminal growth", K["terminal_growth"], pct, "must be below WACC"),
              ("Net debt", K["net_debt"], num, "A$ million at 30 June 2026"),
              ("Shares outstanding (millions)", K["shares_outstanding"], num, "diluted"),
              ("Share price (A$)", K["share_price"], money, "close on 30 June 2026")]
    for i, (label, value, fmt, why) in enumerate(inputs):
        r = 4 + i
        ws.write(r, 0, label)
        if isinstance(value, tuple):
            ws.write_formula(r, 1, value[0], fmt, value[1])
        else:
            ws.write_number(r, 1, value, fmt)
        ws.write(r, 2, why)
    ws.set_column(2, 2, 44)

    ws = wb.add_worksheet("DCF")
    years = ["FY2026A"] + [f"FY{y}F" for y in range(2027, 2032)]
    head(ws, ["Item"] + years)
    L = "BCDEFG"
    rows = [("Revenue growth", pct, [None] + K["growth"], None),
            ("Revenue", num, n["rev"], lambda c, p: "=Inputs!$B$5" if p is None else f"={p}6*(1+{c}5)"),
            ("EBIT", num, n["ebit"], lambda c, p: f"={c}6*Inputs!$B$6"),
            ("Tax on EBIT", num, n["tax"], lambda c, p: f"={c}7*Inputs!$B$7"),
            ("NOPAT", num, n["nopat"], lambda c, p: f"={c}7-{c}8"),
            ("Depreciation and amortisation", num, n["da"], lambda c, p: f"={c}6*Inputs!$B$8"),
            ("Capital expenditure", num, n["capex"], lambda c, p: f"={c}6*Inputs!$B$9"),
            ("Change in net working capital", num, n["dnwc"], lambda c, p: None if p is None else f"=({c}6-{p}6)*Inputs!$B$10"),
            ("Free cash flow to firm", num, n["fcff"], lambda c, p: None if p is None else f"={c}9+{c}10-{c}11-{c}12"),
            ("Year (t)", None, n["t"], None),
            ("Discount factor", dec, n["df"], lambda c, p: None if p is None else f"=1/(1+Inputs!$B$18)^{c}14"),
            ("PV of FCFF", num, n["pv"], lambda c, p: None if p is None else f"={c}13*{c}15")]
    for i, (label, fmt, values, formula) in enumerate(rows):
        r = 4 + i
        ws.write(r, 0, label)
        for j, c in enumerate(L):
            v = values[j]
            if v is None or (isinstance(v, float) and np.isnan(v)):
                continue
            f = formula(c, L[j - 1] if j else None) if formula else None
            if f:
                ws.write_formula(r, 1 + j, f, fmt, float(v))
            elif label == "Year (t)":
                if j:
                    ws.write_number(r, 1 + j, int(v))
            else:
                ws.write_number(r, 1 + j, float(v), fmt)

    ws = wb.add_worksheet("Valuation"); head(ws, ["Item", "Value"])
    val = [("Sum of PV of FCFF", "=SUM(DCF!C16:G16)", n["sum_pv"], num),
           ("Terminal value at FY2031", "=DCF!G13*(1+Inputs!B19)/(Inputs!B18-Inputs!B19)", n["tv"], num),
           ("PV of terminal value", "=B6*DCF!G15", n["pv_tv"], num),
           ("Enterprise value", "=B5+B7", n["ev"], num),
           ("Net debt", "=Inputs!B20", K["net_debt"], num),
           ("Equity value", "=B8-B9", n["equity"], num),
           ("Shares outstanding (millions)", "=Inputs!B21", K["shares_outstanding"], num),
           ("Value per share (A$)", "=B10/B11", n["per_share"], money),
           ("Terminal value share of enterprise value", "=B7/B8", n["pv_tv"] / n["ev"], pct),
           ("Share price (A$)", "=Inputs!B22", K["share_price"], money),
           ("Value per share / share price - 1", "=B12/B14-1", n["per_share"] / K["share_price"] - 1, pct)]
    for i, (label, f, v, fmt) in enumerate(val):
        ws.write(4 + i, 0, label); ws.write_formula(4 + i, 1, f, fmt, float(v))
    ws.set_column(0, 0, 42)

    ws = wb.add_worksheet("Sensitivity"); head(ws, ["WACC \\ terminal growth"] + G_GRID)
    for j, g in enumerate(G_GRID):
        ws.write_number(3, 1 + j, g, pct)
    for i, w in enumerate(WACC_GRID):
        r = 4 + i
        ws.write_number(r, 0, w, pct)
        for j, c in enumerate("BCDEF"):
            f = (f"=(SUMPRODUCT(DCF!$C$13:$G$13/(1+$A{r+1})^DCF!$C$14:$G$14)"
                 f"+DCF!$G$13*(1+{c}$4)/($A{r+1}-{c}$4)/(1+$A{r+1})^5-Inputs!$B$20)/Inputs!$B$21")
            ws.write_formula(r, 1 + j, f, money, float(n["sens"][i][j]))
    wb.close()


def fictional_files():
    n = dcf_numbers()
    workbook(n)
    index = pd.read_csv(DATA / "prices_close.csv", index_col="Date", parse_dates=True)["^AXJO"].dropna()
    index = index.loc["2023-07-03":"2026-06-30"]
    rng = np.random.default_rng(2027)
    r = 1.1 * index.pct_change().fillna(0.0).to_numpy() + rng.normal(0.0001, 0.011, len(index))
    r[0] = 0.0
    path = np.cumprod(1 + r)
    close = (path / path[-1] * K["share_price"]).round(3)
    prices = pd.DataFrame({"KJL": close}, index=index.index); prices.index.name = "Date"
    prices.to_csv(DATA / "kurrajong_prices.csv")
    dates = ["2023-08-25", "2024-02-23", "2024-08-23", "2025-02-21", "2025-08-22", "2026-02-20"]
    factors = [1.22, 1.08, 1.18, 0.97, 1.12, 1.20]
    rows = []
    for d, f in zip(dates, factors):
        p = prices["KJL"].asof(pd.Timestamp(d))
        target = round(p * f, 2)
        ret = target / p - 1 + 0.045
        rows.append({"date": d, "target_price": target, "rating": "Buy" if ret > 0.15 else ("Hold" if ret >= 0 else "Sell")})
    pd.DataFrame(rows).to_csv(DATA / "kurrajong_price_targets.csv", index=False, float_format="%.2f")
    ebit26 = n["ebit"][0]; interest = K["net_debt"] * K["pre_tax_cost_of_debt"]
    npat26 = (ebit26 - interest) * (1 - K["tax_rate"]); npat27 = (n["ebit"][1] - interest) * (1 - K["tax_rate"])
    company = {"note": "Fictional company. Every number is illustrative and was invented for teaching.",
               "name": K["name"], "code": K["code"], "sector": "Industrials", "currency": "AUD", "financial_currency": "AUD",
               "fiscal_year_end": K["fiscal_year_end"], "as_at": "2026-06-30", "share_price": K["share_price"],
               "shares_outstanding_m": K["shares_outstanding"], "revenue_fy2026_m": K["revenue_fy2026"],
               "ebit_fy2026_m": round(ebit26, 3), "net_income_fy2026_m": round(npat26, 3),
               "net_income_fy2027_forecast_m": round(npat27, 3), "total_assets_fy2025_m": 1150.0,
               "total_assets_fy2026_m": 1250.0, "equity_fy2026_m": 620.0, "net_debt_fy2026_m": K["net_debt"],
               "dividends": [{"date": "2025-09-18", "dividend": 0.08}, {"date": "2026-03-19", "dividend": 0.07}],
               "expected_dps_next_12m": 0.16}
    (DATA / "kurrajong_company.json").write_text(json.dumps(company, indent=2) + "\n")
    out = {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in n.items()}
    print(json.dumps(out, indent=1, default=float))
    print(prices.describe().T, prices.head(2), prices.tail(2)); print(pd.DataFrame(rows))
    print("npat26", npat26, "eps26", npat26 / 200, "npat27", npat27, "eps27", npat27 / 200)


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    if "--fictional-only" not in sys.argv:
        real_market_files()
    fictional_files()
