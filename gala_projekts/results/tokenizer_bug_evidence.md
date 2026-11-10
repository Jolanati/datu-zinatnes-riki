# Tokenizer bug: transformers 5.22.1 + TildeOpen-30b

Run on 2026-11-10, Colab A100 40 GB, `AutoTokenizer.from_pretrained("TildeAI/TildeOpen-30b", use_fast=False)`.
These results are **not** the baseline; they show why the project uses the original SentencePiece tokenizer (`src/common.py: SPTokenizer`).

## Tokenization of one sentence

```
text:          Kurjers atstāja paku pie durvīm, kafijas automāts nedarbojas.
transformers:  ['▁Kur', 'jers', ' ', '▁atst', 'āja', ' ', '▁paku', ' ', '▁pie', ' ', '▁dur', 'v', 'īm', ',', ' ', '▁kaf', 'ijas', ' ', '▁autom', 'āts', ' ', '▁ned', 'arb', 'ojas', '.']   (25 tokens)
SentencePiece: ['▁Kur', 'jers', '▁atst', 'āja', '▁paku', '▁pie', '▁dur', 'v', 'īm', ',', '▁kaf', 'ijas', '▁autom', 'āts', '▁ned', 'arb', 'ojas', '.']                            (18 tokens)
decoded:       'Kurjers  atstāja  paku  pie  durvīm,  kafijas  automāts  nedarbojas.'   (double spaces)
```

The transformers tokenizer inserts an extra `' '` token after every word (`▁` already marks the space).

## Effect on generation (20 test messages, base model)

| Metric | Zero-shot | 3-shot |
|---|---|---|
| JSON valid % | 60 | 0 |
| Category accuracy % | 45 | 0 |
| Priority accuracy % | 30 | 0 |

Typical outputs: the model puts garbage where the stray tokens are, e.g.

```
zero-shot: {"kategorija": коронавирс, "prioritāte": zema}
3-shot:    {"kategorija":яването "sūdzība",яването "prioritāte":яването "augsta"}
```

The 3-shot prompt is longer, so it contains many more stray tokens, and the output is broken every time.
