# Phish-Net

Phish-Net is a university machine learning project for four-class URL classification. Its Streamlit app provides prediction, dataset results, and a tuning lab.

## Deployment

Live app: https://appapppy-fuemtajyxnwj3moq95qk73.streamlit.app/

The app opens with a demo sign-in. Enter any name and a made-up password to continue. Manage deployment access through Streamlit Community Cloud sharing settings.

## Local setup

Install Python 3.14 and uv, then run the following commands from the repository root.

```console
uv sync --locked
uv run --locked streamlit run streamlit_app.py
```

The training notebook and app use the expanded 40,000-row CSV with a stratified 70/30 training and test split in the notebook. See [data/README.md](data/README.md) for file paths, class counts and checksums. The [project plan](PROJECT_PLAN.md) describes the training protocol and application requirements.

Rebuild the ordered feature CSV from the repository root:

```console
uv run --locked python -m src.feature_extractor
```

Feature extraction represents an omitted web path as `/`. Keep the original URLs in the source CSV and regenerate the features and model artifacts together whenever feature definitions change.

Open [train_and_test.ipynb](notebooks/train_and_test.ipynb) in VS Code or Jupyter with the project Python environment. Run sections 1-8 in order to compare, tune, and evaluate the five models. Section 8 writes the fitted pipelines and results to `artifacts/`. The app loads those files through [model_runtime.py](src/model_runtime.py).

For read-only diagnostics, run [EDA](notebooks/eda.ipynb) section 5 and training section 9 separately in clean Jupyter kernels using the project environment. The latter compares grouped folds for 18, 19 and 23 features. Both diagnostics need the [pinned offline PSL](docs/EVALUATION_PROTOCOL.md). Set PHISHNET_PSL to the trusted CLI path if needed. Neither the course evaluation on the reused split nor the grouped development scores constitute independent final testing.

In **Predict**, choose **XGBoost + Random Forest** to scan a URL or file with the weighted pair. Run [xgboost_random_forest.ipynb](notebooks/xgboost_random_forest.ipynb) to refit and export that option after updating the training data or base model settings.

After changing dependencies, regenerate the submission file with:

```console
uv export --locked --format requirements-txt --no-hashes --no-dev --no-emit-project --output-file requirements.txt
```
