from io import StringIO
from pathlib import Path
import sys
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from src.feature_extractor import WORKING_SAMPLE_PATH
from src.file_extractor import ExtractedURL, extract_urls_from_csv, extract_urls_from_pdf, extract_urls_from_text
from src.model_runtime import ENSEMBLE_NAME, load_results, predict_ensemble_urls, predict_fitted_urls, predict_urls


PROJECT_ROOT = Path(__file__).resolve().parent
EXTENDED = "--plus" in sys.argv[1:]


def scan_input(key: str) -> tuple[str, list[ExtractedURL]] | None:
    mode = st.radio("Input", ["URL", "File"], horizontal=True, key=f"{key}-mode")
    if mode == "URL":
        url = st.text_input("URL", key=f"{key}-url").strip()
        if st.button("Scan", key=f"{key}-button", type="primary", disabled=not url):
            return mode, [ExtractedURL(url, "Direct input")]
        return

    upload = st.file_uploader("CSV, PDF or TXT file", type=["csv", "pdf", "txt"], key=f"{key}-file")
    if upload is None:
        return
    content = upload.getvalue()
    extension = Path(upload.name).suffix.lower()
    try:
        if extension == ".csv":
            columns = pd.read_csv(StringIO(content.decode("utf-8-sig")), nrows=0).columns.tolist()
            default = columns.index("url") if "url" in columns else 0
            column = st.selectbox("CSV URL column", columns, index=default, key=f"{key}-column")
        if not st.button("Scan", key=f"{key}-button", type="primary"):
            return
        if extension == ".csv":
            _, items = extract_urls_from_csv(content, column)
        elif extension == ".pdf":
            items = extract_urls_from_pdf(content)
        else:
            lines = content.decode("utf-8-sig").splitlines()
            items = [url for i, line in enumerate(lines, 1) for url in extract_urls_from_text(line, f"line {i}")]
    except (UnicodeDecodeError, ValueError, RuntimeError) as error:
        st.error(f"The file could not be scanned: {error}")
        return
    if items:
        return mode, items
    st.warning("No usable URLs were found in the uploaded file.")


def scan_results(items, labels, column="Predicted class"):
    return pd.DataFrame({"URL": [item.url for item in items], "Source": [item.source for item in items],
                         column: [label or "Invalid URL" for label in labels]})


def prediction_view() -> None:
    st.subheader("Predict")
    use_ensemble = EXTENDED and st.segmented_control(
        "Prediction mode", ["All five models", ENSEMBLE_NAME],
        default="All five models", key="prediction-mode",
    ) == ENSEMBLE_NAME
    if not (scan := scan_input("scan")):
        return
    mode, items = scan
    urls = [item.url for item in items]

    try:
        with st.spinner(f"Scanning with {ENSEMBLE_NAME if use_ensemble else 'five models'}..."):
            if use_ensemble:
                primary = predict_ensemble_urls(PROJECT_ROOT, urls)
            else:
                winner = load_results(PROJECT_ROOT)["selected_model"]
                predictions = predict_urls(PROJECT_ROOT, urls)
                primary = predictions[winner]
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        st.error(f"The scan could not complete: {error}")
        return

    results = scan_results(items, primary)
    if mode == "URL":
        if primary[0] is None:
            st.error("Invalid URL. Enter a web address with a valid hostname.")
            return
        message = st.info if primary[0] == "benign" else st.warning
        message(f"Predicted class: {primary[0]}")
    else:
        st.dataframe(results, hide_index=True)

    if use_ensemble:
        st.caption(f"Combined prediction from {ENSEMBLE_NAME}.")
    else:
        st.caption(f"Primary prediction from {winner}, selected by cross-validation.")
        results = results.assign(**predictions)
        with st.expander("Predictions from all five models"):
            if mode == "URL":
                details = pd.DataFrame({"Model": list(predictions),
                                        "Predicted class": [labels[0] for labels in predictions.values()]})
            else:
                details = results.drop(columns="Predicted class")
            st.dataframe(details, hide_index=True)

    # Keep spreadsheet programs from interpreting untrusted URL text as formulas.
    risky = results.URL.str.match(r"\s*[=+@-]")
    results.loc[risky, "URL"] = "'" + results.loc[risky, "URL"]
    st.download_button("Download results CSV", results.to_csv(index=False).encode("utf-8-sig"),
                       file_name="predictions.csv", mime="text/csv", on_click="ignore")


def reset_lab_upload() -> None:
    for key in ("lab_data", "lab_features", "lab_fit"):
        st.session_state.pop(key, None)


def training_view() -> None:
    from src.tuning import FAST_TRAIN_ROWS, PARAMETERS, Choice, fit_experiment, training_features, training_rows

    st.subheader("Train model")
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
            st.caption("Train with fixed settings on 70% of usable rows. The remaining 30% stays reserved.")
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
    if not (scan := scan_input("lab-scan")):
        return
    _, items = scan
    try:
        with st.spinner("Scanning with your trained model..."):
            labels = predict_fitted_urls(active["pipeline"], active["classes"], [item.url for item in items])
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        st.error(f"The scan could not complete: {error}")
        return
    st.dataframe(scan_results(items, labels, "Trained model prediction"), hide_index=True)


@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


def feature_importance_view() -> None:
    st.subheader("Feature importance")
    path = PROJECT_ROOT / "report" / "feature-importance.png"
    if not path.is_file():
        st.warning("The feature importance report is unavailable.")
        return
    image = path.read_bytes()
    st.image(image, alt="F1 drop for each of the 18 URL features across all five models")
    st.caption("Darker cells indicate a larger drop in F1 when the feature is shuffled.")
    st.download_button("Download comparison for all five models", image,
                       file_name=path.name, mime="image/png", on_click="ignore")


def roc_view(model_name: str, test: dict, class_order: list[str]) -> None:
    st.subheader("ROC curves")
    curves = test.get("roc_curves_ovr")
    if not curves or not set(class_order).issubset(curves):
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
    frame = load_data(str(PROJECT_ROOT / WORKING_SAMPLE_PATH))
    st.write(f"{len(frame):,} rows")
    st.dataframe(frame.head(20), alt="Preview of the selected URL dataset")
    counts = frame["type"].value_counts()
    fig, ax = plt.subplots()
    counts.plot.bar(ax=ax, xlabel="Class", ylabel="Rows")
    st.pyplot(fig)
    plt.close(fig)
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
    models = {row["model"]: row for row in saved["models"]}
    comparison = []
    for name, row in models.items():
        test = row["test"]
        recall = test["test_recall_macro"] if "test_recall_macro" in test else test["recall_macro"]
        comparison.append([name, row["cv_accuracy_mean"], row["cv_macro_f1_mean"], test["accuracy"],
                           test["precision_macro"], recall, test["f1_macro"], test["roc_auc_ovr_macro"]])
    columns = ["Model", "CV accuracy", "CV F1", "Test accuracy", "Test precision", "Test recall", "Test F1", "Test ROC-AUC"]
    table = pd.DataFrame(comparison, columns=columns).set_index("Model")
    st.dataframe(table.style.format("{:.4f}"), alt="Cross-validation and test results for the saved models")

    names = list(models)
    model_name = st.selectbox("Model for confusion matrix and ROC curves", names,
                              index=names.index(saved["selected_model"]), key="evaluation-model")
    test = models[model_name]["test"]
    classes = saved["class_order"]
    ticks = range(len(classes))
    fig, axis = plt.subplots()
    image = axis.imshow(test["confusion_matrix"], cmap="Blues")
    axis.set_xticks(ticks, classes, rotation=45, ha="right")
    axis.set_yticks(ticks, classes)
    axis.set(xlabel="Predicted", ylabel="Actual")
    for (row, col), count in np.ndenumerate(test["confusion_matrix"]):
        axis.text(col, row, str(count), ha="center", va="center")
    fig.colorbar(image, ax=axis)
    st.pyplot(fig, alt=f"Held-out confusion matrix for {model_name}")
    plt.close(fig)
    roc_view(model_name, test, classes)
    feature_importance_view()


st.set_page_config(page_title="Phish-Net", page_icon="🛡️", layout="wide")
if not st.session_state.get("demo_entered"):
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
    st.stop()

st.title("🛡️ Phish-Net")
views = {"Predict": prediction_view, "Data and results": data_view, "Train model": training_view}
tabs = st.tabs(list(views), key="main-tab", on_change="rerun")
for tab, render in zip(tabs, views.values(), strict=True):
    if tab.open:
        with tab:
            render()
