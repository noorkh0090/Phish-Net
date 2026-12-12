import unittest
from pathlib import Path
from unittest.mock import Mock

import numpy as np

from src.model_runtime import (
    TRUSTED_MODEL_FILES, ensemble_class_ids, load_model, load_results,
    predict_ensemble_urls, predict_url, predict_urls, url_feature_frame,
)


ROOT = Path(__file__).resolve().parents[1]


class ModelRuntimeTests(unittest.TestCase):
    def test_saved_metrics_follow_actual_rows_and_predicted_columns(self):
        saved = load_results(ROOT)
        self.assertEqual(saved["class_order"], ["benign", "defacement", "phishing", "malware"])
        for model in saved["models"]:
            with self.subTest(model=model["model"]):
                test = model["test"]
                matrix = np.asarray(test["confusion_matrix"])
                support = matrix.sum(axis=1)
                np.testing.assert_array_equal(support, [3759, 2722, 3189, 2330])
                self.assertEqual(test["alerts"], 3759 - matrix[0, 0])
                self.assertEqual(test["passes"], matrix[1:, 0].sum())
                self.assertEqual(test["phishing_passes"], matrix[2, 0])
                self.assertAlmostEqual(test["accuracy"], matrix.trace() / 12000)
                f1 = 2 * matrix.diagonal() / (support + matrix.sum(axis=0))
                self.assertAlmostEqual(test["f1_macro"], f1.mean())
                folds = [fold["f1_macro"] for fold in model["course_folds"]]
                self.assertEqual(len(folds), 5)
                self.assertAlmostEqual(model["cv_macro_f1_std"], np.std(folds, ddof=0))
                for curve in test["roc_curves_ovr"].values():
                    self.assertAlmostEqual(curve["auc"], np.trapezoid(curve["tpr"], curve["fpr"]))

    def test_results_match_shared_schema(self):
        results = load_results(ROOT)
        self.assertEqual(len(results["models"]), 5)
        winner = max(results["models"], key=lambda row: row["cv_macro_f1_mean"])
        self.assertEqual(results["selected_model"], winner["model"])

    def test_trusted_model_allowlist(self):
        pipeline = load_model(ROOT, "XGBoost")
        self.assertEqual(pipeline.__class__.__name__, "Pipeline")
        with self.assertRaises(ValueError):
            load_model(ROOT, "untrusted.pkl")

    def test_url_prediction(self):
        predicted, probabilities = predict_url(
            ROOT,
            "XGBoost",
            "https://example.test/login?id=42",
        )
        self.assertIn(predicted, {
            "benign",
            "defacement",
            "phishing",
            "malware",
        })
        self.assertEqual(set(probabilities), {
            "benign",
            "defacement",
            "phishing",
            "malware",
        })
        self.assertAlmostEqual(sum(probabilities.values()), 1.0)

    def test_batch_predictions_match_single_model_predictions(self):
        urls = ["https://example.test/cart?id=42", "https://docs.example.test/about"]
        predictions = predict_urls(ROOT, urls)
        self.assertEqual(tuple(predictions), tuple(TRUSTED_MODEL_FILES))
        for name, labels in predictions.items():
            with self.subTest(model=name):
                self.assertEqual(labels, [predict_url(ROOT, name, url)[0] for url in urls])

    def test_svm_returns_a_class_without_inventing_probabilities(self):
        label, probabilities = predict_url(
            ROOT, "Support Vector Machine (SVM)", "https://example.test/cart"
        )
        self.assertIn(label, load_results(ROOT)["class_order"])
        self.assertEqual(probabilities, {})

    def test_malformed_url_is_skipped_without_losing_row_alignment(self):
        malformed = "www.example test@#$#@#@%#example.com"
        valid = "https://example.test/cart"
        predictions = predict_urls(ROOT, [malformed, valid])
        self.assertEqual(tuple(predictions), tuple(TRUSTED_MODEL_FILES))
        for labels in predictions.values():
            self.assertIsNone(labels[0])
            self.assertIn(labels[1], load_results(ROOT)["class_order"])
        with self.assertRaisesRegex(ValueError, "valid hostname"):
            predict_url(ROOT, "XGBoost", malformed)

    def test_root_url_variants_have_identical_predictions(self):
        variants = ["shop.example", "https://shop.example/", "http://shop.example"]
        for name, labels in predict_urls(ROOT, variants).items():
            with self.subTest(model=name):
                self.assertIsNotNone(labels[0])
                self.assertEqual(labels, [labels[0]] * len(variants))

    def test_ensemble_combines_scores_before_choosing_a_class(self):
        models = {
            "XGBoost": Mock(predict_proba=Mock(return_value=np.array([
                [0.65, 0.05, 0.25, 0.05], [0.10, 0.80, 0.05, 0.05],
            ]))),
            "Random Forest": Mock(predict_proba=Mock(return_value=np.array([
                [0.40, 0.05, 0.50, 0.05], [0.10, 0.80, 0.05, 0.05],
            ]))),
        }
        features = url_feature_frame(["example.test", "example.org"])
        self.assertEqual(ensemble_class_ids(models, features).tolist(), [2, 1])

    def test_ensemble_prediction_keeps_invalid_rows_in_place(self):
        urls = ["example.test", "mailto:user@example.test", "https://example.test/"]
        labels = predict_ensemble_urls(ROOT, urls)
        self.assertIn(labels[0], load_results(ROOT)["class_order"])
        self.assertEqual(labels, [labels[0], None, labels[0]])


if __name__ == "__main__":
    unittest.main(verbosity=2)
