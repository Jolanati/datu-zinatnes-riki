# Datu kopa: IT atbalsta pieteikumi

## Situācija

IT atbalsta dienests (service desk) apkalpo organizāciju ar ~1000 darbiniekiem un vairākiem birojiem. Darbinieki raksta pieteikumus latviešu valodā e-pastā vai pieteikumu portālā. Dispečers katru pieteikumu izlasa, nosaka kategoriju un prioritāti un nodod atbildīgajai komandai. Prioritāte nosaka SLA reakcijas laiku.

Modelis saņem pieteikuma tekstu un atgriež vienu JSON rindu:

```json
{"kategorija": "tīkls", "prioritāte": "P2"}
```

## Formāts

Viens JSON objekts katrā rindā (JSON Lines):

```json
{"id": "tr-001", "pieteikums": "...", "kategorija": "piekļuve", "prioritāte": "P2"}
```

ID prefiksi: `tr` (train), `va` (validation), `te` (test), `ho` (holdout).

```text
Sadalījums (python data/validate_data.py):

kategorija       train  validation  test  holdout
piekļuve            30           4     7        7
aparatūra           30           4     7        7
programmatūra       30           4     7        7
tīkls               30           4     7        7
e-pasts             30           4     7        7
drošība             30           5     7        7
pieprasījums        30           5     8        8

prioritāte       train  validation  test  holdout
P1                  27           3     7        7
P2                  54           6    13       12
P3                  70          11    15       15
P4                  59          10    15       16
```

| Fails | Skaits | Nolūks |
|---|---|---|
| `train.jsonl` | 210 | Apmācība (30 katrā kategorijā) |
| `validation.jsonl` | 30 | Apmācības laikā: vai modelis vispārina vai tikai iegaumē; pēc tā izvēlas epohu skaitu |
| `test.jsonl` | 50 | Novērtēšana pirms un pēc pielāgošanas, kļūdu analīze izstrādes laikā |
| `holdout.jsonl` | 50 | Galīgais novērtējums: tiek izmantots tikai vienu reizi pašās beigās, kad visi lēmumi pieņemti |
| `validate_data.py` | – | Formāta, etiķešu, dublikātu, pārklāšanās starp failiem un klašu sadalījuma pārbaude |

## Kategorijas (7)

| Kategorija | Ietver | Piemērs |
|---|---|---|
| `piekļuve` | Nevar ielogoties, aizmirsta vai beigusies parole, bloķēts konts, MFA, **tiesības uz esošiem resursiem** (mapes, koplietotā pastkaste, loma sistēmā) | „Konts bloķēts pēc 3 nepareizām parolēm” |
| `aparatūra` | Fiziskas ierīces: dators, monitors, dokstacija, tastatūra, pele, printeris, skeneris, telefons | „Klēpjdators neieslēdzas” |
| `programmatūra` | Lietotņu kļūdas un avārijas, esošu licenču problēmas (beidzas, neaktivizējas), Office, Teams, iekšējās sistēmas (CRM, grāmatvedība, dokumentu vadība) | „Excel aizveras, atverot failu” |
| `tīkls` | Internets, Wi-Fi, VPN, tīkla diski vai iekšējās lapas nav sasniedzamas savienojuma dēļ | „VPN nekonektējas no mājām” |
| `e-pasts` | Outlook, e-pastu piegāde, kalendārs, sapulču ielūgumi, dalīšanas saraksti | „Ārējiem klientiem e-pasti neaiziet” |
| `drošība` | Pikšķerēšana, vīrusi, aizdomīga pieteikšanās, pazaudēta vai nozagta ierīce, nejauši nosūtīti konfidenciāli dati | „Uzklikšķināju saitei e-pastā un ievadīju paroli” |
| `pieprasījums` | Kaut kas **jauns**, nevis salūzis: jauns darbinieks, jauna tehnika, jauna programma, darbinieka aiziešana | „Pirmdien sāk jauna kolēģe, vajag datoru un kontus” |

## Prioritātes (ITIL: ietekme × steidzamība)

| Prioritāte | Nozīme | Piemēri |
|---|---|---|
| **P1** kritiska | **Daudziem** (nodaļai, birojam, visai organizācijai) nestrādā svarīgs pakalpojums, un nav apiešanas ceļa; **vai aktīvs drošības incidents** | Visai grāmatvedībai nav sistēmas algu dienā; lietotājs ievadīja paroli pikšķerēšanas lapā |
| **P2** augsta | **Viens lietotājs pilnībā bloķēts** (nevar strādāt); vai grupai būtiski traucējumi; vai drošības risks bez aktīva uzbrukuma | Nevar ielogoties datorā; printeris nestrādā visam stāvam; pazaudēts šifrēts klēpjdators |
| **P3** vidēja | **Traucējums, bet var strādāt** (lēni, ar pārtraukumiem, nestrādā viena funkcija, ir apiešanas ceļš) | Outlook lēni sinhronizē; monitors mirgo; aizdomīgs e-pasts, uz kuru **nav** klikšķināts |
| **P4** zema | **Pieprasījumi un jautājumi** ar laika rezervi, kosmētiskas problēmas | Jauna pele; uzinstalēt programmu; jauns darbinieks pēc 2 nedēļām |

## Robežgadījumu noteikumi

1. **Ietekme pirms tēmas.** „Man nestrādā” un „mums visiem nestrādā” ir viena kategorija, bet dažāda prioritāte.
2. **Pēc cēloņa, ja tas ir skaidrs; pēc simptoma, ja nav.** „Outlook nesinhronizē, jo nav interneta” ir `tīkls`. „Outlook nesinhronizē” ir `e-pasts`.
3. **Drošība vienmēr uzvar.** Ja pieteikumā ir drošības incidents un vēl kaut kas cits, kategorija ir `drošība`.
4. **Vairākas problēmas vienā pieteikumā:** kategorija un prioritāte pēc **nopietnākās**.
5. **Jauns darbinieks** (konti un dators kopā) ir `pieprasījums`. **Tiesības esošam darbiniekam** ir `piekļuve`.
6. **Lietotāja teiktais „steidzami!!!”** pats par sevi prioritāti nepaaugstina. Izšķir ietekme (cik cilvēku, vai var strādāt) un termiņš (piemēram, algu diena, klienta prezentācija pēc stundas).
7. **Salūzusi vai bojāta ierīce, kas jānomaina,** ir `aparatūra`. **Papildu vai jauna ierīce**, programma vai licence ir `pieprasījums`.
8. **Pieprasījums ir P4**, ja ir laika rezerve; **P3**, ja vajag dažu dienu laikā; **P2**, ja kāds jau tagad nevar strādāt (piemēram, jauns darbinieks sēž bez datora).
9. **Jautājumi par noteikumiem** (vai drīkst…, kā iestatīt…) ir P4 tajā kategorijā, par kuru jautā.

## Kā dati tika izveidoti

Visi pieteikumi ir **sintētiski**; reālu organizāciju vai darbinieku dati netika izmantoti. Vārdi, sistēmu nosaukumi un numuri ir izdomāti.

**Kā tie tapa:**
1. Autore izvēlējās biznesa gadījumu, apstiprināja kategorijas, prioritātes un robežgadījumu noteikumus (šis fails) un datu apjomu (240 / 50 / 50).
2. Pieteikumus ģenerēja **MI asistents (Claude)** pēc šiem noteikumiem un iepriekš noteikta sadalījuma plāna (cik pieteikumu katrā kategorijā, prioritātē un kopā), rakstot katras kategorijas pieteikumus visām kopām vienlaikus, lai testa un holdout kopā nebūtu apmācības pieteikumu pārfrāzējumu.
3. `validate_data.py` automātiski pārbauda formātu, etiķetes, dublikātus un tuvus dublikātus starp kopām.
4. Autore pārskata pieteikumus un etiķetes; labojumi tiek veikti tieši `*.jsonl` failos.

Lai dati nebūtu pārāk vienkārši, tajos apzināti ir:
- latviešu un angļu IT žargons („VPN nekonektējas”, „Teams iebremzē”, „reboot”);
- ziņas bez garumzīmēm, drukas kļūdas, ļoti īsi un gari pieteikumi;
- neskaidri pieteikumi („nekas nestrādā”), lietotāja nepareiza pašdiagnoze;
- vairākas problēmas vienā pieteikumā;
- ietekmes noteikšana no konteksta („visam stāvam”, „klients gaida”, „kolēģiem viss ok”);
- maldinošs steidzamības tonis bez reālas ietekmes un otrādi;
- drošības incidenti, kas ir reti, bet kritiski.

## Ierobežojumi

- Sintētiski dati: reāli pieteikumi var būt garāki, ar pielikumiem, ekrānšāviņiem un citās valodās (krievu, angļu).
- Testa kopas ir 50 + 50 pieteikumu: viens pieteikums ir 2 procentpunkti, tāpēc nelielas atšķirības (dažu procentpunktu) nav statistiski drošas.
- Prioritātes nav līdzsvarotas apzināti (P1 ~13 %), jo arī reālā plūsmā kritisku pieteikumu ir mazāk.
- Pieteikumus ģenerēja viens avots (MI asistents) pēc vieniem noteikumiem, tāpēc stils ir viendabīgāks nekā reālos pieteikumos, un robežgadījumos marķējums var būt subjektīvs. Noteikumi augstāk padara lēmumus atkārtojamus.
