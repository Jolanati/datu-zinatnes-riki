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


class SPTokenizer:
    """TildeOpen's original SentencePiece tokenizer (tokenizer.model), used instead of the transformers one.

    transformers 5.x builds a tokenizer for this model that inserts an extra " " token between
    words, so decoding gives double spaces. No BOS token is added, matching add_bos_token=false
    in the model's tokenizer_config.json. BOS = EOS = PAD = <|endoftext|> (id 48).
    """

    def __init__(self, model_file, eos_token_id):
        import sentencepiece as spm

        self.sp = spm.SentencePieceProcessor(model_file=model_file)
        self.eos_token_id = eos_token_id

    @classmethod
    def from_hub(cls, model_id, eos_token_id):
        from huggingface_hub import hf_hub_download

        return cls(hf_hub_download(model_id, "tokenizer.model"), eos_token_id)

    def encode(self, text):
        return self.sp.encode(text)

    def decode(self, ids):
        return self.sp.decode([int(i) for i in ids if int(i) != self.eos_token_id])


def tokenize_example(tokenizer, row, max_len=512):
    """Training example: prompt + answer + EOS. Loss only on the answer, so prompt tokens get label -100."""
    prompt_ids = tokenizer.encode(build_prompt(row["ziņa"]))
    full_ids = tokenizer.encode(build_prompt(row["ziņa"]) + format_answer(row)) + [tokenizer.eos_token_id]
    # Encoding the joined text must keep the prompt tokens unchanged, otherwise the -100 mask would be misaligned
    if full_ids[:len(prompt_ids)] != prompt_ids:
        raise ValueError(f"{row['id']}: prompt tokens change when the answer is appended")
    if len(full_ids) > max_len:
        raise ValueError(f"{row['id']}: {len(full_ids)} tokens > max_len {max_len}")
    return {"input_ids": full_ids, "labels": [-100] * len(prompt_ids) + full_ids[len(prompt_ids):]}


def collate(batch, pad_id):
    """Right-pad a list of tokenize_example() dicts into tensors for the Trainer."""
    import torch

    width = max(len(ex["input_ids"]) for ex in batch)
    pad = lambda seq, value: seq + [value] * (width - len(seq))
    return {
        "input_ids": torch.tensor([pad(ex["input_ids"], pad_id) for ex in batch]),
        "labels": torch.tensor([pad(ex["labels"], -100) for ex in batch]),
        "attention_mask": torch.tensor([pad([1] * len(ex["input_ids"]), 0) for ex in batch]),
    }


def predict(model, tokenizer, rows, examples=(), max_new_tokens=40):
    """Greedy generation for each row with an SPTokenizer; returns one prediction dict per row."""
    import torch

    # A transformers tokenizer also has encode/decode, but gives broken results for TildeOpen
    assert isinstance(tokenizer, SPTokenizer), f"Expected SPTokenizer, got {type(tokenizer).__name__}; run the tokenizer cell"
    preds = []
    for row in rows:
        input_ids = torch.tensor([tokenizer.encode(build_prompt(row["ziņa"], examples))], device=model.device)
        with torch.no_grad():
            out = model.generate(
                input_ids=input_ids,
                attention_mask=torch.ones_like(input_ids),
                max_new_tokens=max_new_tokens,
                do_sample=False,
                eos_token_id=tokenizer.eos_token_id,
                pad_token_id=tokenizer.eos_token_id,
            )
        text = tokenizer.decode(out[0, input_ids.shape[1]:].tolist())
        text = text.split("###")[0].strip()  # base models keep going and invent the next message
        cat, pri, valid = parse_answer(text)
        preds.append({"id": row["id"], "raw": text, "kategorija": cat, "prioritāte": pri, "valid_json": valid})
    return preds


def predict_batched(model, tokenizer, rows, examples=(), batch_size=10, max_new_tokens=30, device="cuda", verbose=True):
    """Like predict(), but several messages per generate() call and stops each answer at its closing "}".

    On a small GPU with a quantized model, generation time is dominated by reading the weights once
    per token, so a batch of 10 costs about as much as a single message.
    """
    import time

    import torch
    from transformers import StoppingCriteria, StoppingCriteriaList

    assert isinstance(tokenizer, SPTokenizer), f"Expected SPTokenizer, got {type(tokenizer).__name__}; run the tokenizer cell"

    class StopAtBrace(StoppingCriteria):
        def __init__(self, prompt_len):
            self.prompt_len = prompt_len

        def __call__(self, input_ids, scores, **kwargs):
            done = ["}" in tokenizer.decode(row[self.prompt_len:].tolist()) for row in input_ids]
            return torch.tensor(done, device=input_ids.device)

    pad = tokenizer.eos_token_id
    preds, start = [], time.time()
    for i in range(0, len(rows), batch_size):
        chunk = rows[i:i + batch_size]
        enc = [tokenizer.encode(build_prompt(r["ziņa"], examples)) for r in chunk]
        width = max(map(len, enc))  # left padding, so every answer starts at the same position
        input_ids = torch.tensor([[pad] * (width - len(e)) + e for e in enc], device=device)
        attention_mask = torch.tensor([[0] * (width - len(e)) + [1] * len(e) for e in enc], device=device)
        with torch.no_grad():
            out = model.generate(
                input_ids=input_ids,
                attention_mask=attention_mask,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                eos_token_id=pad,
                pad_token_id=pad,
                stopping_criteria=StoppingCriteriaList([StopAtBrace(width)]),
            )
        for r, seq in zip(chunk, out):
            text = tokenizer.decode(seq[width:].tolist()).split("###")[0].strip()
            cat, pri, valid = parse_answer(text)
            preds.append({"id": r["id"], "raw": text, "kategorija": cat, "prioritāte": pri, "valid_json": valid})
        if verbose:
            print(f"  {i + len(chunk)}/{len(rows)} | {time.time() - start:.0f} s")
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
