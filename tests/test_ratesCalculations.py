import pytest

from szakdolgozat_backend.calculations.ratesCalculations import (
    Avarage,
    ExchangePercentChange,
    WaterfallVarianceMonth,
)


def test_avarage_returns_mean_of_rates():
    assert Avarage([1.0, 2.0, 3.0]) == pytest.approx(2.0)


def test_avarage_returns_none_for_empty_list():
    assert Avarage([]) is None


def test_exchange_percent_change_returns_decimal_ratio():
    assert ExchangePercentChange(1.05, 1.0) == pytest.approx(0.05)
    assert ExchangePercentChange(0.9, 1.0) == pytest.approx(-0.1)


def test_exchange_percent_change_guards_against_invalid_input():
    assert ExchangePercentChange(1.1, 0) is None
    assert ExchangePercentChange(None, 1.0) is None
    assert ExchangePercentChange(1.0, None) is None


def test_waterfall_variance_month_is_difference_of_averages():
    current = [1.4, 1.6]  
    previous = [1.0, 1.2]  
    assert WaterfallVarianceMonth(current, previous) == pytest.approx(0.4)


def test_waterfall_variance_month_returns_none_for_empty_list():
    assert WaterfallVarianceMonth([], [1.0]) is None
    assert WaterfallVarianceMonth([1.0], []) is None
