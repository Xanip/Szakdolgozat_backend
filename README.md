
# Backend fejlesztési és futtatási útmutató

Az alábbi parancsokat a `Szakdolgozat_backend` könyvtárból kell futtatni.

## UV és a `.venv` környezet felépítése

Az UV telepítése után a projekt lockolt függőségei és a fejlesztői függőségek a következő paranccsal telepíthetők:

```powershell
uv sync --dev
```

Ez létrehozza vagy frissíti a projekt `.venv` környezetét a `uv.lock` alapján. A virtuális környezet közvetlenül is aktiválható PowerShellben:

```powershell
.\.venv\Scripts\Activate.ps1
```

Aktivált környezetből a projekt Python-interpretere a következőképpen ellenőrizhető:

```powershell
python --version
```

A környezetből való kilépés:

```powershell
deactivate
```

## Tesztek futtatása

A teljes pytest tesztcsomag futtatása UV-val:

```powershell
uv run python -m pytest -ra
```

Csak egy tesztfájl futtatása:

```powershell
uv run python -m pytest tests/test_ratesCalculations.py -ra
```

Egy konkrét teszt futtatása név alapján:

```powershell
uv run python -m pytest tests/test_ratesCalculations.py -k average -ra
```

Sikeres futtatáskor a pytest `passed` eredményt és 0-s kilépési kódot jelez. Sikertelen teszt esetén `FAILED`, import- vagy gyűjtési probléma esetén `ERROR collecting` jelenik meg, és a parancs nem nulla kilépési kóddal áll le.

## Docker indítása

A Docker Desktop futása és a backend könyvtárában található `.env` fájl szükséges. A konténer image-ének felépítése és a backend indítása:

```powershell
docker compose up --build
```

A backend ezután a következő címen érhető el:

```text
http://localhost:8000
```

A szolgáltatás háttérben történő indítása:

```powershell
docker compose up --build -d
```

A konténer naplóinak megtekintése:

```powershell
docker compose logs -f backend
```

A szolgáltatás leállítása és a létrehozott konténerek eltávolítása:

```powershell
docker compose down
```

Az előrejelzési elemzés indításkor a következő környezeti változóval kapcsolható be:

```powershell
$env:RUN_PREDICTION_ANALYSIS = "1"
docker compose up --build
```

# sources
https://docs.astral.sh/uv/getting-started/features/#the-pip-interface

https://docs.astral.sh/uv/guides/projects/

https://docs.docker.com/desktop/setup/install/windows-install/

https://fastapi.tiangolo.com/features/#starlette-features

https://www.geeksforgeeks.org/python/fastapi-uvicorn/

https://docs.sqlalchemy.org/en/21/core/connections.html#basic-usage

https://www.geeksforgeeks.org/python/sqlalchemy-introduction/

https://databytesandinsights.substack.com/p/day-24-of-50-days-of-python-using

https://docs.sqlalchemy.org/en/21/dialects/mssql.html#module-sqlalchemy.dialects.mssql.pyodbc

https://pydantic.dev/docs/validation/latest/concepts/pydantic_settings/

https://www.geeksforgeeks.org/python/python-object/
https://www.geeksforgeeks.org/python/context-manager-in-python/
https://fastapi.tiangolo.com/advanced/events/#lifespan

https://pandas.pydata.org/pandas-docs/stable/getting_started/index.html
https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.html#pandas.DataFrame
https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.html
https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.read_json.html
https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.json_normalize.html
https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.to_json.html
https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.io.json.build_table_schema.html
https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.read_sql.html
https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.read_sql_table.html
https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.to_sql.html
https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.read_sql_query.html

https://www.geeksforgeeks.org/python/python-object/
https://www.geeksforgeeks.org/python/aenter-in-python/
https://fastapi.tiangolo.com/advanced/events/#lifespan


# frontend sources
https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/figure
https://echarts.apache.org/examples/en/editor.html?c=bar-stack-borderRadius&lang=ts
https://echarts.apache.org/handbook/en/concepts/data-transform#filter-transform
https://echarts.apache.org/examples/en/index.html#chart-type-pie
https://echarts.apache.org/examples/en/editor.html?c=line-smooth

https://tanstack.com/table/latest/docs/framework/react/examples/virtualized-rows?utm_source=chatgpt.com