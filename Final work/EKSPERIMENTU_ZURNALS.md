# Eksperimentu žurnāls

Hronoloģisks pieraksts par to, ko mēģināju, kas nedarbojās un kāpēc, un kā nonācu līdz galīgajam risinājumam.

## Posms 1: TildeOpen-30b uz maksas Colab GPU (10.–12.11.2026)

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

Ideja: saspiest modeli vairāk, bet ne vienādi. Uzmanības slāņi 4 bitos, MLP slāņi (~80 % parametru) 2 bitos (HQQ), `lm_head` 4 bitos, embedding CPU atmiņā. Aprēķinātais izmērs ~11 GB. Piezīmju grāmatiņa: `06_free_t4_check.ipynb`.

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

**Lēmums (16.11.2026):** pāriet uz mazāku atvērtu modeli, kas apmācīts ES valodām un ietilpst T4 ar standarta QLoRA (Unsloth, 4 biti).

### Ko iemācījos šajā posmā

- 30 mljrd. parametru modelim pat lietošanai vajag vismaz ~17 GB GPU atmiņas 4 bitos. Bezmaksas resursos tas ir uz robežas.
- Atmiņas pīķis ielādes laikā var būt daudz lielāks nekā gatavā modeļa izmērs (kvantizācijas pagaidu kopijas).
- Ar 2 bitu saspiešanu bez kalibrācijas 30B modelis ir neizmantojams. Kvalitātes zudums pieaug ļoti strauji zem 3–4 bitiem.
- Ģenerēšanas ātrumu ar saspiestiem svariem nosaka svaru atspiešana, nevis aprēķini, tāpēc partiju apstrāde dod gandrīz lineāru paātrinājumu.

## Posms 4: nākamie soļi

_Tiks papildināts._

- [x] Apmācības tests (atmiņas pīķis, sākuma loss) ar pašreizējo konfigurāciju
- [x] Vairāk bitu nav iespējams: 3 bitos modelis aizņem ~13,4 GB, tāpēc apmācībai nepaliek vietas
- [ ] Mazāks modelis ar Unsloth uz T4 (kandidāts: EuroLLM-9B)
- [ ] Jautājums pasniedzējam par desmitnieka prasību, ar šī žurnāla pierādījumiem
