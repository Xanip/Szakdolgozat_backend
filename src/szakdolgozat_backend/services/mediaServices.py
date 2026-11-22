from datetime import date

import pandas as pd

from szakdolgozat_backend.snapshots.store import Snapshot


def SelectedDateNews(
    snapshot: Snapshot,
    FromDate: date,
    ToDate: date,
) -> pd.DataFrame:
    """
    Returns news articles between FromDate and ToDate.

    The returned DataFrame contains the original FactNews columns.
    """

    if FromDate > ToDate:
        raise ValueError("FromDate cannot be later than ToDate.")

    dates = snapshot.DimDates.copy()
    dates["Date"] = pd.to_datetime(
        dates["Date"],
        errors="coerce",
    ).dt.normalize()

    def resolve_date_id(date_value: date) -> object:
        if not isinstance(date_value, date):
            raise TypeError("Date values must be date instances.")

        parsed_date = pd.Timestamp(date_value).normalize()

        date_matches = dates.loc[
            dates["Date"].eq(parsed_date),
            "DateID",
        ].unique()

        if len(date_matches) != 1:
            raise ValueError(
                f"Unknown or ambiguous date: {date_value}"
            )

        return date_matches[0]

    from_date_id = resolve_date_id(FromDate)
    to_date_id = resolve_date_id(ToDate)

    fact_news = snapshot.FactNews

    mask = (
        fact_news["DateID"].ge(from_date_id)
        & fact_news["DateID"].le(to_date_id)
    )

    return (
        fact_news.loc[mask]
        .sort_values("DateID")
        .reset_index(drop=True)
    )


def enrich_news_with_dimensions(
    snapshot: Snapshot,
    news: pd.DataFrame,
) -> pd.DataFrame:
    """
    Adds Date, SourceName and CategoryName to FactNews records.
    """

    # Csak a szükséges DIM-oszlopokat használjuk.
    dates = snapshot.DimDates[["DateID", "Date"]].copy()
    sources = snapshot.DimSources[["SourceID", "SourceName"]].copy()
    categories = snapshot.DimCategories[
        ["CategoryID", "CategoryName"]
    ].copy()

    dates["Date"] = pd.to_datetime(
        dates["Date"],
        errors="coerce",
    ).dt.date

    result = news.merge(
        dates,
        on="DateID",
        how="left",
        validate="many_to_one",
    )

    result = result.merge(
        sources,
        on="SourceID",
        how="left",
        validate="many_to_one",
    )

    result = result.merge(
        categories,
        on="CategoryID",
        how="left",
        validate="many_to_one",
    )

    return result


def build_media_dataset(
    snapshot: Snapshot,
    news: pd.DataFrame,
) -> dict:
    """
    Builds the article table of the Media Analytics page.

    The chart data and the cross-filtering are computed on the frontend
    from this table, so only the table is returned.
    """

    enriched = enrich_news_with_dimensions(snapshot, news)

    table = (
        enriched[
            ["Date", "SourceName", "CategoryName", "Title", "Url"]
        ]
        .rename(columns={"Url": "URL"})
        .sort_values("Date")
        .reset_index(drop=True)
    )

    # NaN / NaT értékek szabályos JSON-kompatibilis None értékké alakítása.
    table = table.astype(object).where(table.notna(), None)

    return {
        "table": table.to_dict(orient="records"),
    }
