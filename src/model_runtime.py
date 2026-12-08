"""Load trusted project artifacts and run the same ordered URL feature schema."""

import json
from pathlib import Path

import joblib
import pandas as pd

from src.data_prep import CLASSES
from src.feature_extractor import FEATURE_COLUMNS, FEATURE_SCHEMA_VERSION, extract_features


TRUSTED_MODEL_FILES = {
    "Gaussian Naive Bayes": "gaussian_naive_bayes.joblib",
    "Decision Tree": "decision_tree.joblib",
    "Random Forest": "random_forest.joblib",
    "XGBoost": "xgboost.joblib",
    "Support Vector Machine (SVM)": "svm.joblib",
}


def load_results(root: Path) -> dict:
    results_path = root / "artifacts" / "results.json"
    results = json.loads(results_path.read_text(encoding="utf-8"))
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
    return pd.DataFrame(map(extract_features, urls), columns=list(FEATURE_COLUMNS), dtype=float)


def _predict_labels(pipeline, valid: pd.DataFrame, class_order, row_count: int) -> list[str | None]:
    labels = [None] * row_count
    if not valid.empty:
        for index, label in zip(valid.index, pipeline.predict(valid), strict=True):
            labels[index] = class_order[int(label)]
    return labels


def predict_fitted_urls(pipeline, class_order, urls: list[str]) -> list[str | None]:
    frame = url_feature_frame(urls)
    return _predict_labels(pipeline, frame.loc[frame["hostname_length"].notna()], class_order, len(frame))


def predict_urls(root: Path, urls: list[str]) -> dict[str, list[str | None]]:
    """Classify usable URLs and leave invalid entries at their original positions."""
    frame = url_feature_frame(urls)
    valid = frame.loc[frame["hostname_length"].notna()]
    if valid.empty:
        return {name: [None] * len(urls) for name in TRUSTED_MODEL_FILES}

    class_order = load_results(root)["class_order"]
    return {
        name: _predict_labels(load_model(root, name), valid, class_order, len(frame))
        for name in TRUSTED_MODEL_FILES
    }


def predict_url(root: Path, model_name: str, url: str) -> tuple[str, dict[str, float]]:
    features = extract_features(url)
    if features["hostname_length"] is None:
        raise ValueError("Enter a web URL with a valid hostname.")
    return predict_manual(root, model_name, features)


def predict_manual(root: Path, model_name: str, values: dict) -> tuple[str, dict[str, float]]:
    frame = pd.DataFrame([values], columns=list(FEATURE_COLUMNS), dtype=float)
    pipeline = load_model(root, model_name)
    results = load_results(root)
    predicted_id = int(pipeline.predict(frame)[0])
    probabilities = {}
    if hasattr(pipeline, "predict_proba"):
        scores = pipeline.predict_proba(frame)[0]
        probabilities = {
            results["class_order"][int(label)]: float(score)
            for label, score in zip(pipeline.classes_, scores, strict=True)
        }
    return results["class_order"][predicted_id], probabilities
