"""Validate the data files: format, labels, duplicates, overlap between files, class balance.

train.jsonl (v1 training), train_extra.jsonl (extra v2 training examples), test.jsonl (test set),
holdout.jsonl (separate check set written before v2 training, used to compare v1 and v2 fairly).

Usage: python validate_data.py   (standard library only, no GPU needed)
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

DATA_DIR = Path(__file__).parent
FILES = {
    "train": DATA_DIR / "train.jsonl",
    "train_extra": DATA_DIR / "train_extra.jsonl",
    "test": DATA_DIR / "test.jsonl",
    "holdout": DATA_DIR / "holdout.jsonl",
}
MIN_COUNTS = {"train": 40, "train_extra": 1, "test": 10, "holdout": 10}
TRAIN_SPLITS = ("train", "train_extra")

CATEGORIES = {"sūdzība", "jautājums", "pasūtījums", "atteikums", "tehniska_problēma", "cits"}
PRIORITIES = {"augsta", "vidēja", "zema"}
REQUIRED_FIELDS = {"id", "ziņa", "kategorija", "prioritāte"}


def normalize(text):
    """Lowercase and strip punctuation/whitespace, so near-identical messages count as duplicates."""
    return re.sub(r"[\W_]+", " ", text.lower()).strip()


def load(split, path, errors):
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as e:
            errors.append(f"{split}:{line_no}: invalid JSON ({e})")
            continue
        missing = REQUIRED_FIELDS - row.keys()
        if missing:
            errors.append(f"{split}:{line_no}: missing fields {sorted(missing)}")
            continue
        if not row["ziņa"].strip():
            errors.append(f"{split}:{line_no}: empty message")
        if row["kategorija"] not in CATEGORIES:
            errors.append(f"{split}:{line_no}: unknown category '{row['kategorija']}'")
        if row["prioritāte"] not in PRIORITIES:
            errors.append(f"{split}:{line_no}: unknown priority '{row['prioritāte']}'")
        rows.append(row)
    return rows


def print_distribution(split, rows):
    print(f"\n{split}: {len(rows)} examples")
    for field, labels in (("kategorija", CATEGORIES), ("prioritāte", PRIORITIES)):
        counts = Counter(r[field] for r in rows)
        print(f"  {field}:")
        for label in sorted(labels):
            n = counts.get(label, 0)
            print(f"    {label:<18} {n:>3}  {'#' * n}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # Windows console default cannot print ā, ē, ž ...
    errors = []
    data = {split: load(split, path, errors) for split, path in FILES.items()}

    for split, rows in data.items():
        if len(rows) < MIN_COUNTS[split]:
            errors.append(f"{split}: only {len(rows)} examples, need {MIN_COUNTS[split]}+")
        for field in ("id", "ziņa"):
            key = (lambda r: r[field]) if field == "id" else (lambda r: normalize(r["ziņa"]))
            dupes = [k for k, n in Counter(key(r) for r in rows).items() if n > 1]
            for d in dupes:
                errors.append(f"{split}: duplicate {field}: {d}")
        missing_cats = CATEGORIES - {r["kategorija"] for r in rows}
        if missing_cats and split != "train_extra":
            errors.append(f"{split}: no examples for categories {sorted(missing_cats)}")

    # No message or id may appear in two files (evaluation sets must be unseen in training)
    seen_msg, seen_id = {}, {}
    for split, rows in data.items():
        for r in rows:
            for key, seen in ((normalize(r["ziņa"]), seen_msg), (r["id"], seen_id)):
                if key in seen and seen[key] != split:
                    errors.append(f"{split} {r['id']}: also in {seen[key]} (data leak)")
                seen.setdefault(key, split)

    for split, rows in data.items():
        print_distribution(split, rows)
    print_distribution("train + train_extra (v2 training)", [r for s in TRAIN_SPLITS for r in data[s]])

    if errors:
        print(f"\nFAILED: {len(errors)} problem(s)")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("\nOK: all checks passed")


if __name__ == "__main__":
    main()
