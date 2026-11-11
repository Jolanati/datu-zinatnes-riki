# Noslēguma projekts: pielāgots lokāls LLM biznesa uzdevumam (B iespēja)

> Status: datu kopa gatava, modelis pielāgots un novērtēts; demo vēl nav izveidots.

## Biznesa uzdevums
Latviešu valodā rakstītu klientu ziņu automātiska šķirošana elektronikas un mājsaimniecības preču interneta veikalam. Modelis nolasa klienta e-pastu vai čata ziņu un atgriež kategoriju un prioritāti JSON formātā:

```json
{"kategorija": "sūdzība", "prioritāte": "augsta"}
```

_TBD: detalizēts biznesa pamatojums (laika ietaupījums, GDPR, kāpēc lokāls modelis)._

## Modelis
TildeAI/TildeOpen-30b (30,7 mljrd. parametru, Llama arhitektūra, CC-BY-4.0), pielāgots ar QLoRA (4 bitu kvantizācija).

## Datu kopa

| Fails | Piemēri | Nolūks |
|---|---|---|
| `data/train.jsonl` | 80 | Apmācība |
| `data/test.jsonl` | 20 | Novērtēšana pirms un pēc pielāgošanas (apmācībā netiek izmantota) |
| `data/validate_data.py` | – | Formāta, marķējumu, dublikātu, train/test pārklāšanās un klašu sadalījuma pārbaude |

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

## Demo
[03_demo.ipynb](03_demo.ipynb): adapteris tiek ielādēts no privātā Hugging Face repozitorija `Jolanati/tildeopen-klientu-zinas-lora`, testa rezultāti tiek pārbaudīti atkārtoti, jaunām ziņām salīdzināts bāzes un pielāgotais modelis, un ir Gradio saskarne.

_TBD: saite uz ierakstu._
