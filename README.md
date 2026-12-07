# Phish-Net

Phish-Net is a university machine learning project for four-class URL classification. It provides a two-tab Streamlit interface for URL/file extraction and dataset exploration.

## Deployment

Live app: https://appapppy-fuemtajyxnwj3moq95qk73.streamlit.app/

The instructor-accessible deployment uses a private app sign-in gate. The deployment password is managed only in Streamlit Community Cloud secrets and is not stored in this repository.

## Local setup

Install Python 3.14 and uv, then run the following commands from the repository root.

```console
uv sync --locked
uv run --locked streamlit run streamlit_app.py
```

Set a deployment password in Streamlit secrets:

```toml
[auth]
password = "replace-with-a-private-password"
```

Or set `PHISH_NET_PASSWORD` in the hosting environment. Do not commit secrets or uploaded files.

The training notebook and app use the expanded 40,000-row CSV with a stratified 70/30 training and test split in the notebook. See [data/README.md](data/README.md) for file paths, class counts and checksums. The [project plan](PROJECT_PLAN.md) describes the training protocol and application requirements.

Rebuild the ordered feature CSV from the repository root:

```console
uv run --locked python -m src.feature_extractor
```

Feature extraction represents an omitted web path as `/`. Keep the original URLs in the source CSV and regenerate the features and model artifacts together whenever feature definitions change.

Open [train_and_test.ipynb](notebooks/train_and_test.ipynb) in VS Code or Jupyter with the project Python environment. Run its cells in order to compare, tune, and evaluate the five models. The final cell writes the fitted pipelines and results to `artifacts/`. The app loads those files through [model_runtime.py](src/model_runtime.py).

After changing dependencies, regenerate the submission file with:

```console
uv export --locked --format requirements-txt --no-hashes --no-dev --no-emit-project --output-file requirements.txt
```
