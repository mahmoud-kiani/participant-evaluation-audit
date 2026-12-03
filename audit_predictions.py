"""Audit one fixed participant-level binary-classification partition. Standard library only."""

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

VERSION = "0.1.0"
FIELDS = ("participant_id", "split", "y_true", "y_pred")
SPLITS = ("train", "validation", "test")


def load_rows(path):
    """Reject malformed input instead of silently dropping or aggregating records."""
    rows = []
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(FIELDS):
            raise ValueError("CSV header must be exactly: " + ",".join(FIELDS))
        for line, row in enumerate(reader, 2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Line {line}: incorrect number of columns")
            row = {key: value.strip() for key, value in row.items()}
            if not row["participant_id"]:
                raise ValueError(f"Line {line}: participant_id is empty")
            if row["split"] not in SPLITS:
                raise ValueError(f"Line {line}: split must be train, validation or test")
            if row["y_true"] not in ("0", "1"):
                raise ValueError(f"Line {line}: y_true must be 0 or 1")
            if row["y_pred"] not in ("0", "1"):
                if not (row["split"] == "train" and row["y_pred"] == ""):
                    raise ValueError(f"Line {line}: y_pred must be 0 or 1 (blank allowed for train)")
            rows.append(row)
    if not rows:
        raise ValueError("CSV contains no participant records")
    return rows


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def binary_metrics(rows):
    """Positive label is 1. Undefined ratios are JSON null, never silently zero."""
    counts = Counter((int(r["y_true"]), int(r["y_pred"])) for r in rows)
    tn, fp, fn, tp = (counts[(0, 0)], counts[(0, 1)], counts[(1, 0)], counts[(1, 1)])
    sensitivity, specificity = ratio(tp, tp + fn), ratio(tn, tn + fp)
    return {
        "n_predictions": len(rows),
        "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        "accuracy": ratio(tp + tn, len(rows)),
        "precision": ratio(tp, tp + fp),
        "recall": sensitivity,
        "specificity": specificity,
        "f1": ratio(2 * tp, 2 * tp + fp + fn),
        "balanced_accuracy": (sensitivity + specificity) / 2
        if sensitivity is not None and specificity is not None else None,
    }


def audit(rows):
    """Do not issue participant metrics when the participant unit is invalid."""
    membership, labels, grouped = defaultdict(set), defaultdict(set), defaultdict(list)
    duplicates = Counter()
    for row in rows:
        person, split = row["participant_id"], row["split"]
        membership[person].add(split)
        labels[person].add(row["y_true"])
        grouped[split].append(row)
        duplicates[(person, split)] += 1
    issues = {
        "participants_in_multiple_splits": sum(len(v) > 1 for v in membership.values()),
        "duplicate_participant_split_pairs": sum(v > 1 for v in duplicates.values()),
        "participants_with_conflicting_labels": sum(len(v) > 1 for v in labels.values()),
    }
    valid = not any(issues.values())
    reports = {}
    for split in SPLITS:
        if split not in grouped:
            continue
        records = grouped[split]
        predictions = [r for r in records if r["y_pred"] != ""]
        label_counts = Counter(r["y_true"] for r in records)
        metrics = binary_metrics(predictions) if valid and predictions else None
        reports[split] = {
            "n_rows": len(records),
            "n_participants": len({r["participant_id"] for r in records}),
            "class_counts": {"0": label_counts["0"], "1": label_counts["1"]},
            "n_missing_predictions": len(records) - len(predictions),
            "metrics": metrics,
            "warnings": ["Only one true class is present; some metrics may be undefined."]
            if len(label_counts) < 2 else [],
        }
    return {
        "tool_version": VERSION,
        "unit": "participant",
        "positive_label": 1,
        "id_comparison": "case-sensitive after trimming surrounding whitespace",
        "partition_checks_passed": valid,
        "issues": issues,
        "splits": reports,
        "interpretation": "Passing these checks does not establish absence of other leakage or clinical validity.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--output", type=Path, help="Write JSON to this local file; default: stdout")
    args = parser.parse_args(argv)
    try:
        if args.output and args.output.resolve() == args.csv_path.resolve():
            raise ValueError("Output must differ from the input CSV")
        report = audit(load_rows(args.csv_path))
        report["input_sha256"] = hashlib.sha256(args.csv_path.read_bytes()).hexdigest()
        payload = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        if args.output:
            args.output.write_text(payload, encoding="utf-8")
        else:
            print(payload, end="")
    except (OSError, ValueError, csv.Error) as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2
    return 0 if report["partition_checks_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
