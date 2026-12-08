"""Writes runas_teksts.md from the speaker notes in prezentacija.html, so both always match.

Usage: python notes_to_md.py
"""
import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
page = (HERE / "prezentacija.html").read_text(encoding="utf-8")
slides_html = page[page.index('<div class="slides">'):page.index("</div></div>\n\n<script")]

md = [
    "# Prezentācijas ieraksts: runas teksts",
    "",
    "Ģenerēts no [prezentacija.html](prezentacija.html) runātāja piezīmēm (`python notes_to_md.py`). Laika atzīmes iekavās ir aptuvenas, kopā ~9–10 min.",
    "",
    "## Kā lietot prezentāciju",
    "",
    "Atver `prezentacija.html` pārlūkā (vajag interneta savienojumu, jo reveal.js tiek ielādēts no CDN).",
    "",
    "| Taustiņš | Darbība |",
    "|---|---|",
    "| → vai Space | nākamais slaids (iet cauri arī sadaļu apakšslaidiem) |",
    "| **S** | runātāja skats atsevišķā logā: piezīmes, taimeris, nākamais slaids |",
    "| F | pilnekrāns |",
    "| Esc | visu slaidu pārskats |",
    "",
    "Ierakstam: galveno logu (slaidi) rādi Loom ierakstā, runātāja skatu turi uz otra ekrāna vai blakus.",
    "",
    "## Pirms ieraksta",
    "",
    "1. Palaid [IT_pieteikumu_triaza_demo.ipynb](../IT_pieteikumu_triaza_demo.ipynb) uz Colab T4 (Run All, ~10 min) un pārliecinies, ka Gradio lapa atveras.",
    "2. Izmēģini 3 demo pieteikumus (slaids „Demo”) un pārbaudi, ka rezultāts ir tāds, kā gaidīts.",
    "3. Ierakstā nerādi tokenus un Gradio publisko saiti adreses joslā; lapa ir redzama arī notebook izvadē.",
    "4. Pēc ieraksta palaid `demo.close()` šūnu un izslēdz Colab serveri.",
    "",
    "## Runas teksts",
    "",
]
n = 0
for sec in re.findall(r"<section[^>]*>(?:(?!<section).)*?</aside>", slides_html, re.S):
    title = re.search(r"<h[12][^>]*>(.*?)</h[12]>", sec, re.S)
    notes = re.search(r'<aside class="notes">(.*?)</aside>', sec, re.S)
    n += 1
    t = html.unescape(re.sub(r"<[^>]+>", "", title.group(1))).strip() if title else f"Slaids {n}"
    md += [f"### {n}. {t}", ""]
    for p in re.findall(r"<p>(.*?)</p>", notes.group(1), re.S):
        md += [html.unescape(re.sub(r"<[^>]+>", "", p)).strip(), ""]
(HERE / "runas_teksts.md").write_text("\n".join(md), encoding="utf-8")
print(f"{n} slides -> runas_teksts.md")
