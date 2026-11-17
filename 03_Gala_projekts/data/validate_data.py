"""Checks the IT support ticket dataset (see data/README.md).

Run from any folder:  python data/validate_data.py
Exit code 0 means all checks passed; otherwise every problem is listed.
"""
import json
import re
import sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent
CATEGORIES = ["piekļuve", "aparatūra", "programmatūra", "tīkls", "e-pasts", "drošība", "pieprasījums"]
PRIORITIES = ["P1", "P2", "P3", "P4"]
FIELDS = {"id", "pieteikums", "kategorija", "prioritāte"}
# file -> (id prefix, expected size, minimum examples per category)
FILES = {
    "train.jsonl": ("tr", 210, 25),
    "validation.jsonl": ("va", 30, 4),
    "test.jsonl": ("te", 50, 6),
    "holdout.jsonl": ("ho", 50, 6),
}
MIN_CHARS, MAX_CHARS = 15, 600
NEAR_DUPLICATE = 0.85  # SequenceMatcher ratio above which two tickets count as near-duplicates

errors = []


def normalize(text):
    return re.sub(r"[^\w]+", " ", text.lower()).strip()


rows_by_file = {}
for name, (prefix, expected, _) in FILES.items():
    path = DATA_DIR / name
    if not path.exists():
        errors.append(f"{name}: file missing")
        continue
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as e:
            errors.append(f"{name}:{n}: invalid JSON ({e})")
            continue
        if set(row) != FIELDS:
            errors.append(f"{name}:{n}: fields {sorted(row)} != {sorted(FIELDS)}")
            continue
        if not re.fullmatch(rf"{prefix}-\d{{3}}", row["id"]):
            errors.append(f"{name}:{n}: id {row['id']!r} should look like {prefix}-001")
        if row["kategorija"] not in CATEGORIES:
            errors.append(f"{name}:{row['id']}: unknown category {row['kategorija']!r}")
        if row["prioritāte"] not in PRIORITIES:
            errors.append(f"{name}:{row['id']}: unknown priority {row['prioritāte']!r}")
        if not MIN_CHARS <= len(row["pieteikums"]) <= MAX_CHARS:
            errors.append(f"{name}:{row['id']}: ticket length {len(row['pieteikums'])} outside {MIN_CHARS}-{MAX_CHARS}")
        rows.append(row)
    if len(rows) != expected:
        errors.append(f"{name}: {len(rows)} rows, expected {expected}")
    rows_by_file[name] = rows

# Unique ids and texts, within and across files
all_rows = [(name, r) for name, rows in rows_by_file.items() for r in rows]
for key, label in (("id", "id"), ("pieteikums", "ticket text")):
    seen = {}
    for name, r in all_rows:
        k = normalize(r[key]) if key == "pieteikums" else r[key]
        if k in seen:
            errors.append(f"duplicate {label}: {r['id']} ({name}) and {seen[k]}")
        seen[k] = f"{r['id']} ({name})"

# Near-duplicates between different files (leakage into test/holdout)
norm = [(name, r["id"], normalize(r["pieteikums"])) for name, r in all_rows]
for i in range(len(norm)):
    for j in range(i + 1, len(norm)):
        if norm[i][0] != norm[j][0]:
            ratio = SequenceMatcher(None, norm[i][2], norm[j][2]).ratio()
            if ratio > NEAR_DUPLICATE:
                errors.append(f"near-duplicate across files ({ratio:.2f}): {norm[i][1]} and {norm[j][1]}")

# Every category in every file, every priority in every evaluation file
for name, (_, _, min_per_cat) in FILES.items():
    rows = rows_by_file.get(name, [])
    cats = Counter(r["kategorija"] for r in rows)
    for c in CATEGORIES:
        if cats[c] < min_per_cat:
            errors.append(f"{name}: category {c!r} has {cats[c]} examples, expected at least {min_per_cat}")
    pris = Counter(r["prioritāte"] for r in rows)
    for p in PRIORITIES:
        if pris[p] == 0:
            errors.append(f"{name}: priority {p} missing")

# Distribution tables
print(f"{'kategorija':15}" + "".join(f"{n.split('.')[0]:>12}" for n in FILES))
for c in CATEGORIES:
    print(f"{c:15}" + "".join(f"{sum(r['kategorija'] == c for r in rows_by_file.get(n, [])):>12}" for n in FILES))
print()
print(f"{'prioritāte':15}" + "".join(f"{n.split('.')[0]:>12}" for n in FILES))
for p in PRIORITIES:
    print(f"{p:15}" + "".join(f"{sum(r['prioritāte'] == p for r in rows_by_file.get(n, [])):>12}" for n in FILES))
lengths = [len(r["pieteikums"]) for _, r in all_rows]
print(f"\n{len(all_rows)} tickets, length {min(lengths)}-{max(lengths)} characters, mean {sum(lengths) / len(lengths):.0f}")

if errors:
    print(f"\nFAILED: {len(errors)} problem(s)")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("\nOK: all checks passed")
