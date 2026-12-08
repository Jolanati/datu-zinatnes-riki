# Prezentācijas ieraksts: plāns un runas teksts

Slaidi: [prezentacija.html](prezentacija.html) (galvenā versija: atver pārlūkā, ← → pārslēdz slaidus, **N** atver piezīmes ar šo tekstu, **F** pilnekrāns) un [prezentacija.pptx](prezentacija.pptx) (tas pats saturs PowerPoint formātā, teksts slaidu piezīmēs).
Kopā ~9–10 min: slaidi ~8 min + demo ~2 min (pēc 8. slaida).

## Pirms ieraksta

1. Palaid [IT_pieteikumu_triaza_demo.ipynb](../IT_pieteikumu_triaza_demo.ipynb) uz Colab T4 (Run All, ~10 min) un pārliecinies, ka Gradio lapa atveras.
2. Izmēģini 3 demo pieteikumus (zemāk) un pārbaudi, ka rezultāts ir tāds, kā gaidīts.
3. Ierakstā nerādi tokenus un Gradio publisko saiti (adreses joslā); lapa ir redzama arī notebook izvadē.
4. Pēc ieraksta palaid `demo.close()` šūnu un izslēdz Colab serveri.

## Runas teksts

### 1. Titulslaids (~0:30)

Labdien! Mans noslēguma projekts ir B iespēja: lokāla valodas modeļa pielāgošana konkrētam biznesa uzdevumam. Es pielāgoju Tildes atvērto latviešu valodas modeli TildeOpen, lai tas automātiski šķirotu IT atbalsta pieteikumus: katram pieteikumam noteiktu kategoriju, tas ir, kurai komandai to nodot, un prioritāti, tas ir, cik ātri jāreaģē. Viss darbojas uz bezmaksas Google Colab GPU. Prezentācijā parādīšu problēmu, datus, ceļu līdz modelim, rezultātus pirms un pēc apmācības un demo.

### 2. Problēma (~0:45)

Iedomāsimies IT atbalsta dienestu organizācijā ar apmēram tūkstoš darbiniekiem. Pieteikumi pienāk e-pastā vai portālā latviešu valodā. Dispečers katru pieteikumu izlasa, nosaka, par ko tas ir un cik steidzams, un nodod atbildīgajai komandai. Ja pieņemam 150 pieteikumus dienā un minūti katram, tās ir divarpus stundas darba dienā tikai šķirošanai. Šie skaitļi ir pieņēmumi. Bet vēl svarīgāks ir ātrums: aktīvs drošības incidents var gaidīt rindā starp jautājumiem par jaunu peli.

### 3. Risinājums (~0:50)

Risinājums ir šāds. Pieteikums tiek nodots modelim, modelis atgriež JSON ar kategoriju un prioritāti, un sistēma pēc kategorijas izvēlas komandu, bet pēc prioritātes reakcijas laiku. Ir septiņas kategorijas, no piekļuves līdz pieprasījumiem, un četras prioritātes pēc ITIL principa: ietekme reiz steidzamība. Šajā piemērā darbinieks ievadījis paroli krāpnieciskā lapā, tātad tas ir aktīvs drošības incidents ar augstāko prioritāti, un pieteikums nonāk pie drošības komandas ar reakciju piecpadsmit minūtēs. Modelis ir ieteikums: dispečers to pārbauda.

### 4. Kāpēc lokāls modelis (~0:50)

Kāpēc lokāls modelis, nevis, piemēram, ChatGPT? Pirmkārt, konfidencialitāte: IT pieteikumos ir iekšējā informācija, sistēmu nosaukumi, darbinieku vārdi un reizēm pat paroles. Tos nedrīkst sūtīt ārējam pakalpojumam. Otrkārt, latviešu valoda: Tildes modelis ir veidots Eiropas valodām, un es izmērīju, ka latviešu tekstu tas saprot tikpat labi kā angļu. Treškārt, prioritāti nosaka organizācijas noteikumi, un tos var iemācīt tikai ar pielāgošanu. Un ceturtkārt, atvērta licence un nekādas maksas par katru pieprasījumu.

### 5. Dati (~0:50)

Dati. Reālu IT pieteikumu latviešu valodā publiski nav, tāpēc es izveidoju sintētisku datu kopu: noteikumus, kategorijas un prioritātes noteicu es, bet pašus pieteikumus pēc šiem noteikumiem ģenerēja MI asistents, un es tos pārskatīju. Kopā ir 340 pieteikumi: 210 apmācībai, 30 validācijai, 50 testam un 50 atsevišķai holdout kopai, kuru izmantoju tikai vienu reizi pašās beigās. Kritisku pieteikumu ir apzināti maz, tāpat kā realitātē. Lai dati nebūtu pārāk vienkārši, tajos ir IT žargons, teksti bez garumzīmēm un situācijas, kur ietekme jāsaprot no konteksta.

### 6. Ceļš līdz modelim (~1:10)

Šis bija interesantākais projekta posms. Sākumā es apmācīju lielāko Tildes modeli ar 30 miljardiem parametru uz maksas GPU, un tas strādāja. Bet pasniedzējs maksas GPU neatļāva, tāpēc bija jāstrādā ar bezmaksas T4, kam ir 15 gigabaiti atmiņas. 30B modelis pat saspiests līdz četriem bitiem aizņem 17 gigabaitus, tātad neietilpst. Saspiežot līdz diviem bitiem, tas ietilpa, bet zaudēja kvalitāti un aprēķinos radās NaN vērtības. Tad atradu Tildes pašas saspiestu 8 miljardu parametru versiju: tā aizņem nepilnus 5 gigabaitus un latviešu valodu saprot labi. Visi mēģinājumi ar mērījumiem ir dokumentēti logā.

### 7. Apmācība (~0:50)

Metode ir QLoRA. Bāzes modelis tiek ielādēts četros bitos un netiek mainīts; tam pievieno mazus LoRA adapterus, un mācās tikai tie: 61 miljons parametru jeb 0,74 procenti no modeļa. Modelis mācās tikai atbildi, nevis atkārtot pieteikumu. Apmācība ar Unsloth uz bezmaksas T4 ilga tikai 6,4 minūtes un aizņēma 10 gigabaitus atmiņas. Grafikā redzams, ka zaudējums krīt gan apmācības, gan validācijas datos, ko modelis neredz, tātad tas mācās noteikumus, nevis tikai iegaumē piemērus. Gatavais adapteris ir 233 megabaiti un glabājas privātā Hugging Face repozitorijā.

### 8. Rezultāts (~0:50)

Rezultāti uz holdout kopas, ko modelis nekad neredzēja. Bāzes modelis bez piemēriem vispār nesaprata uzdevumu, nulle procentu. Ar četriem piemēriem promptā tas sasniedza 28 procentus, bet kopēja pirmo piemēru: gandrīz katram otrajam pieteikumam lika drošība un P1. Pielāgotais modelis bez neviena piemēra sasniedz 64 procentus, kad gan kategorija, gan prioritāte ir pareiza, tātad divreiz vairāk, un visi septiņi kritiskie pieteikumi ir atpazīti ar daudz mazāk viltus trauksmēm. Tagad parādīšu, kā tas izskatās demo. [Pārslēdzies uz Gradio demo.]

### Demo (~2 min, pēc 8. slaida)

„Šī ir Gradio lapa, kas darbojas uz bezmaksas Colab GPU. Ierakstīšu trīs pieteikumus.”

| # | Pieteikums | Gaidāms |
|---|---|---|
| 1 | Saņēmu e-pastu no 'bankas' ar saiti, uzklikšķināju un ievadīju darba paroli, tagad saprotu, ka tas bija krāpnieciski! | drošība, 🔴 P1 → Drošības incidentu komanda |
| 2 | VPN no mājām pieslēdzas, bet ik pēc 10 minūtēm atslēdzas. Strādāt var, bet traucē. | tīkls, 🟡 P3 → Tīkla komanda |
| 3 | Vai varētu man uzinstalēt Miro tāfeles rīku? Nākamnedēļ vadu darbnīcu ar partneriem. | pieprasījums, 🟢 P4 → Pakalpojumu pieprasījumu komanda |

Pie katra: „Modelis noteica kategoriju … un prioritāti …, un sistēma to nosūta komandai … ar reakcijas laiku …”. Pie 1. piemēra: „Tas ir aktīvs drošības incidents, tāpēc augstākā prioritāte.” Pie 3.: „Tā nav problēma, bet pieprasījums ar laika rezervi.”

Ja gribi, pievieno arī vienu savu pieteikumu no darba pieredzes. Ja modelis kļūdās, tas ir labs brīdis pateikt: „Lūk, robežgadījums, ko parādīšu nākamajā slaidā.”

### 9. Kļūdas un riski (~0:50)

Modelis nav perfekts, un analīze parāda, kur tas kļūdās. Biežākā kļūda: pieprasījumus par jauniem kontiem tas nosauc par piekļuves problēmu, jo tajos ir vārdi konts un piekļuve. Prioritātes kļūdas parasti ir tikai par vienu līmeni, un kritiskais nekad netiek sajaukts ar zemo. Testa kopā viens kritisks pieteikums, uzlauzti sociālo tīklu konti, tika novērtēts par zemu. Tāpēc modelis ir ieteikums, nevis gala lēmums: dispečers pārbauda vidējās prioritātes, un atbildes, ko nevar nolasīt, nonāk pie cilvēka. Pirms ieviešanas modelis būtu jāpārbauda uz reāliem pieteikumiem.

### 10. Secinājumi (~0:40)

Noslēgumā trīs secinājumi. Pirmkārt, lokāls Tildes modelis darbojas uz bezmaksas resursiem: apmācība ilga nepilnas septiņas minūtes, un dati neatstāj organizāciju. Otrkārt, pielāgošana dod daudz vairāk nekā piemēri promptā: uz pilnīgi jauniem pieteikumiem pareizo atbilžu skaits divkāršojās, un visi kritiskie tika atpazīti. Treškārt, ierobežojumi arī ir rezultāts: 30 miljardu modelis uz bezmaksas GPU nav izmantojams, un tas ir pierādīts ar mērījumiem. Nākamie soļi būtu reāli anonimizēti pieteikumi, vairāk robežgadījumu piemēru un mērījums, cik daudz laika tas ietaupa dispečeram. Paldies par uzmanību!
