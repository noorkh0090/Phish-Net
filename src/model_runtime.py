"""Load trusted project artifacts and run the same ordered URL feature schema."""

import json
from pathlib import Path

import joblib
import pandas as pd

from src.feature_extractor import CLASSES, FEATURE_COLUMNS, FEATURE_SCHEMA_VERSION, extract_features


TRUSTED_MODEL_FILES = {
    "Gaussian Naive Bayes": "gaussian_naive_bayes.joblib",
    "Decision Tree": "decision_tree.joblib",
    "Random Forest": "random_forest.joblib",
    "XGBoost": "xgboost.joblib",
    "Support Vector Machine (SVM)": "svm.joblib",
}
ENSEMBLE_NAME = "XGBoost + Random Forest"
ENSEMBLE_FILE = Path("artifacts/models/xgboost_random_forest.joblib")
ENSEMBLE_WEIGHTS = {"XGBoost": 0.20, "Random Forest": 0.80}
ENSEMBLE_PHISHING_OFFSET = 0.05


def load_results(root: Path) -> dict:
    results = json.loads((root / "artifacts/results.json").read_text(encoding="utf-8"))
    if results.get("feature_order") != list(FEATURE_COLUMNS):
        raise ValueError("Saved feature order does not match the shared extractor.")
    if results.get("feature_schema_version") != FEATURE_SCHEMA_VERSION:
        raise ValueError("The saved models require a fresh export from the training notebook.")
    if results["class_order"] != list(CLASSES):
        raise ValueError("Unexpected saved class order.")
    return results


def load_model(root: Path, model_name: str):
    if model_name not in TRUSTED_MODEL_FILES:
        raise ValueError("Only trusted project models may be loaded.")
    path = root / "artifacts" / "models" / TRUSTED_MODEL_FILES[model_name]
    if not path.is_file():
        raise FileNotFoundError(f"Missing saved model: {path}")
    return joblib.load(path)


def url_feature_frame(urls) -> pd.DataFrame:
    rows = (extract_features(url, validate_host=True) for url in urls)
    return pd.DataFrame(rows, columns=FEATURE_COLUMNS, dtype=float)


def _predict_labels(predict, valid: pd.DataFrame, class_order, row_count: int) -> list[str | None]:
    """Keep invalid inputs in place for single, batch and combined predictions."""
    labels = [None] * row_count
    if not valid.empty:
        for index, label in zip(valid.index, predict(valid), strict=True):
            labels[index] = class_order[int(label)]
    return labels


def predict_fitted_urls(pipeline, class_order, urls: list[str]) -> list[str | None]:
    frame = url_feature_frame(urls)
    return _predict_labels(pipeline.predict, frame.dropna(subset=["hostname_length"]), class_order, len(frame))


def predict_urls(root: Path, urls: list[str]) -> dict[str, list[str | None]]:
    """Classify usable URLs and leave invalid entries at their original positions."""
    frame = url_feature_frame(urls)
    valid = frame.dropna(subset=["hostname_length"])
    if valid.empty:
        return {name: [None] * len(urls) for name in TRUSTED_MODEL_FILES}

    class_order = load_results(root)["class_order"]
    return {name: _predict_labels(load_model(root, name).predict, valid, class_order, len(frame))
            for name in TRUSTED_MODEL_FILES}


def ensemble_class_ids(models, features: pd.DataFrame):
    """Combine scores in class order and return the highest-scoring class IDs."""
    scores = sum(weight * models[name].predict_proba(features) for name, weight in ENSEMBLE_WEIGHTS.items())
    scores[:, CLASSES.index("phishing")] += ENSEMBLE_PHISHING_OFFSET
    return scores.argmax(axis=1)


def predict_ensemble_urls(root: Path, urls: list[str]) -> list[str | None]:
    """Classify valid URLs using the separately fitted XGBoost and Random Forest pair."""
    frame = url_feature_frame(urls)
    valid = frame.dropna(subset=["hostname_length"])
    if valid.empty:
        return [None] * len(frame)

    bundle = joblib.load(root / ENSEMBLE_FILE)
    if (bundle["feature_schema_version"] != FEATURE_SCHEMA_VERSION
            or bundle["feature_order"] != list(FEATURE_COLUMNS)
            or bundle["class_order"] != list(CLASSES)):
        raise ValueError("Regenerate the ensemble from notebooks/xgboost_random_forest.ipynb for the current schema.")

    return _predict_labels(lambda x: ensemble_class_ids(bundle["models"], x), valid, CLASSES, len(frame))


def predict_url(root: Path, model_name: str, url: str) -> tuple[str, dict[str, float]]:
    frame = url_feature_frame([url])
    if frame.hostname_length.isna().any():
        raise ValueError("Enter a web URL with a valid hostname.")
    pipeline = load_model(root, model_name)
    classes = load_results(root)["class_order"]
    predicted = classes[int(pipeline.predict(frame)[0])]
    if not hasattr(pipeline, "predict_proba"):
        return predicted, {}
    scores = pipeline.predict_proba(frame)[0].astype(float)
    names = (classes[int(label)] for label in pipeline.classes_)
    return predicted, dict(zip(names, (scores / scores.sum()).tolist(), strict=True))
