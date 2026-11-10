"""Shared prompt format, answer parsing, prediction and metrics.

Used by 01_baseline, 02_finetune and 03_demo, so the "before" and "after" models
see exactly the same prompt and are scored exactly the same way.
"""
import json
import re
from pathlib import Path

CATEGORIES = ["sūdzība", "jautājums", "pasūtījums", "atteikums", "tehniska_problēma", "cits"]
PRIORITIES = ["augsta", "vidēja", "zema"]
INVALID = "nederīgs"  # placeholder label when the model output can't be parsed

INSTRUCTION = (
    "Klasificē interneta veikala klienta ziņu. Atbildi tikai ar vienu JSON rindu formā "
    '{"kategorija": "...", "prioritāte": "..."}.\n'
    f"Kategorijas: {', '.join(CATEGORIES)}.\n"
    f"Prioritātes: {', '.join(PRIORITIES)}."
)


def load_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def format_answer(row):
    """Target answer the model should produce (also used as the training label)."""
    return json.dumps({"kategorija": row["kategorija"], "prioritāte": row["prioritāte"]}, ensure_ascii=False)


def _message_block(message):
    return f"### Ziņa\n{message}\n\n### Atbilde\n"


def build_prompt(message, examples=()):
    """Plain-text prompt (TildeOpen is a base model without a chat template).

    `examples` are optional few-shot rows shown before the actual message.
    """
    parts = [f"### Uzdevums\n{INSTRUCTION}\n\n"]
    for ex in examples:
        parts.append(_message_block(ex["ziņa"]) + format_answer(ex) + "\n\n")
    parts.append(_message_block(message))
    return "".join(parts)


def parse_answer(text):
    """Return (kategorija, prioritāte, valid_json). A label is None if missing or not an allowed value."""
    match = re.search(r"\{.*?\}", text, re.S)
    if not match:
        return None, None, False
    try:
        obj = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None, None, False
    cat, pri = obj.get("kategorija"), obj.get("prioritāte")
    return (cat if cat in CATEGORIES else None, pri if pri in PRIORITIES else None, True)


def predict(model, tokenizer, rows, examples=(), max_new_tokens=40):
    """Greedy generation for each row; returns one prediction dict per row."""
    import torch

    preds = []
    for row in rows:
        inputs = tokenizer(build_prompt(row["ziņa"], examples), return_tensors="pt").to(model.device)
        with torch.no_grad():
            out = model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                pad_token_id=tokenizer.pad_token_id or tokenizer.eos_token_id,
            )
        text = tokenizer.decode(out[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True)
        text = text.split("###")[0].strip()  # base models keep going and invent the next message
        cat, pri, valid = parse_answer(text)
        preds.append({"id": row["id"], "raw": text, "kategorija": cat, "prioritāte": pri, "valid_json": valid})
    return preds


def compute_metrics(rows, preds):
    from sklearn.metrics import accuracy_score, f1_score

    y_cat = [r["kategorija"] for r in rows]
    y_pri = [r["prioritāte"] for r in rows]
    p_cat = [p["kategorija"] or INVALID for p in preds]
    p_pri = [p["prioritāte"] or INVALID for p in preds]
    n = len(rows)
    return {
        "JSON derīgs %": 100 * sum(p["valid_json"] for p in preds) / n,
        "Kategorija accuracy %": 100 * accuracy_score(y_cat, p_cat),
        "Kategorija macro-F1 %": 100 * f1_score(y_cat, p_cat, labels=CATEGORIES, average="macro", zero_division=0),
        "Prioritāte accuracy %": 100 * accuracy_score(y_pri, p_pri),
        "Abi pareizi %": 100 * sum(yc == pc and yp == pp for yc, pc, yp, pp in zip(y_cat, p_cat, y_pri, p_pri)) / n,
    }
