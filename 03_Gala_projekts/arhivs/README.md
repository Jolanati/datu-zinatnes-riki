# Arhīvs

Iepriekšējie posmi, saglabāti nemainīti kā pierādījumi. Šos failus vairs nav paredzēts palaist. Pilns ceļš un lēmumu pamatojumi ir aprakstīti [../EKSPERIMENTU_ZURNALS.md](../EKSPERIMENTU_ZURNALS.md).

## 1_tildeopen30b_maksas_gpu (10.–12.11.2026)

Pirmā versija: TildeOpen-30b, interneta veikala klientu ziņu klasifikācija, apmācība uz **maksas** Colab GPU (L4, A100). Pasniedzējs 13.11 maksas GPU neatļāva, tāpēc šie rezultāti galīgajā iesniegumā netiek izmantoti.

| Fails | Saturs |
|---|---|
| `00_colab_check.ipynb` | Colab un GPU pārbaude |
| `01_baseline.ipynb` | Bāzes modelis (zero-shot 30 %, 3-shot 55 % abi pareizi) |
| `02_finetune.ipynb` | QLoRA v1 ar Unsloth (80 % abi pareizi) |
| `03_demo.ipynb` | Gradio demo |
| `04_finetune_v2.ipynb` | v2 ar papildu steidzamām ziņām |
| `05_salidzinajums.ipynb` | v1 pret v2 uz atsevišķas pārbaudes kopas (v1 labāks) |
| `data/`, `results/`, `prezentacija/`, `README.md` | šīs versijas dati, rezultāti, slaidi un apraksts |
| `src/common.py` | `src/common.py` kopija 16.11 stāvoklī |

Notebook ceļi norāda uz `gala_projekts/`, kas bija projekta mapes vecais nosaukums (vēlāk `Final work/`, tagad `03_Gala_projekts/`).

## 2_bezmaksas_t4_testi (14.–16.11.2026)

Eksperimenti uz bezmaksas Colab T4 (15 GB).

| Fails | Saturs |
|---|---|
| `06_free_t4_check.ipynb` | TildeOpen-30b ar jauktu 2/4 bitu HQQ kvantizāciju un paša rakstītu ielādētāju. Modelis ietilpst, bet ir nelietojams: perplexity 143, 0 % derīga JSON, NaN apmācībā (fp16 pārplūde) |
| `07_tilde_small_check.ipynb` | Tildes saspiestās versijas TildeOpen 15B un 8B ar Unsloth 4 bitos. Abas labi prot latviešu valodu (perplexity ~3). 8B apmācās stabili, 15B dod NaN |

Šie notebook izmanto datus un rezultātus no `1_tildeopen30b_maksas_gpu/` (vecās testa ziņas un 30B atsauces rezultātus).
