"""Prepare an uploaded URL dataset and fit a temporary classifier."""

from dataclasses import dataclass, replace
from io import BytesIO

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

from src.data_prep import CLASSES
from src.feature_extractor import extract_hostname
from src.model_runtime import url_feature_frame


@dataclass(frozen=True)
class Number:
    label: str
    default: int | float
    minimum: int | float
    maximum: int | float
    step: int | float
    note: str


@dataclass(frozen=True)
class Choice:
    label: str
    default: str | bool | None
    options: tuple
    note: str


TREE_PARAMETERS = {
    "criterion": Choice("Split criterion", "gini", ("gini", "entropy", "log_loss"),
                        "Gini and entropy-based criteria rank splits by class separation."),
    "max_depth": Number("Maximum depth (0 = unlimited)", 0, 0, 50, 1,
                        "Higher values allow more detailed rules. Lower values make smaller trees."),
    "min_samples_split": Number("Minimum samples to split", 2, 2, 100, 1,
                                "Higher values prevent splitting small groups."),
    "min_samples_leaf": Number("Minimum samples per leaf", 1, 1, 100, 1,
                               "Higher values smooth predictions by requiring larger leaves."),
    "max_features": Choice("Features per split", None, (None, "sqrt", "log2"),
                          "Search all features or a smaller subset. Smaller subsets add randomness."),
    "max_leaf_nodes": Number("Maximum leaves (0 = unlimited)", 0, 0, 512, 1,
                             "Lower limits keep the trees smaller."),
    "min_impurity_decrease": Number("Minimum impurity decrease", 0.0, 0.0, 0.5, 0.001,
                                    "Higher values require a larger improvement before splitting."),
    "min_weight_fraction_leaf": Number("Minimum weight fraction per leaf", 0.0, 0.0, 0.5, 0.01,
                                       "Higher fractions force each leaf to represent more training weight."),
    "ccp_alpha": Number("Pruning strength", 0.0, 0.0, 0.1, 0.0001,
                        "Higher values remove more branches after the tree is built."),
}

CLASS_WEIGHT = Choice("Class weighting", None, (None, "balanced"),
                      "Balanced weighting gives rare labels more influence during fitting.")

PARAMETERS = {
    "XGBoost": {
        "n_estimators": Number("Number of trees", 200, 10, 800, 10,
                               "More trees can learn finer patterns and take longer to train."),
        "max_depth": Number("Maximum depth", 6, 1, 16, 1,
                            "Deeper trees learn more complex rules and can overfit."),
        "learning_rate": Number("Learning rate", 0.3, 0.001, 1.0, 0.001,
                                "Lower values make smaller updates and may need more trees."),
        "min_child_weight": Number("Minimum child weight", 1.0, 0.0, 100.0, 0.5,
                                   "Higher values make splits on small groups harder."),
        "gamma": Number("Minimum gain to split", 0.0, 0.0, 20.0, 0.1,
                        "Higher values make the model demand more gain before splitting."),
        "subsample": Number("Rows sampled per tree", 1.0, 0.1, 1.0, 0.05,
                            "Lower fractions use fewer rows per tree and add randomness."),
        "colsample_bytree": Number("Features sampled per tree", 1.0, 0.1, 1.0, 0.05,
                                   "Lower fractions expose each tree to fewer URL features."),
        "colsample_bylevel": Number("Features sampled per level", 1.0, 0.1, 1.0, 0.05,
                                    "Lower fractions restrict feature choices at each depth level."),
        "colsample_bynode": Number("Features sampled per split", 1.0, 0.1, 1.0, 0.05,
                                   "Lower fractions restrict feature choices at each split."),
        "reg_alpha": Number("L1 regularization", 0.0, 0.0, 20.0, 0.1,
                            "Higher values can push small leaf scores to zero."),
        "reg_lambda": Number("L2 regularization", 1.0, 0.0, 20.0, 0.1,
                             "Higher values shrink large leaf scores."),
        "max_bin": Number("Histogram bins", 256, 16, 512, 16,
                          "Fewer bins can speed up fitting. More bins allow finer split thresholds."),
        "max_delta_step": Number("Maximum leaf update (0 = unrestricted)", 0.0, 0.0, 10.0, 0.1,
                                 "A small positive value limits how far a leaf score can move."),
    },
    "Decision Tree": {
        **TREE_PARAMETERS,
        "max_depth": replace(TREE_PARAMETERS["max_depth"], default=20),
        "splitter": Choice("Splitter", "best", ("best", "random"),
                           "Best searches for the strongest candidate. Random adds variation to the search."),
        "class_weight": CLASS_WEIGHT,
    },
    "Random Forest": {
        "n_estimators": Number("Number of trees", 100, 10, 400, 10,
                               "More trees usually make predictions steadier and take longer to fit."),
        **TREE_PARAMETERS,
        "max_features": replace(TREE_PARAMETERS["max_features"], default="sqrt"),
        "min_samples_leaf": replace(TREE_PARAMETERS["min_samples_leaf"], default=2),
        "bootstrap": Choice("Bootstrap rows", True, (True, False),
                            "Bootstrapping trains each tree on a resample of the training rows."),
        "max_samples": Number("Rows sampled per tree", 1.0, 0.1, 1.0, 0.05,
                              "Lower fractions reduce work per tree when bootstrapping is enabled."),
        "class_weight": replace(CLASS_WEIGHT, options=(None, "balanced", "balanced_subsample")),
    },
    "Gaussian Naive Bayes": {
        "var_smoothing": Number("Variance smoothing", 0.1, 0.000000001, 1.0, 0.000000001,
                                "Higher values reduce the influence of very small feature variances."),
        "priors": Choice("Class priors", "Training frequencies", ("Training frequencies", "Equal priors"),
                         "Equal priors give every class the same starting weight."),
    },
    "Support Vector Machine (SVM)": {
        "kernel": Choice("Kernel", "rbf", ("rbf", "linear", "poly", "sigmoid"),
                         "Linear uses a straight boundary. Nonlinear kernels can learn more complex boundaries."),
        "C": Number("Regularization (C)", 10.0, 0.01, 100.0, 0.1,
                    "A higher C penalizes training mistakes more. A lower C favors a wider margin."),
        "gamma_mode": Choice("Kernel gamma mode", "Manual", ("Manual", "scale", "auto"),
                             "Scale adapts to feature variance. Auto uses the feature count. Linear ignores gamma."),
        "gamma": Number("Manual gamma", 0.1, 0.00001, 10.0, 0.001,
                        "Higher manual gamma gives each example a smaller area of influence."),
        "degree": Number("Polynomial degree", 3, 1, 6, 1,
                         "Higher degrees allow a more flexible boundary with the polynomial kernel."),
        "coef0": Number("Kernel offset", 0.0, -10.0, 10.0, 0.1,
                        "Changes the influence of lower-order terms in polynomial and sigmoid kernels."),
        "tol": Number("Solver tolerance", 0.001, 0.00001, 0.1, 0.0001,
                      "Higher tolerance can stop sooner. Lower tolerance solves more precisely."),
        "max_iter": Number("Iteration limit (0 = unlimited)", 0, 0, 100000, 100,
                           "A limit bounds solver iterations. Training may stop before convergence."),
        "shrinking": Choice("Shrinking heuristic", True, (True, False),
                            "Shrinking can speed up fitting by reducing the solver's active set."),
        "class_weight": CLASS_WEIGHT,
    },
}

SPLIT_SEED = 42
TEST_FRACTION = 0.30
FAST_TRAIN_ROWS = 5000


def training_rows(content: bytes) -> tuple[pd.DataFrame, int, int]:
    data = pd.read_csv(BytesIO(content), encoding="utf-8-sig", dtype=str, keep_default_na=False)
    if not {"url", "type"} <= set(data.columns):
        raise ValueError("Provide a labeled CSV with url and type columns.")
    data = data.loc[:, ["url", "type"]].assign(
        url=data["url"].str.strip(), type=data["type"].str.strip().str.lower()
    ).drop_duplicates()
    allowed = ", ".join(CLASSES)
    if not set(data["type"]) <= set(CLASSES):
        raise ValueError(f"Use project labels in the type column: {allowed}.")
    if data["url"].duplicated().any():
        raise ValueError("Resolve URLs with conflicting labels before training.")
    valid = data["url"].map(extract_hostname).notna()
    usable = data.loc[valid]
    counts = usable["type"].value_counts()
    if len(counts) < 2 or counts.min() < 2:
        raise ValueError("Provide at least two usable URLs per class from at least two classes.")
    train, test = train_test_split(
        usable, test_size=TEST_FRACTION, stratify=usable["type"], random_state=SPLIT_SEED
    )
    if train["type"].nunique() != len(counts) or test["type"].nunique() != len(counts):
        raise ValueError("Add examples for the rare labels so each class appears in both partitions.")
    return train, len(test), int((~valid).sum())


def training_features(rows: pd.DataFrame, fast: bool) -> tuple[pd.DataFrame, pd.Series, tuple[str, ...]]:
    sample = rows
    if fast and len(rows) > FAST_TRAIN_ROWS:
        sample, _ = train_test_split(rows, train_size=FAST_TRAIN_ROWS, stratify=rows["type"], random_state=SPLIT_SEED)
    present = set(rows["type"])
    classes = tuple(label for label in CLASSES if label in present)
    if sample["type"].nunique() != len(classes):
        raise ValueError("Use the full training partition to include all labels.")
    labels = sample["type"].map({label: index for index, label in enumerate(classes)})
    return url_feature_frame(sample["url"]), labels.reset_index(drop=True), classes


def fit_experiment(model_name: str, params: dict, features: pd.DataFrame, labels: pd.Series):
    options = dict(params)
    class_count = labels.nunique()
    if model_name == "XGBoost":
        estimator = XGBClassifier(
            **options, objective="binary:logistic" if class_count == 2 else "multi:softprob",
            eval_metric="logloss" if class_count == 2 else "mlogloss",
            tree_method="hist", random_state=SPLIT_SEED, n_jobs=2,
        )
    elif model_name == "Gaussian Naive Bayes":
        priors = [1.0 / class_count] * class_count if options.pop("priors") == "Equal priors" else None
        estimator = GaussianNB(**options, priors=priors)
    elif model_name == "Support Vector Machine (SVM)":
        gamma_mode = options.pop("gamma_mode")
        if gamma_mode != "Manual":
            options["gamma"] = gamma_mode
        options["max_iter"] = options["max_iter"] or -1
        estimator = SVC(**options, random_state=SPLIT_SEED)
    else:
        for limit in ("max_depth", "max_leaf_nodes"):
            options[limit] = options[limit] or None
        if model_name == "Random Forest":
            if not options["bootstrap"]:
                options["max_samples"] = None
            estimator = RandomForestClassifier(**options, random_state=SPLIT_SEED, n_jobs=2)
        elif model_name == "Decision Tree":
            estimator = DecisionTreeClassifier(**options, random_state=SPLIT_SEED)
        else:
            raise ValueError("Choose a supported model.")
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), estimator).fit(features, labels)
