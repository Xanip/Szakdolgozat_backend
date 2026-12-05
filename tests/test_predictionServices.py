import pandas as pd
import pytest

from szakdolgozat_backend.services import predictionServices


def test_get_all_model_names_contains_registered_predictors():
    assert set(predictionServices.get_all_model_names()) == set(
        predictionServices.PREDICTORS
    )


def test_get_all_predictions_from_history_returns_empty_results_for_empty_history():
    result = predictionServices.get_all_predictions_from_history(pd.DataFrame())

    assert set(result) == set(predictionServices.PREDICTORS)
    assert all(frame.empty for frame in result.values())
    assert all(
        list(frame.columns)
        == ["Date", "PredictedRate", "LowerBound", "UpperBound"]
        for frame in result.values()
    )


def test_get_prediction_calls_selected_predictor(monkeypatch):
    history = pd.DataFrame(
        {"Date": ["2026-01-01"], "Rate": [1.1]}
    )
    prediction = pd.DataFrame(
        {
            "Date": ["2026-01-02"],
            "PredictedRate": [1.2],
            "LowerBound": [1.0],
            "UpperBound": [1.4],
        }
    )
    calls = []

    def fake_history(*args, **kwargs):
        return history

    def fake_predictor(received_history):
        calls.append(received_history)
        return prediction

    monkeypatch.setattr(predictionServices, "get_prediction_history", fake_history)
    monkeypatch.setitem(
        predictionServices.PREDICTORS,
        predictionServices.PredictionModel.PROPHET,
        fake_predictor,
    )

    result = predictionServices.get_prediction(
        snapshot=None,
        predictionModel="prophet",
        BaseCurrency="EUR",
        TargetCurrency="USD",
    )

    pd.testing.assert_frame_equal(result, prediction)
    assert len(calls) == 1
    pd.testing.assert_frame_equal(calls[0], history)


def test_get_prediction_rejects_unknown_model(monkeypatch):
    monkeypatch.setattr(
        predictionServices,
        "get_prediction_history",
        lambda *args, **kwargs: pd.DataFrame(),
    )

    with pytest.raises(ValueError, match="Invalid prediction model"):
        predictionServices.get_prediction(None, "unknown", "EUR", "USD")
