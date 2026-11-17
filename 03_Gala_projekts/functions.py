"""IT atbalsta pieteikumu triāža: palīgfunkcijas.

Šo failu izmanto galvenais notebook (IT_pieteikumu_triaza.ipynb) un demo notebook,
lai abos būtu tieši tie paši noteikumi, prompts un novērtēšana.

Funkcijas tiek pievienotas pa soļiem tajā secībā, kādā tās vajag notebook:
  1. Dati: etiķetes un datu ielāde
  2. Modelis un tokenizators
  3. Prompts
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

