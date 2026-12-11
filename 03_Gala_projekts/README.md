# IT atbalsta pieteikumu triāža ar lokālu Tildes valodas modeli

**RSU Datu zinātnes rīki, noslēguma projekts, B iespēja:** pielāgots lokāls LLM biznesa uzdevumam.

Tildes valodas modelis **TildeOpen 8B**, pielāgots ar **QLoRA (Unsloth)** uz **bezmaksas Google Colab T4 GPU**, nolasa IT atbalsta pieteikumu latviešu valodā un nosaka tā **kategoriju** (kurai komandai nodot) un **prioritāti** (cik ātri reaģēt):

```json
{"kategorija": "drošība", "prioritāte": "P1"}
```

## Rezultāts

50 pieteikumi, ko modelis apmācībā neredzēja. **Holdout** kopa netika izmantota nevienā izstrādes lēmumā, tāpēc tā ir godīgākais novērtējums.

| Metrika | Bāzes modelis + 4 piemēri promptā | **Pielāgotais modelis** (bez piemēriem) |
|---|---|---|
| Kategorija pareiza | 58 % | **84 %** |
| Prioritāte pareiza | 52 % | **80 %** |
| **Abi pareizi** | **28 %** | **64 %** |
| Kritiskie (P1) atpazīti | 7 no 7, bet P1 piešķirts 19 pieteikumiem | **7 no 7**, P1 piešķirts 9 pieteikumiem |
| P1 precizitāte | 37 % | **78 %** |

Bāzes modelis bez piemēriem promptā deva 0 % (atbildēja kā atbalsta darbinieks, nevis JSON). Testa kopā (50 pieteikumi): abi pareizi 22 % → **70 %**. Apmācība ilga **6,4 minūtes** uz bezmaksas T4, un viena pieteikuma klasificēšana aizņem ~0,5–1,5 s.

## Biznesa pamatojums

**Situācija.** IT atbalsta dienests (service desk) apkalpo organizāciju ar ~1000 darbiniekiem. Pieteikumi pienāk latviešu valodā e-pastā vai portālā. Dispečers katru pieteikumu izlasa, nosaka kategoriju un prioritāti un nodod atbildīgajai komandai. Prioritāte nosaka SLA reakcijas laiku.

**Problēma.**
- Šķirošana ir rutīna, kas aizņem dispečera laiku katram pieteikumam.
- Kritisks pieteikums (aktīvs drošības incidents, visai nodaļai nestrādā sistēma) var gaidīt rindā starp jautājumiem par jaunu peli.
- Nepareizi novirzīts pieteikums zaudē laiku, kamēr tas atgriežas un tiek pārsūtīts.

**Risinājums.** Modelis uzreiz piešķir kategoriju un prioritāti. Sistēma pēc kategorijas izvēlas komandu un pēc prioritātes reakcijas laiku (demo: [IT_pieteikumu_triaza_demo.ipynb](IT_pieteikumu_triaza_demo.ipynb)). Dispečers pārbauda ieteikumu, nevis šķiro no nulles.

**Vērtības novērtējums** (pieņēmumi, nevis mērījumi):

| Rādītājs | Pieņēmums |
|---|---|
| Pieteikumu skaits dienā | ~150 (organizācija ar ~1000 darbiniekiem) |
| Dispečera laiks šķirošanai | ~1 min pieteikumam (izlasīt, izlemt, pārsūtīt) |
| Šķirošanas darbs dienā | 150 × 1 min ≈ **2,5 stundas** |
| Modeļa laiks | ~0,5–1,5 s pieteikumam uz viena T4 GPU |

Ja dispečers pārbauda gatavu ieteikumu, nevis šķiro no nulles, ietaupījums varētu būt ~1–1,5 stundas dienā. Svarīgāks par laiku ir ātrums: kritisks pieteikums tiek pamanīts uzreiz. Holdout kopā visi 7 kritiskie pieteikumi tika atpazīti.

**Kāpēc lokāls modelis, nevis mākoņa AI (ChatGPT u. c.):**
- **Konfidencialitāte un GDPR.** Pieteikumos ir organizācijas iekšējā informācija: sistēmu nosaukumi, darbinieku vārdi, klientu dati, dažreiz pat paroles. Lokāls modelis tos apstrādā organizācijas infrastruktūrā, un dati netiek nodoti ārējam pakalpojumam.
- **Latviešu valoda.** TildeOpen ir apmācīts Eiropas valodām; latviešu valodas perplexity šim modelim ir tikpat zema kā angļu, vācu un čehu (pārbaudīts [arhivs/2_bezmaksas_t4_testi/07_tilde_small_check.ipynb](arhivs/2_bezmaksas_t4_testi/07_tilde_small_check.ipynb)).
- **Organizācijas noteikumi.** Kas ir P1 un kas P2, nosaka organizācija. Pielāgošana tos iemāca modelim; bāzes modelis ar piemēriem promptā to nespēja (28 %).
- **Izmaksas un kontrole.** Atvērta licence (CC-BY-4.0), nav maksas par pieprasījumu, modelis nemainās bez brīdinājuma. Pietiek ar vienu GPU ar 15 GB atmiņas.

**Riski un to mazināšana:**
- **Kritisks pieteikums var tikt palaists garām** (testa kopā 1 no 7). Modelis ir ieteikums, nevis gala lēmums: dispečers pārskata P2 un P3, un atbildes, ko nevar nolasīt, nonāk pie cilvēka.
- **Sintētiski dati.** Pirms ieviešanas modelis jāpārbauda uz reāliem, anonimizētiem pieteikumiem un jāapmāca no jauna ar tiem.
- **Pieprasījumi par kontiem tiek jaukti ar piekļuves problēmām** (sk. „Analīze”). To var uzlabot ar papildu piemēriem.

## Kā tas strādā

```
Pieteikums ─► prompts (uzdevums + pieteikums) ─► TildeOpen 8B (4 biti) + LoRA adapteris ─► JSON
                                                                                       │
                                     komanda (pēc kategorijas) ◄─── kategorija ◄──────┤
                                     reakcijas laiks (pēc prioritātes) ◄─ prioritāte ◄┘
```

## Modelis

**TildeAI/TildeOpen8B-64k-wmt26-compression-task-cs-de** (8,2 mljrd. parametru, 60 slāņi, CC-BY-4.0): Tildes saspiestā TildeOpen versija.

Sākotnēji tika izmantots TildeOpen-30b, bet pasniedzējs neatļāva maksas GPU. Uz bezmaksas T4 (15 GB) 30B nav izmantojams: 4 bitos tas aizņem 17 GB, 2 bitos zaudē kvalitāti (perplexity 143), un fp16 formātā tā aprēķini pārplūst (NaN). Uzdevuma desmitnieka prasība ir „Tildes atvērtā koda modelis”, bez noteikta izmēra, tāpēc tika izvēlēta Tildes pašas saspiestā 8B versija. Viss ceļš ar neveiksmīgajiem mēģinājumiem: [UZDEVUMA_IZPILDE.md](UZDEVUMA_IZPILDE.md).

## Dati

340 **sintētiski** IT atbalsta pieteikumi latviešu valodā. Tos ģenerēja MI asistents (Claude) pēc autores noteiktiem marķēšanas noteikumiem un sadalījuma plāna; autore tos pārskatīja. Reālu organizāciju vai darbinieku dati netika izmantoti.

| Kopa | Pieteikumi | Kam izmanto |
|---|---|---|
| train | 210 (30 katrā kategorijā) | apmācība |
| validation | 30 | zaudējuma mērīšana apmācības laikā |
| test | 50 | novērtēšana pirms un pēc, kļūdu analīze |
| holdout | 50 | galīgais novērtējums, izmantots vienu reizi |

- **7 kategorijas:** piekļuve, aparatūra, programmatūra, tīkls, e-pasts, drošība, pieprasījums.
- **4 prioritātes (ITIL):** P1 kritiska, P2 augsta, P3 vidēja, P4 zema. P1 ir ~13 %, jo arī reālā plūsmā kritisku pieteikumu ir mazāk.
- Definīcijas, 9 robežgadījumu noteikumi un datu izveides apraksts: [data/README.md](data/README.md).
- [data/validate_data.py](data/validate_data.py) pārbauda formātu, etiķetes, dublikātus un tuvus dublikātus starp kopām (līdzība > 85 %).

## Apmācība

QLoRA ar Unsloth: bāzes modelis 4 bitos (NF4), apmācīti tikai LoRA adapteri. Zaudējums tiek rēķināts tikai atbildes tokeniem (~20), ne promptam.

| Hiperparametrs | Vērtība |
|---|---|
| LoRA r / alpha / dropout | 16 / 16 / 0 |
| LoRA slāņi | q, k, v, o, gate, up, down (visos 60 slāņos) |
| Apmācāmie parametri | 61 milj. (0,74 %) |
| Learning rate | 2e-4, lineāri samazinās, 5 iesildīšanās soļi |
| Epohas / soļi | 3 / 81 |
| Batch | 4 × 2 (gradient accumulation) = 8 |
| Optimizators | adamw_8bit |
| Precizitāte | fp16 (T4 neatbalsta bf16) |
| Max seq length | 512 (pieteikums ar promptu: 166–212 tokeni) |
| Seed | 3407 |

Apmācība: 6,4 min, maksimālā GPU atmiņa 10,1 GB. Zaudējums beigās: train 0,014, validation 0,054 (sākumā validation 0,148). Adapteris (233 MB) ir publiski pieejams Hugging Face: [Jolanati/tildeopen8b-it-triaza-lora](https://huggingface.co/Jolanati/tildeopen8b-it-triaza-lora).

## Novērtēšana

Bāzes modelis un pielāgotais modelis saņem **vienu un to pašu promptu**, tāpēc atšķirība rodas tikai no apmācības. Ģenerēšana ir deterministiska (greedy).

| Metrika | Test: pirms | Test: pēc | Holdout: pirms | Holdout: pēc |
|---|---|---|---|---|
| JSON derīgs | 100 % | 100 % | 100 % | 100 % |
| Kategorija | 52 % | 86 % | 58 % | 84 % |
| Kategorija macro-F1 | 45,6 % | 86,5 % | 52,5 % | 83,5 % |
| Prioritāte | 44 % | 82 % | 52 % | 80 % |
| **Abi pareizi** | 22 % | **70 %** | 28 % | **64 %** |
| P1 atsaukums | 100 % | 85,7 % | 100 % | 100 % |
| P1 precizitāte | 35 % | 66,7 % | 36,8 % | 77,8 % |
| Drošības atsaukums | 100 % | 100 % | 85,7 % | 85,7 % |

„Pirms”: bāzes modelis ar 4 piemēriem promptā (labākais variants bez apmācības; bez piemēriem 0 %). „Pēc”: pielāgotais modelis bez piemēriem.

**Analīze (testa kopa, 15 kļūdas no 50):**
- Bāzes modelis ar piemēriem **kopē pirmo piemēru** („drošība / P1”): P1 tika piešķirts ~20 no 50 pieteikumiem. Pēc apmācības šīs kļūdas nav.
- Pielāgotā modeļa biežākā kategorijas kļūda: **`pieprasījums` → `piekļuve`** (4 no 8 pieprasījumiem par jauniem kontiem vai viesu kontiem).
- Prioritātes kļūdas ir viena līmeņa attālumā (P2 → P1 vai P3); P1 ↔ P4 sajaukumu nav.
- Viens palaists garām kritiskais pieteikums: uzlauzti uzņēmuma sociālo tīklu konti (P1 → P3).
- 50 pieteikumu kopās viens pieteikums ir 2 procentpunkti, tāpēc nelielas atšķirības nav statistiski drošas; atšķirība 28 % → 64 % ir liela.

## Demo

[IT_pieteikumu_triaza_demo.ipynb](IT_pieteikumu_triaza_demo.ipynb) ielādē bāzes modeli un apmācīto adapteri no Hugging Face (bez apmācības), pārbauda rezultātu uz testa kopas (68 %, vienu pieteikumu atšķirība no galvenā notebook fp16 noapaļošanas dēļ) un atver Gradio lapu: ievada pieteikumu, un redz prioritāti ar reakcijas laiku, kategoriju un komandu, kurai to nodot.

**Video ieraksts (prezentācija + demo):** [Google Drive](https://drive.google.com/file/d/1UI2Wxg6OIz0C46khiNKj98EQFoF4B7AB/view?usp=drive_link)

## Kā palaist

Abi notebook darbojas Google Colab ar **bezmaksas T4 GPU** (VS Code: Select Kernel → Colab → New Colab Server → GPU → T4).

| Notebook | Ko dara | Laiks | Vajag |
|---|---|---|---|
| [IT_pieteikumu_triaza.ipynb](IT_pieteikumu_triaza.ipynb) | dati → bāzes modelis → apmācība → novērtēšana → analīze | ~40 min | GitHub token (read), Hugging Face token (write) |
| [IT_pieteikumu_triaza_demo.ipynb](IT_pieteikumu_triaza_demo.ipynb) | demo ar apmācīto adapteri | ~10 min | GitHub token (read), Hugging Face token (read) |

Abi notebook vienlaikus vienā Colab serverī neietilpst vienā T4: pirms demo galvenā notebook kernel jāaptur. Pēc pirmās bibliotēku instalēšanas jaunā serverī demo notebook kernel jārestartē (sk. demo 1.2).

## Struktūra

```
03_Gala_projekts/
├── README.md                        ← šis fails
├── UZDEVUMA_IZPILDE.md              ← plāns, statuss un logs ar visiem mēģinājumiem
├── uzdevums.pdf                     ← uzdevuma teksts
├── IT_pieteikumu_triaza.ipynb       ← galvenais notebook
├── IT_pieteikumu_triaza_demo.ipynb  ← demo (Gradio)
├── functions.py                     ← prompts, modeļa ielāde, klasificēšana, metrikas, apmācības palīgfunkcijas
├── data/                            ← datu kopa, marķēšanas noteikumi, validācijas skripts
└── arhivs/                          ← iepriekšējie posmi (TildeOpen-30b uz maksas GPU, testi uz T4)
```

## MI rīku izmantošana

Projekta izstrādē tika izmantots MI asistents **Claude (Anthropic)**, Claude Code vidē:
- **kods:** notebook šūnas un `functions.py` tika rakstīti kopā ar asistentu, soli pa solim, ar paskaidrojumiem;
- **dati:** sintētiskos pieteikumus ģenerēja asistents pēc autores apstiprinātiem marķēšanas noteikumiem un sadalījuma;
- **kļūdu meklēšana:** piemēram, 30B modeļa atmiņas problēmu cēloņa atrašana bibliotēku pirmkodā;
- **dokumentācija:** README, apraksti pirms šūnām un logs.

Autores lēmumi: biznesa gadījums (IT pieteikumu triāža), marķēšanas noteikumu apstiprināšana, datu apjoms, modeļa maiņa pēc pasniedzēja ierobežojuma, ka neveiksmīgie mēģinājumi tiek dokumentēti, pārbaudes un demo palaišana un rezultātu interpretācija.

## Uzdevuma prasības

| Prasība | Kur |
|---|---|
| Lokāls modelis | TildeOpen 8B, darbojas uz bezmaksas Colab T4, bez ārējiem AI API |
| 40+ apmācības piemēri | 210 train + 30 validation |
| QLoRA (Unsloth uz Colab) | galvenais notebook, 6. sadaļa |
| Pirms/pēc salīdzinājums | 5., 7. un 8. sadaļa |
| 10+ testa gadījumi | 50 test + 50 holdout |
| Apmācības process un hiperparametri | 6. sadaļa un „Apmācība” augstāk |
| Desmitnieks: Tildes atvērtā koda modelis | TildeOpen 8B (Tilde, CC-BY-4.0) |
