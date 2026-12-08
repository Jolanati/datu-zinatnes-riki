"""IT atbalsta pieteikumu triāža: palīgfunkcijas.

Šo failu izmanto galvenais notebook (IT_pieteikumu_triaza.ipynb) un demo notebook,
lai abos būtu tieši tie paši noteikumi, prompts un novērtēšana.

Funkcijas tiek pievienotas pa soļiem tajā secībā, kādā tās vajag notebook:
  1. Dati: etiķetes un datu ielāde
  2. Modelis un tokenizators
  3. Prompts
  4. Novērtēšana: atbildes nolasīšana, klasificēšana, metrikas
  5. Apmācība: piemēru sagatavošana
"""
import json
from pathlib import Path

# ============================================================================
# 1. Dati
# ============================================================================

# Atļautās etiķetes. Definīcijas un robežgadījumu noteikumi: data/README.md
CATEGORIES = ["piekļuve", "aparatūra", "programmatūra", "tīkls", "e-pasts", "drošība", "pieprasījums"]
PRIORITIES = ["P1", "P2", "P3", "P4"]


def load_jsonl(path):
    """Nolasa JSON Lines failu un atgriež pieteikumu sarakstu.

    JSON Lines: katrā faila rindā ir viens JSON objekts, piemēram
    {"id": "tr-001", "pieteikums": "...", "kategorija": "tīkls", "prioritāte": "P2"}.
    Tukšās rindas tiek izlaistas.
    """
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


# ============================================================================
# 2. Modelis un tokenizators
# ============================================================================

# TildeOpen 8B: Tildes saspiestā TildeOpen versija (60 slāņi, CC-BY-4.0).
# Kāpēc šis modelis, nevis TildeOpen-30b: UZDEVUMA_IZPILDE.md, logs, posmi 3-4.
MODEL_ID = "TildeAI/TildeOpen8B-64k-wmt26-compression-task-cs-de"
# 8B repozitorijā nav oriģinālā tokenizatora faila (tokenizer.model), bet vārdnīca ir tieši
# tāda pati kā TildeOpen-30b (pārbaudīts arhivs/2_bezmaksas_t4_testi/07_tilde_small_check.ipynb),
# tāpēc tokenizators tiek ņemts no 30B repozitorija (tikai 2 MB fails, ne pats modelis).
TOKENIZER_REPO = "TildeAI/TildeOpen-30b"
EOS_ID = 48         # <|endoftext|>: teksta beigu zīme (tā pati arī sākumam un aizpildījumam)
MAX_SEQ_LEN = 512   # maksimālais tokenu skaits vienā piemērā; mūsu pieteikumi ar promptu ir ~150-250


class SPTokenizer:
    """Tildes oriģinālais SentencePiece tokenizators.

    Tokenizators sadala tekstu gabaliņos (tokenos) un katram piešķir numuru, jo modelis
    strādā ar skaitļiem, nevis burtiem: "Nevaru ielogoties" -> [▁Nev, aru, ▁iel, og, oties] -> [15778, 6336, 17750, 635, 12389].

    Kāpēc nevis transformers AutoTokenizer: transformers 5.x šim modelim izveido tokenizatoru,
    kas starp vārdiem ievieto lieku " " tokenu (atklāts projekta sākumā, sk. logu).
    """

    def __init__(self, model_file, eos_token_id=EOS_ID):
        import sentencepiece as spm

        self.sp = spm.SentencePieceProcessor(model_file=model_file)
        self.eos_token_id = eos_token_id

    @classmethod
    def from_hub(cls, repo_id=TOKENIZER_REPO, eos_token_id=EOS_ID):
        """Lejupielādē tokenizer.model no Hugging Face un izveido tokenizatoru."""
        from huggingface_hub import hf_hub_download

        return cls(hf_hub_download(repo_id, "tokenizer.model"), eos_token_id)

    def encode(self, text):
        """Teksts -> tokenu numuru saraksts. Sākuma zīme netiek pievienota (tā noteikts modelim)."""
        return self.sp.encode(text)

    def decode(self, ids):
        """Tokenu numuri -> teksts (beigu zīme <|endoftext|> tiek izlaista)."""
        return self.sp.decode([int(i) for i in ids if int(i) != self.eos_token_id])

    def pieces(self, text):
        """Teksts -> tokenu gabaliņi kā teksts, lai var redzēt, kā tokenizators sadala vārdus."""
        return self.sp.encode(text, out_type=str)


def load_model(model_id=MODEL_ID, max_seq_length=MAX_SEQ_LEN):
    """Ielādē modeli 4 bitos ar Unsloth un sagatavo to lietošanai (inference).

    - load_in_4bit=True: katrs svars aizņem 4 bitus 16 bitu vietā, tāpēc 8B modelis ietilpst T4 (~6 GB).
    - dtype=None: Unsloth pats izvēlas skaitļu formātu; T4 neatbalsta bf16, tāpēc tiek izmantots fp16.
    Unsloth tokenizators netiek izmantots, jo mums ir SPTokenizer.
    """
    from unsloth import FastLanguageModel  # Unsloth jāimportē pirms transformers, tāpēc imports ir šeit

    model, _ = FastLanguageModel.from_pretrained(
        model_name=model_id, max_seq_length=max_seq_length, dtype=None, load_in_4bit=True,
    )
    FastLanguageModel.for_inference(model)  # ātrāka ģenerēšana; apmācībai pārslēgsim atpakaļ
    return model


def generate_text(model, tokenizer, prompt, max_new_tokens=30):
    """Modelis turpina doto tekstu (greedy: katrā solī izvēlas visticamāko tokenu)."""
    import torch

    input_ids = torch.tensor([tokenizer.encode(prompt)], device=model.device)
    with torch.no_grad():
        out = model.generate(
            input_ids=input_ids,
            attention_mask=torch.ones_like(input_ids),
            max_new_tokens=max_new_tokens,
            do_sample=False,
            eos_token_id=tokenizer.eos_token_id,
            pad_token_id=tokenizer.eos_token_id,
        )
    return tokenizer.decode(out[0, input_ids.shape[1]:].tolist())


# ============================================================================
# 3. Prompts
# ============================================================================

# Instrukcija modelim. TildeOpen ir bāzes modelis bez "čata" formāta, tāpēc prompts ir vienkāršs teksts
# ar skaidrām sadaļām. Īsās prioritāšu definīcijas palīdz bāzes modelim pirms apmācības; tas pats
# prompts tiek izmantots arī pēc apmācības, lai salīdzinājums būtu godīgs.
INSTRUCTION = (
    "Klasificē IT atbalsta pieteikumu. Atbildi tikai ar vienu JSON rindu formā "
    '{"kategorija": "...", "prioritāte": "..."}.\n'
    f"Kategorijas: {', '.join(CATEGORIES)}.\n"
    "Prioritātes: P1 – daudziem nestrādā svarīgs pakalpojums vai aktīvs drošības incidents; "
    "P2 – viens lietotājs nevar strādāt vai grupai būtiski traucējumi; "
    "P3 – traucējums, bet var strādāt; P4 – pieprasījums vai jautājums."
)

# Piemēri "few-shot" promptam (sadaļa 5): pa vienam katrai prioritātei, katrs no citas kategorijas.
# Tie ņemti no train kopas, tāpēc nekad nav testa vai holdout kopā.
FEW_SHOT_IDS = ["tr-194", "tr-210", "tr-142", "tr-126"]  # drošība P1, aparatūra P2, e-pasts P3, pieprasījums P4


def format_answer(row):
    """Pareizā atbilde JSON formātā, piemēram {"kategorija": "tīkls", "prioritāte": "P2"}.

    Apmācībā (sadaļa 6) modelis mācās uzrakstīt tieši šo tekstu.
    ensure_ascii=False: garumzīmes paliek kā burti ("tīkls"), nevis kodi ("t\\u012bkls").
    """
    return json.dumps({"kategorija": row["kategorija"], "prioritāte": row["prioritāte"]}, ensure_ascii=False)


def build_prompt(ticket, examples=()):
    """Izveido promptu modelim: uzdevums, (neobligāti) atrisināti piemēri, pieteikums, vieta atbildei.

    examples: train pieteikumi, kas tiek parādīti ar pareizo atbildi (few-shot). Bez tiem: zero-shot.
    Prompts beidzas ar "### Atbilde" un jaunu rindu, tāpēc modeļa nākamais teksts ir atbilde.
    """
    parts = [f"### Uzdevums\n{INSTRUCTION}\n\n"]
    for ex in examples:
        parts.append(f"### Pieteikums\n{ex['pieteikums']}\n\n### Atbilde\n{format_answer(ex)}\n\n")
    parts.append(f"### Pieteikums\n{ticket}\n\n### Atbilde\n")
    return "".join(parts)


# ============================================================================
# 4. Novērtēšana
# ============================================================================

def parse_answer(text):
    """Nolasa modeļa atbildi. Atgriež (kategorija, prioritāte, derīgs_json).

    - Meklē pirmo {...} bloku tekstā (bāzes modelis dažreiz pirms vai pēc tā raksta vēl kaut ko).
    - Ja JSON nav vai tas ir bojāts: (None, None, False).
    - Ja JSON ir derīgs, bet etiķete nav atļauta (piemēram "kritiska" vai "P5"): šī etiķete ir None.
    """
    import re

    match = re.search(r"\{.*?\}", text, re.S)
    if not match:
        return None, None, False
    try:
        obj = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None, None, False
    cat, pri = obj.get("kategorija"), obj.get("prioritāte")
    return (cat if cat in CATEGORIES else None, pri if pri in PRIORITIES else None, True)


def predict(model, tokenizer, rows, examples=(), batch_size=10, max_new_tokens=30):
    """Modelis klasificē pieteikumus. Atgriež vienu prognozi (dict) katram pieteikumam.

    - batch_size: cik pieteikumus apstrādā vienlaikus. Uz mazas GPU ar saspiestu modeli laiku
      galvenokārt aizņem svaru nolasīšana katram tokenam, tāpēc 10 pieteikumi maksā gandrīz tikpat,
      cik viens.
    - Promptiem ir dažāds garums, tāpēc īsākie tiek papildināti ar tukšiem tokeniem kreisajā pusē
      (attention_mask = 0 nozīmē "šo neskaitīt"), lai visas atbildes sāktos vienā pozīcijā.
    - Katrs pieteikums apstājas, tiklīdz atbildē parādās "}" (JSON beigas), un greedy ģenerēšana
      (do_sample=False) dod vienādu rezultātu katru reizi.
    """
    import torch
    from transformers import StoppingCriteria, StoppingCriteriaList

    class StopAtBrace(StoppingCriteria):
        def __init__(self, prompt_len):
            self.prompt_len = prompt_len

        def __call__(self, input_ids, scores, **kwargs):
            done = ["}" in tokenizer.decode(row[self.prompt_len:].tolist()) for row in input_ids]
            return torch.tensor(done, device=input_ids.device)

    pad = tokenizer.eos_token_id
    preds = []
    for i in range(0, len(rows), batch_size):
        batch = rows[i:i + batch_size]
        encoded = [tokenizer.encode(build_prompt(r["pieteikums"], examples)) for r in batch]
        width = max(len(e) for e in encoded)
        input_ids = torch.tensor([[pad] * (width - len(e)) + e for e in encoded], device=model.device)
        attention_mask = torch.tensor([[0] * (width - len(e)) + [1] * len(e) for e in encoded], device=model.device)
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
        for row, seq in zip(batch, out):
            raw = tokenizer.decode(seq[width:].tolist()).split("###")[0].strip()  # bāzes modelis var turpināt ar nākamo "### Pieteikums"
            cat, pri, valid = parse_answer(raw)
            preds.append({"id": row["id"], "raw": raw, "kategorija": cat, "prioritāte": pri, "valid_json": valid})
    return preds


def compute_metrics(rows, preds):
    """Salīdzina prognozes ar pareizajām etiķetēm. Visas vērtības ir procentos (0-100).

    - JSON derīgs: cik atbildēs vispār bija nolasāms JSON.
    - Kategorija / Prioritāte: precizitāte (accuracy), cik procentos etiķete ir pareiza.
    - Kategorija macro-F1: F1 katrai kategorijai atsevišķi un tad vidējais, tāpēc katra kategorija
      sver vienādi (F1 apvieno precizitāti un atsaukumu, sk. zemāk).
    - Abi pareizi: gan kategorija, gan prioritāte pareiza; tā ir galvenā metrika.
    - P1 atsaukums (recall): no visiem patiesajiem P1 pieteikumiem, cik modelis atzīmēja kā P1.
      Biznesā tas ir svarīgākais: kritisku pieteikumu nedrīkst palaist garām.
    - P1 precizitāte (precision): no visiem, ko modelis atzīmēja kā P1, cik tiešām ir P1
      (cik bieži "viltus trauksme").
    - Drošības atsaukums: no visiem patiesajiem drošības pieteikumiem, cik modelis atpazina kā drošību.
    """
    n = len(rows)
    pairs = list(zip(rows, preds))

    def pct(count, total):
        return 100 * count / total if total else 0.0

    def f1(label):
        tp = sum(r["kategorija"] == label and p["kategorija"] == label for r, p in pairs)
        predicted = sum(p["kategorija"] == label for _, p in pairs)
        actual = sum(r["kategorija"] == label for r, _ in pairs)
        precision, recall = pct(tp, predicted), pct(tp, actual)
        return 2 * precision * recall / (precision + recall) if precision + recall else 0.0

    true_p1 = [p for r, p in pairs if r["prioritāte"] == "P1"]
    pred_p1 = [r for r, p in pairs if p["prioritāte"] == "P1"]
    true_sec = [p for r, p in pairs if r["kategorija"] == "drošība"]
    return {
        "JSON derīgs %": pct(sum(p["valid_json"] for p in preds), n),
        "Kategorija %": pct(sum(r["kategorija"] == p["kategorija"] for r, p in pairs), n),
        "Kategorija macro-F1 %": sum(f1(c) for c in CATEGORIES) / len(CATEGORIES),
        "Prioritāte %": pct(sum(r["prioritāte"] == p["prioritāte"] for r, p in pairs), n),
        "Abi pareizi %": pct(sum(r["kategorija"] == p["kategorija"] and r["prioritāte"] == p["prioritāte"] for r, p in pairs), n),
        "P1 atsaukums %": pct(sum(p["prioritāte"] == "P1" for p in true_p1), len(true_p1)),
        "P1 precizitāte %": pct(sum(r["prioritāte"] == "P1" for r in pred_p1), len(pred_p1)),
        "Drošības atsaukums %": pct(sum(p["kategorija"] == "drošība" for p in true_sec), len(true_sec)),
    }



# ============================================================================
# 5. Apmācība
# ============================================================================

def tokenize_example(tokenizer, row, max_len=MAX_SEQ_LEN):
    """Sagatavo vienu train pieteikumu apmācībai: prompts + pareizā atbilde + beigu zīme.

    Atgriež divus vienāda garuma sarakstus:
    - input_ids: viss teksts tokenos (ko modelis redz);
    - labels: ko modelim jāiemācās uzminēt. Prompta tokeniem tur ir -100, kas nozīmē "šo nevērtēt",
      tāpēc modelis mācās tikai atbildi (~20 tokenu), nevis atkārtot pieteikumu.
    Beigu zīme <|endoftext|> pēc atbildes iemāca modelim apstāties.
    """
    prompt_ids = tokenizer.encode(build_prompt(row["pieteikums"]))
    full_ids = tokenizer.encode(build_prompt(row["pieteikums"]) + format_answer(row)) + [tokenizer.eos_token_id]
    # Kopā tokenizētajam tekstam sākumā jābūt tieši tiem pašiem tokeniem kā promptam, citādi -100 maska nobīdītos
    if full_ids[:len(prompt_ids)] != prompt_ids:
        raise ValueError(f"{row['id']}: prompt tokens change when the answer is appended")
    if len(full_ids) > max_len:
        raise ValueError(f"{row['id']}: {len(full_ids)} tokens > max_len {max_len}")
    return {"input_ids": full_ids, "labels": [-100] * len(prompt_ids) + full_ids[len(prompt_ids):]}


def collate(batch, pad_id=EOS_ID):
    """Saliek vairākus piemērus vienā partijā (tenzorā), papildinot īsākos līdz garākā garumam.

    Papildinājums ir labajā pusē: input_ids ar pad_id, labels ar -100 (nevērtē),
    attention_mask ar 0 (modelis tos neskata).
    """
    import torch

    width = max(len(ex["input_ids"]) for ex in batch)

    def pad(seq, value):
        return seq + [value] * (width - len(seq))

    return {
        "input_ids": torch.tensor([pad(ex["input_ids"], pad_id) for ex in batch]),
        "labels": torch.tensor([pad(ex["labels"], -100) for ex in batch]),
        "attention_mask": torch.tensor([pad([1] * len(ex["input_ids"]), 0) for ex in batch]),
    }
