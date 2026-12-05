from types import SimpleNamespace

import pandas as pd
import pytest
from fastapi import HTTPException

from szakdolgozat_backend.api import pagesData
from szakdolgozat_backend.response_models.correlationResponses import (
    AnyalysisPeriod,
    CategoryCorrelationRow,
    CorrelationResponse,
    LLMAnalysisResponse,
)
from szakdolgozat_backend.snapshots.store import Snapshot


def make_request(snapshot: Snapshot) -> SimpleNamespace:
    return SimpleNamespace(
        app=SimpleNamespace(state=SimpleNamespace(snapshot=snapshot))
    )


def make_snapshot() -> Snapshot:
    empty = pd.DataFrame()
    return Snapshot(empty, empty, empty, empty, empty, empty, empty)


def make_cached_response(analysis: str = "") -> CorrelationResponse:
    return CorrelationResponse(
        currency_pair="EUR/USD",
        correlation_analysis=analysis,
        analysis_period=AnyalysisPeriod(
            start_date=None,
            end_date=None,
        ),
        correlation_results=[
            CategoryCorrelationRow(
                category_name="economy",
                pearson_r=0.5,
                pearson_p_value=0.1,
                pearson_adjusted_p_value=0.2,
                spearman_r=0.4,
                spearman_p_value=0.2,
                spearman_adjusted_p_value=0.3,
                sample_size=10,
            )
        ],
        paired_observations=[],
        exchange_rate_series=[],
    )


@pytest.mark.asyncio
async def test_llm_endpoint_returns_404_without_cached_correlation():
    snapshot = make_snapshot()

    with pytest.raises(HTTPException) as error:
        await pagesData.get_correlation_llm_analysis(
            make_request(snapshot), "EUR", "USD"
        )

    assert error.value.status_code == 404


@pytest.mark.asyncio
async def test_llm_endpoint_generates_and_caches_analysis(monkeypatch):
    snapshot = make_snapshot()
    cached_response = make_cached_response()
    snapshot.CorrelationResponseCache[("EUR", "USD")] = cached_response
    calls = []

    async def fake_analyze(response):
        calls.append(response)
        return "Generated analysis"

    monkeypatch.setattr(pagesData, "analyze_cached_correlation_with_llm", fake_analyze)

    result = await pagesData.get_correlation_llm_analysis(
        make_request(snapshot), "eur", "usd"
    )

    assert result == LLMAnalysisResponse(analysis="Generated analysis")
    assert len(calls) == 1
    assert snapshot.CorrelationResponseCache[("EUR", "USD")].correlation_analysis == (
        "Generated analysis"
    )


@pytest.mark.asyncio
async def test_llm_endpoint_returns_cached_analysis_without_regenerating(monkeypatch):
    snapshot = make_snapshot()
    snapshot.CorrelationResponseCache[("EUR", "USD")] = make_cached_response(
        "Existing analysis"
    )

    async def fail_if_called(response):
        raise AssertionError("LLM should not run for a cached analysis")

    monkeypatch.setattr(pagesData, "analyze_cached_correlation_with_llm", fail_if_called)

    result = await pagesData.get_correlation_llm_analysis(
        make_request(snapshot), "EUR", "USD"
    )

    assert result == LLMAnalysisResponse(analysis="Existing analysis")


@pytest.mark.asyncio
async def test_correlation_endpoint_caches_empty_analysis_without_calling_llm(monkeypatch):
    snapshot = make_snapshot()
    empty_correlation_data = pd.DataFrame(
        columns=["Date", "ExchangeRate", "PercentChange", "CategoryName", "CategoryCount"]
    )
    empty_exchange_rate_series = pd.DataFrame(columns=["Date", "ExchangeRate"])
    empty_results = pd.DataFrame(
        columns=[
            "CategoryName",
            "pearson_r",
            "pearson_p_value",
            "pearson_adjusted_p_value",
            "spearman_r",
            "spearman_p_value",
            "spearman_adjusted_p_value",
            "sample_size",
        ]
    )

    monkeypatch.setattr(
        pagesData,
        "get_exchange_rate_series",
        lambda *args: empty_exchange_rate_series,
    )
    monkeypatch.setattr(
        pagesData,
        "get_correlation_data",
        lambda *args: empty_correlation_data,
    )
    monkeypatch.setattr(
        pagesData,
        "get_correlation_results",
        lambda *args, **kwargs: empty_results,
    )

    async def fail_if_called(response):
        raise AssertionError("LLM should not run during correlation calculation")

    monkeypatch.setattr(pagesData, "analyze_cached_correlation_with_llm", fail_if_called)

    result = await pagesData.get_correlation_page_data(
        make_request(snapshot), "EUR", "USD"
    )

    assert result.correlation_analysis == ""
    assert snapshot.CorrelationResponseCache[("EUR", "USD")] == result
