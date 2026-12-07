from pathlib import Path
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

from src.data_prep import WORKING_SAMPLE_PATH
from src.file_extractor import (
    ExtractedURL, extract_urls_from_csv, extract_urls_from_pdf, extract_urls_from_text,
)
from src.model_runtime import load_results, predict_urls


PROJECT_ROOT = Path(__file__).resolve().parent


def configured_password() -> str | None:
    password = os.getenv("PHISH_NET_PASSWORD")
    if password:
        return password
    try:
        return st.secrets["auth"]["password"]
    except (KeyError, StreamlitSecretNotFoundError):
        return None


def require_sign_in() -> bool:
    password = configured_password()
    if password is None:
        st.caption("Development mode: configure `PHISH_NET_PASSWORD` or `[auth] password` for deployment.")
        return True
    if st.session_state.get("signed_in"):
        return True

    st.title("Phish-Net")
    with st.form("sign-in"):
        username = st.text_input("Username")
        entered = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in")
    if submitted:
        if username and entered == password:
            st.session_state["signed_in"] = True
            st.rerun()
        st.error("Incorrect username or password.")
    return False


def prediction_view() -> None:
    st.subheader("Predict")
    mode = st.radio("Input", ["URL", "File"], horizontal=True, key="scan-mode")
    if mode == "URL":
        url = st.text_input("URL", key="scan-url").strip()
        submitted = st.button("Scan", key="scan-button", type="primary", disabled=not url)
        if not submitted:
            return
        items = [ExtractedURL(url, "Direct input")]
    else:
        upload = st.file_uploader("CSV, PDF or TXT file", type=["csv", "pdf", "txt"], key="scan-file")
        if upload is None:
            return
        content = upload.getvalue()
        extension = Path(upload.name).suffix.lower()
        try:
            if extension == ".csv":
                columns = pd.read_csv(pd.io.common.StringIO(content.decode("utf-8-sig")), nrows=0).columns.tolist()
                column = st.selectbox("CSV URL column", columns, index=columns.index("url") if "url" in columns else 0)
            if not st.button("Scan", key="scan-button", type="primary"):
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

    try:
        winner = load_results(PROJECT_ROOT)["selected_model"]
        with st.spinner("Scanning with five models..."):
            predictions = predict_urls(PROJECT_ROOT, [item.url for item in items])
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
    st.caption(f"Primary prediction from {winner}, selected by cross-validation.")

    with st.expander("Predictions from all five models"):
        if mode == "URL":
            details = pd.DataFrame({"Model": list(predictions),
                                    "Predicted class": [labels[0] for labels in predictions.values()]})
        else:
            details = pd.DataFrame({"URL": [item.url for item in items],
                                    "Source": [item.source for item in items], **predictions})
        st.dataframe(details, hide_index=True)


@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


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
    st.dataframe(frame.head(20), use_container_width=True)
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
    comparison = []
    for row in saved["models"]:
        comparison.append({
            "Model": row["model"],
            "CV accuracy": row["cv_accuracy_mean"],
            "CV macro-F1": row["cv_macro_f1_mean"],
            "Test accuracy": row["test"]["accuracy"],
            "Test precision": row["test"]["precision_macro"],
            "Test recall": row["test"]["test_recall_macro"]
            if "test_recall_macro" in row["test"]
            else row["test"]["recall_macro"],
            "Test macro-F1": row["test"]["f1_macro"],
            "Test ROC-AUC": row["test"]["roc_auc_ovr_macro"],
        })
    st.dataframe(
        pd.DataFrame(comparison).set_index("Model").style.format("{:.4f}"),
        use_container_width=True,
    )

    model_name = st.selectbox(
        "Confusion matrix",
        [row["model"] for row in saved["models"]],
        index=[row["model"] for row in saved["models"]].index(saved["selected_model"]),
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
    st.pyplot(fig)

    st.subheader("Winner feature importance")
    importance = saved["winner_feature_importance"]
    importance_frame = pd.DataFrame({
        "feature": list(importance),
        "importance": list(importance.values()),
    }).sort_values("importance", ascending=True)
    fig, axis = plt.subplots(figsize=(8, 6))
    axis.barh(importance_frame["feature"], importance_frame["importance"])
    axis.set_xlabel("Importance")
    st.pyplot(fig)


st.set_page_config(page_title="Phish-Net", page_icon="🛡️", layout="wide")
if not require_sign_in():
    st.stop()

st.title("🛡️ Phish-Net")
predict_tab, data_tab = st.tabs(["Predict", "Data and results"])
with predict_tab:
    prediction_view()
with data_tab:
    data_view()
