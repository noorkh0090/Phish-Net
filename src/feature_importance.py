"""One permutation importance comparison for the course report and Streamlit."""

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def comparison_figure(importance: dict):
    scores = pd.DataFrame({
        name: {feature: values["mean_pp"] for feature, values in features.items()}
        for name, features in importance["models"].items()
    })
    scores = scores.loc[scores.mean(axis=1).sort_values(ascending=False).index]
    scores.rename(columns={"Gaussian Naive Bayes": "Naive Bayes",
                           "Support Vector Machine (SVM)": "SVM"}, inplace=True)
    fig, ax = plt.subplots(figsize=(10, 7), layout="constrained")
    sns.heatmap(scores, ax=ax, cmap="Blues", annot=True, fmt=".2f", linewidths=1,
                cbar=False, annot_kws={"fontsize": 10})
    ax.xaxis.tick_top()
    ax.tick_params(length=0, pad=7)
    ax.set_title("Mean drop in macro F1 after shuffling each feature (percentage points)", pad=36)
    return fig
