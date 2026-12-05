from datetime import date

import pandas as pd
import pytest

from szakdolgozat_backend.services.mediaServices import (
    SelectedDateNews,
    build_media_dataset,
)
from szakdolgozat_backend.snapshots.store import Snapshot


@pytest.fixture
def snapshot() -> Snapshot:
    empty = pd.DataFrame()
    return Snapshot(
        DimAuthors=empty,
        DimCategories=pd.DataFrame(
            {"CategoryID": [10, 20], "CategoryName": ["Economy", "Politics"]}
        ),
        DimCurrencies=empty,
        DimDates=pd.DataFrame(
            {
                "DateID": [1, 2],
                "Date": ["2026-01-01", "2026-01-02"],
            }
        ),
        DimSources=pd.DataFrame(
            {"SourceID": [100, 200], "SourceName": ["Source A", "Source B"]}
        ),
        FactExchangeRates=empty,
        FactNews=pd.DataFrame(
            {
                "DateID": [2, 1, 2],
                "SourceID": [100, 100, 200],
                "CategoryID": [10, 20, 10],
                "Title": ["Second", "First", "Third"],
                "Url": ["/2", "/1", "/3"],
            }
        ),
    )


def test_selected_date_news_filters_and_sorts_by_date(snapshot):
    result = SelectedDateNews(snapshot, date(2026, 1, 1), date(2026, 1, 2))

    assert result["Title"].tolist() == ["First", "Second", "Third"]


def test_build_media_dataset_returns_only_the_table(snapshot):
    result = build_media_dataset(snapshot, snapshot.FactNews)

    assert list(result) == ["table"]
    assert result["table"][0] == {
        "Date": date(2026, 1, 1),
        "SourceName": "Source A",
        "CategoryName": "Politics",
        "Title": "First",
        "URL": "/1",
    }
    dates = [row["Date"] for row in result["table"]]
    assert dates == sorted(dates)
    assert len(result["table"]) == 3
