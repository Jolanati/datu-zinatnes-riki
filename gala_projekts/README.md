# Noslēguma projekts: pielāgots lokāls LLM biznesa uzdevumam (B iespēja)

> Status: datu kopa gatava, modelis pielāgots un novērtēts, demo palaists; vēl jāsagatavo video ieraksts.

## Biznesa uzdevums
Latviešu valodā rakstītu klientu ziņu automātiska šķirošana elektronikas un mājsaimniecības preču interneta veikalam. Modelis nolasa klienta e-pastu vai čata ziņu un atgriež kategoriju un prioritāti JSON formātā:

```json
{"kategorija": "sūdzība", "prioritāte": "augsta"}
```

### Biznesa pamatojums

**Kas izmanto un kāds ir pašreizējais process.** Ziņas, kas pienāk kopējā e-pastā vai čatā, lasa klientu apkalpošanas komanda. Darbinieks katru ziņu izlasa, nosaka, kas tā ir un cik steidzama, un pārsūta atbildīgajai komandai: pasūtījumu nodaļai, atgriešanai, IT atbalstam vai klientu apkalpošanai. Steidzamās ziņas (bīstama prece, kļūdaini noņemta nauda, nestrādājoša apmaksa) var stundām gaidīt kopējā rindā starp pateicībām un mēstulēm.

**Ko dara modelis.** Katrai ziņai uzreiz piešķir kategoriju un prioritāti. Ziņa automātiski nonāk pareizās komandas rindā, un steidzamās ziņas parādās rindas augšā. Demo ([03_demo.ipynb](03_demo.ipynb)) parāda arī ieteicamo rindu katrai kategorijai.

**Vērtības novērtējums.** Skaitļi ir pieņēmumi, nevis mērījumi:

| Rādītājs | Pieņēmums / mērījums |
|---|---|
| Ziņu skaits dienā | 500 (pieņēmums vidējam interneta veikalam) |
| Cilvēka laiks vienas ziņas šķirošanai | ~30 s (pieņēmums: izlasīt, izlemt, pārsūtīt) |
| Šķirošanas darbs dienā bez modeļa | 500 × 30 s ≈ **4,2 stundas** |
| Modeļa apstrādes laiks | ~2,3–4,4 s ziņai uz viena NVIDIA L4 GPU (mērīts: 45 s 20 ziņām ar Unsloth, 88 s ar standarta `transformers` + `peft`), 500 ziņas ≈ 19–37 min GPU laika |
| Precizitāte testa kopā | kategorija 100 %, prioritāte 80 %, abi pareizi 80 % |

Pat ja darbinieks pārbauda modeļa atbildi, pārbaudīt gatavu ieteikumu ir ātrāk nekā šķirot no nulles. Ja ietaupījums ir puse no šķirošanas laika, tas ir ~2 stundas darba dienā. Svarīgāks par laiku ir ātrums: steidzama ziņa tiek pamanīta minūtēs, nevis tad, kad līdz tai nonāk rindā.

**Kāpēc lokāls modelis, nevis ChatGPT vai cits mākoņa API:**
- **GDPR.** Klientu ziņās ir personas dati: vārdi, adreses, tālruņi, pasūtījumu numuri, dažreiz arī veselības vai finanšu informācija. Lokāli darbināts modelis apstrādā tos uzņēmuma infrastruktūrā. Nav jānodod dati ārējam apstrādātājam, nav jāslēdz datu apstrādes līgums ar ārvalstu AI piegādātāju, un dati nepamet ES.
- **Latviešu valoda.** TildeOpen ir apmācīts Eiropas valodām, ieskaitot latviešu. Bāzes modelis jau bez apmācības saprata ziņu nozīmi (kategorija 70–85 %).
- **Kontrole un izmaksas.** Atvērtā licence CC-BY-4.0 ļauj izmantot modeli komerciāli. Nav maksas par katru pieprasījumu, un modeļa versija nemainās bez brīdinājuma, kā tas var notikt ar API. Izmaksas ir viena GPU servera noma vai iegāde, un tās nav atkarīgas no ziņu skaita.
- **Uzņēmuma noteikumi.** Prioritāte ir atkarīga no uzņēmuma iekšējiem noteikumiem. Pielāgošana iemāca tos tieši modelim, un modelis pārspēja bāzes modeli ar piemēriem promptā (abi pareizi 55 % → 80 %).

**Riski un kā tos mazināt:**
- **Steidzamas ziņas var tikt palaistas garām.** Testā 2 no 4 `augsta` ziņām novērtētas kā `vidēja`. Tāpēc modelis ir ieteikums, nevis gala lēmums: cilvēks pārskata visas `vidēja` ziņas, un vienkāršs noteikums paaugstina prioritāti, ja ziņā ir vārdi "šodien", "rīt", "bīstami" vai "nedarbojas". Kļūdas jāuzskaita un jāpievieno nākamajai apmācības kopai.
- **Sintētiski dati.** Pirms ieviešanas modelis jāpārbauda uz vairākiem simtiem reālu, anonimizētu ziņu, un tad jāapmāca no jauna ar reāliem piemēriem.
- **Ziņas citās valodās** (krievu, angļu) un ziņas ar vairākām tēmām nav pārbaudītas.
- **GPU izmaksas.** 30 mljrd. parametru modelim vajag ~17 GB GPU atmiņas. Ja slodze ir maza, var izvērtēt mazāku modeli vai ziņu apstrādi partijās.

## Modelis
TildeAI/TildeOpen-30b (30,7 mljrd. parametru, Llama arhitektūra, CC-BY-4.0), pielāgots ar QLoRA (4 bitu kvantizācija).

## Datu kopa

| Fails | Piemēri | Nolūks |
|---|---|---|
| `data/train.jsonl` | 80 | Apmācība |
| `data/test.jsonl` | 20 | Novērtēšana pirms un pēc pielāgošanas (apmācībā netiek izmantota) |
| `data/train_extra.jsonl` | 20 | v2 papildu apmācības piemēri: 16 steidzamas (`augsta`) ziņas un 4 pretpiemēri ([04_finetune_v2.ipynb](04_finetune_v2.ipynb)) |
| `data/holdout.jsonl` | 17 | Atsevišķa pārbaudes kopa, uzrakstīta pirms v2 apmācības; v1 un v2 godīgam salīdzinājumam ([05_salidzinajums.ipynb](05_salidzinajums.ipynb)) |
| `data/validate_data.py` | – | Formāta, marķējumu, dublikātu, pārklāšanās starp visiem failiem un klašu sadalījuma pārbaude |

Formāts (viens JSON objekts katrā rindā):
```json
{"id": "tr-001", "ziņa": "...", "kategorija": "sūdzība", "prioritāte": "vidēja"}
```

### Kā dati tika izveidoti
Visas ziņas ir sintētiskas, sarakstītas šim projektam; reālu klientu dati netika izmantoti. Ziņas atspoguļo reālistisku klientu rakstības stilu: oficiāls un neformāls tonis, drukas kļūdas, ziņas bez garumzīmēm, īsas un garas ziņas, kā arī robežgadījumi starp kategorijām (piemēram, sūdzība, kurā klients atsakās no pasūtījuma).

### Kategoriju definīcijas

| Kategorija | Definīcija | Piemērs |
|---|---|---|
| `sūdzība` | Klients ir neapmierināts ar preci, piegādi, cenu vai apkalpošanu un sagaida risinājumu (arī bojāta prece) | "Atnāca austiņas ar saskrāpētu korpusu" |
| `jautājums` | Informācijas pieprasījums bez problēmas un bez konkrēta pasūtījuma maiņas | "Cik ilgi notiek piegāde uz Liepāju?" |
| `pasūtījums` | Jauns pasūtījums, esoša pasūtījuma maiņa, statusa vai rēķina pieprasījums | "Lūdzu nomainīt piegādes adresi" |
| `atteikums` | Pasūtījuma atcelšana, preces atgriešana, abonementa, līguma vai jaunumu atteikšana, konta dzēšana | "Vēlos izmantot 14 dienu atteikuma tiesības" |
| `tehniska_problēma` | Nedarbojas mājaslapa, lietotne, konts, maksājumu sistēma vai cita veikala tehniskā sistēma | "Nevaru ielogoties savā kontā" |
| `cits` | Pateicības, sadarbības piedāvājumi, darba pieteikumi, mēstules, testa ziņas, pārējais | "Paldies kurjeram Jānim!" |

Robežgadījumu noteikums: izšķir pēc klienta galvenā nodoma. Piemēram, "Atsakos no pasūtījuma, trīs nedēļas nekas nav atnācis!" ir `atteikums`, jo klients vēlas atcelt pasūtījumu, lai gan ir arī neapmierināts. Bojāta prece ir `sūdzība`; nestrādājoša veikala mājaslapa vai lietotne ir `tehniska_problēma`.

### Prioritāšu definīcijas

| Prioritāte | Definīcija |
|---|---|
| `augsta` | Jārisina šodien: drošības risks, nauda noņemta kļūdaini, sistēma nedarbojas, termiņš šodien vai rīt, ļoti dusmīgs klients vai juridisks jautājums |
| `vidēja` | Nepieciešama darbinieka rīcība, bet nav steidzami |
| `zema` | Vispārīga informācija, nav nepieciešama tūlītēja rīcība (pateicības, mēstules, jaunumu atteikšana) |

### Klašu sadalījums

| Kategorija | Train | Test |
|---|---|---|
| sūdzība | 14 | 4 |
| jautājums | 14 | 4 |
| pasūtījums | 13 | 3 |
| atteikums | 13 | 3 |
| tehniska_problēma | 13 | 3 |
| cits | 13 | 3 |
| **Kopā** | **80** | **20** |

| Prioritāte | Train | Test |
|---|---|---|
| augsta | 13 | 4 |
| vidēja | 31 | 7 |
| zema | 36 | 9 |

Kategorijas ir līdzsvarotas. Prioritātes nav līdzsvarotas apzināti, jo arī reālā plūsmā steidzamu ziņu ir mazāk.

### Ierobežojumi
- Sintētiski dati: reālās ziņas var būt garākas, saturēt vairākas tēmas vienlaikus vai būt citās valodās (krievu, angļu).
- Mazs testa komplekts (20 piemēri): rezultātiem ir liela statistiskā nenoteiktība, katrs piemērs ir 5 procentpunkti.
- Marķējumu veidoja viens cilvēks, tāpēc robežgadījumos ir iespējama subjektivitāte.

## Apmācība
Notiek Google Colab GPU, piezīmju grāmatiņa tiek rediģēta VS Code ar Google Colab paplašinājumu: [02_finetune.ipynb](02_finetune.ipynb).

Datu sadalījums: 68 apmācības + 12 validācijas piemēri (2 no katras kategorijas no `train.jsonl`, `SEED = 3407`); 20 testa ziņas apmācībā netiek izmantotas. Zaudējums tiek rēķināts tikai atbildes tokeniem.

| Hiperparametrs | Vērtība |
|---|---|
| Metode | QLoRA (4 bitu NF4 bāzes modelis + LoRA adapteri), Unsloth |
| LoRA rank (r) / alpha / dropout | 16 / 16 / 0 |
| Target modules | q, k, v, o, gate, up, down proj |
| Apmācāmie parametri | ~117 milj. (~0,4 %) |
| Learning rate | 2e-4, lineārs samazinājums, 3 iesildīšanās soļi |
| Epohas | 3 |
| Efektīvais batch | 8 (1 × 8 uz L4, izmantots; 2 × 4 uz A100) |
| Optimizators | adamw_8bit |
| Max seq length | 512 |
| Seed | 3407 |

## Novērtēšana (pirms vs. pēc)

Testa kopa: 20 ziņas (`data/test.jsonl`), greedy decoding, vienāds prompta formāts (`src/common.py`).

| Metrika | Bāzes zero-shot | Bāzes 3-shot | Pielāgots (zero-shot) |
|---|---|---|---|
| JSON derīgs % | 100 | 100 | 100 |
| Kategorija accuracy % | 70 | 85 | **100** |
| Kategorija macro-F1 % | 70,3 | 83,5 | **100** |
| Prioritāte accuracy % | 55 | 65 | **80** |
| Abi pareizi % | 30 | 55 | **80** |
| Laiks 20 ziņām | 80 s | 98 s | 45 s |

Bāzes modelis labi ievēro formātu un saprot ziņu nozīmi, bet kļūdās prioritātēs (visas sūdzības atzīmē kā `augsta`) un robežgadījumos, kur izšķir uzņēmuma definīcijas (jaunumu atteikums, pasūtījuma statusa jautājums, mēstules). Detalizēta analīze: [01_baseline.ipynb](01_baseline.ipynb), sadaļa "Secinājumi".

Pielāgotais modelis bez piemēriem promptā pārspēj bāzes modeli ar 3 piemēriem: visas kategorijas ir pareizas, un izlabotas sūdzību prioritātes un robežgadījumi (pasūtījuma statuss, SMS atteikums, pikšķerēšanas ziņa). Palikušas 4 prioritāšu kļūdas, katra par vienu līmeni. Svarīgākā no tām: 2 no 4 steidzamām (`augsta`) ziņām novērtētas kā `vidēja` (termiņš "līdz rītdienai", nestrādājoša mājaslapa). Apmācība: 8,6 min uz NVIDIA L4, 18,8 GB GPU atmiņas, validācijas zaudējums 0,153 → 0,048 ([results/loss_curve.png](results/loss_curve.png)). Detalizēta analīze: [02_finetune.ipynb](02_finetune.ipynb), sadaļa "Secinājumi"; rezultāti: [results/finetuned.json](results/finetuned.json).

Demo ([03_demo.ipynb](03_demo.ipynb)) apstiprina, ka adapteris no Hugging Face dod tās pašas atbildes (20/20). Uz 5 jaunām ziņām pielāgotais modelis kategorijas nosaka labi, bet divos gadījumos ar termiņu vai nestrādājošu apmaksu dod `vidēja`, nevis `augsta`. Tas apstiprina, ka galvenā vājā vieta ir steidzamu ziņu nenovērtēšana.

## v2: papildu steidzamo ziņu piemēri

v1 kļūdu analīze parādīja, ka modelis sistemātiski nenovērtē steidzamas ziņas (`augsta` apmācībā tikai 16 %). v2 apmācībā pievienoti 20 piemēri (`augsta` daļa 29 %), visi pārējie iestatījumi nemainīti ([04_finetune_v2.ipynb](04_finetune_v2.ipynb)). Tā kā papildu dati izvēlēti pēc testa kopas kļūdām, v1 un v2 tiek salīdzināti arī uz atsevišķas pārbaudes kopas, kas uzrakstīta pirms v2 apmācības ([05_salidzinajums.ipynb](05_salidzinajums.ipynb)).

**Testa kopa (20 ziņas):** prioritāte 80 % → **85 %**, abi pareizi 80 % → **85 %**, kategorija nemainīgi 100 %; `augsta` atsaukums 2/4 → 3/4. Izlabots termiņš „līdz rītdienai”, bet parādījās viena jauna kļūda (mierīgs atgriešanas pieprasījums novērtēts kā `zema`). Apmācība 10,6 min, validācijas zaudējums 0,036 (v1: ~0,048). Šis salīdzinājums ir optimistisks, jo papildu dati izvēlēti pēc testa kopas kļūdām ([04_finetune_v2.ipynb](04_finetune_v2.ipynb), `results/finetuned_v2.json`, `results/loss_curve_v2.png`).

**Atsevišķā pārbaudes kopa (17 ziņas, uzrakstīta pirms v2):**

| Metrika | Bāzes 3-shot | v1 | v2 |
|---|---|---|---|
| Kategorija accuracy % | 82,4 | **100** | 94,1 |
| Prioritāte accuracy % | 64,7 | **76,5** | 64,7 |
| Abi pareizi % | 58,8 | **76,5** | 64,7 |
| `augsta` atsaukums / precizitāte % | 100 / 60 | 50 / 100 | 50 / 100 |

Uz jaunām ziņām v2 **nav labāks** par v1. Abi palaiž garām tās pašas 3 no 6 steidzamajām ziņām, un v2 papildus divas mierīgas `vidēja` ziņas novērtē kā `zema`. Testa kopas +5 procentpunkti radās tāpēc, ka papildu dati tika izvēlēti pēc šīs kopas kļūdām. Uz neatkarīgas kopas šis efekts nevispārinās, un tieši tāpēc pārbaudes kopa tika izveidota pirms apmācības.

**Lēmums: izmantojam v1.** v2 adapteris un rezultāti ir saglabāti kā dokumentēts eksperiments ([05_salidzinajums.ipynb](05_salidzinajums.ipynb), `results/holdout_comparison.json`). Uzlabojuma iespējas ir daudzveidīgāki dati, kas rakstīti bez skatīšanās testa kopā, slieksnis `augsta` varbūtībai un krusteniskā validācija.

## Demo
[03_demo.ipynb](03_demo.ipynb): adapteris tiek ielādēts no privātā Hugging Face repozitorija `Jolanati/tildeopen-klientu-zinas-lora`, testa rezultāti tiek pārbaudīti atkārtoti, jaunām ziņām salīdzināts bāzes un pielāgotais modelis, un ir Gradio saskarne.

_TBD: saite uz ierakstu._
