import pandas as pd
from pandas import DataFrame
from datetime import date
from pydantic import BaseModel

def exchangeRateChartResponse(
    chartData: DataFrame | None,
    dim_dates: DataFrame,
) -> dict:
    chart_data = None
    if chartData is not None:
        dates = dim_dates[["DateID", "Date"]].copy()
        dates["Date"] = pd.to_datetime(dates["Date"], errors="coerce")
        chart_data = chartData.merge(
            dates,
            on="DateID",
            how="left",
            validate="many_to_one",
        )

    return {
        "lineChart_X": chart_data["Date"].dt.strftime("%Y-%m-%d").tolist() if chart_data is not None else [],
        "lineChart_Y": chart_data["Rate"].tolist() if chart_data is not None else [],
    }

def waterfallVarianceResponse(waterfall_variance: DataFrame | None) -> dict:
    return {
        "waterfallVarianceChart_X": waterfall_variance["Year_Month"].astype(str).tolist() if waterfall_variance is not None else [],
        "waterfallVarianceChart_Y": waterfall_variance["Variance"].tolist() if waterfall_variance is not None else [],
    }

class ExchangeRateChart(BaseModel):
    """Line chart of the FX performance page, built by exchangeRateChartResponse()."""
    lineChart_X: list[str]
    lineChart_Y: list[float]

class WaterfallVarianceChart(BaseModel):
    """Monthly variance chart of the FX performance page, built by waterfallVarianceResponse()."""
    waterfallVarianceChart_X: list[str]
    waterfallVarianceChart_Y: list[float | None]

class DailyHeatmapResponse(BaseModel):
    calculation_date: date | None
    x_data: list[str]
    y_data: list[str]
    data: list[list[float | None]]