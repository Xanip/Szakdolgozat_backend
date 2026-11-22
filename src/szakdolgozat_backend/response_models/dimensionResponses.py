from pydantic import BaseModel

# Response models of GET /exchange-rates/pages.
# Field names follow the DimFact table columns, because the frontend
# expects them in this form.


class DimAuthorRow(BaseModel):
    AuthorID: int
    AuthorName: str


class DimCategoryRow(BaseModel):
    CategoryID: int
    CategoryName: str


class DimCurrencyRow(BaseModel):
    CurrencyID: int
    CurrencyCode: str
    # Nullable columns in DimCurrency.
    CurrencyName: str | None
    CurrencySymbol: str | None


class DimSourceRow(BaseModel):
    SourceID: int
    SourceName: str


class DimensionsResponse(BaseModel):
    DimAuthors: list[DimAuthorRow]
    DimCategories: list[DimCategoryRow]
    DimCurrencies: list[DimCurrencyRow]
    DimSources: list[DimSourceRow]
