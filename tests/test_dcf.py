"""Tests for dcf.py: known values, the fictional company's numbers and the error behaviour."""

import numpy as np
import pandas as pd
import pytest

import dcf

GROWTH_RATES = [0.08, 0.07, 0.06, 0.05, 0.04]


def kurrajong_forecast():
    return dcf.project_free_cash_flows(800.0, GROWTH_RATES, 0.12, 0.30, 0.04, 0.05, 0.10)


def test_cost_of_equity_and_wacc():
    assert dcf.cost_of_equity(0.04, 1.1, 0.06) == pytest.approx(0.106)
    assert np.isclose(dcf.wacc(0.106, 0.06, 0.30, 0.75), 0.09)
    assert dcf.wacc(0.106, 0.06, 0.30, 1.0) == pytest.approx(0.106)
    assert dcf.wacc(0.106, 0.06, 0.30, 0.0) == pytest.approx(0.042)
    with pytest.raises(ValueError):
        dcf.wacc(0.106, 0.06, 0.30, 1.2)
    with pytest.raises(ValueError):
        dcf.wacc(0.106, 0.06, 0.30, -0.1)


def test_project_free_cash_flows():
    forecast = kurrajong_forecast()
    assert forecast.index.name == "year"
    assert forecast.index.tolist() == [1, 2, 3, 4, 5]
    assert list(forecast.columns) == ["revenue", "ebit", "tax", "nopat", "da", "capex",
                                      "change_in_nwc", "fcff"]
    assert forecast["fcff"].round(3).tolist() == [57.536, 62.364, 66.969, 71.242, 75.072]
    assert forecast.loc[1, "change_in_nwc"] == pytest.approx(6.4)
    assert np.allclose(forecast["fcff"], forecast["nopat"] + forecast["da"] - forecast["capex"]
                       - forecast["change_in_nwc"])
    with pytest.raises(ValueError):
        dcf.project_free_cash_flows(800.0, [], 0.12, 0.30, 0.04, 0.05, 0.10)


def test_present_value():
    assert np.isclose(dcf.present_value([110], 0.10), 100)
    assert dcf.present_value([110.0, 121.0], 0.10) == pytest.approx(200.0)
    assert dcf.present_value(np.array([110.0, 121.0]), 0.10) == pytest.approx(200.0)
    assert dcf.present_value(pd.Series([110.0, 121.0], index=[7, 8]), 0.10) == pytest.approx(200.0)
    assert dcf.present_value([], 0.10) == 0.0
    assert isinstance(dcf.present_value([110], 0.10), float)
    with pytest.raises(ValueError):
        dcf.present_value([100], -1)
    with pytest.raises(ValueError):
        dcf.present_value([100], -1.5)


def test_terminal_value():
    assert np.isclose(dcf.terminal_value(100, 0.10, 0.0), 1000)
    assert dcf.terminal_value(75.072, 0.09, 0.025) == pytest.approx(1183.83, abs=0.01)
    with pytest.raises(ValueError) as error:
        dcf.terminal_value(75.07, 0.09, 0.10)
    assert str(error.value) == "terminal growth must be below the discount rate"
    with pytest.raises(ValueError):
        dcf.terminal_value(75.07, 0.09, 0.09)


def test_dcf_valuation():
    result = dcf.dcf_valuation(kurrajong_forecast()["fcff"], 0.09, 0.025, 300.0, 200.0)
    assert sorted(result) == sorted(["pv_cash_flows", "terminal_value", "pv_terminal_value",
                                     "enterprise_value", "equity_value", "value_per_share",
                                     "terminal_share"])
    assert round(result["value_per_share"], 4) == 3.6283
    assert result["enterprise_value"] == pytest.approx(1025.655, abs=0.001)
    assert result["terminal_share"] == pytest.approx(0.750, abs=0.0005)
    # A level 100 for ever at 10% is worth 1,000.
    assert np.isclose(dcf.dcf_valuation([100] * 5, 0.10, 0.0, 0, 1)["enterprise_value"], 1000)
    with pytest.raises(ValueError):
        dcf.dcf_valuation([100] * 5, 0.10, 0.0, 0, 0)
    with pytest.raises(ValueError):
        dcf.dcf_valuation([100] * 5, 0.10, 0.10, 0, 1)
    with pytest.raises(ValueError):
        dcf.dcf_valuation([], 0.10, 0.0, 0, 1)


def test_sensitivity_table():
    wacc_values = [0.080, 0.085, 0.090, 0.095, 0.100]
    growth_values = [0.015, 0.020, 0.025, 0.030, 0.035]
    cash_flows = kurrajong_forecast()["fcff"]
    table = dcf.sensitivity_table(cash_flows, wacc_values, growth_values, 300.0, 200.0)
    assert table.index.name == "wacc"
    assert table.columns.name == "terminal_growth"
    assert table.index.tolist() == wacc_values
    assert table.columns.tolist() == growth_values
    assert round(table.loc[0.090, 0.025], 4) == 3.6283
    assert round(table.loc[0.080, 0.015], 4) == 3.8060
    assert round(table.loc[0.100, 0.035], 4) == 3.4583
    assert table.loc[0.090, 0.025] == pytest.approx(
        dcf.dcf_valuation(cash_flows, 0.09, 0.025, 300.0, 200.0)["value_per_share"], abs=1e-12)
    assert (table.diff().dropna() < 0).all().all()
    assert dcf.sensitivity_table([100] * 5, [0.10], [0.0], 0, 1).iloc[0, 0] == pytest.approx(1000)


def test_sensitivity_table_gives_nan_where_growth_reaches_the_discount_rate():
    table = dcf.sensitivity_table([100] * 5, [0.03, 0.05], [0.02, 0.03, 0.04], 0, 1)
    assert table.isna().to_numpy().tolist() == [[False, True, True], [False, False, False]]


def test_target_price_and_return():
    assert dcf.target_price(3.6283, 0.106, 0.16) == pytest.approx(3.8529, abs=0.0001)
    assert dcf.target_price(10.0, 0.10) == pytest.approx(11.0)
    assert dcf.implied_total_return(3.85, 3.30, 0.16) == pytest.approx(0.2152, abs=0.0001)
    assert dcf.implied_total_return(11.0, 10.0) == pytest.approx(0.10)
    with pytest.raises(ValueError):
        dcf.implied_total_return(3.85, 0.0)


def test_rating_from_return():
    assert dcf.rating_from_return(0.215) == "Buy"
    assert dcf.rating_from_return(0.15) == "Hold"
    assert dcf.rating_from_return(0.0) == "Hold"
    assert dcf.rating_from_return(-0.01) == "Sell"
    assert dcf.rating_from_return(0.18, buy_above=0.20, sell_below=-0.05) == "Hold"
    assert dcf.rating_from_return(-0.03, buy_above=0.20, sell_below=-0.05) == "Hold"
    with pytest.raises(ValueError):
        dcf.rating_from_return(0.1, buy_above=0.0, sell_below=0.15)
