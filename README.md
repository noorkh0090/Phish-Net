# Phish-Net

Phish-Net is a university machine learning project for four-class URL classification. Its Streamlit app provides prediction, dataset results and session training.

## Deployment

Live app: https://appapppy-fuemtajyxnwj3moq95qk73.streamlit.app/

The app opens with a demo sign-in. Enter any name and a made-up password to continue. Manage deployment access through Streamlit Community Cloud sharing settings.

## Local setup

Install Python 3.14 and uv, then run the following commands from the repository root.

```console
uv sync --locked --inexact
```

This installs the project in editable mode and keeps extra local tools such as Jupyter. Run one command at a time from this checkout. Repeat sync after changes to the lockfile or entry points.

| Command | Purpose |
| --- | --- |
| `uv run --no-sync phish` | Standard Mode with demo sign-in, URL and CSV/PDF/TXT scans, Data and results, and Train model |
| `uv run --no-sync phishplus` | Plus Mode adds advanced training controls and the XGBoost + Random Forest option |
| `uv run --no-sync phishtest` | Discover and run the unittest suite in `tests/` |

On Windows PowerShell, use the installed launchers directly without activation or uv on PATH.

```powershell
.\.venv\Scripts\phish.exe
.\.venv\Scripts\phishplus.exe
.\.venv\Scripts\phishtest.exe
```

After activating the environment with `.\.venv\Scripts\Activate.ps1`, the short commands are `phish`, `phishplus` and `phishtest`. Stop the server with Ctrl+C. Arguments pass through, for example `phish --server.port=8502` or `phishtest -v`. Direct Streamlit deployment of `streamlit_app.py` defaults to Standard Mode. For Plus Mode use phishplus or pass -- --plus after the Streamlit script name. Data and results shows only the approved 40,000-row sample and saved results. Predictions use features extracted automatically from URL text.

In **Predict**, enter a URL or select File. Choose a URL column for CSV uploads. PDF text and annotations retain page locations and TXT links retain line numbers. The default scan shows the primary result and all five saved predictions. Download results CSV includes source locations. Plus can export the selected pair's combined result instead.

In **Train model**, upload a labeled CSV with url and type columns and select one of five classifiers. Standard uses the existing defaults on the full stratified 70% training partition. Plus also offers quick sampling and editable hyperparameters. Scan from this tab with the temporary session model. Predict keeps using the saved pipelines.

The training notebook and app use [sample B](data/README.md) with 20,000 retained and 20,000 new URLs with a stratified 70/30 training and test split in the notebook. See [data/README.md](data/README.md) for file paths, class counts and checksums. The [project plan](PROJECT_PLAN.md) describes the training protocol and application requirements.

Rebuild the ordered feature CSV from the repository root:

```console
uv run --locked python -m src.feature_extractor
```

Feature extraction represents an omitted web path as `/`. Keep the original URLs in the source CSV and regenerate the features and model artifacts together whenever feature definitions change.

Open [train_and_test.ipynb](notebooks/train_and_test.ipynb) with the project kernel. Run sections 1-5 in order to compare the five models and view one feature importance heatmap. Section 6 replaces the five local pipelines, results JSON and [image used by Streamlit](report/feature-importance.png). The reused 30% test scores are exploratory.

[EDA](notebooks/eda.ipynb) contains the data checks. The [archived training notebook](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/notebooks/train_and_test.ipynb) preserves the earlier grids, grouped experiments and external evaluations. Its grouped diagnostics use the [pinned offline PSL](docs/EVALUATION_PROTOCOL.md).

In **phishplus** under **Predict**, choose **XGBoost + Random Forest** to scan a URL or file with the weighted pair. Run [xgboost_random_forest.ipynb](notebooks/xgboost_random_forest.ipynb) to refit and export that option after updating the training data or base model settings.

After changing dependencies, regenerate the submission file with:

```console
uv export --locked --format requirements-txt --no-hashes --no-dev --no-emit-project --output-file requirements.txt
```
