"""Ratio functions for the week 2 notebooks. Taught in notebook 2.

Conventions: yields, margins and returns are decimals (0.04, not 4). Money amounts passed to
one function must all be in the same currency; the functions cannot check that, so convert
first (`usd_to_aud`) and label every result with its currency and its as-at date.

A function returns `None` when the ratio is not meaningful (for example a P/E on a loss) and
raises `ValueError` when an input cannot be right (for example a share count of zero).
"""

import math

import pandas as pd


def _is_missing(value):
    """True if `value` is None or NaN."""
    if value is None:
        return True
    return isinstance(value, float) and math.isnan(value)


def calculate_eps(net_income, shares_outstanding):
    """Earnings per share: net income divided by the number of shares.

    Parameters
    ----------
    net_income : float
        Net income for the period, in currency units (not millions unless `shares_outstanding`
        is in millions too).
    shares_outstanding : float
        Number of shares, in the same scale as `net_income`.

    Returns
    -------
    float
        Currency per share, in the currency of `net_income`. This is a simple EPS on the share
        count you pass. A statement's diluted EPS uses the weighted average diluted share count
        and can differ slightly.

    Raises
    ------
    ValueError
        If `shares_outstanding` is zero or negative.
    """
    if shares_outstanding <= 0:
        raise ValueError("shares_outstanding must be positive")
    return net_income / shares_outstanding


def calculate_pe_ratio(price, eps):
    """Price to earnings ratio: share price divided by earnings per share.

    Parameters
    ----------
    price : float
        Share price.
    eps : float
        Earnings per share, in the same currency as `price`. The function cannot check the
        currencies. Say whether `eps` is trailing (reported) or forward (forecast).

    Returns
    -------
    float or None
        The ratio, or `None` when it is not meaningful: `eps` is zero or negative, or an input
        is `None` or NaN.
    """
    if _is_missing(price) or _is_missing(eps):
        return None
    if eps <= 0:
        return None
    return price / eps


def calculate_roa(net_income, average_total_assets):
    """Return on assets: net income divided by average total assets.

    Parameters
    ----------
    net_income : float
        Net income for the year.
    average_total_assets : float
        The average of total assets at the start and the end of the year, in the same currency
        and scale as `net_income`.

    Returns
    -------
    float
        A decimal (0.085 is 8.5%).

    Raises
    ------
    ValueError
        If `average_total_assets` is zero or negative.
    """
    if average_total_assets <= 0:
        raise ValueError("average_total_assets must be positive")
    return net_income / average_total_assets


def calculate_dividend_yield(annual_dividend, price):
    """Dividend yield: twelve months of dividends per share divided by the share price.

    Parameters
    ----------
    annual_dividend : float
        Dividends per share over twelve months, not one payment. Use
        `calculate_trailing_dividends` to add up the payments.
    price : float
        Share price, in the same currency as the dividends.

    Returns
    -------
    float
        A decimal (0.0318 is 3.18%).

    Raises
    ------
    ValueError
        If `price` is zero or negative.
    """
    if price <= 0:
        raise ValueError("price must be positive")
    return annual_dividend / price


def describe_pe(price, eps):
    """A P/E ratio as text for a table or a report.

    Parameters
    ----------
    price : float
        Share price.
    eps : float
        Earnings per share, in the same currency as `price`.

    Returns
    -------
    str
        `"n/a"` (not available) if either input is `None` or NaN; `"n/m"` (not meaningful) if
        `eps` is zero or negative; otherwise the ratio to one decimal place followed by `x`,
        for example `"20.2x"`.
    """
    if _is_missing(price) or _is_missing(eps):
        return "n/a"
    if eps <= 0:
        return "n/m"
    return f"{price / eps:.1f}x"


def usd_to_aud(amount_usd, audusd):
    """Convert an amount in US dollars to Australian dollars.

    Parameters
    ----------
    amount_usd : float
        The amount in US dollars.
    audusd : float
        The exchange rate quoted as US dollars per one Australian dollar (for example 0.68).
        Use the average rate over the period for an income-statement item and the rate on the
        balance date for a balance-sheet item.

    Returns
    -------
    float
        `amount_usd / audusd`, in Australian dollars.

    Raises
    ------
    ValueError
        If `audusd` is zero or negative.
    """
    if audusd <= 0:
        raise ValueError("audusd must be positive")
    return amount_usd / audusd


def calculate_trailing_dividends(dividends, as_at, months=12):
    """Dividends per share paid in the months up to and including a date.

    Parameters
    ----------
    dividends : pandas.Series
        Dividend per share by date, with a `DatetimeIndex` that has no time zone (what
        `market_data.load_dividends` returns).
    as_at : pandas.Timestamp or str
        The date the figure refers to, for example `"2026-12-22"`.
    months : int
        The length of the window in calendar months (default 12).

    Returns
    -------
    float
        The sum of the payments dated after `as_at - months` and on or before `as_at`, in the
        currency of `dividends`. 0.0 when there is no payment in the window.

    Raises
    ------
    ValueError
        If the index of `dividends` has a time zone.
    """
    if dividends.index.tz is not None:
        raise ValueError(
            "the index of dividends has a time zone; remove it with .tz_localize(None)"
        )
    as_at = pd.Timestamp(as_at)
    window_start = as_at - pd.DateOffset(months=months)
    in_window = (dividends.index > window_start) & (dividends.index <= as_at)
    return float(dividends[in_window].sum())


def calculate_grossed_up_yield(dividend_yield, franking=1.0, company_tax_rate=0.30):
    """Dividend yield including the franking credit attached to the dividend.

    Parameters
    ----------
    dividend_yield : float
        The cash dividend yield as a decimal.
    franking : float
        The franked share of the dividend, from 0.0 (unfranked) to 1.0 (fully franked). It
        comes from the company's dividend announcement; Yahoo does not report it.
    company_tax_rate : float
        The tax rate the company paid on the profit behind the dividend. The default, 0.30, is
        an illustrative company tax rate; use the rate that applies to the company.

    Returns
    -------
    float
        `dividend_yield * (1 + franking * company_tax_rate / (1 - company_tax_rate))`, a
        decimal. What the credit is worth to a shareholder depends on that shareholder's own
        tax position.

    Raises
    ------
    ValueError
        If `franking` is outside 0 to 1, or `company_tax_rate` is outside 0 to 1 (1 excluded).
    """
    if franking < 0 or franking > 1:
        raise ValueError("franking must be between 0 and 1")
    if company_tax_rate < 0 or company_tax_rate >= 1:
        raise ValueError("company_tax_rate must be at least 0 and below 1")
    return dividend_yield * (1 + franking * company_tax_rate / (1 - company_tax_rate))


def calculate_roe(net_income, equity):
    """Return on equity: net income divided by shareholders' equity.

    Parameters
    ----------
    net_income : float
        Net income for the year.
    equity : float
        Shareholders' equity, in the same currency and scale. State whether it is the year-end
        figure or an average.

    Returns
    -------
    float or None
        A decimal, or `None` when equity is zero or negative (the ratio is not meaningful).
    """
    if equity <= 0:
        return None
    return net_income / equity


def calculate_market_cap(price, shares_outstanding):
    """Market capitalisation: share price times the number of shares.

    Parameters
    ----------
    price : float
        Share price.
    shares_outstanding : float
        Number of shares (in millions if you want the answer in millions).

    Returns
    -------
    float
        In the currency of `price`, which is the trading currency.
    """
    return price * shares_outstanding


def calculate_enterprise_value(market_cap, net_debt):
    """Enterprise value: market capitalisation plus net debt.

    Parameters
    ----------
    market_cap : float
        Market capitalisation.
    net_debt : float
        Debt less cash, in the same currency and scale as `market_cap`. It may be negative
        (net cash). Convert first if the balance sheet is in another currency.

    Returns
    -------
    float
        In the currency of the inputs.
    """
    return market_cap + net_debt
