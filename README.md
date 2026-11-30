# InsightFlow

InsightFlow is a local, Streamlit-based analytics assistant for uploading datasets, profiling data, cleaning records, exploring trends, detecting statistical anomalies, and generating business insights with an optional local Ollama model.

This repository is being built incrementally. Phases 1–7 establish the application shell, validated data workflow, visual analytics, anomaly detection, and safe local AI analysis; additional reporting and Power BI modules will be added and tested separately.

## Technology stack

- Python 3.11
- Streamlit
- Pandas and NumPy
- SciPy and scikit-learn
- Plotly
- OpenPyXL
- Ollama for optional local language-model analysis
- ReportLab for PDF exports

## Project layout

```text
InsightFlow/
├── app.py
├── config/
│   └── settings.py
├── modules/
│   └── upload.py         # CSV/Excel upload and preview
├── services/             # Analytics and integration services
│   └── profiling_service.py
│   └── cleaning_service.py
│   └── eda_service.py
│   └── anomaly_service.py
│   └── ollama_service.py
│   └── ai_analyst_service.py
│   └── insights_service.py
│   └── report_service.py
├── utils/                # Validation and file helpers
├── data/
│   ├── uploads/
│   ├── processed/
│   └── exports/
├── tests/
│   └── test_upload.py
├── requirements.txt
├── .env.example
└── .gitignore
```

## Windows PowerShell setup

From the project directory:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks activation, run the following once in the current user scope:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

The application opens at `http://localhost:8501`.

## Phase 2 upload workflow

Open **Upload Dataset** in the sidebar and choose a `.csv`, `.xlsx`, or `.xlsm` file. CSV files support common UTF-8, Windows-1252, and Latin-1 encodings. Excel workbooks expose a worksheet selector before loading.

Files are parsed in memory and validated before they enter the session. The default limits are 100 MB per file and 1,000,000 rows; override them with `INSIGHTFLOW_MAX_UPLOAD_SIZE_MB` and `INSIGHTFLOW_MAX_ROWS`. Duplicate or blank column names, empty files, unsupported extensions, and oversized datasets are rejected with a readable error.

After loading, the app keeps the original dataframe in Streamlit session state and displays row/column counts, missing values, duplicate rows, column types, unique values, and a 100-row preview.

## Ollama setup

Ollama is optional until the AI analyst phase. Install Ollama locally, start its service, and pull a model such as `llama3.2`. The defaults can be overridden through `.env` or environment variables:

```text
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

## Development phases

1. Architecture and environment setup ✅
2. CSV/Excel upload and validation ✅
3. Automated profiling ✅
4. Data cleaning and preprocessing ✅
5. Exploratory data analysis and interactive charts ✅
6. Isolation Forest anomaly detection ✅
7. Safe Ollama-powered analysis ✅
3. Automated profiling
4. Cleaning and preprocessing
5. EDA and interactive visualizations
6. Isolation Forest anomaly detection
7. Safe Ollama-powered analysis
8. Business insights and downloadable reports
9. Power BI exports and guide
10. Testing, polish, and documentation

## Security principles

- Uploaded files are treated as data, never executable code.
- LLM responses will not be executed as Python or SQL.
- Calculated values will be produced by validated application operations.
- Ollama is optional; the non-AI analytics workflow remains functional without it.
- Model output is displayed as text only and is never executed as Python or SQL.

