import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from audit_predictions import audit, binary_metrics, load_rows, main


def record(person, truth, prediction, split="test"):
    return dict(participant_id=person, split=split, y_true=str(truth), y_pred=str(prediction))


class AuditTests(unittest.TestCase):
    def test_known_confusion_counts_and_metrics(self):
        rows = [record(str(i), t, p) for i, (t, p) in enumerate([(1, 1), (1, 1), (1, 0), (0, 1), (0, 0), (0, 0)])]
        result = binary_metrics(rows)
        self.assertEqual(result["confusion_matrix"], dict(tn=2, fp=1, fn=1, tp=2))
        for key in ("accuracy", "precision", "recall", "specificity", "f1", "balanced_accuracy"):
            self.assertAlmostEqual(result[key], 2 / 3)

    def test_overlap_suppresses_metrics(self):
        result = audit([record("same", 1, "", "train"), record("same", 1, 1)])
        self.assertFalse(result["partition_checks_passed"])
        self.assertEqual(result["issues"]["participants_in_multiple_splits"], 1)
        self.assertIsNone(result["splits"]["test"]["metrics"])

    def test_duplicate_unit_is_not_silently_counted_twice(self):
        result = audit([record("same", 1, 1), record("same", 1, 0)])
        self.assertEqual(result["issues"]["duplicate_participant_split_pairs"], 1)
        self.assertIsNone(result["splits"]["test"]["metrics"])

    def test_conflicting_labels_are_flagged(self):
        result = audit([record("same", 0, 0, "train"), record("same", 1, 1)])
        self.assertEqual(result["issues"]["participants_with_conflicting_labels"], 1)

    def test_undefined_metrics_are_null(self):
        metrics = binary_metrics([record("one", 0, 0)])
        self.assertIsNone(metrics["precision"])
        self.assertIsNone(metrics["recall"])
        self.assertIsNone(metrics["f1"])
        self.assertIsNone(metrics["balanced_accuracy"])
        self.assertEqual(metrics["specificity"], 1)

    def test_train_membership_can_omit_predictions(self):
        result = audit([record("train", 1, "", "train"), record("test", 0, 0)])
        self.assertTrue(result["partition_checks_passed"])
        self.assertIsNone(result["splits"]["train"]["metrics"])
        self.assertEqual(result["splits"]["train"]["n_missing_predictions"], 1)

    def test_malformed_csv_is_rejected(self):
        cases = [
            "person,split,y_true,y_pred\na,test,1,1\n",
            "participant_id,split,y_true,y_pred\na,test,1,1,extra\n",
            "participant_id,split,y_true,y_pred\na,test,1\n",
            "participant_id,split,y_true,y_pred\na,test,1,\n",
            "participant_id,split,y_true,y_pred\na,test,2,1\n",
            "participant_id,split,y_true,y_pred\n,test,1,1\n",
            "participant_id,split,y_true,y_pred\na,fold1,1,1\n",
            "participant_id,split,y_true,y_pred\n",
        ]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.csv"
            for content in cases:
                with self.subTest(content=content):
                    path.write_text(content, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_rows(path)

    def test_cli_writes_json_and_protects_input(self):
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "input.csv", Path(folder) / "report.json"
            source.write_text("participant_id,split,y_true,y_pred\na,test,1,1\nb,test,0,0\n", encoding="utf-8")
            self.assertEqual(main([str(source), "--output", str(output)]), 0)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["splits"]["test"]["metrics"]["accuracy"], 1)
            self.assertEqual(len(report["input_sha256"]), 64)
            original = source.read_bytes()
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main([str(source), "--output", str(source)]), 2)
            self.assertEqual(source.read_bytes(), original)

    def test_cli_overlap_returns_failure(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "input.csv"
            source.write_text("participant_id,split,y_true,y_pred\na,train,1,\na,test,1,1\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main([str(source)]), 1)


if __name__ == "__main__":
    unittest.main()
