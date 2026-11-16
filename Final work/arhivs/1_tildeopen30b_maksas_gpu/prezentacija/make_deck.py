import sys
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION

ROOT = sys.argv[1]  # gala_projekts dir
OUT = sys.argv[2]

DARK = RGBColor(0x1B, 0x24, 0x30)
INK = RGBColor(0x26, 0x2F, 0x3B)
MUTED = RGBColor(0x5F, 0x68, 0x75)
CARMINE = RGBColor(0x9E, 0x30, 0x39)
ROSE = RGBColor(0xF7, 0xE9, 0xEA)
CARD = RGBColor(0xF2, 0xF4, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN = RGBColor(0x2E, 0x7D, 0x5B)
GREY_BAR = RGBColor(0xB8, 0xBF, 0xC8)
SLATE_BAR = RGBColor(0x6B, 0x77, 0x86)
HEAD = "Cambria"
BODY = "Calibri"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
TOTAL = 13
count = [0]


def new_slide(dark=False):
    s = prs.slides.add_slide(BLANK)
    count[0] += 1
    bg = s.background.fill
    bg.solid()
    bg.fore_color.rgb = DARK if dark else WHITE
    if not dark:
        text(s, f"{count[0]} / {TOTAL}", 11.9, 6.95, 0.9, 0.3, 11, MUTED, align=PP_ALIGN.RIGHT)
        text(s, "TildeOpen-30b + QLoRA · klientu ziņu šķirošana", 0.6, 6.95, 6, 0.3, 11, MUTED)
    return s


def text(s, t, x, y, w, h, size=16, color=INK, bold=False, font=BODY, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, italic=False):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    lines = t if isinstance(t, list) else [t]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        runs = line if isinstance(line, list) else [(line, {})]
        for rt, ro in runs:
            r = p.add_run()
            r.text = rt.replace(' %', ' %')
            f = r.font
            f.name = ro.get("font", font)
            f.size = Pt(ro.get("size", size))
            f.bold = ro.get("bold", bold)
            f.italic = ro.get("italic", italic)
            f.color.rgb = ro.get("color", color)
        if i < len(lines) - 1:
            p.space_after = Pt(ro.get("after", 8) if runs else 8)
    return tb


def title(s, t, sub=None):
    text(s, t, 0.6, 0.45, 12.1, 0.8, 34, DARK, bold=True, font=HEAD)
    if sub:
        text(s, sub, 0.6, 1.25, 12.1, 0.5, 17, MUTED)


def box(s, x, y, w, h, fill=CARD, radius=True):
    shp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                             Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    shp.shadow.inherit = False
    if radius:
        shp.adjustments[0] = 0.08
    return shp


def badge(s, label, x, y, d=0.62, fill=CARMINE, color=WHITE, size=18):
    c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    c.fill.solid()
    c.fill.fore_color.rgb = fill
    c.line.fill.background()
    c.shadow.inherit = False
    tf = c.text_frame
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.name = HEAD
    r.font.color.rgb = color
    return c


def bullets(s, items, x, y, w, h, size=16, color=INK, after=10):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    from pptx.oxml.ns import qn
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(Emu(Inches(0.28))))
        pPr.set("indent", str(-Emu(Inches(0.28))))
        bu = pPr.makeelement(qn("a:buChar"), {"char": "•"})
        pPr.append(bu)
        p.space_after = Pt(after)
        runs = it if isinstance(it, list) else [(it, {})]
        for rt, ro in runs:
            r = p.add_run()
            r.text = rt.replace(' %', ' %')
            r.font.name = BODY
            r.font.size = Pt(size)
            r.font.bold = ro.get("bold", False)
            r.font.color.rgb = ro.get("color", color)
    return tb


def bar_chart(s, x, y, w, h, cats, series, colors, title_txt=None, maxv=100, legend=True, label_size=12, fmt='0'):
    cd = CategoryChartData()
    cd.categories = cats
    for name, vals in series:
        cd.add_series(name, vals)
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    ch = gf.chart
    ch.font.name = BODY
    ch.font.size = Pt(12)
    ch.font.color.rgb = MUTED
    if title_txt:
        ch.has_title = True
        ch.chart_title.text_frame.text = title_txt
        tp = ch.chart_title.text_frame.paragraphs[0]
        tp.runs[0].font.size = Pt(14)
        tp.runs[0].font.bold = True
        tp.runs[0].font.color.rgb = INK
        tp.runs[0].font.name = BODY
    else:
        ch.has_title = False
    ch.has_legend = legend
    if legend:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(12)
    va = ch.value_axis
    va.maximum_scale = maxv
    va.minimum_scale = 0
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RGBColor(0xE3, 0xE6, 0xEA)
    va.format.line.fill.background()
    va.tick_labels.font.size = Pt(11)
    ca = ch.category_axis
    ca.format.line.color.rgb = RGBColor(0xC9, 0xCE, 0xD4)
    ca.tick_labels.font.size = Pt(12)
    ca.tick_labels.font.color.rgb = INK
    plot = ch.plots[0]
    plot.gap_width = 60
    plot.overlap = -10
    for ser, col in zip(plot.series, colors):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = col
        ser.data_labels.show_value = True
        ser.data_labels.number_format = fmt
        ser.data_labels.number_format_is_linked = False
        ser.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
        ser.data_labels.font.size = Pt(label_size)
        ser.data_labels.font.color.rgb = INK
    return ch


NOTES = []


def notes(s, t):
    s.notes_slide.notes_text_frame.text = t
    NOTES.append(t)


# 1 Title -------------------------------------------------------------
s = new_slide(dark=True)
text(s, "RSU · Datu zinātnes rīki · noslēguma projekts (B iespēja)", 0.8, 1.2, 11.5, 0.4, 16, RGBColor(0xC9, 0xCF, 0xD8))
text(s, "Klientu ziņu šķirošana ar lokālu latviešu valodas modeli", 0.8, 1.9, 11.0, 1.9, 44, WHITE, bold=True, font=HEAD)
text(s, "TildeOpen-30b, pielāgots ar QLoRA: kategorija un prioritāte JSON formātā", 0.8, 4.0, 11.0, 0.5, 20, RGBColor(0xE6, 0xE9, 0xEE))
box(s, 0.8, 4.95, 7.9, 0.85, RGBColor(0x2A, 0x35, 0x44))
text(s, '{"kategorija": "sūdzība", "prioritāte": "augsta"}', 1.05, 5.12, 7.5, 0.5, 18, RGBColor(0xF2, 0xC6, 0xCA), font="Courier New", anchor=MSO_ANCHOR.MIDDLE)
text(s, "2026", 0.8, 6.55, 3, 0.4, 14, RGBColor(0xC9, 0xCF, 0xD8))
notes(s, "Labdien! Mans noslēguma projekts ir B iespēja: lokāla valodas modeļa pielāgošana konkrētam biznesa uzdevumam. "
         "Es pielāgoju Tilde atvērto latviešu valodas modeli TildeOpen ar 30 miljardiem parametru, lai tas automātiski šķirotu klientu ziņas: "
         "katrai ziņai noteiktu kategoriju un prioritāti un atgrieztu rezultātu JSON formātā. "
         "Prezentācijā parādīšu problēmu, datus, apmācību, rezultātus pirms un pēc, vienu eksperimentu, kas neizdevās, un demo.")

# 2 Problem -------------------------------------------------------------
s = new_slide()
title(s, "Problēma: steidzamas ziņas pazūd kopējā rindā",
      "Interneta veikals: e-pasti un čata ziņas latviešu valodā, ko šķiro cilvēks")
stats = [("500", "ziņu dienā", "pieņēmums vidējam interneta veikalam"),
         ("~30 s", "vienas ziņas šķirošana", "izlasīt, izlemt, pārsūtīt"),
         ("4,2 h", "šķirošanas darbs dienā", "500 × 30 s, bez paša atbildēšanas")]
for i, (big, lab, sub) in enumerate(stats):
    x = 0.6 + i * 4.1
    box(s, x, 2.1, 3.8, 2.4)
    text(s, big, x + 0.35, 2.35, 3.2, 1.0, 54, CARMINE, bold=True, font=HEAD)
    text(s, lab, x + 0.35, 3.45, 3.2, 0.4, 18, INK, bold=True)
    text(s, sub, x + 0.35, 3.85, 3.2, 0.5, 14, MUTED)
box(s, 0.6, 4.85, 12.1, 1.45, ROSE)
text(s, "Galvenais risks nav laiks, bet ātrums", 0.95, 5.05, 11.4, 0.4, 18, CARMINE, bold=True)
text(s, "Bīstama prece, kļūdaini noņemta nauda vai nestrādājoša apmaksa var stundām gaidīt rindā starp pateicībām un mēstulēm.",
     0.95, 5.5, 11.4, 0.9, 16, INK)
notes(s, "Iedomāsimies elektronikas un mājsaimniecības preču interneta veikalu. Klientu ziņas pienāk kopējā e-pastā vai čatā, un tās lasa klientu apkalpošanas komanda. "
         "Darbinieks katru ziņu izlasa, izlemj, kas tā ir un cik steidzama, un pārsūta pareizajai komandai. "
         "Ja pieņemam 500 ziņas dienā un 30 sekundes katrai, tas ir vairāk nekā četras stundas darba dienā tikai šķirošanai. Šie skaitļi ir pieņēmumi, nevis mērījumi. "
         "Bet vēl svarīgāks ir ātrums: steidzama ziņa, piemēram, par bīstamu preci vai kļūdaini noņemtu naudu, var stundām gaidīt rindā.")

# 3 Solution flow --------------------------------------------------------
s = new_slide()
title(s, "Risinājums: modelis piešķir kategoriju un prioritāti",
      "Ziņa automātiski nonāk pareizās komandas rindā, steidzamās rindas augšā")
steps = [("1", "Klienta ziņa", "„Mēģinu apmaksāt ar karti, bet pēc koda ievadīšanas lapa ielādējas bezgalīgi.”"),
         ("2", "TildeOpen-30b + LoRA", "Lokāls modelis, 4 bitu kvantizācija, viens GPU"),
         ("3", "JSON atbilde", '{"kategorija": "tehniska_problēma", "prioritāte": "augsta"}'),
         ("4", "Rinda", "IT atbalsts · rindas augšā")]
for i, (n, h, d) in enumerate(steps):
    x = 0.6 + i * 3.1
    box(s, x, 2.1, 2.8, 2.9)
    badge(s, n, x + 0.3, 2.35)
    text(s, h, x + 0.3, 3.15, 2.3, 0.4, 17, INK, bold=True)
    mono = n == "3"
    text(s, d, x + 0.3, 3.6, 2.3, 1.3, 13 if mono else 14, CARMINE if mono else MUTED,
         font="Courier New" if mono else BODY)
    if i < 3:
        a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 2.83), Inches(3.4), Inches(0.24), Inches(0.3))
        a.fill.solid(); a.fill.fore_color.rgb = GREY_BAR; a.line.fill.background(); a.shadow.inherit = False
text(s, "6 kategorijas", 0.6, 5.35, 3, 0.4, 16, INK, bold=True)
text(s, "sūdzība · jautājums · pasūtījums · atteikums · tehniska_problēma · cits", 0.6, 5.75, 6.4, 0.8, 15, MUTED)
text(s, "3 prioritātes", 7.4, 5.35, 3, 0.4, 16, INK, bold=True)
text(s, [[("augsta", {"bold": True, "color": CARMINE}), (" – jārisina šodien · ", {}), ("vidēja", {"bold": True}),
          (" – vajag rīcību · ", {}), ("zema", {"bold": True}), (" – informācija", {})]], 7.4, 5.75, 5.3, 0.8, 15, MUTED)
notes(s, "Risinājums ir šāds. Ziņa tiek nodota modelim, modelis atgriež JSON ar kategoriju un prioritāti, un sistēma ziņu automātiski ieliek pareizās komandas rindā. "
         "Ir sešas kategorijas: sūdzība, jautājums, pasūtījums, atteikums, tehniska problēma un cits. Un trīs prioritātes: augsta nozīmē, ka jārisina šodien, vidēja nozīmē, ka vajadzīga darbinieka rīcība, bet nav steidzami, un zema ir informatīvas ziņas. "
         "Šajā piemērā klients nevar samaksāt ar karti, tāpēc tā ir tehniska problēma ar augstu prioritāti, un ziņa nonāk IT atbalsta rindas augšā.")

# 4 Why local ------------------------------------------------------------
s = new_slide()
title(s, "Kāpēc lokāls modelis, nevis mākoņa API")
cards = [("§", "GDPR", "Ziņās ir vārdi, adreses, tālruņi, pasūtījumu numuri. Dati paliek uzņēmuma infrastruktūrā un nepamet ES."),
         ("LV", "Latviešu valoda", "TildeOpen ir apmācīts Eiropas valodām. Bāzes modelis jau bez apmācības saprata ziņu nozīmi."),
         ("€", "Kontrole un izmaksas", "CC-BY-4.0 licence ļauj komerciālu lietošanu. Nav maksas par pieprasījumu, versija nemainās bez brīdinājuma."),
         ("✓", "Uzņēmuma noteikumi", "Prioritāte ir atkarīga no iekšējiem noteikumiem. Pielāgošana tos iemāca tieši modelim.")]
for i, (ic, h, d) in enumerate(cards):
    x = 0.6 + (i % 2) * 6.15
    y = 1.65 + (i // 2) * 2.55
    box(s, x, y, 5.95, 2.3)
    badge(s, ic, x + 0.35, y + 0.35, 0.75, size=20 if len(ic) == 1 else 17)
    text(s, h, x + 1.35, y + 0.4, 4.3, 0.45, 20, INK, bold=True)
    text(s, d, x + 1.35, y + 0.95, 4.3, 1.25, 15, MUTED)
notes(s, "Kāpēc lokāls modelis, nevis, piemēram, ChatGPT? Pirmkārt, GDPR. Klientu ziņās ir personas dati, un lokāls modelis apstrādā tos uzņēmuma infrastruktūrā. Nav jānodod dati ārējam apstrādātājam ārpus ES. "
         "Otrkārt, latviešu valoda. TildeOpen ir apmācīts tieši Eiropas valodām, un jau bāzes modelis saprata ziņu nozīmi. "
         "Treškārt, kontrole un izmaksas. Licence ir CC-BY-4.0, nav maksas par katru pieprasījumu, un modelis nemainās bez brīdinājuma. "
         "Un ceturtkārt, prioritāte ir atkarīga no uzņēmuma noteikumiem. Tos var iemācīt modelim ar pielāgošanu, un tieši to es arī darīju.")

# 5 Data ------------------------------------------------------------------
s = new_slide()
title(s, "Dati: 137 sintētiskas ziņas latviešu valodā",
      "Sarakstītas šim projektam, reālu klientu dati netika izmantoti")
rows = [("80", "apmācība", "68 apmācībai + 12 validācijai", CARD, INK),
        ("20", "testa kopa", "novērtēšana pirms un pēc", CARD, INK),
        ("20", "papildu (v2)", "16 steidzamas ziņas + 4 pretpiemēri", CARD, INK),
        ("17", "pārbaudes kopa", "uzrakstīta pirms v2, godīgam salīdzinājumam", ROSE, CARMINE)]
for i, (n, h, d, fill, col) in enumerate(rows):
    y = 1.95 + i * 1.12
    box(s, 0.6, y, 6.0, 0.95, fill)
    text(s, n, 0.85, y + 0.12, 1.2, 0.7, 34, col, bold=True, font=HEAD, anchor=MSO_ANCHOR.MIDDLE)
    text(s, h, 2.1, y + 0.13, 4.3, 0.35, 17, INK, bold=True)
    text(s, d, 2.1, y + 0.5, 4.3, 0.35, 14, MUTED)
text(s, "Kā izskatās dati", 7.2, 1.95, 5.5, 0.4, 18, INK, bold=True)
bullets(s, ["Oficiāls un neformāls tonis, drukas kļūdas, ziņas bez garumzīmēm",
            "Robežgadījumi: „Atsakos no pasūtījuma, trīs nedēļas nekas nav atnācis!” ir atteikums, nevis sūdzība",
            "Kategorijas līdzsvarotas, prioritātes apzināti nē: augsta tikai 16 % apmācības kopā",
            "Validācijas skripts: formāts, marķējumi, dublikāti un pārklāšanās starp failiem"],
        7.2, 2.5, 5.5, 3.9, 15, MUTED)
notes(s, "Dati. Visas ziņas ir sintētiskas, es tās uzrakstīju šim projektam, tāpēc nekādi reāli klientu dati netika izmantoti. "
         "Pamatā ir 80 apmācības ziņas, no kurām 12 atstāju validācijai, un 20 testa ziņas, ko modelis apmācībā neredz. "
         "Vēlāk pievienoju vēl 20 papildu piemērus otrajai versijai un 17 ziņu atsevišķu pārbaudes kopu. Par tām pastāstīšu vēlāk. "
         "Ziņās ir dažāds tonis, drukas kļūdas, ziņas bez garumzīmēm un robežgadījumi starp kategorijām. "
         "Kategorijas ir līdzsvarotas, bet prioritātes ne: steidzamu ziņu ir mazāk, tāpat kā realitātē. Datu pareizību pārbauda skripts.")

# 6 Method ------------------------------------------------------------------
s = new_slide()
title(s, "Metode: QLoRA uz viena 22 GB GPU",
      "Bāzes modelis 4 bitos, apmācīti tikai mazi LoRA adapteri")
facts = [("30,8 mljrd.", "parametru bāzes modelim, 4 bitu NF4: ~17 GB GPU atmiņas"),
         ("117 milj.", "apmācāmo parametru (0,4 %): LoRA rank 16, visi projekcijas slāņi"),
         ("8,6 min", "apmācība: 3 epohas, 27 soļi, Unsloth uz NVIDIA L4, maks. 18,8 GB"),
         ("446 MB", "adapteris, privāts Hugging Face repozitorijs")]
for i, (big, d) in enumerate(facts):
    y = 1.95 + i * 1.18
    text(s, big, 0.6, y, 2.6, 0.55, 26, CARMINE, bold=True, font=HEAD)
    text(s, d, 3.25, y + 0.07, 3.3, 1.0, 15, INK)
s.shapes.add_picture(f"{ROOT}/results/loss_curve.png", Inches(6.85), Inches(1.95), width=Inches(5.85))
text(s, "Zaudējums tiek rēķināts tikai atbildes tokeniem. Validācijas zaudējums nostabilizējas ~0,05 pēc 1. epohas.",
     6.85, 5.45, 5.85, 0.8, 13, MUTED)
notes(s, "Metode ir QLoRA. Bāzes modelis ar 30 miljardiem parametru tiek ielādēts 4 bitu kvantizācijā, un tas aizņem apmēram 17 gigabaitus GPU atmiņas. "
         "Bāzes modeļa svari netiek mainīti. Tiek apmācīti tikai mazi LoRA adapteri, kas ir 117 miljoni parametru jeb 0,4 procenti. "
         "Apmācība notika Google Colab uz NVIDIA L4 ar Unsloth bibliotēku un ilga mazāk nekā 9 minūtes. Gatavais adapteris ir 446 megabaiti, un tas ir privātā Hugging Face repozitorijā. "
         "Grafikā redzams, ka validācijas zaudējums strauji krītas pirmajā epohā un tad paliek stabils, tātad liela pārmācīšanās nav.")

# 7 Results before/after ----------------------------------------------------
s = new_slide()
title(s, "Rezultāti: pielāgotais modelis pārspēj bāzes modeli",
      "Testa kopa, 20 ziņas, bāzes modelis ar un bez 3 piemēriem promptā")
bar_chart(s, 0.6, 1.85, 8.0, 4.85, ["Kategorija", "Prioritāte", "Abi pareizi"],
          [("Bāzes zero-shot", (70, 55, 30)), ("Bāzes 3-shot", (85, 65, 55)), ("Pielāgots (v1)", (100, 80, 80))],
          [GREY_BAR, SLATE_BAR, CARMINE], maxv=110)
box(s, 9.0, 1.95, 3.7, 2.15, ROSE)
text(s, "55 % → 80 %", 9.3, 2.15, 3.2, 0.7, 34, CARMINE, bold=True, font=HEAD)
text(s, "abi pareizi pret labāko bāzes variantu, bez piemēriem promptā", 9.3, 2.9, 3.1, 1.0, 14, INK)
box(s, 9.0, 4.35, 3.7, 2.15)
text(s, "45 s", 9.3, 4.55, 3.2, 0.7, 34, INK, bold=True, font=HEAD)
text(s, "20 ziņām (bāzes 3-shot: 98 s), jo prompts ir īsāks", 9.3, 5.3, 3.1, 1.0, 14, MUTED)
notes(s, "Rezultāti uz 20 testa ziņām. Bāzes modelis bez piemēriem pareizi nosaka kategoriju 70 procentos gadījumu, bet abus laukus kopā tikai 30 procentos. "
         "Ar trim piemēriem promptā tas uzlabojas līdz 55 procentiem. "
         "Pielāgotais modelis bez neviena piemēra promptā kategoriju nosaka visām 20 ziņām pareizi, prioritāti 80 procentos, un abi lauki ir pareizi 80 procentos. "
         "Turklāt tas ir divreiz ātrāks nekā bāzes modelis ar piemēriem, jo prompts ir īsāks. JSON formāts visos variantos bija derīgs.")

# 8 Weak point ----------------------------------------------------------------
s = new_slide()
title(s, "Vājā vieta: steidzamās ziņas tiek novērtētas par zemu",
      "Kategorijas ir pareizas, visas atlikušās kļūdas ir prioritātē")
big = [("2 / 4", "steidzamās ziņas atpazītas testa kopā"), ("16 %", "steidzamo ziņu apmācības kopā")]
for i, (b, l) in enumerate(big):
    y = 1.95 + i * 2.25
    box(s, 0.6, y, 4.0, 2.0, ROSE if i == 0 else CARD)
    text(s, b, 0.9, y + 0.2, 3.5, 0.9, 48, CARMINE, bold=True, font=HEAD)
    text(s, l, 0.9, y + 1.15, 3.5, 0.7, 15, INK)
text(s, "Piemēri, kur modelis teica „vidēja”, nevis „augsta”", 5.1, 1.95, 7.6, 0.4, 17, INK, bold=True)
ex = ["„Kad tiks piegādāts mans pasūtījums? Man tas vajadzīgs līdz rītdienai, jo dodos prom.”",
      "„Mājaslapā nerādās neviena preces bilde, tikai tukši kvadrātiņi visās lapās.”",
      "Demo: „Mēģinu apmaksāt ar karti, bet pēc koda ievadīšanas lapa ielādējas bezgalīgi.”"]
for i, e in enumerate(ex):
    y = 2.5 + i * 1.05
    box(s, 5.1, y, 7.6, 0.85)
    text(s, e, 5.4, y, 7.1, 0.85, 15, INK, italic=True, anchor=MSO_ANCHOR.MIDDLE)
text(s, "Hipotēze: modelim ir par maz steidzamu piemēru. Tāpēc v2 → vairāk steidzamu ziņu apmācībā.",
     5.1, 5.75, 7.6, 0.7, 16, CARMINE, bold=True)
notes(s, "Bet kļūdu analīze parādīja vienu sistemātisku problēmu. Visas atlikušās kļūdas ir prioritātē, un modelis atpazina tikai divas no četrām steidzamajām ziņām. "
         "Piemēram, ziņu, ka pasūtījums vajadzīgs līdz rītdienai, vai to, ka mājaslapā nerādās neviena bilde, modelis novērtēja kā vidēju. Tas pats notika demo ar kartes maksājuma kļūdu. "
         "Biznesā tas ir sliktākais kļūdas veids, jo steidzama ziņa paliek rindā. Mana hipotēze bija, ka apmācībā ir par maz steidzamu piemēru, tikai 16 procenti. Tāpēc izveidoju otro versiju.")

# 9 v2 experiment ----------------------------------------------------------------
s = new_slide()
title(s, "v2 eksperiments: +20 steidzamas ziņas apmācībā",
      "Tie paši hiperparametri, steidzamo ziņu daļa 16 % → 29 %")
bar_chart(s, 0.6, 1.85, 6.0, 4.85, ["Testa kopa (20)", "Pārbaudes kopa (17)"],
          [("v1", (80, 76.5)), ("v2", (85, 64.7))], [SLATE_BAR, CARMINE], maxv=100,
          title_txt="Abi pareizi, %", fmt='General')
text(s, "Testa kopā v2 izskatījās labāks…", 7.1, 2.0, 5.6, 0.45, 18, INK, bold=True)
text(s, "+5 procentpunkti, izlabots termiņš „līdz rītdienai”. Bet papildu piemērus izvēlējos, skatoties tieši uz šīs kopas kļūdām.",
     7.1, 2.5, 5.6, 1.2, 15, MUTED)
text(s, "…bet uz jaunām ziņām ir sliktāks", 7.1, 3.85, 5.6, 0.45, 18, CARMINE, bold=True)
bullets(s, ["Abi palaiž garām tās pašas 3 no 6 steidzamajām ziņām",
            "v2 mierīgas „vidēja” ziņas novērtē kā „zema”",
            "Kategorija 100 % → 94 %"], 7.1, 4.4, 5.6, 2.0, 15, INK)
notes(s, "Otrajā versijā pievienoju 20 papildu piemērus, galvenokārt steidzamas ziņas, un dažus pretpiemērus. Visi pārējie iestatījumi palika tādi paši. "
         "Uz testa kopas v2 izskatījās labāks: plus pieci procentpunkti, un izlabota kļūda ar termiņu līdz rītdienai. "
         "Bet te ir problēma: papildu piemērus es izvēlējos, skatoties tieši uz šīs testa kopas kļūdām. Tāpēc testa kopa vairs nav godīgs mērs. "
         "Tāpēc jau pirms v2 apmācības uzrakstīju atsevišķu pārbaudes kopu ar 17 jaunām ziņām. Uz tās v2 bija sliktāks: 65 procenti pret 76,5. "
         "Abas versijas palaida garām tās pašas trīs steidzamās ziņas, un v2 papildus sāka mierīgas ziņas novērtēt kā zemas prioritātes.")

# 10 Lesson & decision --------------------------------------------------------------
s = new_slide()
title(s, "Lēmums: izmantojam v1")
box(s, 0.6, 2.1, 5.9, 3.0, ROSE)
badge(s, "!", 0.95, 2.4, 0.75, size=24)
text(s, "Galvenā mācība", 1.95, 2.55, 4.3, 0.5, 20, CARMINE, bold=True)
text(s, "Ja dati tiek izvēlēti pēc testa kopas kļūdām, testa kopa vairs nemēra vispārināšanu. "
        "Tikai neatkarīga pārbaudes kopa, uzrakstīta pirms apmācības, parādīja, ka v2 iemācījās konkrētus vārdus, nevis steidzamību.",
     0.95, 3.35, 5.25, 1.7, 17, INK)
text(s, "Bez atsevišķās pārbaudes kopas es būtu izvēlējusies v2.", 0.6, 5.45, 5.9, 0.8, 17, CARMINE, bold=True)
cols = [("Bāzes 3-shot", "100 / 60", "atpazīst visas steidzamās, bet daudz viltus trauksmju"),
        ("v1", "50 / 100", "ja saka „augsta”, vienmēr pareizi; abi pareizi 76,5 %"),
        ("v2", "50 / 100", "tas pats atsaukums, bet jaunas kļūdas; abi pareizi 64,7 %")]
text(s, "Steidzamās ziņas pārbaudes kopā: atsaukums / precizitāte, %", 6.9, 1.6, 5.8, 0.4, 15, MUTED)
for i, (h, v, d) in enumerate(cols):
    y = 2.1 + i * 1.5
    box(s, 6.9, y, 5.8, 1.3, CARD)
    text(s, h, 7.2, y + 0.18, 1.9, 0.4, 17, CARMINE if h == "v1" else INK, bold=True)
    text(s, v, 7.2, y + 0.6, 1.9, 0.5, 20, CARMINE if h == "v1" else INK, bold=True, font=HEAD)
    text(s, d, 9.2, y + 0.15, 3.3, 1.0, 14, MUTED, anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Mans lēmums ir izmantot pirmo versiju. Tā ir labākā abās neatkarīgajās kopās, un, ja tā saka, ka ziņa ir steidzama, tas vienmēr ir pareizi. "
         "Bāzes modelis ar piemēriem ir pretējā galējība: tas atzīmē visas steidzamās ziņas, bet arī daudzas mierīgas, tāpēc steidzamības atzīme zaudē nozīmi. "
         "Galvenā mācība man bija par novērtēšanu. Ja dati tiek izvēlēti pēc testa kopas kļūdām, testa kopa vairs nemēra, kā modelis darbojas uz jaunām ziņām. "
         "Starpība ir tikai dažas ziņas, tāpēc tā nav statistiski droša. Bet v2 nebija labāks nevienā metrikā, un bez atsevišķās pārbaudes kopas es būtu izvēlējusies sliktāko versiju.")

# 11 Demo -----------------------------------------------------------------------
s = new_slide()
title(s, "Demo: Gradio saskarne", "Adapteris tiek ielādēts no Hugging Face uz Colab GPU")
routing = [("sūdzība", "Klientu apkalpošana"), ("jautājums", "Klientu apkalpošana (FAQ)"),
           ("pasūtījums", "Pasūtījumu nodaļa"), ("atteikums", "Atgriešana un atteikumi"),
           ("tehniska_problēma", "IT atbalsts"), ("cits", "Vispārējā pastkaste")]
text(s, "Kategorija → rinda", 0.6, 1.95, 5.6, 0.4, 18, INK, bold=True)
for i, (k, v) in enumerate(routing):
    y = 2.5 + i * 0.68
    box(s, 0.6, y, 5.6, 0.56, CARD)
    text(s, k, 0.85, y, 2.4, 0.56, 15, CARMINE, font="Courier New", anchor=MSO_ANCHOR.MIDDLE)
    text(s, v, 3.3, y, 2.8, 0.56, 15, INK, anchor=MSO_ANCHOR.MIDDLE)
text(s, "Ko rāda demo", 6.9, 1.95, 5.8, 0.4, 18, INK, bold=True)
bullets(s, ["Ievada jaunu ziņu latviešu valodā",
            "Modelis atgriež JSON ar kategoriju un prioritāti",
            "Parāda ieteicamo rindu katrai kategorijai",
            "Salīdzinājumam: bāzes modelis uz tās pašas ziņas",
            "~4 s ziņai ar standarta transformers + peft"],
        6.9, 2.5, 5.8, 2.9, 16, INK)
box(s, 6.9, 5.35, 5.8, 1.15, ROSE)
text(s, [[("Palaišana: ", {"bold": True, "color": CARMINE}), ("03_demo.ipynb uz Colab GPU (v1 adapteris). Modeļa ielāde ~4–6 min, tāpēc palaid pirms ieraksta.", {})]],
     7.2, 5.35, 5.3, 1.15, 14, INK, anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Tagad parādīšu demo. Šī ir Gradio saskarne, kas darbojas Google Colab uz GPU. Modelis tiek ielādēts no Hugging Face kopā ar manu adapteri. "
         "[Pārslēdzies uz demo.] Ievadīšu ziņu, piemēram: Mēģinu apmaksāt ar karti, bet pēc koda ievadīšanas lapa ielādējas bezgalīgi. "
         "Modelis atgriež kategoriju tehniska problēma, un sistēma parāda, ka ziņa jānosūta IT atbalstam. "
         "Pamēģināsim vēl vienu: Lūdzu, vairs nesūtiet man savus e-pasta jaunumus. Tas ir atteikums ar zemu prioritāti. "
         "Vienas ziņas apstrāde aizņem apmēram četras sekundes.")

# 12 Value & risks -------------------------------------------------------------------
s = new_slide()
title(s, "Biznesa vērtība un riski")
text(s, "Vērtība", 0.6, 1.5, 5.8, 0.45, 20, INK, bold=True)
box(s, 0.6, 2.05, 5.8, 1.4, ROSE)
text(s, "~2 h", 0.9, 2.2, 2.4, 0.8, 44, CARMINE, bold=True, font=HEAD)
text(s, "darba dienā, ja cilvēks tikai pārbauda gatavu ieteikumu (puse no 4,2 h)", 3.0, 2.3, 3.2, 1.1, 15, INK)
bullets(s, ["Steidzama ziņa pamanīta minūtēs, nevis kad pienāk tās kārta",
            "500 ziņas ≈ 19–37 min GPU laika uz viena L4",
            "Kategorija 100 % abās neatkarīgajās kopās"], 0.6, 3.8, 5.8, 2.3, 15, INK)
text(s, "Riski un mazināšana", 6.9, 1.5, 5.8, 0.45, 20, INK, bold=True)
risks = [("Steidzamas ziņas palaistas garām", "cilvēks pārskata visas „vidēja” ziņas; atslēgvārdu noteikums"),
         ("Sintētiski dati", "pirms ieviešanas: simtiem reālu anonimizētu ziņu"),
         ("Citas valodas, vairākas tēmas", "krievu un angļu ziņas nav pārbaudītas"),
         ("GPU izmaksas", "~17 GB atmiņas; ziņas apstrādāt partijās")]
for i, (h, d) in enumerate(risks):
    y = 2.05 + i * 1.12
    box(s, 6.9, y, 5.8, 0.98, CARD)
    text(s, h, 7.2, y + 0.12, 5.3, 0.35, 15, INK, bold=True)
    text(s, d, 7.2, y + 0.5, 5.3, 0.4, 14, MUTED)
notes(s, "Biznesa vērtība. Ja darbinieks tikai pārbauda modeļa ieteikumu, nevis šķiro no nulles, ietaupījums varētu būt ap divām stundām darba dienā. Atkal, tas ir pieņēmums. "
         "Bet svarīgākais ir tas, ka steidzama ziņa tiek pamanīta uzreiz. "
         "Riski. Galvenais ir tas, ka modelis var palaist garām steidzamu ziņu. Tāpēc modelis ir ieteikums, nevis gala lēmums: cilvēks pārskata vidējas prioritātes ziņas, un vienkāršs atslēgvārdu noteikums var paaugstināt prioritāti. "
         "Dati ir sintētiski, tāpēc pirms ieviešanas modelis jāpārbauda uz reālām anonimizētām ziņām. Citas valodas nav pārbaudītas. Un 30 miljardu parametru modelim vajag GPU ar apmēram 17 gigabaitiem atmiņas.")

# 13 Conclusions -----------------------------------------------------------------
s = new_slide(dark=True)
text(s, "Secinājumi", 0.8, 0.6, 11, 0.9, 38, WHITE, bold=True, font=HEAD)
concl = [("1", "QLoRA strādā uz viena GPU", "30 mljrd. parametru modelis pielāgots 9 minūtēs ar 68 piemēriem"),
         ("2", "Pielāgošana pārspēj piemērus promptā", "abi pareizi 55 % → 80 %, kategorija 100 %, divreiz ātrāk"),
         ("3", "Godīgs novērtējums ir svarīgāks par skaitli", "atsevišķā pārbaudes kopa atklāja, ka v2 nav labāks")]
for i, (n, h, d) in enumerate(concl):
    y = 1.8 + i * 1.25
    badge(s, n, 0.8, y + 0.05, 0.7, fill=CARMINE, size=20)
    text(s, h, 1.8, y, 10.5, 0.45, 20, WHITE, bold=True)
    text(s, d, 1.8, y + 0.5, 10.5, 0.45, 16, RGBColor(0xC9, 0xCF, 0xD8))
text(s, "Nākamie soļi", 0.8, 5.65, 4, 0.4, 16, RGBColor(0xF2, 0xC6, 0xCA), bold=True)
text(s, "Reāli anonimizēti dati · slieksnis „augsta” varbūtībai · krusteniskā validācija",
     0.8, 6.1, 11.5, 0.5, 16, WHITE)
notes(s, "Noslēgumā trīs secinājumi. Pirmkārt, ar QLoRA 30 miljardu parametru modeli var pielāgot uz viena GPU mazāk nekā 10 minūtēs ar nepilniem 70 piemēriem. "
         "Otrkārt, pielāgošana dod vairāk nekā piemēri promptā: abi lauki pareizi 80 procentos, nevis 55, un divreiz ātrāk. "
         "Treškārt, godīgs novērtējums ir svarīgāks par skaistu skaitli. Neatkarīgā pārbaudes kopa parādīja, ka mans uzlabojums patiesībā nebija uzlabojums. "
         "Nākamie soļi būtu reāli anonimizēti dati, slieksnis steidzamības varbūtībai, lai apzināti noķertu vairāk steidzamo ziņu, un krusteniskā validācija. Paldies par uzmanību!")

assert count[0] == TOTAL, count[0]
prs.save(OUT)
with open(OUT.replace(".pptx", "_notes.txt"), "w", encoding="utf-8") as f:
    for i, n in enumerate(NOTES, 1):
        f.write(f"--- {i}\n{n}\n")
print("saved", OUT)
