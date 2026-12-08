"""Draw feature importance charts consistently in the app and report."""

from textwrap import fill

import matplotlib.pyplot as plt
from matplotlib.axes import Axes


METHODS = {
    "gain": ("Built-in", "Built-in importance (gain)",
             "The left chart shows the average training loss reduction when a feature splits a tree."),
    "impurity": ("Built-in", "Built-in importance (impurity decrease)",
                 "The left chart shows how much each feature helped separate classes in the fitted trees, weighted by the samples reaching each split."),
    "training_permutation": ("Training permutation", "Training Macro-F1 drop (percentage points)",
                             "The left chart shuffles each feature on a sample of the URLs used for training. This model has no built-in feature ranking."),
}


def importance_pairs(saved: dict):
    winner = saved["selected_model"]
    permuted = saved.get("permutation_feature_importance", {}).get("models", {})
    left_charts = saved.get("training_feature_importance", {})
    if not permuted and saved.get("winner_feature_importance"):
        yield [(f"{winner} (Built-in)", saved["winner_feature_importance"], "Built-in importance")], (
            "This chart shows the selected model's built-in importance."
        )
    for name in sorted(permuted, key=lambda model: model != winner):
        charts = []
        explanation = "The right chart shows how much test Macro-F1 dropped after shuffling each feature."
        if name in left_charts:
            left = left_charts[name]
            title, label, description = METHODS[left["method"]]
            charts.append((f"{name} ({title})", left["values"], label))
            explanation = f"{description} {explanation}"
        elif name == winner and saved.get("winner_feature_importance"):
            charts.append((f"{name} (Built-in)", saved["winner_feature_importance"], "Built-in importance"))
            explanation = f"The left chart shows the model's built-in importance. {explanation}"
        else:
            explanation = "This chart shows how much test Macro-F1 dropped after shuffling each feature."
        values = {feature: score["mean_pp"] for feature, score in permuted[name].items()}
        charts.append((f"{name} (Test permutation)", values, "Test Macro-F1 drop (percentage points)"))
        yield charts, explanation


def comparison_figure(saved: dict):
    pairs = list(importance_pairs(saved))
    fig = plt.figure(figsize=(14, 5.3 * len(pairs)), layout="constrained")
    grid = fig.add_gridspec(len(pairs) * 2, 2, height_ratios=[5, 0.45] * len(pairs))
    fig.suptitle("Phish-Net feature importance", fontsize=18)
    for row, (charts, explanation) in enumerate(pairs):
        for column, chart in enumerate(charts):
            axis = fig.add_subplot(grid[2 * row, column])
            plot_importance(axis, *chart)
            axis.tick_params(axis="y", labelsize=9)
        caption = fig.add_subplot(grid[2 * row + 1, :])
        caption.set_axis_off()
        caption.text(0, 0.85, fill(explanation, 145), va="top", fontsize=10)
    return fig


def plot_importance(axis: Axes, name: str, values: dict[str, float], label: str) -> None:
    ordered = sorted(values.items(), key=lambda entry: entry[1])
    features, scores = zip(*ordered, strict=True)
    axis.barh(features, scores, color="#1f77b4")
    axis.set_title(name)
    axis.set_xlabel(label)
