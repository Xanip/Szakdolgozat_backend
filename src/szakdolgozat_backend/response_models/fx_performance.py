from pandas import DataFrame
from pydantic import BaseModel

from szakdolgozat_backend.response_models.chartResponses import (
    ExchangeRateChart,
    WaterfallVarianceChart,
    exchangeRateChartResponse,
    waterfallVarianceResponse,
)


class FxPerformanceResponse(BaseModel):
    """Response of GET /exchange-rates/pages/FX_performance."""

    # KPI cards
    todaysRate: float | None
    previousDayRate: float | None
    firstRateInPeriod: float | None

    # The misspelled name is part of the API contract used by the frontend.
    changeSinceYesteray: float | None
    changeSinceTheStartOfPeriod: float | None

    # Charts
    exchangeRateChart: ExchangeRateChart
    waterfallVarianceChart: WaterfallVarianceChart


def create_fx_performance_response(
        dim_dates: DataFrame,
        
        #kpi kártyák adatai
        previousDayRate: float | None,
        changeSinceYesteray: float | None, 

        todaysRate: float | None, 

        firstRateInPeriod: float | None, 
        changeSinceTheStartOfPeriod: float | None, 

        #gráfok adatai
        exchangeRateData: DataFrame | None, 
        waterfall_variance: DataFrame | None
    ) -> FxPerformanceResponse:
    return FxPerformanceResponse(
        todaysRate=todaysRate,
        previousDayRate=previousDayRate,
        firstRateInPeriod=firstRateInPeriod,

        changeSinceYesteray=changeSinceYesteray,
        changeSinceTheStartOfPeriod=changeSinceTheStartOfPeriod,

        exchangeRateChart=exchangeRateChartResponse(exchangeRateData, dim_dates),
        waterfallVarianceChart=waterfallVarianceResponse(waterfall_variance),
    )
