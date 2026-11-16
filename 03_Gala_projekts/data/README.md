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

| Fails | Skaits | Nolūks |
|---|---|---|
| `train.jsonl` | 120 | Apmācība (no tiem 14 tiek atdalīti validācijai: 2 no katras kategorijas) |
| `test.jsonl` | 30 | Novērtēšana pirms un pēc pielāgošanas, apmācībā netiek izmantota |
| `holdout.jsonl` | 30 | Atsevišķa pārbaudes kopa, rakstīta neatkarīgi no testa kļūdām; godīgam galīgajam novērtējumam |
| `validate_data.py` | – | Formāta, etiķešu, dublikātu, pārklāšanās starp failiem un klašu sadalījuma pārbaude |

## Kategorijas (7)

| Kategorija | Ietver | Piemērs |
|---|---|---|
| `piekļuve` | Nevar ielogoties, aizmirsta vai beigusies parole, bloķēts konts, MFA, **tiesības uz esošiem resursiem** (mapes, koplietotā pastkaste, loma sistēmā) | „Konts bloķēts pēc 3 nepareizām parolēm” |
| `aparatūra` | Fiziskas ierīces: dators, monitors, dokstacija, tastatūra, pele, printeris, skeneris, telefons | „Klēpjdators neieslēdzas” |
| `programmatūra` | Lietotņu kļūdas un avārijas, licences, Office, Teams, iekšējās sistēmas (CRM, grāmatvedība, dokumentu vadība) | „Excel aizveras, atverot failu” |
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

Visi pieteikumi ir **sintētiski**, sarakstīti šim projektam; reālu organizāciju vai darbinieku dati netika izmantoti. Vārdi, sistēmu nosaukumi un numuri ir izdomāti.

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
- Mazas testa kopas (30 + 30): viens pieteikums ir ~3,3 procentpunkti, tāpēc rezultātiem ir liela statistiskā nenoteiktība.
- Marķējumu veidoja viens autors; robežgadījumos ir iespējama subjektivitāte. Noteikumi augstāk padara lēmumus atkārtojamus.
