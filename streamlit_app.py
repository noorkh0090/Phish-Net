from pathlib import Path
import sys
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from src.feature_extractor import FEATURE_COLUMNS, WORKING_SAMPLE_PATH, extract_features
from src.feature_importance import importance_pairs, plot_importance
from src.file_extractor import (
    ExtractedURL, extract_urls_from_csv, extract_urls_from_pdf, extract_urls_from_text,
)
from src.model_runtime import (
    ENSEMBLE_NAME, TRUSTED_MODEL_FILES, load_results, predict_ensemble_urls, predict_fitted_urls,
    predict_manual, predict_urls,
)


PROJECT_ROOT = Path(__file__).resolve().parent
EXTENDED = "--plus" in sys.argv[1:]
TRAINING_TAB = "Tuning lab" if EXTENDED else "Train model"


def show_demo_sign_in() -> bool:
    if st.session_state.get("demo_entered"):
        return True

    st.title("Phish-Net")
    st.subheader("Demo sign-in")
    st.caption("Use any name and a made-up password to continue.")
    with st.form("sign-in"):
        name = st.text_input("Name")
        password = st.text_input("Demo password", type="password")
        submitted = st.form_submit_button("Continue")
    if submitted:
        if name.strip() and password.strip():
            st.session_state["demo_entered"] = True
            st.rerun()
        st.error("Enter a name and a demo password.")
    return False


def scan_input(key: str) -> tuple[str, list[ExtractedURL]] | None:
    mode = st.radio("Input", ["URL", "File"], horizontal=True, key=f"{key}-mode") if EXTENDED else "URL"
    if mode == "URL":
        url = st.text_input("URL", key=f"{key}-url").strip()
        submitted = st.button("Scan", key=f"{key}-button", type="primary", disabled=not url)
        if not submitted:
            return
        items = [ExtractedURL(url, "Direct input")]
    else:
        upload = st.file_uploader("CSV, PDF or TXT file", type=["csv", "pdf", "txt"], key=f"{key}-file")
        if upload is None:
            return
        content = upload.getvalue()
        extension = Path(upload.name).suffix.lower()
        try:
            if extension == ".csv":
                columns = pd.read_csv(pd.io.common.StringIO(content.decode("utf-8-sig")), nrows=0).columns.tolist()
                column = st.selectbox("CSV URL column", columns, index=columns.index("url") if "url" in columns else 0,
                                      key=f"{key}-column")
            if not st.button("Scan", key=f"{key}-button", type="primary"):
                return
            if extension == ".csv":
                _, items = extract_urls_from_csv(content, column)
            elif extension == ".pdf":
                items = extract_urls_from_pdf(content)
            else:
                items = extract_urls_from_text(content.decode("utf-8-sig"))
        except (UnicodeDecodeError, ValueError, RuntimeError) as error:
            st.error(f"The file could not be scanned: {error}")
            return
        if not items:
            st.warning("No usable URLs were found in the uploaded file.")
            return
    return mode, items


def manual_view() -> None:
    st.caption("Edit the 18 raw values for example.org or enter your own. The saved pipeline applies scaling.")
    defaults = extract_features("example.org")
    with st.form("manual"):
        model = st.selectbox("Saved model", list(TRUSTED_MODEL_FILES), key="manual-model")
        columns = st.columns(3)
        values = {}
        for i, name in enumerate(FEATURE_COLUMNS):
            ratio = name == "digit_ratio"
            binary = name.startswith(("host_is_", "host_has_", "has_"))
            values[name] = columns[i % 3].number_input(
                name, min_value=0.0 if ratio else 0,
                max_value=1.0 if ratio else 1 if binary else None,
                value=float(defaults[name]) if ratio else int(defaults[name]),
                step=0.001 if ratio else 1, format="%.6f" if ratio else "%d",
            )
        if st.form_submit_button("Predict from features"):
            try:
                label, _ = predict_manual(PROJECT_ROOT, model, values)
                st.write(f"{model} predicted class: {label}")
            except (OSError, ValueError, KeyError, RuntimeError) as error:
                st.error(f"Prediction failed: {error}")


def prediction_view() -> None:
    st.subheader("Predict")
    if st.radio("Input method", ["Scan", "Manual features"], horizontal=True, key="method") == "Manual features":
        manual_view()
        return
    use_ensemble = EXTENDED and st.segmented_control(
        "Prediction mode", ["All five models", ENSEMBLE_NAME],
        default="All five models", key="prediction-mode",
    ) == ENSEMBLE_NAME
    scan = scan_input("scan")
    if scan is None:
        return
    mode, items = scan
    urls = [item.url for item in items]

    try:
        if use_ensemble:
            with st.spinner(f"Scanning with {ENSEMBLE_NAME}..."):
                primary = predict_ensemble_urls(PROJECT_ROOT, urls)
        else:
            winner = load_results(PROJECT_ROOT)["selected_model"]
            with st.spinner("Scanning with five models..."):
                predictions = predict_urls(PROJECT_ROOT, urls)
            primary = predictions[winner]
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        st.error(f"The scan could not complete: {error}")
        return

    if mode == "URL":
        if primary[0] is None:
            st.error("Invalid URL. Enter a web address with a valid hostname.")
            return
        if primary[0] == "benign":
            st.info("Predicted class: benign")
        else:
            st.warning(f"Predicted class: {primary[0]}")
    else:
        st.dataframe(pd.DataFrame({
            "URL": [item.url for item in items],
            "Source": [item.source for item in items],
            "Predicted class": [label if label is not None else "Invalid URL" for label in primary],
        }), hide_index=True)
    if use_ensemble:
        st.caption(f"Combined prediction from {ENSEMBLE_NAME}.")
        return

    st.caption(f"Primary prediction from {winner}, selected by cross-validation.")

    with st.expander("Predictions from all five models"):
        if mode == "URL":
            details = pd.DataFrame({"Model": list(predictions),
                                    "Predicted class": [labels[0] for labels in predictions.values()]})
        else:
            details = pd.DataFrame({"URL": [item.url for item in items],
                                    "Source": [item.source for item in items], **predictions})
        st.dataframe(details, hide_index=True)


def reset_lab_upload() -> None:
    for key in ("lab_data", "lab_features", "lab_fit"):
        st.session_state.pop(key, None)


def training_view() -> None:
    from src.tuning import FAST_TRAIN_ROWS, PARAMETERS, Choice, fit_experiment, training_features, training_rows

    st.subheader(TRAINING_TAB)
    st.caption("Train and scan using your own data. Upload a labeled CSV with url and type columns.")
    upload = st.file_uploader("Training CSV", type=["csv"], key="lab-upload", on_change=reset_lab_upload)
    model_name = st.selectbox("Algorithm", list(PARAMETERS), key="lab-model")
    rules = PARAMETERS[model_name]
    ready = upload is not None or "lab_data" in st.session_state
    with st.form(f"lab-settings-{model_name}"):
        fast = False
        params = {name: rule.default for name, rule in rules.items()}
        if EXTENDED:
            mode = st.radio("Training size", [f"Quick sample (up to {FAST_TRAIN_ROWS:,} training rows)", "Full training partition"],
                            horizontal=True, key="lab-training-size")
            st.caption("A stratified 30% of the uploaded data is reserved. Quick mode samples from the training partition.")
            fast = mode.startswith("Quick")
            columns = st.columns(2)
            for index, (name, rule) in enumerate(rules.items()):
                with columns[index % len(columns)]:
                    key = f"lab-param-{model_name}-{name}"
                    if isinstance(rule, Choice):
                        params[name] = st.selectbox(
                            rule.label, rule.options, index=rule.options.index(rule.default), key=key,
                            format_func=lambda value: {None: "Default", True: "Enabled", False: "Disabled"}.get(value, value),
                        )
                    else:
                        params[name] = st.number_input(
                            rule.label, min_value=rule.minimum, max_value=rule.maximum, value=rule.default,
                            step=rule.step, format="%.6g" if isinstance(rule.step, float) else None, key=key,
                        )
                    st.caption(rule.note)
        else:
            st.caption("Train with fixed settings on the full 70% training split. The remaining 30% stays reserved. Your model is temporary and runs on this tab only.")
        train = st.form_submit_button("Train model", type="primary", key="lab-train", disabled=not ready)

    if not ready:
        st.info("Upload a training CSV to enable fitting.")
        return

    try:
        if train:
            st.session_state.pop("lab_fit", None)
            started = perf_counter()
            with st.spinner(f"Training {model_name} on the uploaded data..."):
                if "lab_data" not in st.session_state:
                    st.session_state["lab_data"] = (upload.name, *training_rows(upload.getvalue()))
                _, rows, _, _ = st.session_state["lab_data"]
                cached = st.session_state.get("lab_features")
                if cached is None or cached[0] != fast:
                    cached = (fast, *training_features(rows, fast))
                    st.session_state["lab_features"] = cached
                _, features, labels, classes = cached
                pipeline = fit_experiment(model_name, params, features, labels)
            st.session_state["lab_fit"] = {
                "model": model_name, "params": params, "pipeline": pipeline, "classes": classes,
                "rows": len(features), "seconds": perf_counter() - started,
            }
    except (OSError, ValueError, RuntimeError) as error:
        st.error(f"Training could not be prepared: {error}")
        return

    if "lab_data" in st.session_state:
        filename, rows, reserved, invalid = st.session_state["lab_data"]
        st.caption(f"{filename} · {len(rows):,} training rows available · {reserved:,} rows reserved")
        if invalid:
            st.caption(f"Skipped {invalid:,} rows with invalid URLs.")

    active = st.session_state.get("lab_fit")
    if active is None or active["model"] != model_name:
        st.info("Train a model with these settings to enable scanning.")
        return

    st.caption(f"Active model · {model_name} · {active['rows']:,} fitted rows · {active['seconds']:.2f}s")
    if EXTENDED:
        with st.expander("Applied settings"):
            st.write(active["params"])
    scan = scan_input("lab-scan")
    if scan is None:
        return
    _, items = scan
    try:
        with st.spinner("Scanning with your trained model..."):
            labels = predict_fitted_urls(active["pipeline"], active["classes"], [item.url for item in items])
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        st.error(f"The scan could not complete: {error}")
        return
    st.dataframe(pd.DataFrame({
        "URL": [item.url for item in items],
        "Source": [item.source for item in items],
        "Trained model prediction": [label if label is not None else "Invalid URL" for label in labels],
    }), hide_index=True)


@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


def feature_importance_view(saved: dict) -> None:
    st.subheader("Feature importance")
    comparison = saved.get("permutation_feature_importance", {})
    if comparison:
        st.caption(
            f"Compare the five test permutation charts using the same {comparison['test_sample_rows']:,} test URLs."
        )

    for charts, explanation in importance_pairs(saved):
        with st.container(border=True):
            for slot, (name, values, label) in zip(st.columns(len(charts)), charts, strict=True):
                fig, axis = plt.subplots(figsize=(8, 6), layout="constrained")
                plot_importance(axis, name, values, label)
                slot.pyplot(fig, alt=f"Feature importance for {name}")
                plt.close(fig)
            st.caption(explanation)

    figure_path = PROJECT_ROOT / "report" / "feature-importance.png"
    if comparison and figure_path.is_file():
        st.download_button("Download comparison for all five models", figure_path.read_bytes(),
                           file_name=figure_path.name, mime="image/png", on_click="ignore")


def roc_view(model_name: str, test: dict, class_order: list[str]) -> None:
    st.subheader("ROC curves")
    curves = test.get("roc_curves_ovr")
    if not curves or any(label not in curves for label in class_order):
        st.info("ROC curves are unavailable in this results export. Run the evaluation and export cells in the training notebook.")
        return

    fig, axis = plt.subplots(figsize=(7, 4), layout="constrained")
    for label in class_order:
        curve = curves[label]
        axis.plot(curve["fpr"], curve["tpr"], label=f"{label} (AUC {curve['auc']:.3f})")
    axis.plot([0, 1], [0, 1], color="0.5", linestyle=":", label="Random ranking")
    axis.set(xlim=(0, 1), ylim=(0, 1.02), xlabel="False positive rate", ylabel="True positive rate",
             title=f"{model_name} · Macro-AUC {test['roc_auc_ovr_macro']:.3f}")
    axis.legend(loc="lower right")
    st.pyplot(fig, alt=f"Held-out one-vs-rest ROC curves for {model_name}")
    plt.close(fig)


def data_view() -> None:
    st.subheader("Data and results")
    source = st.radio("Dataset", ["Sample", "Upload labeled CSV"], horizontal=True)
    if source == "Sample":
        frame = load_data(str(PROJECT_ROOT / WORKING_SAMPLE_PATH))
    else:
        uploaded = st.file_uploader("Labeled URL CSV", type=["csv"], key="labeled-csv")
        if uploaded is None:
            st.info("Upload a CSV with `url` and `type` columns.")
            return
        try:
            frame = pd.read_csv(uploaded)
        except pd.errors.ParserError as error:
            st.error(f"The CSV could not be read: {error}")
            return
        missing = {"url", "type"} - set(frame.columns)
        if missing:
            st.error("Missing required column(s): " + ", ".join(sorted(missing)))
            return

    st.write(f"{len(frame):,} rows")
    st.dataframe(frame.head(20), alt="Preview of the selected URL dataset")
    if "type" in frame.columns:
        counts = frame["type"].value_counts()
        fig, axis = plt.subplots()
        counts.plot(kind="bar", ax=axis)
        axis.set_xlabel("Class")
        axis.set_ylabel("Rows")
        st.pyplot(fig)
        st.dataframe(counts.rename("count"))

    try:
        saved = load_results(PROJECT_ROOT)
    except (FileNotFoundError, ValueError, KeyError) as error:
        st.error(f"Saved results unavailable: {error}")
        return

    st.subheader("Saved model results")
    split = saved["split"]
    st.caption(f"Saved training run: {split['train']:,} training URLs and {split['test']:,} test URLs.")
    st.caption("F1 gives each of the four URL classes equal weight.")
    comparison = []
    for row in saved["models"]:
        comparison.append({
            "Model": row["model"],
            "CV accuracy": row["cv_accuracy_mean"],
            "CV F1": row["cv_macro_f1_mean"],
            "Test accuracy": row["test"]["accuracy"],
            "Test precision": row["test"]["precision_macro"],
            "Test recall": row["test"]["test_recall_macro"]
            if "test_recall_macro" in row["test"]
            else row["test"]["recall_macro"],
            "Test F1": row["test"]["f1_macro"],
            "Test ROC-AUC": row["test"]["roc_auc_ovr_macro"],
        })
    st.dataframe(
        pd.DataFrame(comparison).set_index("Model").style.format("{:.4f}"),
        alt="Cross-validation and test results for the saved models",
    )

    model_name = st.selectbox(
        "Model for confusion matrix and ROC curves",
        [row["model"] for row in saved["models"]],
        index=[row["model"] for row in saved["models"]].index(saved["selected_model"]),
        key="evaluation-model",
    )
    selected = next(row for row in saved["models"] if row["model"] == model_name)
    matrix = np.asarray(selected["test"]["confusion_matrix"])
    fig, axis = plt.subplots()
    image = axis.imshow(matrix, cmap="Blues")
    axis.set_xticks(range(len(saved["class_order"])))
    axis.set_yticks(range(len(saved["class_order"])))
    axis.set_xticklabels(saved["class_order"], rotation=45, ha="right")
    axis.set_yticklabels(saved["class_order"])
    axis.set_xlabel("Predicted")
    axis.set_ylabel("Actual")
    for row_index in range(matrix.shape[0]):
        for column_index in range(matrix.shape[1]):
            axis.text(column_index, row_index, str(matrix[row_index, column_index]),
                      ha="center", va="center")
    fig.colorbar(image, ax=axis)
    st.pyplot(fig, alt=f"Held-out confusion matrix for {model_name}")
    plt.close(fig)

    roc_view(model_name, selected["test"], saved["class_order"])
    feature_importance_view(saved)


st.set_page_config(page_title="Phish-Net", page_icon="🛡️", layout="wide")
if not show_demo_sign_in():
    st.stop()

st.title("🛡️ Phish-Net")
predict_tab, data_tab, training_tab = st.tabs(
    ["Predict", "Data and results", TRAINING_TAB], key="main-tab", on_change="rerun"
)
if predict_tab.open:
    with predict_tab:
        prediction_view()
if data_tab.open:
    with data_tab:
        data_view()
if training_tab.open:
    with training_tab:
        training_view()
