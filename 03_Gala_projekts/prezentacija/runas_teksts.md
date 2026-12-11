# Prezentācijas ieraksts: runas teksts

Ģenerēts no [prezentacija.html](prezentacija.html) runātāja piezīmēm (`python notes_to_md.py`). Laika atzīmes iekavās ir aptuvenas, kopā ~9–10 min.

## Kā lietot prezentāciju

Atver `prezentacija.html` pārlūkā (vajag interneta savienojumu, jo reveal.js tiek ielādēts no CDN).

| Taustiņš | Darbība |
|---|---|
| → vai Space | nākamais slaids |
| **S** | runātāja skats atsevišķā logā: piezīmes, taimeris, nākamais slaids |
| F | pilnekrāns |
| Esc | visu slaidu pārskats |

Ierakstam: galveno logu (slaidi) rādi Loom ierakstā, runātāja skatu turi uz otra ekrāna vai blakus.

## Pirms ieraksta

1. Palaid [IT_pieteikumu_triaza_demo.ipynb](../IT_pieteikumu_triaza_demo.ipynb) uz Colab T4 (Run All, ~10 min) un pārliecinies, ka Gradio lapa atveras.
2. Izmēģini 3 demo pieteikumus (slaids „Demo”) un pārbaudi, ka rezultāts ir tāds, kā gaidīts.
3. Ierakstā nerādi tokenus un Gradio publisko saiti adreses joslā; lapa ir redzama arī notebook izvadē.
4. Pēc ieraksta palaid `demo.close()` šūnu un izslēdz Colab serveri.

## Runas teksts

### 1. IT atbalsta pieteikumu triāža ar lokālu Tildes valodas modeli

(0:00) Labdien! Mans noslēguma projekts ir B iespēja: lokāla valodas modeļa pielāgošana konkrētam biznesa uzdevumam. Es pielāgoju Tildes atvērto latviešu valodas modeli TildeOpen, lai tas automātiski šķirotu IT atbalsta pieteikumus: katram pieteikumam noteiktu kategoriju, tas ir, kurai komandai to nodot, un prioritāti, tas ir, cik ātri jāreaģē. Viss darbojas uz bezmaksas Google Colab GPU.

### 2. Problēma: kritisks pieteikums gaida rindā

(0:20) Iedomāsimies IT atbalsta dienestu organizācijā ar apmēram tūkstoš darbiniekiem. Pieteikumi pienāk e-pastā vai portālā latviešu valodā. Dispečers katru pieteikumu izlasa, nosaka, par ko tas ir un cik steidzams, un nodod atbildīgajai komandai. 150 pieteikumi dienā, apmēram minūte katram: divarpus stundas tikai šķirošanai. Tie ir pieņēmumi, nevis mērījumi.

Bet vēl svarīgāks par laiku ir ātrums. Ja kāds ir ievadījis paroli krāpnieciskā lapā vai visai grāmatvedībai algu dienā nestrādā sistēma, šis pieteikums nedrīkst gaidīt rindā starp jautājumiem par jaunu peli. Un nepareizi novirzīts pieteikums zaudē laiku, līdz atgriežas pie dispečera.

### 3. Risinājums: modelis piešķir kategoriju un prioritāti

(1:10) Risinājums: pieteikums kopā ar uzdevumu tiek nodots modelim, modelis atgriež JSON ar kategoriju un prioritāti, un sistēma pēc kategorijas izvēlas komandu, bet pēc prioritātes reakcijas laiku. Ir septiņas kategorijas un četras prioritātes pēc ITIL principa: ietekme reiz steidzamība. Piemēram, ievadīta parole krāpnieciskā lapā ir drošība un P1, un tā nonāk pie drošības komandas ar reakciju piecpadsmit minūtēs. Modelis ir ieteikums: dispečers to pārbauda.

### 4. Kāpēc lokāls modelis, nevis mākoņa AI

(1:50) Kāpēc lokāls modelis, nevis, piemēram, ChatGPT? Pirmkārt, konfidencialitāte: IT pieteikumos ir iekšējā informācija un reizēm pat paroles, tos nedrīkst sūtīt ārējam pakalpojumam. Otrkārt, latviešu valoda: es izmērīju, ka Tildes modelis latviešu tekstu saprot tikpat labi kā angļu. Treškārt, prioritāti nosaka organizācijas noteikumi, un tos var iemācīt tikai ar pielāgošanu. Un ceturtkārt, atvērta licence un nekādas maksas par katru pieprasījumu.

### 5. Dati: 340 sintētiski pieteikumi, četras kopas

(2:30) Tagad par datiem. Reālu IT pieteikumu latviešu valodā publiski nav. Tuvākais, ko atradu, bija LU pētnieku latviešu klientu atbalsta tvīti, bet tajos pat cilvēki, kas tos marķēja, vienojās tikai pusē gadījumu. No tādiem datiem modelis nevar iemācīties skaidrus noteikumus. Tāpēc es izveidoju sintētisku datu kopu: noteikumus, kategorijas un prioritātes noteicu es, bet pašus pieteikumus pēc šiem noteikumiem ģenerēja MI asistents, un es tos pārskatīju. 210 apmācībai, 30 validācijai, 50 testam un 50 holdout kopai, kuru izmantoju tikai vienu reizi pašās beigās, lai rezultāts būtu godīgs. Kritisku pieteikumu ir apzināti maz, tāpat kā realitātē.

### 6. Kā izskatās pieteikumi

(3:05) Šādi izskatās pieteikumi. Daži ir rakstīti bez garumzīmēm, kā cilvēki raksta steigā. Ietekme bieži jāsaprot no konteksta: "tikai manam datoram" ir P2, bet "visai nodaļai" būtu P1. Validācijas skripts pārbauda, lai testa kopā nebūtu gandrīz tādi paši pieteikumi kā apmācībā, citādi rezultāts būtu pārāk optimistisks.

### 7. Ceļš līdz risinājumam (1/3): 30B uz maksas GPU strādāja

(3:30) Tagad par to, kā es nonācu līdz šim risinājumam, jo tas bija interesantākais projekta posms. Pirmajā versijā es izmantoju lielāko Tildes modeli ar 30 miljardiem parametru uz maksas Colab GPU, un uzdevums bija interneta veikala klientu ziņu šķirošana. Bez piemēriem modelis atbildēja pareizi 30 procentos, ar trim piemēriem promptā 55, bet pēc pielāgošanas 80 procentos. Tātad pieeja strādāja.

Svarīga mācība bija otrajā versijā: es pievienoju datus, kas bija izvēlēti pēc testa kļūdām. Testā rezultāts pieauga līdz 85 procentiem, bet jaunos datos kritās. Modelis bija pielāgots testam, nevis uzdevumam. Tāpēc tagad man ir atsevišķa holdout kopa, ko izmantoju tikai vienu reizi. Un tad pasniedzējs noteica, ka maksas GPU nav atļauts, tikai bezmaksas T4.

### 8. Ceļš līdz risinājumam (2/3): vai 30B var saspiest līdz T4?

(4:15) Pirmais jautājums bija: vai 30 miljardu modeli var saspiest tā, lai tas ietilptu bezmaksas GPU? Četros bitos tas aizņem 17 gigabaitus, bet T4 ir tikai 15. Trīs bitos tas ietilpst, bet nepaliek vietas apmācībai. Tāpēc mēģināju saspiest lielāko daļu modeļa līdz diviem bitiem.

Tas prasīja vienpadsmit mēģinājumus: standarta rīki ielādes laikā pārsniedza atmiņu, tāpēc uzrakstīju pati savu ielādētāju, un modelis beidzot ielādējās. Bet tad mērījumi parādīja, ka modelis ir “salūzis”: perplexity, tas ir, cik ļoti modelis ir pārsteigts par parastu latviešu tekstu, bija 143, normāli ap 3. Neviena derīga atbilde, un apmācībā NaN vērtības, jo T4 neatbalsta skaitļu formātu, kurā modelis apmācīts. Secinājums: divi biti šim modelim ir par daudz.

### 9. Ceļš līdz risinājumam (3/3): Tildes saspiestie modeļi

(5:00) Tad es pārlasīju uzdevumu: tajā prasīts Tildes atvērtā koda modelis, nevis konkrēti 30 miljardu. Tildei ir saspiestas TildeOpen versijas ar 15 un 8 miljardiem parametru. Es abas izmērīju uz T4. Latviešu valodu abas saprot tikpat labi kā lielais modelis: perplexity ap 3. Bet 15B apmācībā deva to pašu NaN problēmu. 8B aizņem tikai 5 gigabaitus, vienmēr atbild derīgā formātā, un apmācība ir stabila un ātra. Tāpēc izvēlējos 8B.

Paralēli nomainīju arī biznesa gadījumu uz interesantāku: IT atbalsta pieteikumu triāžu. Visi mēģinājumi ar mērījumiem ir dokumentēti logā.

### 10. Kas ir QLoRA?

(5:40) Kā es modeli pielāgoju? Metode saucas QLoRA. Burts Q nozīmē, ka bāzes modelis tiek saspiests līdz četriem bitiem, lai tas aizņemtu maz atmiņas, un tas netiek mainīts. LoRA nozīmē, ka modelim pievieno mazus papildu slāņus, adapterus, un apmācībā mācās tikai tie: 61 miljons parametru, mazāk nekā viens procents no modeļa.

Kāpēc tā? Ja mainītu visus astoņus miljardus parametru, vajadzētu vairāk nekā simts gigabaitu GPU atmiņas. Ar QLoRA pietiek ar desmit, un tas ietilpst bezmaksas GPU. Var iedomāties mācību grāmatu: mēs to nepārrakstām, bet pieliekam piezīmju lapiņas ar organizācijas noteikumiem. Rezultāts ir tikai 233 megabaitus liels adapteris, ko var glabāt un koplietot atsevišķi no modeļa.

### 11. Apmācība: QLoRA uz bezmaksas T4

(6:25) Pati apmācība: 210 piemēri, trīs reizes cauri visiem datiem. Modelis mācās tikai atbildi, nevis atkārtot pieteikumu. Apmācība ar Unsloth uz bezmaksas T4 ilga tikai 6,4 minūtes. Grafikā zaudējums krīt arī validācijas datos, ko modelis neredz, tātad tas mācās noteikumus, nevis tikai iegaumē piemērus.

### 12. Rezultāti: 28 % → 64 % uz jauniem pieteikumiem

(7:00) Un tagad rezultāti uz holdout kopas, ko modelis nekad neredzēja. Bāzes modelis bez piemēriem vispār nesaprata uzdevumu, nulle procentu. Ar četriem piemēriem promptā tas sasniedza 28 procentus, bet kopēja pirmo piemēru: gandrīz katram otrajam pieteikumam lika drošība un P1. Pielāgotais modelis bez neviena piemēra sasniedz 64 procentus, kad gan kategorija, gan prioritāte ir pareiza, tātad divreiz vairāk, un visi septiņi kritiskie pieteikumi ir atpazīti ar daudz mazāk viltus trauksmēm.

### 13. Demo: Gradio lapa uz bezmaksas Colab T4

(7:40) Tagad parādīšu, kā tas izskatās. [Nospied „Atvērt demo”: Gradio lapa atveras jaunā cilnē.] Šī lapa darbojas uz bezmaksas Colab GPU ar to pašu apmācīto adapteri.

1. "Saņēmu e-pastu no bankas ar saiti, uzklikšķināju un ievadīju darba paroli…" Modelis: drošība, P1, drošības incidentu komanda, reakcija 15 minūtēs. Tas ir aktīvs incidents, tāpēc augstākā prioritāte.

2. "VPN no mājām pieslēdzas, bet ik pēc 10 minūtēm atslēdzas. Strādāt var, bet traucē." Modelis: tīkls, P3: traucējums, bet var strādāt.

3. "Vai varētu man uzinstalēt Miro tāfeles rīku?" Modelis: pieprasījums, P4: tā nav problēma, bet pieprasījums ar laika rezervi.

Viena pieteikuma apstrāde aizņem apmēram sekundi. [Atgriezies pie slaidiem.]

### 14. Kur modelis kļūdās un kā mazināt risku

(9:30) Modelis nav perfekts, un analīze parāda, kur tas kļūdās. Biežākā kļūda: pieprasījumus par jauniem kontiem tas nosauc par piekļuves problēmu, jo tajos ir vārdi konts un piekļuve. Prioritātes kļūdas parasti ir tikai par vienu līmeni, un kritiskais nekad netiek sajaukts ar zemo. Testa kopā viens kritisks pieteikums tika novērtēts par zemu. Tāpēc modelis ir ieteikums, nevis gala lēmums, un pirms ieviešanas tas būtu jāpārbauda uz reāliem pieteikumiem.

### 15. Ko iemācījos ceļā

(10:10) Pirms secinājumiem gribu apkopot, ko iemācījos no mēģinājumiem, jo tas ir tikpat svarīgi kā rezultāts.

Pirmkārt, testa kopu nedrīkst izmantot lēmumiem: kad pievienoju datus pēc testa kļūdām, testā rezultāts uzlabojās, bet jaunos datos pasliktinājās. Tāpēc galīgo rezultātu mēru uz holdout kopas. Otrkārt, modeļa ielādes laikā atmiņas vajag vairāk nekā gatavajam modelim. Treškārt, zem trim četriem bitiem kvalitāte sabrūk, tāpēc mazāks modelis ir labāks nekā pārāk saspiests liels. Ceturtkārt, aparatūra nosaka skaitļu formātu: bezmaksas GPU neatbalsta formātu, kurā modelis apmācīts, un tas rada NaN. Piektkārt, piemēri promptā nemāca organizācijas noteikumus, pielāgošana māca. Un visbeidzot: pārlasīt prasības. Es pieņēmu, ka vajag lielāko modeli, bet vajadzēja Tildes modeli.

### 16. Secinājumi

(11:00) Noslēgumā trīs secinājumi. Pirmkārt, lokāls Tildes modelis darbojas uz bezmaksas resursiem, un dati neatstāj organizāciju. Otrkārt, pielāgošana dod daudz vairāk nekā piemēri promptā: uz pilnīgi jauniem pieteikumiem pareizo atbilžu skaits divkāršojās. Treškārt, ierobežojumi arī ir rezultāts: 30 miljardu modelis uz bezmaksas GPU nav izmantojams, un tas ir pierādīts ar mērījumiem. Nākamie soļi būtu reāli anonimizēti pieteikumi un mērījums, cik daudz laika tas ietaupa dispečeram. Paldies par uzmanību!
