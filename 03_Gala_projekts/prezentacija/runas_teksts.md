# Prezentācijas ieraksts: runas teksts

Ģenerēts no [prezentacija.html](prezentacija.html) runātāja piezīmēm (`python notes_to_md.py`). Laika atzīmes iekavās ir aptuvenas, kopā ~9–10 min.

## Kā lietot prezentāciju

Atver `prezentacija.html` pārlūkā (vajag interneta savienojumu, jo reveal.js tiek ielādēts no CDN).

| Taustiņš | Darbība |
|---|---|
| → vai Space | nākamais slaids (iet cauri arī sadaļu apakšslaidiem) |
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

### 2. 1 · Problēma

(0:20) Iedomāsimies IT atbalsta dienestu organizācijā ar apmēram tūkstoš darbiniekiem. Pieteikumi pienāk e-pastā vai portālā latviešu valodā. Dispečers katru pieteikumu izlasa, nosaka, par ko tas ir un cik steidzams, un nodod atbildīgajai komandai. 150 pieteikumi dienā, apmēram minūte katram: divarpus stundas tikai šķirošanai. Tie ir pieņēmumi, nevis mērījumi.

### 3. Problēma: kritisks pieteikums gaida rindā

(0:40) Bet vēl svarīgāks par laiku ir ātrums. Ja kāds ir ievadījis paroli krāpnieciskā lapā vai visai grāmatvedībai algu dienā nestrādā sistēma, šis pieteikums nedrīkst gaidīt rindā starp jautājumiem par jaunu peli. Un nepareizi novirzīts pieteikums zaudē laiku, līdz atgriežas pie dispečera.

### 4. Risinājums: modelis piešķir kategoriju un prioritāti

(1:10) Risinājums: pieteikums kopā ar uzdevumu tiek nodots modelim, modelis atgriež JSON ar kategoriju un prioritāti, un sistēma pēc kategorijas izvēlas komandu, bet pēc prioritātes reakcijas laiku. Ir septiņas kategorijas un četras prioritātes pēc ITIL principa: ietekme reiz steidzamība. Piemēram, ievadīta parole krāpnieciskā lapā ir drošība un P1, un tā nonāk pie drošības komandas ar reakciju piecpadsmit minūtēs. Modelis ir ieteikums: dispečers to pārbauda.

### 5. Kāpēc lokāls modelis, nevis mākoņa AI

(1:50) Kāpēc lokāls modelis, nevis, piemēram, ChatGPT? Pirmkārt, konfidencialitāte: IT pieteikumos ir iekšējā informācija un reizēm pat paroles, tos nedrīkst sūtīt ārējam pakalpojumam. Otrkārt, latviešu valoda: es izmērīju, ka Tildes modelis latviešu tekstu saprot tikpat labi kā angļu. Treškārt, prioritāti nosaka organizācijas noteikumi, un tos var iemācīt tikai ar pielāgošanu. Un ceturtkārt, atvērta licence un nekādas maksas par katru pieprasījumu.

### 6. 2 · Dati

(2:30) Tagad par datiem.

### 7. Četras kopas, katrai sava loma

(2:35) Reālu IT pieteikumu latviešu valodā publiski nav, tāpēc es izveidoju sintētisku datu kopu: noteikumus, kategorijas un prioritātes noteicu es, bet pašus pieteikumus pēc šiem noteikumiem ģenerēja MI asistents, un es tos pārskatīju. 210 apmācībai, 30 validācijai, 50 testam un 50 holdout kopai, kuru izmantoju tikai vienu reizi pašās beigās, lai rezultāts būtu godīgs. Kritisku pieteikumu ir apzināti maz, tāpat kā realitātē.

### 8. Kā izskatās pieteikumi

(3:05) Šādi izskatās pieteikumi. Daži ir rakstīti bez garumzīmēm, kā cilvēki raksta steigā. Ietekme bieži jāsaprot no konteksta: "tikai manam datoram" ir P2, bet "visai nodaļai" būtu P1. Validācijas skripts pārbauda, lai testa kopā nebūtu gandrīz tādi paši pieteikumi kā apmācībā, citādi rezultāts būtu pārāk optimistisks.

### 9. 3 · Modelis

(3:30) Tagad par modeli, un tas bija interesantākais projekta posms.

### 10. Ceļš līdz modelim

(3:35) Sākumā es apmācīju lielāko Tildes modeli ar 30 miljardiem parametru uz maksas GPU, un tas strādāja. Bet pasniedzējs maksas GPU neatļāva, tāpēc bija jāstrādā ar bezmaksas T4, kam ir 15 gigabaiti atmiņas. 30B pat četros bitos aizņem 17 gigabaitus, tātad neietilpst. Saspiežot līdz diviem bitiem, tas ietilpa, bet zaudēja kvalitāti, un aprēķinos radās NaN vērtības. Tad atradu Tildes pašas saspiestu 8 miljardu parametru versiju: nepilni 5 gigabaiti, un latviešu valodu tā saprot labi. Visi mēģinājumi ar mērījumiem ir dokumentēti logā.

### 11. Apmācība: QLoRA uz bezmaksas T4

(4:35) Metode ir QLoRA. Bāzes modelis tiek ielādēts četros bitos un netiek mainīts; tam pievieno mazus LoRA adapterus, un mācās tikai tie, 0,74 procenti no modeļa. Modelis mācās tikai atbildi, nevis atkārtot pieteikumu. Apmācība ar Unsloth uz bezmaksas T4 ilga tikai 6,4 minūtes. Grafikā zaudējums krīt arī validācijas datos, ko modelis neredz, tātad tas mācās noteikumus, nevis tikai iegaumē piemērus.

### 12. 4 · Rezultāti

(5:20) Un tagad rezultāti.

### 13. Pirms un pēc apmācības (holdout, 50 pieteikumi)

(5:25) Rezultāti uz holdout kopas, ko modelis nekad neredzēja. Bāzes modelis bez piemēriem vispār nesaprata uzdevumu, nulle procentu. Ar četriem piemēriem promptā tas sasniedza 28 procentus, bet kopēja pirmo piemēru: gandrīz katram otrajam pieteikumam lika drošība un P1. Pielāgotais modelis bez neviena piemēra sasniedz 64 procentus, kad gan kategorija, gan prioritāte ir pareiza, tātad divreiz vairāk, un visi septiņi kritiskie pieteikumi ir atpazīti ar daudz mazāk viltus trauksmēm.

### 14. Demo

(6:05) Tagad parādīšu, kā tas izskatās. [Pārslēdzies uz Gradio lapu.] Šī lapa darbojas uz bezmaksas Colab GPU ar to pašu apmācīto adapteri.

1. "Saņēmu e-pastu no bankas ar saiti, uzklikšķināju un ievadīju darba paroli…" Modelis: drošība, P1, drošības incidentu komanda, reakcija 15 minūtēs. Tas ir aktīvs incidents, tāpēc augstākā prioritāte.

2. "VPN no mājām pieslēdzas, bet ik pēc 10 minūtēm atslēdzas. Strādāt var, bet traucē." Modelis: tīkls, P3: traucējums, bet var strādāt.

3. "Vai varētu man uzinstalēt Miro tāfeles rīku?" Modelis: pieprasījums, P4: tā nav problēma, bet pieprasījums ar laika rezervi.

Viena pieteikuma apstrāde aizņem apmēram sekundi. [Atgriezies pie slaidiem.]

### 15. Kur modelis kļūdās un kā mazināt risku

(8:05) Modelis nav perfekts, un analīze parāda, kur tas kļūdās. Biežākā kļūda: pieprasījumus par jauniem kontiem tas nosauc par piekļuves problēmu, jo tajos ir vārdi konts un piekļuve. Prioritātes kļūdas parasti ir tikai par vienu līmeni, un kritiskais nekad netiek sajaukts ar zemo. Testa kopā viens kritisks pieteikums tika novērtēts par zemu. Tāpēc modelis ir ieteikums, nevis gala lēmums, un pirms ieviešanas tas būtu jāpārbauda uz reāliem pieteikumiem.

### 16. 5 · Secinājumi

(8:50) Noslēgumā trīs secinājumi. Pirmkārt, lokāls Tildes modelis darbojas uz bezmaksas resursiem, un dati neatstāj organizāciju. Otrkārt, pielāgošana dod daudz vairāk nekā piemēri promptā: uz pilnīgi jauniem pieteikumiem pareizo atbilžu skaits divkāršojās. Treškārt, ierobežojumi arī ir rezultāts: 30 miljardu modelis uz bezmaksas GPU nav izmantojams, un tas ir pierādīts ar mērījumiem. Nākamie soļi būtu reāli anonimizēti pieteikumi un mērījums, cik daudz laika tas ietaupa dispečeram. Paldies par uzmanību!
