# Phish-Net

Phish-Net is a university machine learning project for four-class URL classification. Its Streamlit app provides prediction, dataset results, and a tuning lab.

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
| `uv run --no-sync phish` | Standard Mode with demo sign-in, single URL scans using five models, manual feature prediction, Train model and Data and results |
| `uv run --no-sync phishplus` | Plus Mode replaces Train model with Tuning lab and adds CSV, PDF and TXT scans, and the XGBoost + Random Forest option |
| `uv run --no-sync phishtest` | Discover and run the unittest suite in `tests/` |

On Windows PowerShell, use the installed launchers directly without activation or uv on PATH.

```powershell
.\.venv\Scripts\phish.exe
.\.venv\Scripts\phishplus.exe
.\.venv\Scripts\phishtest.exe
```

After activating the environment with `.\.venv\Scripts\Activate.ps1`, the short commands are `phish`, `phishplus` and `phishtest`. Stop the server with Ctrl+C. Arguments pass through, for example `phish --server.port=8502` or `phishtest -v`. Direct Streamlit deployment of `streamlit_app.py` defaults to Standard Mode. For Plus Mode use phishplus or pass -- --plus after the Streamlit script name. Both modes support labeled dataset previews. Choose Manual features in Predict to edit all 18 raw inputs and select a saved model.

In **Train model**, upload a labeled CSV with url and type columns, choose a classifier and train with fixed project settings on the full stratified 70% training partition. The other 30% stays reserved. Scan a URL on that tab using the session model. Predict continues to use saved models. Plus exposes advanced settings and quick sampling in Tuning lab.

The training notebook and app use the expanded 40,000-row CSV with a stratified 70/30 training and test split in the notebook. See [data/README.md](data/README.md) for file paths, class counts and checksums. The [project plan](PROJECT_PLAN.md) describes the training protocol and application requirements.

Rebuild the ordered feature CSV from the repository root:

```console
uv run --locked python -m src.feature_extractor
```

Feature extraction represents an omitted web path as `/`. Keep the original URLs in the source CSV and regenerate the features and model artifacts together whenever feature definitions change.

Open [train_and_test.ipynb](notebooks/train_and_test.ipynb) in VS Code or Jupyter with the project Python environment. Run sections 1-8 in order to compare, tune, and evaluate the five models. Section 8 writes the fitted pipelines and results to `artifacts/`. The app loads those files through [model_runtime.py](src/model_runtime.py).

For offline diagnostics, run [EDA](notebooks/eda.ipynb) sections 5 through 7 in order. These cover quality, split overlap and the Fold 3 group of 934 URLs. Shared offline checks live in [evaluation.py](src/evaluation.py). Run training section 9 separately in clean Jupyter kernels using the project environment. The latter compares grouped folds for 18, 19 and 23 features. Both diagnostics need the [pinned offline PSL](docs/EVALUATION_PROTOCOL.md). Set PHISHNET_PSL to the trusted CLI path if needed. Neither the course evaluation on the reused split nor the grouped development scores constitute independent final testing.

Run [training section 10](notebooks/train_and_test.ipynb) independently with the same offline PSL for the three Phase 6 grouped XGBoost comparisons. It reconstructs section 9 eligibility and reports population standard deviations. The 18-feature unweighted baseline remains deployed.

In **phishplus** under **Predict**, choose **XGBoost + Random Forest** to scan a URL or file with the weighted pair. Run [xgboost_random_forest.ipynb](notebooks/xgboost_random_forest.ipynb) to refit and export that option after updating the training data or base model settings.

After changing dependencies, regenerate the submission file with:

```console
uv export --locked --format requirements-txt --no-hashes --no-dev --no-emit-project --output-file requirements.txt
```
