# Plan: Option B for a grade of 10 (100/100 points)

Deadline: **Friday, 11 December 2026, 23:59** (RSU e-studijas)

## 1. Key decisions

| Decision | Choice | Why |
|---|---|---|
| Model | ~~TildeAI/TildeOpen-30b~~ → **TildeOpen 15B or 8B** (Tilde's own compressed versions, decided 16.11.2026, see `EKSPERIMENTU_ZURNALS.md`) | The top-grade requirement is "a Tilde open-source model or one analogous in parameters/weights"; it does **not** name 30B (earlier assumption, corrected). 30B does not work on a free T4 |
| Model type | Base model (not instruction-tuned) | Good for us: the "before" model barely follows the task, so the "after" improvement is large and easy to show |
| GPU | **Free Colab T4 15 GB** (the lecturer does not allow paid GPUs, 13.11.2026) | ~~Colab A100/L4~~ was used for the first runs, which no longer count |
| Method | QLoRA with Unsloth (4-bit base + LoRA adapters) | Required by the assignment |
| Workflow | Write in VS Code → run on the Colab kernel → push to GitHub | Nothing runs on the local PC |
| Use case | **Latvian customer message classification** (recommended, see section 2) | Gives clean, measurable before/after numbers |

Known gotcha: the TildeOpen model card says the tokenizer must be loaded with `use_fast=False`, because the fast tokenizer inserts stray tokens. Check this in the first notebook.

## 2. Use case (business problem)

**Recommended: automatic sorting of Latvian customer messages**

A company (for example an e-shop or a telecom) gets many emails and chat messages in Latvian. Today a person reads and routes each one. The model reads a message and returns:

```json
{"kategorija": "sūdzība", "prioritāte": "augsta"}
```

- Categories (6): `sūdzība`, `jautājums`, `pasūtījums`, `atteikums`, `tehniska_problēma`, `cits` (complaint, question, order, cancellation, technical problem, other)
- Priority (3): `augsta`, `vidēja`, `zema` (high, medium, low)

**Why this scores well:**
- Evaluation is objective: accuracy and F1 before vs. after.
- There is a strong business argument for a *local* model: customer messages contain personal data (GDPR), so they should not be sent to an external API.
- A Latvian-first model (Tilde) is a natural fit.

The alternative is customer-service tone rewriting (curt reply → polite Latvian). It makes a nicer demo, but evaluation is subjective, so it is harder to get the full 10 points.

## 3. Work plan, mapped to the grading

### Dataset quality and preparation (15 points)
- **80 training + 20 test examples**, double the minimums (40+ and 10+).
- Examples are balanced across categories, with realistic Latvian: typos, informal tone, mixed topics, and some hard borderline cases.
- Examples are synthetic, written for the project with no real customer data. State this in the README.
- No overlap between train and test. A validation script checks format, labels, duplicates and class balance.
- Files: `data/train.jsonl` and `data/test.jsonl`, one JSON object per line:
  `{"ziņa": "...", "kategorija": "...", "prioritāte": "..."}`
- Add a short **data card** to the README: how the data was created, label definitions, class distribution table, and limitations.

### Fine-tuning implementation (15 points)
- Notebook `02_finetune.ipynb`:
  1. Install Unsloth, check the GPU.
  2. Load TildeOpen-30b in 4-bit (`FastLanguageModel.from_pretrained(..., load_in_4bit=True)`).
  3. Define one fixed prompt format (the base model has no chat template).
  4. Add LoRA adapters and train with TRL `SFTTrainer`, computing loss on answers only.
  5. Log the training and validation loss curve.
  6. Save the adapter (~100–200 MB) to Google Drive or a private Hugging Face repo.
- Starting hyperparameters, to document and justify:

| Parameter | Value |
|---|---|
| LoRA r / alpha / dropout | 16 / 16 / 0 |
| Target modules | q, k, v, o, gate, up, down proj |
| Learning rate | 2e-4, linear decay, 5 warmup steps |
| Epochs | 3 (watch for overfitting on the small dataset) |
| Batch size × grad accumulation | 2 × 4 |
| Max sequence length | 512 (messages are short) |
| Optimizer | adamw_8bit |
| Seed | 3407 |

- Fallback if Unsloth fails on TildeOpen: plain Hugging Face `peft` + `bitsandbytes` QLoRA (same method, slower).

### Evaluation, before vs. after (10 points)
- Notebook `01_baseline.ipynb`: the **base** TildeOpen on the 20 test messages, same prompt, zero-shot. Also run a 3-shot variant as a fairer baseline.
- After training, run the same 20 messages through the fine-tuned model.
- Metrics:
  - JSON format validity, as a percentage
  - Category accuracy and macro-F1
  - Priority accuracy
  - Confusion matrix
- Results table + 3–5 example outputs side by side (before / after) + an error analysis of what is still wrong and why.

### Business relevance (10 points)
- Who uses it (support team), current process, time per message.
- A simple value estimate, for example: 500 messages/day × 30 s saved = ~4 hours/day of work.
- Why local and not ChatGPT or another API: GDPR, data stays inside the company, no per-request cost, works in Latvian.
- Risks and limitations: mistakes on borderline messages (keep a human check for "high" priority), synthetic training data, GPU cost.

### Code documentation (10 points)
- `README.md` (Latvian): goal, model, data card, how to run step by step, hyperparameters, results, limitations.
- Notebooks have a markdown explanation before each step.
- Pinned library versions and a fixed seed for reproducibility.

### Top-grade requirement (10 points)
- TildeOpen-30b is used for both baseline and fine-tuning, and stated clearly in the README and the presentation.

### Part 2: Strategic presentation and demo (30 points)
- **Demo** (`03_demo.ipynb`): a Gradio interface in Colab. Paste a customer message → get category + priority, with the base model next to the fine-tuned one.
- **Recording**: Loom, about 5–8 minutes:
  1. The business problem (1 min)
  2. The solution and why a local model (1 min)
  3. The data (1 min)
  4. Live demo (2–3 min)
  5. Results before vs. after (1 min)
  6. Risks and next steps (1 min)
- **Slides**: 6–8, following the same structure.

## 4. Repository structure

Updated 16.11.2026 (the first structure is in `arhivs/1_tildeopen30b_maksas_gpu/`):

```
03_Gala_projekts/
├── PLAN.md                        ← this file
├── README.md                      ← final documentation (to be written)
├── EKSPERIMENTU_ZURNALS.md        ← experiment log, including failed attempts
├── uzdevums.pdf                   ← assignment text
├── data/                          ← IT support tickets: train / test / holdout + validate_data.py
├── src/common.py                  ← prompt, labels, prediction, metrics
├── IT_pieteikumu_triaza.ipynb     ← main notebook: data → before → training → after → analysis
├── IT_pieteikumu_triaza_demo.ipynb← Gradio demo (loads the adapter from Hugging Face)
├── results/                       ← metrics, charts (small files only)
├── prezentacija/                  ← slides and recording script
└── arhivs/                        ← earlier stages, kept as evidence
```

## 5. Timeline

| Week | Dates | Tasks | Needs GPU? |
|---|---|---|---|
| 1 | 10–16 Nov | Confirm use case, write and validate the dataset, ask the lecturer the open questions | No |
| 2 | 17–23 Nov | Get Colab Pro, check TildeOpen loads in 4-bit, run the baseline | Yes (A100) |
| 3 | 24–30 Nov | Fine-tune, evaluate, tune hyperparameters if needed | Yes (A100) |
| 4 | 1–7 Dec | Gradio demo, README, slides, record Loom | Short demo session |
| Buffer | 8–11 Dec | Fixes, submit | – |

## 6. Costs and risks

| Risk | Plan |
|---|---|
| A100 not available or quota used up | Try L4 with seq length 256 and batch size 1. Keep each session short and save the adapter to Drive after training |
| Unsloth does not load TildeOpen | Fall back to `peft` + `bitsandbytes` |
| Colab session disconnects mid-training | Save checkpoints to Drive, small dataset means training takes minutes, not hours |
| 30B model too slow for the demo | Pre-run the demo examples, or record the demo once |
| Cost | Colab Pro is about €10–12/month; this project should fit in one month |

## 7. Questions for the lecturer

1. Does running the model in Google Colab (with a Gradio demo) count as a "local model"?
2. The assignment says "one of three options" but lists only A and B. Is there an Option C?
3. What should be submitted: GitHub link, notebook, video link, slides?
4. Is there a rubric for the 30-point presentation?

Suggested message (Latvian):

> Labdien! Par noslēguma projektu (B iespēja) man ir daži jautājumi:
> 1. Vai modeļa palaišana un demonstrēšana Google Colab vidē (ar Gradio saskarni) atbilst prasībai par lokālu modeli?
> 2. Uzdevumā minētas trīs iespējas, bet aprakstītas divas (A un B). Vai ir arī C iespēja?
> 3. Kas tieši jāiesniedz: GitHub saite, piezīmju grāmatiņa, video saite, prezentācija?
> 4. Vai prezentācijai (30 punkti) ir detalizēti vērtēšanas kritēriji?
> Paldies!
