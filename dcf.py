"""A small discounted cash flow (DCF) valuation. Taught in notebook 3; reused in 4 and 6.

Conventions: rates, margins and growth are decimals (0.09, not 9). Cash flows are end-of-year
amounts for years 1 to n after the valuation date, and discounting is once a year. Money is in
one currency throughout; with money in millions and shares in millions, a value per share is in
currency units.

A DCF built with these functions is internally consistent. Whether it is right depends on the
assumptions you put in, which the functions cannot check.
"""

import numpy as np
import pandas as pd


def cost_of_equity(risk_free_rate, beta, equity_risk_premium):
    """Cost of equity from the capital asset pricing model.

    Parameters
    ----------
    risk_free_rate : float
        Annual risk-free rate, a decimal.
    beta : float
        Equity beta (a number near 1).
    equity_risk_premium : float
        Expected market return above the risk-free rate, a decimal.

    Returns
    -------
    float
        `risk_free_rate + beta * equity_risk_premium`, a decimal.
    """
    return risk_free_rate + beta * equity_risk_premium


def wacc(cost_of_equity, pre_tax_cost_of_debt, tax_rate, weight_equity):
    """Weighted average cost of capital, after tax.

    Parameters
    ----------
    cost_of_equity : float
        Annual cost of equity, a decimal.
    pre_tax_cost_of_debt : float
        Annual interest rate on debt before tax, a decimal.
    tax_rate : float
        Company tax rate, a decimal.
    weight_equity : float
        Equity as a share of debt plus equity, from 0 to 1. The weight of debt is the rest.

    Returns
    -------
    float
        `weight_equity * cost_of_equity
        + (1 - weight_equity) * pre_tax_cost_of_debt * (1 - tax_rate)`, a decimal.

    Raises
    ------
    ValueError
        If `weight_equity` is outside 0 to 1.
    """
    if weight_equity < 0 or weight_equity > 1:
        raise ValueError("weight_equity must be between 0 and 1")
    weight_debt = 1 - weight_equity
    return weight_equity * cost_of_equity + weight_debt * pre_tax_cost_of_debt * (1 - tax_rate)


def project_free_cash_flows(revenue, growth_rates, ebit_margin, tax_rate, da_pct, capex_pct,
                            nwc_pct):
    """Forecast free cash flow to the firm (FCFF) from a few ratios to revenue.

    Parameters
    ----------
    revenue : float
        Revenue of the last reported year (year 0), for example in A$ million.
    growth_rates : list of float
        Revenue growth for each forecast year, decimals. Its length is the number of years.
    ebit_margin : float
        EBIT divided by revenue, a decimal, held constant.
    tax_rate : float
        Tax rate applied to EBIT, a decimal.
    da_pct : float
        Depreciation and amortisation as a share of revenue, a decimal.
    capex_pct : float
        Capital expenditure as a share of revenue, a decimal.
    nwc_pct : float
        Increase in net working capital as a share of the change in revenue, a decimal.

    Returns
    -------
    pandas.DataFrame
        The index is named `year` and runs 1 to n. Columns, all in the units of `revenue`:
        `revenue`, `ebit`, `tax`, `nopat`, `da`, `capex`, `change_in_nwc`, `fcff`, where
        `nopat = ebit - tax`, `change_in_nwc = nwc_pct * (revenue_t - revenue_t-1)` and
        `fcff = nopat + da - capex - change_in_nwc`.

    Raises
    ------
    ValueError
        If `growth_rates` is empty.
    """
    growth_rates = list(growth_rates)
    if len(growth_rates) == 0:
        raise ValueError("growth_rates is empty; give one growth rate per forecast year")
    revenues = []
    previous_revenues = []
    last_revenue = revenue
    for growth in growth_rates:
        previous_revenues.append(last_revenue)
        last_revenue = last_revenue * (1 + growth)
        revenues.append(last_revenue)
    forecast = pd.DataFrame({"revenue": revenues},
                            index=pd.RangeIndex(1, len(revenues) + 1, name="year"))
    forecast["ebit"] = forecast["revenue"] * ebit_margin
    forecast["tax"] = forecast["ebit"] * tax_rate
    forecast["nopat"] = forecast["ebit"] - forecast["tax"]
    forecast["da"] = forecast["revenue"] * da_pct
    forecast["capex"] = forecast["revenue"] * capex_pct
    forecast["change_in_nwc"] = nwc_pct * (forecast["revenue"] - np.array(previous_revenues))
    forecast["fcff"] = (forecast["nopat"] + forecast["da"] - forecast["capex"]
                        - forecast["change_in_nwc"])
    return forecast


def present_value(cash_flows, rate):
    """Present value of end-of-year cash flows at one annual rate, compounded once a year.

    This is the week 2 version. Week 3 discounts continuously with a curve of rates.

    Parameters
    ----------
    cash_flows : list, numpy array or pandas.Series
        Amounts received at the end of years 1, 2, ..., n, in that order.
    rate : float
        Annual discount rate, a decimal.

    Returns
    -------
    float
        The sum of `cash_flow_t / (1 + rate) ** t` for t = 1 to n, in the units of the cash
        flows. 0.0 for an empty list.

    Raises
    ------
    ValueError
        If `rate` is -1 or lower.
    """
    if rate <= -1:
        raise ValueError("rate must be above -1")
    amounts = np.asarray(cash_flows, dtype=float)
    years = np.arange(1, len(amounts) + 1)
    return float((amounts / (1 + rate) ** years).sum())


def terminal_value(final_cash_flow, discount_rate, growth):
    """Gordon growth terminal value: the value of every cash flow after the forecast.

    Parameters
    ----------
    final_cash_flow : float
        The cash flow of the final forecast year.
    discount_rate : float
        Annual discount rate, a decimal.
    growth : float
        Growth of cash flows for ever after the forecast, a decimal. It must be below the
        discount rate.

    Returns
    -------
    float
        `final_cash_flow * (1 + growth) / (discount_rate - growth)`. This is a value at the
        end of the final forecast year, so it still has to be discounted to today.

    Raises
    ------
    ValueError
        If `growth` is equal to or above `discount_rate`.
    """
    if growth >= discount_rate:
        raise ValueError("terminal growth must be below the discount rate")
    return final_cash_flow * (1 + growth) / (discount_rate - growth)


def dcf_valuation(cash_flows, discount_rate, terminal_growth, net_debt, shares):
    """Value a company from forecast cash flows, a terminal value and its net debt.

    Parameters
    ----------
    cash_flows : list, numpy array or pandas.Series
        Free cash flow to the firm at the end of years 1 to n, for example in A$ million.
    discount_rate : float
        WACC, a decimal.
    terminal_growth : float
        Growth after year n, a decimal, below `discount_rate`.
    net_debt : float
        Debt less cash at the valuation date, in the units of the cash flows.
    shares : float
        Number of shares, in millions if the cash flows are in millions.

    Returns
    -------
    dict
        `pv_cash_flows` (present value of the forecast), `terminal_value` (at the end of year
        n), `pv_terminal_value`, `enterprise_value` (the two present values added),
        `equity_value` (enterprise value less net debt), `value_per_share` (equity value over
        shares) and `terminal_share` (present value of the terminal value over enterprise
        value, a decimal).

    Raises
    ------
    ValueError
        If `cash_flows` is empty, if `shares` is zero or negative, or if `terminal_growth` is
        not below `discount_rate`.
    """
    amounts = np.asarray(cash_flows, dtype=float)
    if len(amounts) == 0:
        raise ValueError("cash_flows is empty")
    if shares <= 0:
        raise ValueError("shares must be positive")
    pv_cash_flows = present_value(amounts, discount_rate)
    final_value = terminal_value(float(amounts[-1]), discount_rate, terminal_growth)
    pv_terminal_value = final_value / (1 + discount_rate) ** len(amounts)
    enterprise_value = pv_cash_flows + pv_terminal_value
    equity_value = enterprise_value - net_debt
    return {
        "pv_cash_flows": pv_cash_flows,
        "terminal_value": final_value,
        "pv_terminal_value": pv_terminal_value,
        "enterprise_value": enterprise_value,
        "equity_value": equity_value,
        "value_per_share": equity_value / shares,
        "terminal_share": pv_terminal_value / enterprise_value,
    }


def sensitivity_table(cash_flows, wacc_values, growth_values, net_debt, shares):
    """Value per share for a grid of discount rates and terminal growth rates.

    Parameters
    ----------
    cash_flows : list, numpy array or pandas.Series
        Free cash flow to the firm at the end of years 1 to n.
    wacc_values : list of float
        Discount rates, decimals. They become the rows.
    growth_values : list of float
        Terminal growth rates, decimals. They become the columns.
    net_debt : float
        Debt less cash, in the units of the cash flows.
    shares : float
        Number of shares, in millions if the cash flows are in millions.

    Returns
    -------
    pandas.DataFrame
        Value per share. The index holds `wacc_values` and is named `wacc`; the columns hold
        `growth_values` and are named `terminal_growth`. A cell where growth is equal to or
        above the discount rate is NaN (no error is raised).

    Raises
    ------
    ValueError
        If `cash_flows` is empty or `shares` is zero or negative.
    """
    wacc_values = list(wacc_values)
    growth_values = list(growth_values)
    table = pd.DataFrame(np.nan, index=pd.Index(wacc_values, name="wacc"),
                         columns=pd.Index(growth_values, name="terminal_growth"))
    if len(np.asarray(cash_flows, dtype=float)) == 0:
        raise ValueError("cash_flows is empty")
    if shares <= 0:
        raise ValueError("shares must be positive")
    for row in range(len(wacc_values)):
        for column in range(len(growth_values)):
            if growth_values[column] < wacc_values[row]:
                result = dcf_valuation(cash_flows, wacc_values[row], growth_values[column],
                                       net_debt, shares)
                table.iloc[row, column] = result["value_per_share"]
    return table


def target_price(value_per_share, cost_of_equity, expected_dps=0.0):
    """A 12-month price target from a value per share today.

    One common approach, not a rule: the value grows for a year at the cost of equity, and the
    dividends expected over the year are paid out of it.

    Parameters
    ----------
    value_per_share : float
        Value per share today, in currency units.
    cost_of_equity : float
        Annual cost of equity, a decimal.
    expected_dps : float
        Dividends per share expected over the next twelve months (default 0.0).

    Returns
    -------
    float
        `value_per_share * (1 + cost_of_equity) - expected_dps`, in currency units.
    """
    return value_per_share * (1 + cost_of_equity) - expected_dps


def implied_total_return(target, price, expected_dps=0.0):
    """The return a price target implies from today's share price, dividends included.

    Parameters
    ----------
    target : float
        The price target, in currency units.
    price : float
        Today's share price, in the same currency.
    expected_dps : float
        Dividends per share expected before the target date (default 0.0).

    Returns
    -------
    float
        `target / price - 1 + expected_dps / price`, a decimal: the implied price return plus
        the expected dividend yield.

    Raises
    ------
    ValueError
        If `price` is zero or negative.
    """
    if price <= 0:
        raise ValueError("price must be positive")
    return target / price - 1 + expected_dps / price


def rating_from_return(total_return, buy_above=0.15, sell_below=0.0):
    """Turn an implied total return into Buy, Hold or Sell.

    The default scale is illustrative. Rating scales differ between firms, so every report
    must define the one it uses.

    Parameters
    ----------
    total_return : float
        Implied total return over the target horizon, a decimal.
    buy_above : float
        Buy when the return is above this (default 0.15).
    sell_below : float
        Sell when the return is below this (default 0.0).

    Returns
    -------
    str
        `"Buy"`, `"Sell"`, or `"Hold"` for anything between the two limits (limits included).

    Raises
    ------
    ValueError
        If `sell_below` is above `buy_above`.
    """
    if sell_below > buy_above:
        raise ValueError("sell_below must not be above buy_above")
    if total_return > buy_above:
        return "Buy"
    if total_return < sell_below:
        return "Sell"
    return "Hold"
