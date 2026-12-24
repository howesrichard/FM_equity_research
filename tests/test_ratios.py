"""Tests for ratios.py."""

import math

import pandas as pd
import pytest

import ratios


def test_payout_ratio_is_left_for_the_exercise():
    assert not hasattr(ratios, "calculate_payout_ratio")


def test_calculate_eps():
    assert ratios.calculate_eps(54.6, 200.0) == pytest.approx(0.273)
    with pytest.raises(ValueError):
        ratios.calculate_eps(10.0, 0)
    with pytest.raises(ValueError):
        ratios.calculate_eps(10.0, -5)


def test_calculate_pe_ratio():
    assert ratios.calculate_pe_ratio(3.30, 0.273) == pytest.approx(12.0879, abs=0.0001)
    assert ratios.calculate_pe_ratio(40.0, -2.0) is None
    assert ratios.calculate_pe_ratio(40.0, 0.0) is None
    assert ratios.calculate_pe_ratio(40.0, None) is None
    assert ratios.calculate_pe_ratio(40.0, float("nan")) is None
    assert ratios.calculate_pe_ratio(None, 2.0) is None


def test_positional_order_of_the_four_lecture_functions():
    assert ratios.calculate_eps(100.0, 50.0) == 2.0
    assert ratios.calculate_pe_ratio(20.0, 2.0) == 10.0
    assert ratios.calculate_roa(10.0, 200.0) == 0.05
    assert ratios.calculate_dividend_yield(1.0, 20.0) == 0.05


def test_calculate_roa_and_roe():
    assert ratios.calculate_roa(54.6, 1200.0) == pytest.approx(0.0455)
    with pytest.raises(ValueError):
        ratios.calculate_roa(54.6, 0)
    assert ratios.calculate_roe(54.6, 620.0) == pytest.approx(0.08806, abs=0.00001)
    assert ratios.calculate_roe(54.6, 0) is None
    assert ratios.calculate_roe(54.6, -10.0) is None


def test_calculate_dividend_yield():
    assert ratios.calculate_dividend_yield(5.05, 158.74) == pytest.approx(0.0318, abs=0.00005)
    with pytest.raises(ValueError):
        ratios.calculate_dividend_yield(5.05, 0)


def test_describe_pe():
    assert ratios.describe_pe(57.55, 2.847) == "20.2x"
    assert ratios.describe_pe(40.0, -2.0) == "n/m"
    assert ratios.describe_pe(40.0, 0) == "n/m"
    assert ratios.describe_pe(40.0, None) == "n/a"
    assert ratios.describe_pe(None, 2.0) == "n/a"
    assert ratios.describe_pe(40.0, math.nan) == "n/a"


def test_usd_to_aud():
    assert ratios.usd_to_aud(0.68, 0.68) == pytest.approx(1.0)
    assert ratios.usd_to_aud(1.932, 0.6787) == pytest.approx(2.8466, abs=0.0001)
    with pytest.raises(ValueError):
        ratios.usd_to_aud(1.0, 0)
    with pytest.raises(ValueError):
        ratios.usd_to_aud(1.0, -0.7)


def test_calculate_trailing_dividends_window():
    dividends = pd.Series(
        [1.0, 2.0, 4.0, 8.0],
        index=pd.DatetimeIndex(["2025-06-30", "2025-09-15", "2026-03-15", "2026-06-30"]))
    # The window is after 30 June 2025 and up to and including 30 June 2026.
    assert ratios.calculate_trailing_dividends(dividends, "2026-06-30") == 14.0
    assert ratios.calculate_trailing_dividends(dividends, pd.Timestamp("2026-06-29")) == 7.0
    assert ratios.calculate_trailing_dividends(dividends, "2026-06-30", months=6) == 12.0
    assert ratios.calculate_trailing_dividends(dividends, "2020-01-01") == 0.0
    assert isinstance(ratios.calculate_trailing_dividends(dividends, "2020-01-01"), float)


def test_calculate_trailing_dividends_uses_calendar_months_in_a_leap_year():
    dividends = pd.Series([1.0], index=pd.DatetimeIndex(["2023-03-01"]))
    # One year before 1 March 2024 is 1 March 2023 (excluded); 365 days before is 2 March 2023.
    assert ratios.calculate_trailing_dividends(dividends, "2024-03-01") == 0.0
    assert ratios.calculate_trailing_dividends(dividends, "2024-02-29") == 1.0


def test_calculate_trailing_dividends_refuses_a_time_zone():
    dividends = pd.Series([1.0], index=pd.DatetimeIndex(["2026-03-15"], tz="Australia/Sydney"))
    with pytest.raises(ValueError) as error:
        ratios.calculate_trailing_dividends(dividends, "2026-06-30")
    assert ".tz_localize(None)" in str(error.value)


def test_calculate_grossed_up_yield():
    assert round(ratios.calculate_grossed_up_yield(0.04), 5) == 0.05714
    assert ratios.calculate_grossed_up_yield(0.04, franking=0.0) == pytest.approx(0.04)
    assert ratios.calculate_grossed_up_yield(0.04, 0.5, 0.25) == pytest.approx(0.04 * (1 + 1 / 6))
    with pytest.raises(ValueError):
        ratios.calculate_grossed_up_yield(0.04, franking=1.2)
    with pytest.raises(ValueError):
        ratios.calculate_grossed_up_yield(0.04, franking=-0.1)
    with pytest.raises(ValueError):
        ratios.calculate_grossed_up_yield(0.04, company_tax_rate=1.0)


def test_market_cap_and_enterprise_value():
    assert ratios.calculate_market_cap(3.30, 200.0) == pytest.approx(660.0)
    assert ratios.calculate_enterprise_value(660.0, 300.0) == pytest.approx(960.0)
    assert ratios.calculate_enterprise_value(660.0, -60.0) == pytest.approx(600.0)
