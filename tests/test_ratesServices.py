from datetime import date

import pandas as pd
import pytest

from szakdolgozat_backend.services.ratesServices import (
    DailyPercentChange,
    LatestRate,
    PeriodPercentChange,
    PreviousRate,
    RateAtDate,
    SelectedRateChart,
    StartPeriodRate,
    WaterfallVariance,
)
from szakdolgozat_backend.snapshots.loader import _calculate_daily_rate_percent_change
from szakdolgozat_backend.snapshots.store import Snapshot


@pytest.fixture
def snapshot() -> Snapshot:
    return Snapshot(
        DimAuthors=pd.DataFrame(),
        DimCategories=pd.DataFrame(),
        DimCurrencies=pd.DataFrame(
            {
                "CurrencyID": [1, 2, 3],
                "CurrencyCode": ["EUR", "USD", "GBP"],
                "CurrencyName": ["Euro", "US Dollar", "Pound Sterling"],
                "CurrencySymbol": ["EUR", "$", "GBP"],
            }
        ),
        DimDates=pd.DataFrame(
            {
                "DateID": [10, 20, 30, 40, 50],
                "Date": [
                    "2026-01-01",
                    "2026-01-02",
                    "2026-01-03",
                    "2026-02-01",
                    "2026-02-02",
                ],
            }
        ),
        DimSources=pd.DataFrame(),
        FactExchangeRates=pd.DataFrame(
            {
                "ExchangeID": [3, 1, 2, 4, 5, 6],
                "DateID": [30, 10, 20, 20, 40, 50],
                "BaseCurrencyID": [1, 1, 1, 2, 1, 1],
                "CurrencyID": [2, 2, 2, 1, 2, 2],
                "Rate": [1.2, 1.1, 1.15, 0.87, 1.3, 1.5],
            }
        ),
        FactNews=pd.DataFrame(),
    )


def test_selected_rate_chart_filters_ids_and_sorts_by_date(snapshot):
    result = SelectedRateChart(
        snapshot,
        "EUR",
        "USD",
        date(2026, 1, 1),
        date(2026, 1, 2),
    )

    assert list(result["ExchangeID"]) == [1, 2]
    assert list(result["DateID"]) == [10, 20]
    assert list(result["Rate"]) == [1.1, 1.15]
    assert isinstance(result, pd.DataFrame)


def test_daily_rate_percent_change_stores_latest_calculation_date(snapshot):
    _calculate_daily_rate_percent_change(snapshot)

    assert snapshot.DailyRatePercentChangeDate == date(2026, 2, 2)


def test_selected_rate_chart_rejects_currency_names(snapshot):
    with pytest.raises(ValueError, match="Unknown or ambiguous currency"):
        SelectedRateChart(snapshot, "Euro", "US Dollar", None, None)


def test_selected_rate_chart_keeps_snapshot_unchanged(snapshot):
    original = snapshot.FactExchangeRates.copy(deep=True)

    SelectedRateChart(snapshot, "EUR", "USD", None, None)

    pd.testing.assert_frame_equal(snapshot.FactExchangeRates, original)


def test_selected_rate_chart_returns_empty_dataframe_for_no_matches(snapshot):
    result = SelectedRateChart(
        snapshot,
        "EUR",
        "GBP",
        date(2026, 1, 3),
        None,
    )

    assert result.empty
    assert list(result.columns) == list(snapshot.FactExchangeRates.columns)


def test_rate_helpers_return_scalar_rates(snapshot):
    assert RateAtDate(snapshot, "EUR", "USD", date(2026, 1, 1)) == pytest.approx(1.1)
    assert LatestRate(snapshot, "EUR", "USD", date(2026, 2, 2)) == pytest.approx(1.5)
    assert PreviousRate(snapshot, "EUR", "USD", date(2026, 2, 2)) == pytest.approx(1.3)
    assert StartPeriodRate(snapshot, "EUR", "USD", date(2026, 1, 1)) == pytest.approx(1.1)

    assert DailyPercentChange(
        snapshot,
        "EUR",
        "USD",
        date(2026, 2, 2),
    ) == pytest.approx((1.5 - 1.3) / 1.3)
    assert PeriodPercentChange(
        snapshot,
        "EUR",
        "USD",
        date(2026, 1, 1),
        date(2026, 2, 2),
    ) == pytest.approx((1.5 - 1.1) / 1.1)


def test_waterfall_variance_uses_monthly_averages_and_previous_calendar_month(snapshot):
    result = WaterfallVariance(
        snapshot,
        "EUR",
        "USD",
        date(2026, 1, 1),
        date(2026, 2, 2),
    )

    assert list(result["Year_Month"]) == ["2026-02"]
    assert result.loc[0, "Variance"] == pytest.approx(0.25)


def test_waterfall_variance_uses_supplied_rates_df(snapshot):
    rates_df = SelectedRateChart(
        snapshot,
        "EUR",
        "USD",
        date(2026, 1, 1),
        date(2026, 2, 2),
    )

    result = WaterfallVariance(
        snapshot,
        rates_df=rates_df,
    )

    assert list(result["Year_Month"]) == ["2026-02"]
    assert result.loc[0, "Variance"] == pytest.approx(0.25)


def test_rate_helpers_use_supplied_rates_df_without_filter_parameters(snapshot):
    rates_df = SelectedRateChart(
        snapshot,
        "EUR",
        "USD",
        date(2026, 1, 1),
        date(2026, 2, 2),
    )

    assert LatestRate(snapshot, rates_df=rates_df) == pytest.approx(1.5)
    assert PreviousRate(snapshot, rates_df=rates_df) == pytest.approx(1.3)
    assert StartPeriodRate(snapshot, rates_df=rates_df) == pytest.approx(1.1)


def test_waterfall_variance_omits_only_the_first_month(snapshot):
    snapshot.DimDates = pd.DataFrame(
        {
            "DateID": [10, 20, 30, 40],
            "Date": [
                "2026-01-01",
                "2026-01-02",
                "2026-02-01",
                "2026-04-01",
            ],
        }
    )
    snapshot.FactExchangeRates = pd.DataFrame(
        {
            "ExchangeID": [1, 2, 3, 4],
            "DateID": [10, 20, 30, 40],
            "BaseCurrencyID": [1, 1, 1, 1],
            "CurrencyID": [2, 2, 2, 2],
            "Rate": [1.0, 1.0, 2.0, 4.0],
        }
    )

    result = WaterfallVariance(
        snapshot,
        "EUR",
        "USD",
        date(2026, 1, 1),
        date(2026, 4, 1),
    )

    assert list(result["Year_Month"]) == ["2026-02", "2026-04"]
    assert list(result["Variance"]) == pytest.approx([1.0, 2.0])


@pytest.mark.parametrize(
    (
        "base_currency",
        "target_currency",
        "from_date",
        "to_date",
        "exception_type",
        "message",
    ),
    [
        (
            "HUF",
            "USD",
            None,
            None,
            ValueError,
            "Unknown or ambiguous currency",
        ),
        (
            "EUR",
            "USD",
            date(2026, 3, 1),
            None,
            ValueError,
            "Unknown or ambiguous date",
        ),
        (
            "EUR",
            "USD",
            "2026-01-01",
            None,
            TypeError,
            "must be date values",
        ),
    ],
)
def test_selected_rate_chart_validates_filters(
    snapshot,
    base_currency,
    target_currency,
    from_date,
    to_date,
    exception_type,
    message,
):
    with pytest.raises(exception_type, match=message):
        SelectedRateChart(
            snapshot,
            base_currency,
            target_currency,
            from_date,
            to_date,
        )