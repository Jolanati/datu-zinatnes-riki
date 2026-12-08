"""Builds prezentacija.pptx (10 slides, speaker notes) and runas_teksts.md.

Usage: python make_deck.py   (run from any folder; writes next to this file)
"""
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
OUT = HERE / "prezentacija.pptx"

DARK = RGBColor(0x1B, 0x24, 0x30)
DARK_CARD = RGBColor(0x2A, 0x35, 0x44)
INK = RGBColor(0x26, 0x2F, 0x3B)
MUTED = RGBColor(0x5F, 0x68, 0x75)
SOFT = RGBColor(0xC9, 0xCF, 0xD8)
CARMINE = RGBColor(0x9E, 0x30, 0x39)
ROSE = RGBColor(0xF7, 0xE9, 0xEA)
CARD = RGBColor(0xF2, 0xF4, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN = RGBColor(0x06, 0x76, 0x47)
GREEN_BG = RGBColor(0xEC, 0xFD, 0xF3)
GREY_BAR = RGBColor(0xA8, 0xAD, 0xB4)
GRID = RGBColor(0xE3, 0xE6, 0xEA)
HEAD = "Cambria"
BODY = "Calibri"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
TOTAL = 10
count = [0]
NOTES = []


def nbsp(t):
    return t.replace(" %", " %")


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
            r.text = nbsp(rt)
            f = r.font
            f.name = ro.get("font", font)
            f.size = Pt(ro.get("size", size))
            f.bold = ro.get("bold", bold)
            f.italic = ro.get("italic", italic)
            f.color.rgb = ro.get("color", color)
        if i < len(lines) - 1:
            p.space_after = Pt(8)
    return tb


def new_slide(dark=False):
    s = prs.slides.add_slide(BLANK)
    count[0] += 1
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = DARK if dark else WHITE
    if not dark:
        text(s, f"{count[0]} / {TOTAL}", 11.9, 6.95, 0.9, 0.3, 11, MUTED, align=PP_ALIGN.RIGHT)
        text(s, "TildeOpen 8B + QLoRA · IT atbalsta pieteikumu triāža", 0.6, 6.95, 7, 0.3, 11, MUTED)
    return s


def title(s, t, sub=None):
    text(s, t, 0.6, 0.45, 12.1, 0.8, 34, DARK, bold=True, font=HEAD)
    if sub:
        text(s, sub, 0.6, 1.25, 12.1, 0.5, 17, MUTED)


def box(s, x, y, w, h, fill=CARD):
    shp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    shp.shadow.inherit = False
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
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(Emu(Inches(0.28))))
        pPr.set("indent", str(-Emu(Inches(0.28))))
        pPr.append(pPr.makeelement(qn("a:buChar"), {"char": "•"}))
        p.space_after = Pt(after)
        runs = it if isinstance(it, list) else [(it, {})]
        for rt, ro in runs:
            r = p.add_run()
            r.text = nbsp(rt)
            r.font.name = BODY
            r.font.size = Pt(size)
            r.font.bold = ro.get("bold", False)
            r.font.color.rgb = ro.get("color", color)
    return tb


def arrow(s, x, y, w=0.24, h=0.3):
    a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    a.fill.solid()
    a.fill.fore_color.rgb = GREY_BAR
    a.line.fill.background()
    a.shadow.inherit = False


def style_chart(ch, maxv=None, legend=True):
    ch.font.name = BODY
    ch.font.size = Pt(12)
    ch.font.color.rgb = MUTED
    ch.has_title = False
    ch.has_legend = legend
    if legend:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(12)
    va = ch.value_axis
    if maxv is not None:
        va.maximum_scale = maxv
    va.minimum_scale = 0
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = GRID
    va.format.line.fill.background()
    va.tick_labels.font.size = Pt(11)
    ca = ch.category_axis
    ca.format.line.color.rgb = RGBColor(0xC9, 0xCE, 0xD4)
    ca.tick_labels.font.size = Pt(12)
    ca.tick_labels.font.color.rgb = INK


def column_chart(s, x, y, w, h, cats, series, colors, maxv=100, legend=True):
    cd = CategoryChartData()
    cd.categories = cats
    for name, vals in series:
        cd.add_series(name, vals)
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd).chart
    style_chart(ch, maxv, legend)
    plot = ch.plots[0]
    plot.gap_width = 70
    plot.overlap = -8
    for ser, col in zip(plot.series, colors):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = col
        ser.data_labels.show_value = True
        ser.data_labels.number_format = "0"
        ser.data_labels.number_format_is_linked = False
        ser.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
        ser.data_labels.font.size = Pt(12)
        ser.data_labels.font.color.rgb = INK
    return ch


def notes(s, t):
    s.notes_slide.notes_text_frame.text = t
    NOTES.append(t)


# ---------------------------------------------------------------- 1. Titulslaids
s = new_slide(dark=True)
text(s, "RSU · Datu zinātnes rīki · noslēguma projekts (B iespēja)", 0.8, 1.1, 11.5, 0.4, 16, SOFT)
text(s, "IT atbalsta pieteikumu triāža ar lokālu Tildes valodas modeli", 0.8, 1.8, 11.2, 1.9, 44, WHITE, bold=True, font=HEAD)
text(s, "TildeOpen 8B, pielāgots ar QLoRA uz bezmaksas Google Colab T4 GPU", 0.8, 3.95, 11.0, 0.5, 20, RGBColor(0xE6, 0xE9, 0xEE))
box(s, 0.8, 4.85, 7.9, 0.85, DARK_CARD)
text(s, '{"kategorija": "drošība", "prioritāte": "P1"}', 1.05, 4.85, 7.5, 0.85, 18, RGBColor(0xF2, 0xC6, 0xCA),
     font="Courier New", anchor=MSO_ANCHOR.MIDDLE)
text(s, "2026", 0.8, 6.55, 3, 0.4, 14, SOFT)
notes(s, "Labdien! Mans noslēguma projekts ir B iespēja: lokāla valodas modeļa pielāgošana konkrētam biznesa uzdevumam. "
         "Es pielāgoju Tildes atvērto latviešu valodas modeli TildeOpen, lai tas automātiski šķirotu IT atbalsta pieteikumus: "
         "katram pieteikumam noteiktu kategoriju, tas ir, kurai komandai to nodot, un prioritāti, tas ir, cik ātri jāreaģē. "
         "Viss darbojas uz bezmaksas Google Colab GPU. Prezentācijā parādīšu problēmu, datus, ceļu līdz modelim, rezultātus pirms un pēc apmācības un demo.")

# ---------------------------------------------------------------- 2. Problēma
s = new_slide()
title(s, "Problēma: kritisks pieteikums gaida rindā",
      "IT atbalsta dienests organizācijai ar ~1000 darbiniekiem; pieteikumi latviešu valodā e-pastā un portālā")
for i, (big, lab, sub) in enumerate([
    ("~150", "pieteikumu dienā", "pieņēmums šāda izmēra organizācijai"),
    ("~1 min", "katra pieteikuma šķirošana", "izlasīt, noteikt kategoriju un prioritāti, pārsūtīt"),
    ("≈2,5 h", "dispečera darbs dienā", "150 × 1 min, tikai šķirošanai"),
]):
    x = 0.6 + i * 4.1
    box(s, x, 2.0, 3.8, 2.4)
    text(s, big, x + 0.35, 2.2, 3.2, 1.0, 54, CARMINE, bold=True, font=HEAD)
    text(s, lab, x + 0.35, 3.3, 3.2, 0.4, 18, INK, bold=True)
    text(s, sub, x + 0.35, 3.72, 3.2, 0.6, 14, MUTED)
box(s, 0.6, 4.75, 12.1, 1.55, ROSE)
text(s, "Galvenais risks nav laiks, bet ātrums", 0.95, 4.95, 11.4, 0.4, 18, CARMINE, bold=True)
text(s, "Aktīvs drošības incidents vai visai nodaļai nestrādājoša sistēma var gaidīt rindā starp jautājumiem par jaunu peli, "
        "un nepareizi novirzīts pieteikums zaudē laiku, līdz atgriežas pie dispečera.", 0.95, 5.4, 11.4, 0.85, 16, INK)
notes(s, "Iedomāsimies IT atbalsta dienestu organizācijā ar apmēram tūkstoš darbiniekiem. Pieteikumi pienāk e-pastā vai portālā latviešu valodā. "
         "Dispečers katru pieteikumu izlasa, nosaka, par ko tas ir un cik steidzams, un nodod atbildīgajai komandai. "
         "Ja pieņemam 150 pieteikumus dienā un minūti katram, tās ir divarpus stundas darba dienā tikai šķirošanai. Šie skaitļi ir pieņēmumi. "
         "Bet vēl svarīgāks ir ātrums: aktīvs drošības incidents var gaidīt rindā starp jautājumiem par jaunu peli.")

# ---------------------------------------------------------------- 3. Risinājums
s = new_slide()
title(s, "Risinājums: modelis piešķir kategoriju un prioritāti",
      "Sistēma pēc kategorijas izvēlas komandu, pēc prioritātes reakcijas laiku; dispečers pārbauda ieteikumu")
steps = [("1", "Pieteikums", "„Saņēmu e-pastu no 'bankas', uzklikšķināju un ievadīju darba paroli…”", False),
         ("2", "TildeOpen 8B + LoRA", "lokāls modelis, 4 biti, bezmaksas T4 GPU", False),
         ("3", "JSON atbilde", '{"kategorija": "drošība",\n"prioritāte": "P1"}', True),
         ("4", "Rinda", "Drošības incidentu komanda · reakcija 15 minūtēs", False)]
for i, (n, h, d, mono) in enumerate(steps):
    x = 0.6 + i * 3.1
    box(s, x, 2.0, 2.8, 2.9)
    badge(s, n, x + 0.3, 2.25)
    text(s, h, x + 0.3, 3.05, 2.3, 0.4, 17, INK, bold=True)
    text(s, d, x + 0.3, 3.5, 2.3, 1.3, 13 if mono else 14, CARMINE if mono else MUTED, font="Courier New" if mono else BODY)
    if i < 3:
        arrow(s, x + 2.83, 3.3)
text(s, "7 kategorijas", 0.6, 5.25, 4, 0.4, 16, INK, bold=True)
text(s, "piekļuve · aparatūra · programmatūra · tīkls · e-pasts · drošība · pieprasījums", 0.6, 5.65, 6.5, 0.8, 15, MUTED)
text(s, "4 prioritātes (ITIL)", 7.4, 5.25, 4, 0.4, 16, INK, bold=True)
text(s, [[("P1", {"bold": True, "color": CARMINE}), (" kritiska · ", {}), ("P2", {"bold": True}), (" augsta · ", {}),
          ("P3", {"bold": True}), (" vidēja · ", {}), ("P4", {"bold": True}), (" zema", {})]], 7.4, 5.65, 5.3, 0.8, 15, MUTED)
notes(s, "Risinājums ir šāds. Pieteikums tiek nodots modelim, modelis atgriež JSON ar kategoriju un prioritāti, "
         "un sistēma pēc kategorijas izvēlas komandu, bet pēc prioritātes reakcijas laiku. "
         "Ir septiņas kategorijas, no piekļuves līdz pieprasījumiem, un četras prioritātes pēc ITIL principa: ietekme reiz steidzamība. "
         "Šajā piemērā darbinieks ievadījis paroli krāpnieciskā lapā, tātad tas ir aktīvs drošības incidents ar augstāko prioritāti, "
         "un pieteikums nonāk pie drošības komandas ar reakciju piecpadsmit minūtēs. Modelis ir ieteikums: dispečers to pārbauda.")

# ---------------------------------------------------------------- 4. Kāpēc lokāls
s = new_slide()
title(s, "Kāpēc lokāls modelis, nevis mākoņa AI")
for i, (ic, h, d) in enumerate([
    ("§", "Konfidencialitāte un GDPR", "Pieteikumos ir sistēmu nosaukumi, darbinieku vārdi, klientu dati, pat paroles. Lokāls modelis tos apstrādā organizācijas infrastruktūrā."),
    ("LV", "Latviešu valoda", "TildeOpen ir apmācīts Eiropas valodām: latviešu valodas perplexity ir tikpat zema kā angļu, vācu un čehu."),
    ("✓", "Organizācijas noteikumi", "Kas ir P1, nosaka organizācija. Pielāgošana tos iemāca modelim; piemēri promptā to nespēja."),
    ("€", "Izmaksas un kontrole", "Atvērta licence CC-BY-4.0, nav maksas par pieprasījumu, modelis nemainās bez brīdinājuma. Pietiek ar 15 GB GPU."),
]):
    x = 0.6 + (i % 2) * 6.15
    y = 1.6 + (i // 2) * 2.55
    box(s, x, y, 5.95, 2.3)
    badge(s, ic, x + 0.35, y + 0.35, 0.75, size=20 if len(ic) == 1 else 17)
    text(s, h, x + 1.35, y + 0.4, 4.3, 0.45, 20, INK, bold=True)
    text(s, d, x + 1.35, y + 0.95, 4.3, 1.3, 15, MUTED)
notes(s, "Kāpēc lokāls modelis, nevis, piemēram, ChatGPT? Pirmkārt, konfidencialitāte: IT pieteikumos ir iekšējā informācija, "
         "sistēmu nosaukumi, darbinieku vārdi un reizēm pat paroles. Tos nedrīkst sūtīt ārējam pakalpojumam. "
         "Otrkārt, latviešu valoda: Tildes modelis ir veidots Eiropas valodām, un es izmērīju, ka latviešu tekstu tas saprot tikpat labi kā angļu. "
         "Treškārt, prioritāti nosaka organizācijas noteikumi, un tos var iemācīt tikai ar pielāgošanu. "
         "Un ceturtkārt, atvērta licence un nekādas maksas par katru pieprasījumu.")

# ---------------------------------------------------------------- 5. Dati
s = new_slide()
title(s, "Dati: 340 sintētiski IT pieteikumi latviešu valodā",
      "Ģenerēja MI asistents pēc maniem marķēšanas noteikumiem; reālu organizāciju dati netika izmantoti")
for i, (n, h, d, fill, col) in enumerate([
    ("210", "train", "modelis mācās no šiem piemēriem", CARD, INK),
    ("30", "validation", "zaudējuma mērīšana apmācības laikā", CARD, INK),
    ("50", "test", "novērtēšana pirms un pēc, kļūdu analīze", CARD, INK),
    ("50", "holdout", "galīgais novērtējums, izmantots vienu reizi", ROSE, CARMINE),
]):
    y = 1.95 + i * 1.12
    box(s, 0.6, y, 5.6, 0.95, fill)
    text(s, n, 0.85, y, 1.2, 0.95, 32, col, bold=True, font=HEAD, anchor=MSO_ANCHOR.MIDDLE)
    text(s, h, 2.1, y + 0.13, 3.9, 0.35, 17, INK, bold=True)
    text(s, d, 2.1, y + 0.5, 3.9, 0.35, 14, MUTED)
text(s, "Prioritātes train kopā: kritisku ir apzināti maz", 6.8, 1.95, 5.9, 0.4, 16, INK, bold=True)
ch = column_chart(s, 6.7, 2.35, 6.0, 2.85, ["P1 kritiska", "P2 augsta", "P3 vidēja", "P4 zema"],
                  [("pieteikumi", (27, 54, 70, 59))], [CARMINE], maxv=80, legend=False)
ch.plots[0].series[0].points[0].format.fill.solid()
bullets(s, ["7 kategorijas, 30 katrā train kopā; 9 robežgadījumu noteikumi",
            "Grūtības: IT žargons („VPN nekonektējas”), bez garumzīmēm, ietekme no konteksta („visam stāvam”)",
            "Validācijas skripts: formāts, dublikāti, tuvi dublikāti starp kopām"], 6.8, 5.3, 5.9, 1.5, 14, MUTED, after=4)
notes(s, "Dati. Reālu IT pieteikumu latviešu valodā publiski nav, tāpēc es izveidoju sintētisku datu kopu: "
         "noteikumus, kategorijas un prioritātes noteicu es, bet pašus pieteikumus pēc šiem noteikumiem ģenerēja MI asistents, un es tos pārskatīju. "
         "Kopā ir 340 pieteikumi: 210 apmācībai, 30 validācijai, 50 testam un 50 atsevišķai holdout kopai, kuru izmantoju tikai vienu reizi pašās beigās. "
         "Kritisku pieteikumu ir apzināti maz, tāpat kā realitātē. Lai dati nebūtu pārāk vienkārši, tajos ir IT žargons, "
         "teksti bez garumzīmēm un situācijas, kur ietekme jāsaprot no konteksta.")

# ---------------------------------------------------------------- 6. Ceļš līdz modelim
s = new_slide()
title(s, "Ceļš līdz modelim: no 30B uz Tildes 8B",
      "Pasniedzējs neatļāva maksas GPU, tāpēc viss jādara uz bezmaksas Colab T4 ar 15 GB atmiņas")
path = [("1", "TildeOpen-30b uz maksas L4", "strādāja (80 % pareizi), bet maksas GPU nav atļauts", CARD, MUTED, "✗"),
        ("2", "30B uz bezmaksas T4, 4 biti", "17 GB > 15 GB: neietilpst atmiņā", CARD, MUTED, "✗"),
        ("3", "30B, saspiests līdz 2 bitiem", "ietilpst, bet perplexity 143 un NaN: modelis „salūzis”", CARD, MUTED, "✗"),
        ("4", "Tildes saspiestais TildeOpen 8B", "4,9 GB, latviešu valodu saprot labi, apmācība stabila", GREEN_BG, GREEN, "✓")]
for i, (n, h, d, fill, col, mark) in enumerate(path):
    x = 0.6 + i * 3.1
    box(s, x, 2.0, 2.8, 3.0, fill)
    badge(s, n, x + 0.3, 2.25, fill=GREEN if mark == "✓" else CARMINE)
    text(s, mark, x + 2.05, 2.2, 0.5, 0.6, 26, col, bold=True, align=PP_ALIGN.RIGHT)
    text(s, h, x + 0.3, 3.05, 2.3, 0.8, 17, INK, bold=True)
    text(s, d, x + 0.3, 3.85, 2.3, 1.1, 14, MUTED)
    if i < 3:
        arrow(s, x + 2.83, 3.35)
box(s, 0.6, 5.35, 12.1, 1.2, ROSE)
text(s, [[("Mācība: ", {"bold": True, "color": CARMINE}),
          ("uzdevums prasa „Tildes atvērtā koda modeli”, nevis konkrēti 30B. Visi neveiksmīgie mēģinājumi ar mērījumiem ir dokumentēti logā (UZDEVUMA_IZPILDE.md).", {})]],
     0.95, 5.35, 11.4, 1.2, 16, INK, anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Šis bija interesantākais projekta posms. Sākumā es apmācīju lielāko Tildes modeli ar 30 miljardiem parametru uz maksas GPU, un tas strādāja. "
         "Bet pasniedzējs maksas GPU neatļāva, tāpēc bija jāstrādā ar bezmaksas T4, kam ir 15 gigabaiti atmiņas. "
         "30B modelis pat saspiests līdz četriem bitiem aizņem 17 gigabaitus, tātad neietilpst. Saspiežot līdz diviem bitiem, tas ietilpa, "
         "bet zaudēja kvalitāti un aprēķinos radās NaN vērtības. Tad atradu Tildes pašas saspiestu 8 miljardu parametru versiju: "
         "tā aizņem nepilnus 5 gigabaitus un latviešu valodu saprot labi. Visi mēģinājumi ar mērījumiem ir dokumentēti logā.")

# ---------------------------------------------------------------- 7. Apmācība
s = new_slide()
title(s, "Apmācība: QLoRA uz bezmaksas T4",
      "Bāzes modelis 4 bitos paliek nemainīts; mācās tikai mazi LoRA adapteri")
for i, (big, d) in enumerate([("6,4 min", "apmācība: 210 piemēri × 3 epohas, 81 solis, Unsloth"),
                              ("0,74 %", "apmācāmo parametru (61 milj. no 8,2 mljrd.), LoRA r = 16"),
                              ("10,1 GB", "maksimālā GPU atmiņa no 15 GB"),
                              ("233 MB", "adapteris, privātā Hugging Face repozitorijā")]):
    y = 1.95 + i * 1.18
    text(s, big, 0.6, y, 2.5, 0.55, 26, CARMINE, bold=True, font=HEAD)
    text(s, d, 3.15, y + 0.07, 3.3, 1.0, 15, INK)
cd = CategoryChartData()
cd.categories = ["9", "18", "27", "36", "45", "54", "63", "72", "81"]
cd.add_series("train loss", (0.158, 0.104, 0.134, 0.060, 0.029, 0.012, 0.020, 0.013, 0.014))
cd.add_series("validation loss", (0.148, 0.114, 0.103, 0.067, 0.082, 0.069, 0.059, 0.057, 0.054))
ch = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(6.8), Inches(1.85), Inches(5.9), Inches(3.8), cd).chart
style_chart(ch, maxv=0.18)
ch.value_axis.tick_labels.number_format = "0.00"
ch.value_axis.tick_labels.number_format_is_linked = False
for ser, col in zip(ch.plots[0].series, (RGBColor(0x25, 0x6A, 0xBF), CARMINE)):
    ser.format.line.color.rgb = col
    ser.format.line.width = Pt(2.25)
    ser.smooth = False
    ser.marker.format.fill.solid()
    ser.marker.format.fill.fore_color.rgb = col
    ser.marker.format.line.color.rgb = col
text(s, "Zaudējums (loss) pa apmācības soļiem: abas līknes krīt; validation 0,148 → 0,054", 6.8, 5.7, 5.9, 0.6, 13, MUTED)
notes(s, "Metode ir QLoRA. Bāzes modelis tiek ielādēts četros bitos un netiek mainīts; tam pievieno mazus LoRA adapterus, "
         "un mācās tikai tie: 61 miljons parametru jeb 0,74 procenti no modeļa. Modelis mācās tikai atbildi, nevis atkārtot pieteikumu. "
         "Apmācība ar Unsloth uz bezmaksas T4 ilga tikai 6,4 minūtes un aizņēma 10 gigabaitus atmiņas. "
         "Grafikā redzams, ka zaudējums krīt gan apmācības, gan validācijas datos, ko modelis neredz, tātad tas mācās noteikumus, nevis tikai iegaumē piemērus. "
         "Gatavais adapteris ir 233 megabaiti un glabājas privātā Hugging Face repozitorijā.")

# ---------------------------------------------------------------- 8. Rezultāts
s = new_slide()
title(s, "Rezultāts: pareizi divreiz biežāk nekā pirms apmācības",
      "Holdout kopa: 50 pieteikumi, ko modelis neredzēja un kas netika izmantoti nevienā lēmumā")
column_chart(s, 0.6, 1.85, 8.0, 4.85, ["Kategorija", "Prioritāte", "Abi pareizi", "P1 precizitāte"],
             [("pirms: bāzes modelis + 4 piemēri promptā", (58, 52, 28, 37)),
              ("pēc: pielāgotais modelis, bez piemēriem", (84, 80, 64, 78))],
             [GREY_BAR, CARMINE], maxv=100)
box(s, 9.0, 1.95, 3.7, 2.15, ROSE)
text(s, "28 % → 64 %", 9.3, 2.15, 3.2, 0.7, 34, CARMINE, bold=True, font=HEAD)
text(s, "gan kategorija, gan prioritāte pareiza (testa kopā 22 % → 70 %)", 9.3, 2.9, 3.1, 1.0, 14, INK)
box(s, 9.0, 4.35, 3.7, 2.15)
text(s, "7 no 7", 9.3, 4.55, 3.2, 0.7, 34, INK, bold=True, font=HEAD)
text(s, "kritiskie (P1) atpazīti; P1 piešķirts 9 pieteikumiem, nevis 19", 9.3, 5.3, 3.1, 1.0, 14, MUTED)
notes(s, "Rezultāti uz holdout kopas, ko modelis nekad neredzēja. Bāzes modelis bez piemēriem vispār nesaprata uzdevumu, nulle procentu. "
         "Ar četriem piemēriem promptā tas sasniedza 28 procentus, bet kopēja pirmo piemēru: gandrīz katram otrajam pieteikumam lika drošība un P1. "
         "Pielāgotais modelis bez neviena piemēra sasniedz 64 procentus, kad gan kategorija, gan prioritāte ir pareiza, tātad divreiz vairāk, "
         "un visi septiņi kritiskie pieteikumi ir atpazīti ar daudz mazāk viltus trauksmēm. "
         "Tagad parādīšu, kā tas izskatās demo. [Pārslēdzies uz Gradio demo.]")

# ---------------------------------------------------------------- 9. Kļūdas un riski
s = new_slide()
title(s, "Kur modelis kļūdās un kā mazināt risku")
text(s, "Biežākās kļūdas (testa kopa, 15 no 50)", 0.6, 1.5, 6.0, 0.45, 18, INK, bold=True)
for i, (h, d) in enumerate([
    ("pieprasījums → piekļuve (4 no 8)", "„…vajag viesa kontu ar lasīšanas piekļuvi arhīvam” – vārdi „konts” un „piekļuve” maldina"),
    ("prioritāte par vienu līmeni", "P2 → P1 vai P2 → P3; sajaukumu P1 ↔ P4 nav"),
    ("1 kritisks palaists garām", "uzlauzti uzņēmuma sociālo tīklu konti nosaukti par P3"),
]):
    y = 2.05 + i * 1.45
    box(s, 0.6, y, 6.0, 1.25)
    text(s, h, 0.9, y + 0.15, 5.4, 0.4, 16, CARMINE, bold=True)
    text(s, d, 0.9, y + 0.58, 5.4, 0.65, 14, MUTED)
text(s, "Riski un mazināšana", 7.0, 1.5, 5.7, 0.45, 18, INK, bold=True)
for i, (h, d) in enumerate([
    ("Modelis ir ieteikums", "dispečers pārbauda P2 un P3; neskaidras atbildes nonāk pie cilvēka"),
    ("Sintētiski dati", "pirms ieviešanas pārbaude uz reāliem, anonimizētiem pieteikumiem"),
    ("Robežgadījumi", "vairāk piemēru „pieprasījums pret piekļuvi” un P1 incidentiem"),
]):
    y = 2.05 + i * 1.45
    box(s, 7.0, y, 5.7, 1.25, GREEN_BG)
    text(s, h, 7.3, y + 0.15, 5.1, 0.4, 16, GREEN, bold=True)
    text(s, d, 7.3, y + 0.58, 5.1, 0.65, 14, INK)
notes(s, "Modelis nav perfekts, un analīze parāda, kur tas kļūdās. Biežākā kļūda: pieprasījumus par jauniem kontiem tas nosauc par piekļuves problēmu, "
         "jo tajos ir vārdi konts un piekļuve. Prioritātes kļūdas parasti ir tikai par vienu līmeni, un kritiskais nekad netiek sajaukts ar zemo. "
         "Testa kopā viens kritisks pieteikums, uzlauzti sociālo tīklu konti, tika novērtēts par zemu. "
         "Tāpēc modelis ir ieteikums, nevis gala lēmums: dispečers pārbauda vidējās prioritātes, un atbildes, ko nevar nolasīt, nonāk pie cilvēka. "
         "Pirms ieviešanas modelis būtu jāpārbauda uz reāliem pieteikumiem.")

# ---------------------------------------------------------------- 10. Secinājumi
s = new_slide(dark=True)
text(s, "Secinājumi", 0.8, 0.6, 11, 0.9, 38, WHITE, bold=True, font=HEAD)
for i, (n, h, d) in enumerate([
    ("1", "Lokāls Tildes modelis strādā uz bezmaksas GPU", "TildeOpen 8B, apmācība 6,4 min uz Colab T4, dati paliek organizācijā"),
    ("2", "Pielāgošana pārspēj piemērus promptā", "holdout: abi pareizi 28 % → 64 %, visi kritiskie atpazīti"),
    ("3", "Ierobežojumi ir daļa no rezultāta", "30B uz T4 nav izmantojams; neveiksmes ar mērījumiem dokumentētas"),
]):
    y = 1.8 + i * 1.25
    badge(s, n, 0.8, y + 0.05, 0.7, size=20)
    text(s, h, 1.8, y, 10.5, 0.45, 20, WHITE, bold=True)
    text(s, d, 1.8, y + 0.5, 10.5, 0.45, 16, SOFT)
text(s, "Nākamie soļi", 0.8, 5.65, 4, 0.4, 16, RGBColor(0xF2, 0xC6, 0xCA), bold=True)
text(s, "Reāli anonimizēti pieteikumi · vairāk robežgadījumu piemēru · mērījums, cik daudz dispečera laika ietaupa",
     0.8, 6.1, 11.8, 0.5, 16, WHITE)
notes(s, "Noslēgumā trīs secinājumi. Pirmkārt, lokāls Tildes modelis darbojas uz bezmaksas resursiem: apmācība ilga nepilnas septiņas minūtes, un dati neatstāj organizāciju. "
         "Otrkārt, pielāgošana dod daudz vairāk nekā piemēri promptā: uz pilnīgi jauniem pieteikumiem pareizo atbilžu skaits divkāršojās, un visi kritiskie tika atpazīti. "
         "Treškārt, ierobežojumi arī ir rezultāts: 30 miljardu modelis uz bezmaksas GPU nav izmantojams, un tas ir pierādīts ar mērījumiem. "
         "Nākamie soļi būtu reāli anonimizēti pieteikumi, vairāk robežgadījumu piemēru un mērījums, cik daudz laika tas ietaupa dispečeram. Paldies par uzmanību!")

assert count[0] == TOTAL, count[0]
prs.save(OUT)

# ---------------------------------------------------------------- runas teksts
titles = ["Titulslaids", "Problēma", "Risinājums", "Kāpēc lokāls modelis", "Dati", "Ceļš līdz modelim",
          "Apmācība", "Rezultāts", "Kļūdas un riski", "Secinājumi"]
times = ["0:30", "0:45", "0:50", "0:50", "0:50", "1:10", "0:50", "0:50", "0:50", "0:40"]
md = ["# Prezentācijas ieraksts: plāns un runas teksts", "",
      "Slaidi: [prezentacija.html](prezentacija.html) (galvenā versija: atver pārlūkā, ← → pārslēdz slaidus, **N** atver piezīmes ar šo tekstu, **F** pilnekrāns) "
      "un [prezentacija.pptx](prezentacija.pptx) (tas pats saturs PowerPoint formātā, teksts slaidu piezīmēs).",
      "Kopā ~9–10 min: slaidi ~8 min + demo ~2 min (pēc 8. slaida).", "",
      "## Pirms ieraksta", "",
      "1. Palaid [IT_pieteikumu_triaza_demo.ipynb](../IT_pieteikumu_triaza_demo.ipynb) uz Colab T4 (Run All, ~10 min) un pārliecinies, ka Gradio lapa atveras.",
      "2. Izmēģini 3 demo pieteikumus (zemāk) un pārbaudi, ka rezultāts ir tāds, kā gaidīts.",
      "3. Ierakstā nerādi tokenus un Gradio publisko saiti (adreses joslā); lapa ir redzama arī notebook izvadē.",
      "4. Pēc ieraksta palaid `demo.close()` šūnu un izslēdz Colab serveri.", "",
      "## Runas teksts", ""]
for i, (t, m, n) in enumerate(zip(titles, times, NOTES), 1):
    md += [f"### {i}. {t} (~{m})", "", n, ""]
    if i == 8:
        md += ["### Demo (~2 min, pēc 8. slaida)", "",
               "„Šī ir Gradio lapa, kas darbojas uz bezmaksas Colab GPU. Ierakstīšu trīs pieteikumus.”", "",
               "| # | Pieteikums | Gaidāms |",
               "|---|---|---|",
               "| 1 | Saņēmu e-pastu no 'bankas' ar saiti, uzklikšķināju un ievadīju darba paroli, tagad saprotu, ka tas bija krāpnieciski! | drošība, 🔴 P1 → Drošības incidentu komanda |",
               "| 2 | VPN no mājām pieslēdzas, bet ik pēc 10 minūtēm atslēdzas. Strādāt var, bet traucē. | tīkls, 🟡 P3 → Tīkla komanda |",
               "| 3 | Vai varētu man uzinstalēt Miro tāfeles rīku? Nākamnedēļ vadu darbnīcu ar partneriem. | pieprasījums, 🟢 P4 → Pakalpojumu pieprasījumu komanda |", "",
               "Pie katra: „Modelis noteica kategoriju … un prioritāti …, un sistēma to nosūta komandai … ar reakcijas laiku …”. "
               "Pie 1. piemēra: „Tas ir aktīvs drošības incidents, tāpēc augstākā prioritāte.” Pie 3.: „Tā nav problēma, bet pieprasījums ar laika rezervi.”", "",
               "Ja gribi, pievieno arī vienu savu pieteikumu no darba pieredzes. Ja modelis kļūdās, tas ir labs brīdis pateikt: „Lūk, robežgadījums, ko parādīšu nākamajā slaidā.”", ""]
(HERE / "runas_teksts.md").write_text("\n".join(md), encoding="utf-8")
print("saved", OUT, "and runas_teksts.md")
