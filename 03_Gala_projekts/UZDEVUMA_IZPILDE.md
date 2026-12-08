# Uzdevuma izpilde un logs

Noslēguma projekts, B iespēja: pielāgots lokāls LLM biznesa uzdevumam. Termiņš: **2026. gada 11. decembris, 23:59**.
Uzdevuma teksts: [uzdevums.pdf](uzdevums.pdf).

## 1. Galvenie lēmumi

| Lēmums | Izvēle | Pamatojums |
|---|---|---|
| Biznesa gadījums | **IT atbalsta pieteikumu triāža**: kategorija (7) + prioritāte P1–P4 (ITIL) | Objektīvi izmērāms, reāls IT pakalpojumu darbs, pieteikumos ir konfidenciāla informācija, tāpēc vajag lokālu modeli |
| Modelis | **TildeOpen 8B** (Tildes saspiestā TildeOpen versija, CC-BY-4.0); 15B, ja izdodas novērst NaN | Desmitnieka prasība: „Tildes atvērtā koda modelis”. 30B nedarbojas uz bezmaksas T4 (sk. logu, posmi 3–4) |
| GPU | **Bezmaksas Colab T4, 15 GB** | Pasniedzējs neatļauj maksas GPU (13.11.2026) |
| Metode | QLoRA ar Unsloth (4 bitu bāzes modelis + LoRA adapteri) | Uzdevuma prasība |
| Dati | Sintētiski IT pieteikumi latviešu valodā: **210 train, 30 validation, 50 test, 50 holdout** (340) | Uzdevums prasa 40+ apmācības un 10+ testa piemērus; 5–6× vairāk, lai pietiktu prioritāšu kombinācijām un novērtējums būtu ticamāks (1 pieteikums = 2 procentpunkti). Vairāk par ~300 viena autora sintētiskiem piemēriem dod maz jaunas daudzveidības |
| Iesniegums | Viens galvenais notebook + atsevišķs demo notebook | Bezmaksas T4: modelis tiek ielādēts vienu reizi; pasniedzējam viens fails no sākuma līdz beigām |

## 2. Izpildes plāns un statuss

| # | Solis | Rezultāts | Statuss |
|---|---|---|---|
| 1 | Marķēšanas noteikumi: kategorijas, prioritātes, robežgadījumi | [data/README.md](data/README.md) | ✅ |
| 2 | Datu kopa: train / validation / test / holdout + validācijas skripts | `data/*.jsonl`, `data/validate_data.py` | ✅ |
| 3 | Galvenais notebook un `functions.py`, rakstīti **kopā pa sadaļām** (funkcija tiek pievienota tad, kad notebook to pirmo reizi izmanto) | `IT_pieteikumu_triaza.ipynb`, `functions.py` | ⏳ |
| 3A | 0. Ievads, 1. Vide, 2. Dati | `CATEGORIES`, `PRIORITIES`, `load_jsonl()` | ✅ |
| 3B | 3. Modelis un tokenizators (palaists: 4,9 GB GPU, modelis runā latviski) | `SPTokenizer`, `load_model()`, `generate_text()` | ✅ |
| 3C | 4. Prompts (zero-shot ~165 tokeni, few-shot ar 4 piemēriem ~435) | `INSTRUCTION`, `FEW_SHOT_IDS`, `build_prompt()`, `format_answer()` | ✅ |
| 3D | 5. **Pirms:** bāzes modelis (palaists: zero-shot 0 %, few-shot 22 % abi pareizi) | `parse_answer()`, `predict()`, `compute_metrics()` | ✅ |
| 3E | 6. Apmācība (palaists: 6,4 min, 10,1 GB), adapteris uz Hugging Face | `tokenize_example()`, `collate()` | ✅ |
| 3F | 7. **Pēc** uz testa kopas (palaists: 70 % abi pareizi) | | ✅ |
| 3G | 8. Analīze, holdout (palaists: 28 % → 64 % abi pareizi), 9. Secinājumi | | ✅ |
| 4 | Demo notebook (Gradio, pielāgots izkārtojums ar prioritātes kartīti) | `IT_pieteikumu_triaza_demo.ipynb` | ✅ |
| 5 | README (biznesa pamatojums, dokumentācija, sadaļa **„MI rīku izmantošana”**: kam izmantots asistents un kādi lēmumi bija autores), prezentācija, ieraksts | `README.md` ✅, `prezentacija/` ✅ (HTML ar piezīmēm + PPTX + runas teksts), ieraksts ⬜ |

## 3. Vērtēšanas kritēriji (B iespēja) un kur tie izpildīti

| Kritērijs | Punkti | Kur |
|---|---|---|
| Datu kopas kvalitāte un sagatavošana | 15 | `data/` (noteikumi, validācija, holdout) |
| Pielāgošanas implementācija | 15 | galvenais notebook, 5. solis |
| Novērtēšana (pirms vs. pēc) | 10 | galvenais notebook, 4. un 6. solis |
| Biznesa atbilstība | 10 | `README.md`, prezentācija |
| Koda dokumentācija (apraksts) | 10 | `README.md`, apraksti pirms katras šūnas |
| Desmitnieka prasība (Tildes modelis) | 10 | TildeOpen 8B/15B |
| Stratēģiskā prezentācija | 30 | `prezentacija/`, ieraksts ar demo |

---

# Logs

Hronoloģisks pieraksts par to, ko mēģināju, kas nedarbojās un kāpēc, un kā nonācu līdz galīgajam risinājumam.
Visi minētie posmu 1–4 faili atrodas mapē [arhivs/](arhivs/).

## Posms 1: TildeOpen-30b uz maksas Colab GPU (10.–12.11.2026)

Faili: [arhivs/1_tildeopen30b_maksas_gpu/](arhivs/1_tildeopen30b_maksas_gpu/).

| Datums | Eksperiments | Rezultāts | Secinājums |
|---|---|---|---|
| 10.11 | Bāzes modelis (4 bitu NF4, Colab L4) | Tokenizators `transformers` 5.x ievieto liekas atstarpes | Izmantots oriģinālais SentencePiece tokenizators (`SPTokenizer`) |
| 11.11 | Bāzes modelis, interneta veikala ziņas, 20 testa ziņas | abi pareizi: zero-shot 30 %, 3-shot 55 % | Modelis saprot valodu, bet nezina uzņēmuma noteikumus |
| 11.11 | v1: QLoRA ar Unsloth (L4, 8,6 min) | abi pareizi 80 %, kategorija 100 % | Pielāgošana pārspēj piemērus promptā |
| 12.11 | v2: +20 steidzamas ziņas | testā 85 %, bet atsevišķajā pārbaudes kopā 64,7 % (v1: 76,5 %) | Papildu dati, kas izvēlēti pēc testa kļūdām, nevispārinās. Izvēlēts v1 |

## Posms 2: jauns ierobežojums (13.11.2026)

Pasniedzējs neatļauj izmantot maksas Colab GPU („pay to win”). Atļauts tikai bezmaksas **NVIDIA T4: 15 GB GPU atmiņas, ~12 GB RAM**.

- TildeOpen-30b 4 bitu NF4 formātā aizņem **17,0 GB** (mērīts posmā 1), apmācībā maksimums ir 18,8 GB. **Neietilpst T4.**
- Uzdevuma prasības ir pretrunīgas: „Unsloth uz Colab” + desmitniekam Tildes modelis vai „parametru/svaru ziņā analogs”.

Šajā laikā tika pārskatīts arī biznesa gadījums:
- Meklētas reālas latviešu datu kopas. Tuvākā ir LU pētnieku latviešu klientu atbalsta tvīti ar frustrācijas marķējumu (MIT licence, 679 ziņas, cilvēku savstarpējā vienprātība tikai ~52 %). Tika nolemts to neizmantot un palikt pie sintētiskiem datiem.
- Interneta veikala ziņu vietā izvēlēts interesantāks gadījums: **IT atbalsta pieteikumu triāža** (7 kategorijas, prioritāte P1–P4 pēc ITIL).

## Posms 3: TildeOpen-30b uz bezmaksas T4 (14.–16.11.2026)

Ideja: saspiest modeli vairāk, bet ne vienādi. Uzmanības slāņi 4 bitos, MLP slāņi (~80 % parametru) 2 bitos (HQQ), `lm_head` 4 bitos, embedding CPU atmiņā. Aprēķinātais izmērs ~11 GB. Piezīmju grāmatiņa: [arhivs/2_bezmaksas_t4_testi/06_free_t4_check.ipynb](arhivs/2_bezmaksas_t4_testi/06_free_t4_check.ipynb).

| # | Mēģinājums | Rezultāts | Cēlonis un nākamais solis |
|---|---|---|---|
| 1 | Notebook pieslēgts Colab serverim bez GPU | `nvidia-smi: command not found` | Jāizvēlas serveris ar T4 |
| 2 | HQQ caur `transformers` 5.17 (`HqqConfig`) | `NotImplementedError: QuantizationMethod.HQQ is not available yet` | `transformers` 5.x vēl neatbalsta HQQ. Uzinstalēta 4.57 |
| 3 | HQQ caur `transformers` 4.57, pilns modelis | `CUDA out of memory` pie 11. faila no 13 | Nezināms. Nākamais: mērījums ar mazāku slāņu skaitu |
| 4 | Tas pats, tikai 4 slāņi no 60 | `CUDA out of memory` pie 12. faila no 13 | Atmiņa nav atkarīga no slāņu skaita. Pirmkodā atrasts cēlonis: HQQ optimizators izveido matricas pagaidu kopijas, un `lm_head` (805 milj. parametru) prasa >10 GB. Turklāt `transformers` neļauj HQQ modelim turēt embedding CPU |
| 5 | Paša rakstīts ielādētājs: pa vienam tenzoram, `lm_head` 8 daļās, embedding uzreiz CPU | Pirmais palaidiens: `out of memory`, jo GPU aizņēma iepriekšējais kernel, kas joprojām darbojās | Vecie kernel procesi apturēti |
| 6 | Paša ielādētājs, tīrs GPU | **Modelis ielādējas T4** | Atmiņas problēma atrisināta |
| 7 | Bāzes modeļa novērtēšana pa vienai ziņai | > 60 s uz ziņu, jo 2 bitu svari tiek atspiesti katram tokenam | Ieviesta partiju apstrāde (10 ziņas) un apstāšanās pie `}`: **8,9 s uz ziņu** |
| 8 | Kvalitāte, 20 testa ziņas | zero-shot: „Atbildes, ko, ko, ko…”; 3-shot: `{"kategorija,": "tehniska_problēma, …}`; derīgs JSON 0 % (4 bitos: 100 %) | Modelis saprot uzdevumu, bet nespēj ievērot formātu |
| 9 | Diagnostika | perplexity **143** uz parasta latviešu teikuma (vesels modelis: ~5–30); nav inf/NaN; aktivācijas ~5000 (< fp16 robeža 65 504) | Ielādētājs strādā pareizi. **2 bitu MLP saspiešana ir pārāk agresīva**, un modelis zaudē lielu daļu valodas zināšanu |
| 10 | Apmācības tests (LoRA r=16, gradient checkpointing, 8 bitu AdamW) | atmiņa **12,2 GB** no 14,6 GB, ~10 s uz piemēru (pilna apmācība ~42 min), bet **loss = nan** jau pirmajā solī | Atmiņa un ātrums ir pieņemami, bet skaitļi nav korekti |
| 11 | NaN meklēšana | NaN visos režīmos (eval/train, ar un bez autocast) uz 151 tokena gara piemēra. Pirmā nederīgā vērtība: **25. slāņa MLP izvade** (ievade maks. 11) | MLP izvade pārsniedz fp16 robežu. Modelis apmācīts bf16, bet **T4 neatbalsta bf16**, un 2 bitu kļūdas palielina vērtības |

### Kopsavilkums: kāpēc TildeOpen-30b nevar izmantot uz bezmaksas T4

| Šķērslis | Pierādījums |
|---|---|
| 4 bitos neietilpst | 17,0 GB > 15 GB |
| 3 bitos neietilpst apmācība | ~13,4 GB tikai modelim, bez vietas apmācībai |
| 2 bitos zaudē kvalitāti | perplexity 143, 0 % derīga JSON |
| fp16 pārplūde | NaN 25. slāņa MLP; T4 nav bf16 |

**Lēmums (16.11.2026):** pāriet uz mazāku modeli, kas ietilpst T4 ar standarta QLoRA (Unsloth, 4 biti).

### Ko iemācījos šajā posmā

- 30 mljrd. parametru modelim pat lietošanai vajag vismaz ~17 GB GPU atmiņas 4 bitos. Bezmaksas resursos tas ir uz robežas.
- Atmiņas pīķis ielādes laikā var būt daudz lielāks nekā gatavā modeļa izmērs (kvantizācijas pagaidu kopijas).
- Ar 2 bitu saspiešanu bez kalibrācijas 30B modelis ir neizmantojams. Kvalitātes zudums pieaug ļoti strauji zem 3–4 bitiem.
- Ģenerēšanas ātrumu ar saspiestiem svariem nosaka svaru atspiešana, nevis aprēķini, tāpēc partiju apstrāde dod gandrīz lineāru paātrinājumu.

## Posms 4: Tildes saspiestie modeļi TildeOpen 15B un 8B (16.11.2026)

Uzdevuma desmitnieka prasība ir „Tildes atvērtā koda modelis vai parametru/svaru ziņā analogs”, un tajā **nav minēts 30B** (agrāk tas bija mans pieņēmums sākotnējā plānā).
Tildei ir arī 2026. gada jūlijā publicētas saspiestas TildeOpen versijas WMT26 modeļu saspiešanas uzdevumam (čehu–vācu tulkošana): tie paši 60 slāņi un tā pati vārdnīca, bet šaurāki slāņi.
Piezīmju grāmatiņa: [arhivs/2_bezmaksas_t4_testi/07_tilde_small_check.ipynb](arhivs/2_bezmaksas_t4_testi/07_tilde_small_check.ipynb).

| Mērījums | TildeOpen 15B | TildeOpen 8B | Atsauce: 30B 4 biti (L4) |
|---|---|---|---|
| Parametri / slāņa platums | 15,2 mljrd. / 4096 | 8,2 mljrd. / 2816 | 30,7 mljrd. / 6144 |
| Vārdnīca tāda pati kā 30B | ✓ | ✓ | – |
| Ielāde (Unsloth, 4 biti) | ✓ 8,8 GB | ✗ Unsloth: GPU vēl aizņēma 15B atliekas (6,1 GB brīvi); ielādēts ar `transformers` + `peft` | 17,0 GB |
| Perplexity LV / EN / DE / CS | **3,0** / 3,2 / 3,2 / 3,0 | **2,9** / 3,7 / 3,5 / 3,1 | – |
| Teksta turpinājums „Latvijas galvaspilsēta ir” | „Rīga. Rīga ir Baltijas valstu lielākā pilsēta. Rīgā dzīvo vairāk nekā 600 000” | „Rīga. Rīga ir Latvijas galvaspilsēta. …” | – |
| 3-shot: derīgs JSON / kategorija / abi pareizi | 15 % / 10 % / 10 % | **100 %** / 45 % / 30 % | 100 % / 85 % / 55 % |
| Apmācība: loss pa soļiem | 0,0 / 0,0 / 0,135 (NaN, ko `Trainer` aizstāj ar vidējo) | **0,652 → 0,269 → 0,180** | – |
| Apmācība: s/piemērs, maks. GPU | 3,3 s, 9,6 GB | **1,2 s, 6,8 GB** | – |

**Secinājumi:**
- **Latviešu valoda saspiešanā nav cietusi.** Abiem modeļiem latviešu perplexity ir tikpat zema kā čehu un vācu, kam tie veidoti, un teksta turpinājums ir jēgpilns.
- **8B darbojas stabili:** vienmēr derīgs JSON ar 3 piemēriem, apmācība mācās (loss krīt), un tā ir ātra. Bāzes rezultāts ir zemāks nekā 30B, bet tas ir mērījums pirms apmācības.
- **15B ir skaitliska problēma** (NaN apmācībā, maz derīga JSON), visticamāk, tā pati fp16 pārplūde kā 30B, jo T4 nav bf16. Nav pārbaudīts, vai tas ir saistīts ar Unsloth.
- Unsloth 8B neielādēja tikai tāpēc, ka abi modeļi tika pārbaudīti vienā kernel. Tīrā kernel tas jāpārbauda vēlreiz.

## Posms 5: projekta sakārtošana (16.11.2026)

- Visi iepriekšējie faili pārvietoti uz [arhivs/](arhivs/), nemainīti.
- Jaunais biznesa gadījums: **IT atbalsta pieteikumu triāža** (7 kategorijas, prioritāte P1–P4 pēc ITIL).
- Galīgais iesniegums: viens galvenais notebook (vide → dati → modelis → pirms → apmācība → pēc → analīze → secinājumi) un atsevišķs demo notebook.

## Posms 6: datu kopa (16.11.2026)

- Apjoms izvēlēts 240 / 50 / 50 (apmācība / tests / holdout); apmācības daļa sadalīta 210 train + 30 validation atsevišķos failos.
- Plānots mācīšanās līknes eksperiments (60 / 120 / 210 apmācības piemēri), lai ar mērījumu pārbaudītu, vai datu pietiek.
- Marķēšanas noteikumi [data/README.md](data/README.md) papildināti ar 3 robežgadījumiem, kas parādījās, rakstot datus (salūzusi vs. jauna ierīce, pieprasījumu prioritāte, jautājumi par noteikumiem).
- `data/validate_data.py`: formāts, etiķetes, ID, garums, dublikāti un tuvi dublikāti starp failiem (līdzība > 0,85), minimālais skaits katrā kategorijā, visas prioritātes katrā failā. Rezultāts: OK.

## Posms 7: bāzes modelis uz jaunās datu kopas (17.11.2026)

TildeOpen 8B, Unsloth 4 biti, bezmaksas T4 (4,9 GB GPU). 50 testa pieteikumi, partijās pa 10 (pārbaudīts: 10/10 atbildes tādas pašas kā pa vienam, 3× ātrāk).

| Metrika | Zero-shot | Few-shot (4 piemēri) |
|---|---|---|
| JSON derīgs | 0 % | 100 % |
| Kategorija | 0 % | 52 % |
| Prioritāte | 0 % | 44 % |
| **Abi pareizi** | **0 %** | **22 %** |
| P1 atsaukums / precizitāte | 0 / 0 % | 100 / 35 % |
| Drošības atsaukums | 0 % | 100 % |
| Laiks 50 pieteikumiem | 25 s | 31 s |

**Novērojumi:**
- Zero-shot modelis uzdevumu nesaprot: atbild kā atbalsta darbinieks („Paldies par jūsu ziņojumu…”), dod padomus vai atkārto instrukciju.
- Few-shot modelis formātu ievēro vienmēr, bet **kopē pirmo piemēru** („drošība / P1”): ~20 no 50 pieteikumiem atzīmēti kā P1, arī e-pasta problēma, Wi-Fi jautājums un bloķēts konts. P1 un drošības atsaukums 100 % ir šīs pārmērīgās trauksmes sekas, nevis izpratne.
- Secinājums: piemēri promptā iemāca formātu, bet ne organizācijas noteikumus. Tas ir atskaites punkts apmācībai.

## Posms 8: apmācība un rezultāts uz testa kopas (8.12.2026)

QLoRA ar Unsloth uz bezmaksas T4: LoRA r=16 visiem 7 projekcijas slāņiem (61 milj. apmācāmo parametru, 0,74 %), 3 epohas, 81 solis, batch 4 × 2, learning rate 2e-4, fp16.

- Apmācība ilga **6,4 min**, maksimālā GPU atmiņa **10,1 GB** no 14,6 GB.
- Loss beigās: train 0,014, validation 0,054.
- Adapteris (233 MB) saglabāts privātā Hugging Face repozitorijā `Jolanati/tildeopen8b-it-triaza-lora`.

| Metrika | Bāzes zero-shot | Bāzes few-shot | **Pielāgots (zero-shot)** | Pret few-shot |
|---|---|---|---|---|
| JSON derīgs | 0 % | 100 % | **100 %** | 0 |
| Kategorija | 0 % | 52 % | **86 %** | +34 |
| Kategorija macro-F1 | 0 % | 45,6 % | **86,5 %** | +41 |
| Prioritāte | 0 % | 44 % | **82 %** | +38 |
| **Abi pareizi** | 0 % | 22 % | **70 %** | **+48** |
| P1 atsaukums | 0 % | 100 % | **85,7 %** (6 no 7) | −14 |
| P1 precizitāte | 0 % | 35 % | **66,7 %** | +32 |
| Drošības atsaukums | 0 % | 100 % | **100 %** | 0 |
| Laiks 50 pieteikumiem | 25 s | 31 s | 22 s | |

**Novērojumi:**
- Pielāgotais modelis bez piemēriem promptā ir krietni labāks par bāzes modeli ar piemēriem: abi pareizi 22 % → 70 %.
- Pazudusi „pirmā piemēra kopēšana”: e-pasta problēma, bloķēts konts un e-pastu piegādes incidents tagad ir pareizajās kategorijās.
- P1 atsaukums samazinājās no 100 % uz 85,7 %, jo viens kritisks pieteikums palaists garām. Bāzes modeļa 100 % bija tikai tāpēc, ka P1 tika liekts gandrīz pusei pieteikumu (precizitāte 35 %). Tagad P1 precizitāte ir 66,7 %.
- Validation loss (0,054) ir zems, bet augstāks par train loss (0,014), tātad nedaudz pārmācīšanās ir, tomēr testa rezultāts liecina, ka modelis vispārina.

## Posms 9: analīze un holdout (8.12.2026)

Holdout kopa (50 pieteikumi, nav izmantota nevienā lēmumā), bāzes modelis ar 4 piemēriem pret pielāgoto modeli bez piemēriem:

| Metrika | Pirms | Pēc |
|---|---|---|
| Kategorija | 58 % | 84 % |
| Prioritāte | 52 % | 80 % |
| **Abi pareizi** | **28 %** | **64 %** |
| P1 atsaukums / precizitāte | 100 / 37 % | 100 / 78 % |
| Drošības atsaukums | 86 % | 86 % |

Testa kopā 15 kļūdas no 50 (kategorija 7, prioritāte 9). Galvenās: `pieprasījums` sajaukts ar `piekļuve` (4 no 8, pieprasījumi par kontiem), prioritātes kļūdas viena līmeņa attālumā, viens palaists garām P1 (uzlauzti sociālo tīklu konti → P3).

Problēma ar demo: abi notebook vienā Colab serverī dala vienu T4, un galvenais notebook ar apmācīto modeli aizņēma ~10 GB, tāpēc demo modelis neielādējās. Risinājums: pirms demo apturēt galvenā notebook kernel.

