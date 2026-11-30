# InsightFlow

InsightFlow is a local Streamlit analytics assistant for turning CSV and Excel files into useful, explainable insights. It supports data validation, profiling, cleaning, interactive exploration, anomaly detection, an actual-data home dashboard, optional local AI analysis, business reports, PDF exports, and Power BI-ready data bundles.

## Features

- Upload CSV, XLSX, and XLSM datasets with encoding, size, row-count, and schema validation.
- Review a data-backed dashboard with dataset count, record and column counts, quality signals, findings, and session activity.
- Profile columns, missing values, duplicates, cardinality, and numeric summaries.
- Clean missing values, duplicate rows, and numeric outliers with a transparent change log.
- Explore distributions, correlations, category breakdowns, and time trends with Plotly.
- Detect multivariate anomalies with Isolation Forest and inspect flagged records.
- Ask an optional local Ollama model for narrative analysis without executing model output.
- Generate KPI summaries, trend tables, category summaries, anomaly reports, and PDF reports.
- Export a Power BI-ready ZIP bundle containing clean CSV tables and a setup guide.

## Technology

- Python 3.10+ (the project is developed and tested with Python 3.11)
- Streamlit
- Pandas, NumPy, SciPy, and scikit-learn
- Plotly
- OpenPyXL
- ReportLab
- Optional Ollama for local language-model analysis

## Project layout

```text
InsightFlow/
|-- app.py                         Streamlit entry point and navigation
|-- config/settings.py             Environment-backed application settings
|-- modules/                       Streamlit page components
|   |-- upload.py
|   |-- profiling.py
|   |-- cleaning.py
|   |-- eda.py
|   |-- anomaly_detection.py
|   |-- ai_analyst.py
|   |-- reports.py
|   `-- powerbi.py
|-- services/                      Testable analytics and export services
|   |-- dashboard_service.py
|   |-- profiling_service.py
|   |-- cleaning_service.py
|   |-- eda_service.py
|   |-- anomaly_service.py
|   |-- ollama_service.py
|   |-- ai_analyst_service.py
|   |-- insights_service.py
|   |-- report_service.py
|   `-- powerbi_service.py
|-- utils/                         File parsing and presentation helpers
|   |-- session_state.py            Streamlit session-state helpers
|   `-- ui.py                       Shared theme and UI components
|-- tests/                         Automated unit and smoke tests
|-- data/                          Runtime folders; user data is ignored by Git
|-- .streamlit/config.toml         Committed UI theme configuration
|-- .env.example                   Safe configuration template
|-- requirements.txt               Python dependencies
`-- .gitignore                     Runtime and sensitive-file exclusions
```

## Setup on Windows

From the project directory:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks activation, run this once for the current user:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

The application opens at `http://localhost:8501`.

## Configuration

Copy `.env.example` to `.env` when custom settings are needed. `.env` is ignored by Git.

```text
INSIGHTFLOW_MAX_UPLOAD_SIZE_MB=100
INSIGHTFLOW_MAX_ROWS=1000000
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
OLLAMA_TIMEOUT_SECONDS=120
```

Upload limits protect the local app from accidentally loading an impractical file. The default analytics workflow works without Ollama. To enable the AI Analyst page, install Ollama locally, start its service, and pull a model such as `llama3.2`.

## Application workflow

1. Upload a dataset from the sidebar.
2. Review profiling results and choose cleaning operations.
3. Explore the cleaned data with interactive charts.
4. Run anomaly detection when the dataset contains suitable numeric features.
5. Use AI Analyst for optional narrative questions about the computed dataset summary.
6. Open Reports and Exports for business summaries and PDF output.
7. Open Power BI Exports to download a ZIP bundle, then follow Power BI Guide for import and relationship suggestions.

## UI design system

InsightFlow uses a centralized Streamlit presentation layer in `utils/ui.py`. It provides the premium dark theme, navy sidebar, blue/violet accents, shared page headers, rounded metric cards, empty states, and dark Plotly styling used across the application. The theme is configured in `.streamlit/config.toml` and does not add frontend dependencies.

## Testing and validation

Run the complete automated suite from the project directory:

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
.\.venv\Scripts\python.exe -m compileall app.py config modules services utils tests
```

The tests cover upload parsing, profiling, cleaning, EDA, anomaly detection, AI safety, report generation, Power BI exports, and application imports.

## Git and data hygiene

Runtime uploads and generated outputs are ignored only in their application or output directories. The repository does not globally ignore every CSV, Excel, or PDF file, so legitimate sample data and documentation can be tracked when intentionally added outside those private/output paths. Keep private files under `data/private/` and generated artifacts under `data/generated/`, `data/exports/`, `reports/`, or `exports/`.

## Security and privacy

- Uploaded datasets and generated exports remain local and are excluded from Git by default.
- `.env` files, private datasets, caches, and generated reports are ignored by scoped rules.
- Files are parsed as data and are never treated as executable code.
- Ollama receives only the bounded, aggregated context prepared by the application.
- Model responses are displayed as text and are never executed as Python or SQL.

## Development phases

1. Architecture and environment setup - complete
2. CSV/Excel upload and validation - complete
3. Automated profiling - complete
4. Cleaning and preprocessing - complete
5. Exploratory data analysis and interactive charts - complete
6. Isolation Forest anomaly detection - complete
7. Safe Ollama-powered analysis - complete
8. Business insights and downloadable reports - complete
9. Power BI exports and guide - complete
10. Testing, polish, and documentation - complete

## Future improvements

Potential follow-up work includes persistent user workspaces, richer dataset-specific report templates, scheduled refreshes, and authenticated multi-user deployment. The current application is intentionally local-first and keeps the core analytics path usable without external services.
