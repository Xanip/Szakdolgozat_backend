import json

import numpy as np
import pandas as pd
from scipy import stats

from szakdolgozat_backend.response_models.correlationResponses import (
    CorrelationResponseForLLM,
)
from szakdolgozat_backend.services.correlationServices import get_correlation_results
from szakdolgozat_backend.services.correlationServices import (
    get_categories_number_distribution,
    get_exchange_rate_series,
)
from szakdolgozat_backend.snapshots.store import Snapshot


def test_correlation_filters_non_finite_values_and_uses_valid_values_for_bh():
    correlation_data = pd.DataFrame(
        {
            "CategoryName": ["valid_a"] * 4 + ["valid_b"] * 4 + ["invalid"] * 2,
            "PercentChange": [1, 2, 3, 5, 5, 4, 2, 1, np.inf, 2],
            "CategoryCount": [1, 2, 4, 3, 4, 3, 2, 1, 1, np.nan],
        }
    )

    result = get_correlation_results(None, "EUR", "USD", correlation_data)
    invalid = result[result["CategoryName"] == "invalid"].iloc[0]
    valid_pearson = result["pearson_p_value"].notna()
    valid_spearman = result["spearman_p_value"].notna()

    assert invalid["sample_size"] == 0
    assert pd.isna(invalid["pearson_r"])
    assert pd.isna(invalid["spearman_p_value"])
    assert valid_pearson.sum() == 2
    assert valid_spearman.sum() == 2
    np.testing.assert_allclose(
        result.loc[valid_pearson, "pearson_adjusted_p_value"].to_numpy(dtype=float),
        stats.false_discovery_control(
            result.loc[valid_pearson, "pearson_p_value"].to_numpy(), method="bh"
        ).astype(float),
    )
    np.testing.assert_allclose(
        result.loc[valid_spearman, "spearman_adjusted_p_value"].to_numpy(dtype=float),
        stats.false_discovery_control(
            result.loc[valid_spearman, "spearman_p_value"].to_numpy(), method="bh"
        ).astype(float),
    )


def test_non_finite_correlation_values_are_serialized_as_null():
    correlation_data = pd.DataFrame(
        {
            "CategoryName": ["constant", "constant"],
            "PercentChange": [1, 1],
            "CategoryCount": [2, 2],
        }
    )
    result = get_correlation_results(None, "EUR", "USD", correlation_data)

    response_rows = result.rename(
        columns={
            "CategoryName": "category_name",
            "pearson_r": "pearson_r",
            "pearson_p_value": "pearson_p_value",
            "pearson_adjusted_p_value": "pearson_adjusted_p_value",
            "spearman_r": "spearman_r",
            "spearman_p_value": "spearman_p_value",
            "spearman_adjusted_p_value": "spearman_adjusted_p_value",
            "sample_size": "sample_size",
        }
    )
    response = CorrelationResponseForLLM(
        currency_pair="EUR/USD",
        analysis_period={"start_date": "2026-01-01", "end_date": "2026-01-02"},
        correlation_results=response_rows.to_dict(orient="records"),
    )

    payload = json.loads(response.model_dump_json())
    row = payload["correlation_results"][0]
    assert row["pearson_r"] is None
    assert row["pearson_p_value"] is None
    assert row["spearman_r"] is None
    assert row["spearman_p_value"] is None


def test_correlation_inputs_include_no_news_exchange_dates_and_filter_pair():
    snapshot = Snapshot(
        DimAuthors=pd.DataFrame(),
        DimCategories=pd.DataFrame({"CategoryID": [10, 20], "CategoryName": ["A", "B"]}),
        DimCurrencies=pd.DataFrame({"CurrencyID": [1, 2, 3], "CurrencyCode": ["EUR", "USD", "GBP"]}),
        DimDates=pd.DataFrame({"DateID": [1, 2, 3], "Date": ["2026-01-01", "2026-01-02", "2026-01-03"]}),
        DimSources=pd.DataFrame(),
        FactExchangeRates=pd.DataFrame(
            {
                "DateID": [1, 2, 3, 1],
                "BaseCurrencyID": [1, 1, 1, 3],
                "CurrencyID": [2, 2, 2, 2],
                "Rate": [1.0, 1.1, 1.2, 2.0],
            }
        ),
        FactNews=pd.DataFrame({"DateID": [1, 3], "CategoryID": [10, 10]}),
    )

    distribution = get_categories_number_distribution(snapshot)
    no_news_rows = distribution[distribution["DateID"] == 2]
    series = get_exchange_rate_series(snapshot, "EUR", "USD")

    assert len(no_news_rows) == 2
    assert no_news_rows["CategoryCount"].tolist() == [0, 0]
    assert series["ExchangeRate"].tolist() == [1.0, 1.1, 1.2]


def test_correlation_window_excludes_exchange_dates_outside_news_period():
    snapshot = Snapshot(
        DimAuthors=pd.DataFrame(),
        DimCategories=pd.DataFrame({"CategoryID": [10], "CategoryName": ["A"]}),
        DimCurrencies=pd.DataFrame({"CurrencyID": [1, 2], "CurrencyCode": ["EUR", "USD"]}),
        DimDates=pd.DataFrame({"DateID": [1, 2, 3, 4], "Date": [
            "2025-12-31", "2026-01-01", "2026-01-02", "2026-01-03"
        ]}),
        DimSources=pd.DataFrame(),
        FactExchangeRates=pd.DataFrame({
            "DateID": [1, 2, 3, 4],
            "BaseCurrencyID": [1, 1, 1, 1],
            "CurrencyID": [2, 2, 2, 2],
            "Rate": [0.9, 1.0, 1.1, 1.2],
        }),
        FactNews=pd.DataFrame({"DateID": [2, 3], "CategoryID": [10, 10]}),
    )

    distribution = get_categories_number_distribution(snapshot)
    series = get_exchange_rate_series(snapshot, "EUR", "USD")

    assert distribution["DateID"].unique().tolist() == [2, 3]
    assert series["ExchangeRate"].tolist() == [1.0, 1.1]