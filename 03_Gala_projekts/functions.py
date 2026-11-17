"""IT atbalsta pieteikumu triāža: palīgfunkcijas.

Šo failu izmanto galvenais notebook (IT_pieteikumu_triaza.ipynb) un demo notebook,
lai abos būtu tieši tie paši noteikumi, prompts un novērtēšana.

Funkcijas tiek pievienotas pa soļiem tajā secībā, kādā tās vajag notebook:
  1. Dati: etiķetes un datu ielāde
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
