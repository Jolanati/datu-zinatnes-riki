"""Validate train.jsonl and test.jsonl: format, labels, duplicates, train/test overlap, class balance.

Usage: python validate_data.py   (standard library only, no GPU needed)
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

DATA_DIR = Path(__file__).parent
FILES = {"train": DATA_DIR / "train.jsonl", "test": DATA_DIR / "test.jsonl"}
MIN_COUNTS = {"train": 40, "test": 10}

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
        if missing_cats:
            errors.append(f"{split}: no examples for categories {sorted(missing_cats)}")

    train_msgs = {normalize(r["ziņa"]) for r in data["train"]}
    for r in data["test"]:
        if normalize(r["ziņa"]) in train_msgs:
            errors.append(f"test {r['id']}: same message also in train (data leak)")

    for split, rows in data.items():
        print_distribution(split, rows)

    if errors:
        print(f"\nFAILED: {len(errors)} problem(s)")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("\nOK: all checks passed")


if __name__ == "__main__":
    main()
