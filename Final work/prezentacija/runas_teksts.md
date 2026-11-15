# Prezentācijas ieraksts: plāns un runas teksts

Slaidi: [prezentacija.pptx](prezentacija.pptx). Runas teksts ir arī katra slaida piezīmēs (PowerPoint: View → Notes). Kopējais ilgums ~13–14 min.

## Pirms ieraksta

1. Palaid [03_demo.ipynb](../03_demo.ipynb) uz Colab GPU (Run All, ievadi GitHub un Hugging Face tokenus). Modeļa ielāde aizņem ~4–6 min, tāpēc dari to pirms ieraksta.
2. Pārliecinies, ka Gradio saskarne darbojas, un nokopē demo ziņas no šī faila beigām.
3. Loom: ieraksti ekrānu + kameru (pēc izvēles). Slaidus rādi PowerPoint prezentācijas režīmā, demo brīdī pārslēdzies uz VS Code / Gradio cilni.
4. **Neparādi ierakstā** tokenus, Gradio publisko saiti adreses joslā vai Colab tokenu ievades lodziņu. Ja vajag, Gradio ir redzams arī tieši notebook izvadē.
5. Pēc ieraksta palaid `demo.close()` šūnu un izslēdz Colab serveri.

## Runas teksts

### 1. Titulslaids (~0:30)

Labdien! Mans noslēguma projekts ir B iespēja: lokāla valodas modeļa pielāgošana konkrētam biznesa uzdevumam. Es pielāgoju Tilde atvērto latviešu valodas modeli TildeOpen ar 30 miljardiem parametru, lai tas automātiski šķirotu klientu ziņas: katrai ziņai noteiktu kategoriju un prioritāti un atgrieztu rezultātu JSON formātā. Prezentācijā parādīšu problēmu, datus, apmācību, rezultātus pirms un pēc, vienu eksperimentu, kas neizdevās, un demo.

### 2. Problēma (~1:00)

Iedomāsimies elektronikas un mājsaimniecības preču interneta veikalu. Klientu ziņas pienāk kopējā e-pastā vai čatā, un tās lasa klientu apkalpošanas komanda. Darbinieks katru ziņu izlasa, izlemj, kas tā ir un cik steidzama, un pārsūta pareizajai komandai. Ja pieņemam 500 ziņas dienā un 30 sekundes katrai, tas ir vairāk nekā četras stundas darba dienā tikai šķirošanai. Šie skaitļi ir pieņēmumi, nevis mērījumi. Bet vēl svarīgāks ir ātrums: steidzama ziņa, piemēram, par bīstamu preci vai kļūdaini noņemtu naudu, var stundām gaidīt rindā.

### 3. Risinājums (~1:00)

Risinājums ir šāds. Ziņa tiek nodota modelim, modelis atgriež JSON ar kategoriju un prioritāti, un sistēma ziņu automātiski ieliek pareizās komandas rindā. Ir sešas kategorijas: sūdzība, jautājums, pasūtījums, atteikums, tehniska problēma un cits. Un trīs prioritātes: augsta nozīmē, ka jārisina šodien, vidēja nozīmē, ka vajadzīga darbinieka rīcība, bet nav steidzami, un zema ir informatīvas ziņas. Šajā piemērā klients nevar samaksāt ar karti, tāpēc tā ir tehniska problēma ar augstu prioritāti, un ziņa nonāk IT atbalsta rindas augšā.

### 4. Kāpēc lokāls modelis (~1:00)

Kāpēc lokāls modelis, nevis, piemēram, ChatGPT? Pirmkārt, GDPR. Klientu ziņās ir personas dati, un lokāls modelis apstrādā tos uzņēmuma infrastruktūrā. Nav jānodod dati ārējam apstrādātājam ārpus ES. Otrkārt, latviešu valoda. TildeOpen ir apmācīts tieši Eiropas valodām, un jau bāzes modelis saprata ziņu nozīmi. Treškārt, kontrole un izmaksas. Licence ir CC-BY-4.0, nav maksas par katru pieprasījumu, un modelis nemainās bez brīdinājuma. Un ceturtkārt, prioritāte ir atkarīga no uzņēmuma noteikumiem. Tos var iemācīt modelim ar pielāgošanu, un tieši to es arī darīju.

### 5. Dati (~1:00)

Dati. Visas ziņas ir sintētiskas, es tās uzrakstīju šim projektam, tāpēc nekādi reāli klientu dati netika izmantoti. Pamatā ir 80 apmācības ziņas, no kurām 12 atstāju validācijai, un 20 testa ziņas, ko modelis apmācībā neredz. Vēlāk pievienoju vēl 20 papildu piemērus otrajai versijai un 17 ziņu atsevišķu pārbaudes kopu. Par tām pastāstīšu vēlāk. Ziņās ir dažāds tonis, drukas kļūdas, ziņas bez garumzīmēm un robežgadījumi starp kategorijām. Kategorijas ir līdzsvarotas, bet prioritātes ne: steidzamu ziņu ir mazāk, tāpat kā realitātē. Datu pareizību pārbauda skripts.

### 6. Metode (~1:00)

Metode ir QLoRA. Bāzes modelis ar 30 miljardiem parametru tiek ielādēts 4 bitu kvantizācijā, un tas aizņem apmēram 17 gigabaitus GPU atmiņas. Bāzes modeļa svari netiek mainīti. Tiek apmācīti tikai mazi LoRA adapteri, kas ir 117 miljoni parametru jeb 0,4 procenti. Apmācība notika Google Colab uz NVIDIA L4 ar Unsloth bibliotēku un ilga mazāk nekā 9 minūtes. Gatavais adapteris ir 446 megabaiti, un tas ir privātā Hugging Face repozitorijā. Grafikā redzams, ka validācijas zaudējums strauji krītas pirmajā epohā un tad paliek stabils, tātad liela pārmācīšanās nav.

### 7. Rezultāti (~1:00)

Rezultāti uz 20 testa ziņām. Bāzes modelis bez piemēriem pareizi nosaka kategoriju 70 procentos gadījumu, bet abus laukus kopā tikai 30 procentos. Ar trim piemēriem promptā tas uzlabojas līdz 55 procentiem. Pielāgotais modelis bez neviena piemēra promptā kategoriju nosaka visām 20 ziņām pareizi, prioritāti 80 procentos, un abi lauki ir pareizi 80 procentos. Turklāt tas ir divreiz ātrāks nekā bāzes modelis ar piemēriem, jo prompts ir īsāks. JSON formāts visos variantos bija derīgs.

### 8. Vājā vieta (~1:00)

Bet kļūdu analīze parādīja vienu sistemātisku problēmu. Visas atlikušās kļūdas ir prioritātē, un modelis atpazina tikai divas no četrām steidzamajām ziņām. Piemēram, ziņu, ka pasūtījums vajadzīgs līdz rītdienai, vai to, ka mājaslapā nerādās neviena bilde, modelis novērtēja kā vidēju. Tas pats notika demo ar kartes maksājuma kļūdu. Biznesā tas ir sliktākais kļūdas veids, jo steidzama ziņa paliek rindā. Mana hipotēze bija, ka apmācībā ir par maz steidzamu piemēru, tikai 16 procenti. Tāpēc izveidoju otro versiju.

### 9. v2 eksperiments (~1:15)

Otrajā versijā pievienoju 20 papildu piemērus, galvenokārt steidzamas ziņas, un dažus pretpiemērus. Visi pārējie iestatījumi palika tādi paši. Uz testa kopas v2 izskatījās labāks: plus pieci procentpunkti, un izlabota kļūda ar termiņu līdz rītdienai. Bet te ir problēma: papildu piemērus es izvēlējos, skatoties tieši uz šīs testa kopas kļūdām. Tāpēc testa kopa vairs nav godīgs mērs. Tāpēc jau pirms v2 apmācības uzrakstīju atsevišķu pārbaudes kopu ar 17 jaunām ziņām. Uz tās v2 bija sliktāks: 65 procenti pret 76,5. Abas versijas palaida garām tās pašas trīs steidzamās ziņas, un v2 papildus sāka mierīgas ziņas novērtēt kā zemas prioritātes.

### 10. Lēmums (~1:00)

Mans lēmums ir izmantot pirmo versiju. Tā ir labākā abās neatkarīgajās kopās, un, ja tā saka, ka ziņa ir steidzama, tas vienmēr ir pareizi. Bāzes modelis ar piemēriem ir pretējā galējība: tas atzīmē visas steidzamās ziņas, bet arī daudzas mierīgas, tāpēc steidzamības atzīme zaudē nozīmi. Galvenā mācība man bija par novērtēšanu. Ja dati tiek izvēlēti pēc testa kopas kļūdām, testa kopa vairs nemēra, kā modelis darbojas uz jaunām ziņām. Starpība ir tikai dažas ziņas, tāpēc tā nav statistiski droša. Bet v2 nebija labāks nevienā metrikā, un bez atsevišķās pārbaudes kopas es būtu izvēlējusies sliktāko versiju.

### 11. Demo (~2:00)

Tagad parādīšu demo. Šī ir Gradio saskarne, kas darbojas Google Colab uz GPU. Modelis tiek ielādēts no Hugging Face kopā ar manu adapteri. [Pārslēdzies uz demo.] Ievadīšu ziņu, piemēram: Mēģinu apmaksāt ar karti, bet pēc koda ievadīšanas lapa ielādējas bezgalīgi. Modelis atgriež kategoriju tehniska problēma, un sistēma parāda, ka ziņa jānosūta IT atbalstam. Pamēģināsim vēl vienu: Lūdzu, vairs nesūtiet man savus e-pasta jaunumus. Tas ir atteikums ar zemu prioritāti. Vienas ziņas apstrāde aizņem apmēram četras sekundes.

### 12. Biznesa vērtība un riski (~1:00)

Biznesa vērtība. Ja darbinieks tikai pārbauda modeļa ieteikumu, nevis šķiro no nulles, ietaupījums varētu būt ap divām stundām darba dienā. Atkal, tas ir pieņēmums. Bet svarīgākais ir tas, ka steidzama ziņa tiek pamanīta uzreiz. Riski. Galvenais ir tas, ka modelis var palaist garām steidzamu ziņu. Tāpēc modelis ir ieteikums, nevis gala lēmums: cilvēks pārskata vidējas prioritātes ziņas, un vienkāršs atslēgvārdu noteikums var paaugstināt prioritāti. Dati ir sintētiski, tāpēc pirms ieviešanas modelis jāpārbauda uz reālām anonimizētām ziņām. Citas valodas nav pārbaudītas. Un 30 miljardu parametru modelim vajag GPU ar apmēram 17 gigabaitiem atmiņas.

### 13. Secinājumi (~0:45)

Noslēgumā trīs secinājumi. Pirmkārt, ar QLoRA 30 miljardu parametru modeli var pielāgot uz viena GPU mazāk nekā 10 minūtēs ar nepilniem 70 piemēriem. Otrkārt, pielāgošana dod vairāk nekā piemēri promptā: abi lauki pareizi 80 procentos, nevis 55, un divreiz ātrāk. Treškārt, godīgs novērtējums ir svarīgāks par skaistu skaitli. Neatkarīgā pārbaudes kopa parādīja, ka mans uzlabojums patiesībā nebija uzlabojums. Nākamie soļi būtu reāli anonimizēti dati, slieksnis steidzamības varbūtībai, lai apzināti noķertu vairāk steidzamo ziņu, un krusteniskā validācija. Paldies par uzmanību!

## Demo ziņas

| Ziņa | Gaidāms | v1 rezultāts (03_demo) |
|---|---|---|
| Mēģinu apmaksāt ar karti, bet pēc koda ievadīšanas lapa ielādējas bezgalīgi. | tehniska_problēma / augsta | tehniska_problēma / vidēja |
| Lūdzu, vairs nesūtiet man savus e-pasta jaunumus. | atteikums / zema | atteikums / zema ✓ |
| Apsveicam! Jūs esat laimējis iPhone 17, saņemiet balvu šeit: … | cits / zema | cits / zema ✓ |

Ja demo modelis kļūdās (piemēram, kartes maksājums → `vidēja`), tas ir labs brīdis to pateikt: tieši šo kļūdu veidu analizēju 8. slaidā.
