import pandas as pd

from szakdolgozat_backend.response_models.chartResponses import (
    exchangeRateChartResponse,
    waterfallVarianceResponse,
)
from szakdolgozat_backend.response_models.fx_performance import (
    create_fx_performance_response,
)


def test_exchange_rate_chart_response_joins_dates_by_date_id():
    chart_data = pd.DataFrame(
        {
            "DateID": [20, 10],
            "Rate": [1.15, 1.1],
        }
    )
    dim_dates = pd.DataFrame(
        {
            "DateID": [10, 20],
            "Date": ["2026-01-01", "2026-01-02"],
        }
    )

    result = exchangeRateChartResponse(chart_data, dim_dates)

    assert result == {
        "lineChart_X": ["2026-01-02", "2026-01-01"],
        "lineChart_Y": [1.15, 1.1],
    }

def test_waterfall_variance_response_maps_columns_to_axes():
    waterfall_variance = pd.DataFrame(
        {
            "Year_Month": ["2026-01", "2026-02"],
            "Variance": [0.5, -0.3],
        }
    )

    result = waterfallVarianceResponse(waterfall_variance)

    assert result == {
        "waterfallVarianceChart_X": ["2026-01", "2026-02"],
        "waterfallVarianceChart_Y": [0.5, -0.3],
    }


def test_waterfall_variance_response_returns_empty_lists_when_none():
    assert waterfallVarianceResponse(None) == {
        "waterfallVarianceChart_X": [],
        "waterfallVarianceChart_Y": [],
    }


def test_create_fx_performance_response_assembles_kpis_and_charts():
    dim_dates = pd.DataFrame(
        {
            "DateID": [10],
            "Date": ["2026-01-01"],
        }
    )
    exchange_rate_data = pd.DataFrame(
        {
            "DateID": [10],
            "Rate": [1.1],
        }
    )
    waterfall_variance = pd.DataFrame(
        {
            "Year_Month": ["2026-01"],
            "Variance": [0.5],
        }
    )

    response = create_fx_performance_response(
        dim_dates=dim_dates,
        previousDayRate=1.05,
        changeSinceYesteray=0.05,
        todaysRate=1.1,
        firstRateInPeriod=1.0,
        changeSinceTheStartOfPeriod=0.1,
        exchangeRateData=exchange_rate_data,
        waterfall_variance=waterfall_variance,
    )

    assert response.todaysRate == 1.1
    assert response.previousDayRate == 1.05
    assert response.changeSinceYesteray == 0.05
    assert response.exchangeRateChart.lineChart_X == ["2026-01-01"]
    assert response.exchangeRateChart.lineChart_Y == [1.1]
    assert response.waterfallVarianceChart.waterfallVarianceChart_X == ["2026-01"]
    assert response.waterfallVarianceChart.waterfallVarianceChart_Y == [0.5]
