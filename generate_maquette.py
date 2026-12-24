#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
صلاتي: راحتي وسعادتي — د. محمد بولوز
مجسّم تحريري (Maquette) من 6 صفحات — النسخة الثانية (V2) بعد ملاحظات الاعتماد الأولى.

المواصفات الطباعية / Specifications
-----------------------------------
- Format fermé : 140 × 210 mm (page unique, sans fond perdu pour la maquette).
- Deux tons directs uniquement : Noir 100 % K + Pantone 144 C.
  Le script compose l'orange dans son équivalent #F2A900 (R242 G169 B0), puis
  convertit automatiquement le PDF en couleur directe « PANTONE 144 C »
  (espace Separation, alternative CMYK 0/29/100/0) via pikepdf : le fichier
  livré est donc directement exploitable en offset deux tons (plaque noire
  100 % K + plaque Pantone 144 C).
- Texte : arabe RTL, ligatures et vocalisation via HarfBuzz (uharfbuzz via fpdf2).
- Polices (libres, OFL — dossier fonts/) :
    * Corps      : Noto Naskh Arabic 13 pt, interligne 18 pt, justification
      par kashida (tatweel) contratee — aucun etirement excessif des espaces
    * Versets    : Scheherazade New 16 pt en noir 100 % K ; hadiths en orange
    * Titres     : Noto Kufi Arabic SemiBold (H1 16 pt, H2 13 pt, H3 11,5 pt)
- Le texte est conservé intégralement : aucun mot supprimé, reformulé ou ajouté.
  Seuls la ponctuation typographique et les retours de ligne sont normalisés.
  Les versets sont présentés en blocs d'affichage orange pour la lisibilité.

Installation / Exécution
------------------------
    python3 -m venv .venv
    .venv/bin/pip install fpdf2 uharfbuzz pikepdf Pillow PyMuPDF
    .venv/bin/python generate_maquette.py

Sortie : output/salati_maquette_6pages_140x210.pdf (+ aperçus PNG dans output/preview/)
"""

import os
import statistics

from fpdf import FPDF

BASE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(BASE, "fonts")
OUT_PDF = os.path.join(BASE, "output", "salati_maquette_6pages_140x210.pdf")
PREVIEW_DIR = os.path.join(BASE, "output", "preview")

# ----------------------------------------------------------------------------
# المواصفات / Constantes de mise en page
# ----------------------------------------------------------------------------
PAGE_W, PAGE_H = 140.0, 210.0          # mm
INNER, OUTER = 17.0, 13.0              # marges symétriques miroir (reliure arabe à droite)
TEXT_W = PAGE_W - INNER - OUTER        # 110 mm
TOP_Y = 17.5                           # haut du corps de texte
BOT_Y = 194.5                          # bas du corps de texte

BLACK = (0, 0, 0)                      # Noir 100 % K
ORANGE = (242, 169, 0)                 # Pantone 144 C — équivalent #F2A900

BODY_LH = 6.35   # interligne corps 18 pt                          # hauteur de ligne du corps (mm)
SMALL_LH = 5.9
VERSE_LH = 9.2    # interligne versets 16 pt -> ~26 pt


# ----------------------------------------------------------------------------
# محتوى الصفحات الست (نص المؤلف حرفياً) / Contenu — texte de l'auteur verbatim
# ----------------------------------------------------------------------------
def h1(t): return ("h1", t, {})
def h2(t): return ("h2", t, {})
def h3(t): return ("h3", t, {})
def p(t, **o): return ("p", t, o)
def verse(t, ref=None, below=True): return ("verse", t, {"ref": ref, "below": below})
def hadith(t, ref=None): return ("hadith", t, {"ref": ref})
def reflabel(t): return ("reflabel", t, {})


CONTENT = [
    # --- صفحة 2 : المقدمة ولماذا أصلي (1-2) ---------------------------------
    p("الحمد لله الذي أكرمنا بالصلاة وجعلها لنا زادا وصلة وراحة وسعادة ونورا وضياء "
      "نستضيء به في الدنيا، لنسير إلى الله ويدخلنا جنته وينجينا من غضبه وعقابه ونيرانه، "
      "والصلاة والسلام على المبعوث رحمة للعالمين محمد ﷺ خير من صلى وقام، وعلى آله وصحبه "
      "ومن ولاه وآمن به واتبع هداه إلى يوم الدين، أما بعد، فهذه رسالة مفيدة ونافعة بإذن "
      "الله تعالى في شأن الصلاة، على مذهب السادة المالكية، مبسطة ميسرة تصلح للصغار "
      "والكبار، جعلت لها كتاب الرسالة لابن أبي زيد القيرواني رحمه الله أرضية بتصرف يسير، "
      "أبتغي به وجه الله والدار الآخرة."),
    h1("لماذا أصلي؟"),
    p("أصلي لأنني مسلم يسلم لله فيما يأمر وفيما ينهى وفيما يخبر، وأصلي لأن الصلاة ركن "
      "الإسلام الأعظم، وهي صلة الوصل بين العبد وربه، وأصلي امتثالاً لأمر الله تعالى "
      "لإقامة العبودية الخالصة له، والصلاة لب وجوهر العبادة."),
    h2("فأنا أصلي:"),
    p("لأن الصلاة صلة بالله تعالى تجدد عهدك مع مولاك في أوقات متقاربة، ووسيلة لذكره "
      "سبحانه، بما يجلب السكينة والطمأنينة ويكون سببا للسعادة، قال تعالى:",
      num=1),
    verse("﴿إِنَّنِيَ أَنَا اللَّهُ لَا إِلَهَ إِلَّا أَنَا فَاعْبُدْنِي وَأَقِمِ الصَّلَاةَ لِذِكْرِيَ﴾",
          ref="سورة طه، الآية 14"),
    p("وقال تعالى:", cont=True),
    verse("﴿الَّذِينَ آمَنُوا وَتَطْمَئِنُّ قُلُوبُهُمْ بِذِكْرِ اللَّهِ ۗ أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾",
          ref="سورة الرعد، رقم الآية: 28"),
    p("لأن الصلاة وقاية وحصن من الفواحش والمنكرات، تهذب السلوك وتقوم الأخلاق، قال تعالى:",
      num=2),
    verse("﴿اتْلُ مَا أُوحِيَ إِلَيْكَ مِنَ الْكِتَابِ وَأَقِمِ الصَّلَاةَ إِنَّ الصَّلَاةَ تَنْهَى عَنِ الْفَحْشَاءِ وَالْمُنْكَرِ وَلَذِكْرُ اللَّهِ أَكْبَرُ وَاللَّهُ يَعْلَمُ مَا تَصْنَعُونَ﴾",
          ref="سورة العنكبوت، الآية 45"),

    # --- صفحة 3 : لماذا أصلي (3-4) والخلاصة ----------------------------------
    p("لأن الصلاة مَصدر للاستعانة بالله والثبات على المبادئ في هذه الحياة مهما كانت "
      "تقلباتها في الخير أو الشر، فهي تزود المؤمن بطاقة مواجهة مختلف أشكال الابتلاءات "
      "والهموم والأحزان وغيرها، قال تعالى:", num=3),
    verse("﴿وَاسْتَعِينُوا بِالصَّبْرِ وَالصَّلَاةِ وَإِنَّهَا لَكَبِيرَةٌ إِلَّا عَلَى الْخَاشِعِينَ﴾",
          ref="سورة البقرة، الآية 45"),
    p("لأن الصلاة سبب للفلاح والنجاة في الدنيا والآخرة، وسبب لتحقيق الحياة الطيبة في "
      "الدنيا والفوز بالجنة والنجاة من النار. قال تعالى:", num=4),
    verse("﴿قَدْ أَفْلَحَ الْمُؤْمِنُونَ (1)\nالَّذِينَ هُمْ فِي صَلَاتِهِمْ خَاشِعُونَ (2)﴾",
          ref="سورة المؤمنون، الآيتان 1 و2"),
    p("وقال سبحانه في سورة المدثر عن المجرمين ممن لم يكونوا يبالون بأمر الإيمان والدين والصلاة:",
      cont=True),
    verse("﴿مَا سَلَكَكُمْ فِي سَقَرَ • قَالُوا لَمْ نَكُ مِنَ الْمُصَلِّينَ﴾",
          ref="الآيتان 42 و43"),

    # --- صفحة 4 : المقاصد الشرعية للصلاة ------------------------------------
    h1("المقاصد الشرعية للصلاة"),
    p("تنقسم مقاصد الصلاة بين مقاصد أصلية ومقاصد تابعة ومقاصد تناسب الضروريات الخمس الكبرى:",
      first_gap=True),
    p("فالصلاة ترتبط ارتباطاً وثيقاً بمقاصد الشريعة الضرورية (الكليات الخمس) لحمايتها وتثبيتها:"),
    p("**حفظ الدين:** فالصلاة هي الركيزة الأولى لحفظ الدين؛ وهي عماد الخيمة الإسلامية، وبسقوطها يهدم "
      "الدين في حياة الفرد (قال النبي ﷺ:", bullet=True),
    hadith("«بَيْنَ الرَّجُلِ وَبَيْنَ الشِّرْكِ وَالْكُفْرِ تَرْكُ الصَّلَاةِ»"),
    p(") وهو حديث صحيح أخرجه مسلم في صحيحه وغيره.", cont=True),
    p("**حفظ النفس:** تهب الصلاة الروحَ سكينةً تحميها من الهلاك النفسي، واليأس، والانتحار. "
      "كما أن أحكامها كـ «الرخص في السفر والمرض» شُرعت لرفع الحرج والمشقة لحماية الجسد من التلف.",
      bullet=True),
    p("**حفظ العقل:** يشترط في الصلاة حضور العقل ووعيه قال تعالى:", bullet=True),
    verse("﴿لَا تَقْرَبُوا الصَّلَاةَ وَأَنْتُمْ سُكَارَى حَتَّى تَعْلَمُوا مَا تَقُولُونَ﴾",
          ref="سورة النساء، الآية 43"),
    p("**حفظ النسل والعرض:** فالصلاة حصن حصين ينهى عن الفواحش (الزنا والمقدمات المحرمة) التي تهدم "
      "الأنساب وتخلطها، مصداقاً لقوله تعالى:", bullet=True),
    verse("﴿إِنَّ الصَّلَاةَ تَنْهَى عَنِ الْفَحْشَاءِ وَالْمُنْكَرِ﴾",
          ref="سورة العنكبوت، الآية 45"),
    p("**حفظ المال:** تمنع الصلاة صاحبها من أكل أموال الناس بالباطل (كالسرقة والغش)، لأن المصلي "
      "الحقيقي يراقب الله في كسبه، كما أن الانضباط في الصلاة يبعد الإنسان عن الإسراف والتبذير في المحرمات.",
      bullet=True),

    # --- صفحة 5 : ثمرات الصلاة ----------------------------------------------
    h1("حكم الصلاة ومنزلتها في القرآن الكريم والسنة النبوية الشريفة"),
    h2("أولاً: حكم الصلاة في القرآن الكريم مع بيان وجه الدلالة"),
    p("فيما يأتي الآيات الواردة في حكم الصلاة وفق ترقيم المصحف المحمدي برواية ورش عن نافع، مع وجه الدلالة بجانب كل آية."),
    h3("أ: الآيات الدالة على وجوب الصلاة وفرضيتها"),

    reflabel("1. سورة البقرة، الآية 43"),
    verse("﴿وَأَقِيمُوا الصَّلَاةَ وَآتُوا الزَّكَاةَ وَارْكَعُوا مَعَ الرَّاكِعِينَ﴾", below=False),
    p("**وجه الدلالة:** ورود الأمر الصريح بإقامة الصلاة، والأصل في الأمر أنه يفيد الوجوب ما لم تصرفه قرينة، مما يدل على فرضية الصلاة.",
      indent=True, small=True),
    reflabel("2. سورة البقرة، الآية 110"),
    verse("﴿وَأَقِيمُوا الصَّلَاةَ وَآتُوا الزَّكَاةَ ۚ وَمَا تُقَدِّمُوا لِأَنْفُسِكُمْ مِنْ خَيْرٍ تَجِدُوهُ عِنْدَ اللَّهِ ۗ إِنَّ اللَّهَ بِمَا تَعْمَلُونَ بَصِيرٌ﴾",
          below=False),
    p("**وجه الدلالة:** أمر الله تعالى بإقامة الصلاة، وهو أمر يقتضي الوجوب، كما قرنها بإيتاء الزكاة، وهما من أعظم شعائر الإسلام.",
      indent=True, small=True),
]





# ----------------------------------------------------------------------------
# زخارف هندسية / Motifs géométriques (vectoriels, deux tons)
# ----------------------------------------------------------------------------
def _seg(pdf, pts, close=True):
    for i in range(len(pts) - 1):
        pdf.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
    if close and pts:
        pdf.line(pts[-1][0], pts[-1][1], pts[0][0], pts[0][1])


def diamond(pdf, cx, cy, r, fill=False):
    pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    if fill:
        pdf.set_fill_color(*ORANGE)
        pdf.polygon(pts, style="F")
        pdf.set_fill_color(*BLACK)
    else:
        _seg(pdf, pts)


def star8(pdf, cx, cy, r):
    """نجمة ثمانية: مربعان متقاطعان (0° و45°)."""
    import math
    for rot in (0, 45):
        pts = []
        for k in range(4):
            a = math.radians(rot + 90 * k + 45)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        _seg(pdf, pts)


def octagon(pdf, cx, cy, r, rot=22.5):
    import math
    pts = []
    for k in range(8):
        a = math.radians(rot + 45 * k)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    _seg(pdf, pts)


# ----------------------------------------------------------------------------
# الكتاب / Moteur de composition
# ----------------------------------------------------------------------------
class Book(FPDF):
    def __init__(self):
        super().__init__(unit="mm", format=(PAGE_W, PAGE_H))
        self.set_auto_page_break(True, margin=PAGE_H - BOT_Y)
        self.set_margins(OUTER, TOP_Y, OUTER)
        self.set_author("د. محمد بولوز")
        self.set_title("صلاتي: راحتي وسعادتي — مجسّم تحريري 140×210 مم")
        self.set_subject("Maquette éditoriale deux tons : Noir 100% K + Pantone 144 C")
        self.set_creator("generate_maquette.py — fpdf2 / uharfbuzz")
        self.section_title = "لماذا أصلي؟"
        self.page_index = 0
        self.x0 = OUTER
        self.x1 = OUTER + TEXT_W

    # -- géométrie selon parité ----------------------------------------------
    def _parity_margins(self):
        odd = (self.page_no() % 2 == 1)   # recto (page impaire) : reliure a droite
        if odd:
            self.x0, self.x1 = OUTER, PAGE_W - INNER
        else:
            self.x0, self.x1 = INNER, PAGE_W - OUTER
        self.set_left_margin(self.x0)
        self.set_right_margin(PAGE_W - self.x1)
        self.set_top_margin(TOP_Y)

    def header(self):
        if self.page_no() == 1:
            return
        self._parity_margins()
        odd = (self.page_no() % 2 == 1)
        pdf = self
        pdf.set_draw_color(*BLACK)
        pdf.set_line_width(0.32)
        pdf.line(self.x0, 14.0, self.x1, 14.0)
        cx = (self.x0 + self.x1) / 2
        pdf.set_draw_color(*ORANGE)
        pdf.set_line_width(0.35)
        for dx, r in ((-4.2, 1.15), (0, 1.55), (4.2, 1.15)):
            diamond(pdf, cx + dx, 14.0, r, fill=(dx == 0))
        pdf.set_line_width(0.3)
        star8(pdf, (self.x1 - 2.6) if odd else (self.x0 + 2.6), 10.6, 1.9)
        pdf.set_font("Kufi", "B", 8.5)
        pdf.set_text_color(*BLACK)
        if odd:
            pdf.set_xy(self.x0, 8.2)
            pdf.cell(w=52, h=4.5, text="صلاتي: راحتي وسعادتي", align="L")
        else:
            pdf.set_xy(self.x1 - 52, 8.2)
            pdf.cell(w=52, h=4.5, text=self.section_title, align="R")
        pdf.set_text_color(*BLACK)

    def footer(self):
        if self.page_no() == 1:
            return
        odd = (self.page_no() % 2 == 1)
        cx = (self.x0 + 3.2) if odd else (self.x1 - 3.2)
        cy = 198.5
        self.set_draw_color(*ORANGE)
        self.set_line_width(0.5)
        diamond(self, cx, cy, 3.4)
        self.set_font("Kufi", "B", 9)
        self.set_text_color(*BLACK)
        self.set_xy(cx - 3.4, cy - 2.1)
        self.cell(w=6.8, h=4.2, text=str(self.page_no()), align="C")
        self.set_text_color(*BLACK)

    def new_content_page(self):
        self.page_index += 1
        self.add_page()   # header() : en-tete + marges miroir
        self.set_xy(self.x0, TOP_Y)
        self.y = TOP_Y

    def ensure(self, need):
        if self.y + need > BOT_Y:
            self.new_content_page()

    # -- blocs ----------------------------------------------------------------
    def draw_h1(self, text):
        self.section_title = text.replace("ثانياً: ", "").replace("أولاً: ", "")
        self.set_font("Kufi", "", 16)
        hh = float(self.multi_cell(w=TEXT_W, h=9.0, text=text, align="R",
                                   dry_run=True, output="HEIGHT"))
        self.ensure(hh + 34)
        self.y += 2.4
        self.set_xy(self.x0, self.y)
        self.set_text_color(*BLACK)
        self.multi_cell(w=TEXT_W, h=9.0, text=text, align="R")
        self.y = self.get_y() + 1.0
        # filet orange court + losange, côté départ (droite)
        self.set_draw_color(*ORANGE)
        self.set_line_width(0.55)
        self.line(self.x1 - 21, self.y, self.x1 - 3.4, self.y)
        diamond(self, self.x1 - 1.6, self.y, 1.3, fill=True)
        self.y += 2.0

    def draw_h2(self, text):
        self.set_font("Kufi", "", 13)
        hh = float(self.multi_cell(w=TEXT_W - 6, h=7.6, text=text, align="R",
                                   dry_run=True, output="HEIGHT"))
        self.ensure(hh + 24)
        self.y += 1.6
        # losange marqueur à droite du titre
        self.set_draw_color(*ORANGE)
        self.set_line_width(0.45)
        diamond(self, self.x1 - 2.2, self.y + 3.6, 1.9, fill=True)
        self.set_xy(self.x0, self.y)
        self.set_font("Kufi", "", 13)
        self.set_text_color(*BLACK)
        self.multi_cell(w=TEXT_W - 6, h=7.6, text=text, align="R")
        self.y = self.get_y() + 1.0

    def draw_h3(self, text):
        self.set_font("Kufi", "", 11.5)
        hh = float(self.multi_cell(w=TEXT_W, h=7.0, text=text, align="R",
                                   dry_run=True, output="HEIGHT"))
        self.ensure(hh + 9)
        self.y += 1.6
        self.set_xy(self.x0, self.y)
        self.set_font("Kufi", "", 11.5)
        self.set_text_color(*BLACK)
        self.multi_cell(w=TEXT_W, h=7.0, text=text, align="R")
        # filet fin sous le titre de rubrique
        self.y = self.get_y() + 0.6
        self.set_draw_color(*ORANGE)
        self.set_line_width(0.35)
        self.line(self.x0, self.y, self.x1, self.y)
        self.y += 1.4

    # -- justification arabe par kashida (tatweel) ---------------------------
    _NONJOIN = set("اأإآدذرزوؤةىء")
    _PUNCT = "،.:)؛؟»﴾"
    _DIAC = set(chr(c) for c in range(0x064B, 0x0653))

    def _tokens(self, text):
        """Decoupe en mots en preservant les spans **gras** du markdown."""
        out = []; bold = False
        for tok in text.split():
            t = tok
            if t.startswith("**"):
                bold = True; t = t[2:]
            ends = t.endswith("**") and len(t) > 2
            core = t[:-2] if ends else t
            if core:
                out.append((core, bold))
            if ends:
                bold = False
        return out

    def _wrap(self, text, w, size):
        """Retourne les lignes justifiees : l'excedent est absorbe par des
        tatweels (kashida) sur les mots extensibles, puis un residu minime
        d'espacement inter-mots plafonne. Derniere ligne : alignement naturel."""
        meas = []
        for core, b in self._tokens(text):
            self.set_font("Naskh", "B" if b else "", size)
            meas.append([core, b, self.get_string_width(core)])
        self.set_font("Naskh", "", size)
        sp = self.get_string_width(" ")
        tw = max((self.get_string_width("بـــ") - self.get_string_width("بـ")) / 2.0, 0.4)
        lines = []; cur = []; curw = 0.0
        for it in meas:
            add = it[2] if not cur else sp + it[2]
            if cur and curw + add > w:
                lines.append(cur); cur = [it]; curw = it[2]
            else:
                cur.append(it); curw += add
        if cur:
            lines.append(cur)
        wrapped = []
        for li, line in enumerate(lines):
            drawn = [[c, b, wd] for c, b, wd in line]
            spacing = sp
            if li < len(lines) - 1 and len(line) > 1:
                total = sum(i[2] for i in line) + sp * (len(line) - 1)
                extra = w - total
                if extra > 0.5:
                    elig = []
                    for idx, (core, b, wd) in enumerate(drawn):
                        stem = core[:len(core.rstrip(self._PUNCT))]
                        if stem and stem[-1] not in self._NONJOIN and stem[-1] not in self._DIAC:
                            elig.append(idx)
                    elong = {}; remain = extra; pool = list(elig); guard = 0
                    while remain > tw * 0.55 and pool and guard < 300:
                        guard += 1
                        for idx in list(pool):
                            if remain <= tw * 0.55:
                                break
                            if elong.get(idx, 0) * tw >= 7.0:
                                pool.remove(idx); continue
                            elong[idx] = elong.get(idx, 0) + 1; remain -= tw
                    for idx, k in elong.items():
                        core, b, wd = drawn[idx]
                        cut = len(core.rstrip(self._PUNCT))
                        new = core[:cut] + "ـ" * k + core[cut:]
                        self.set_font("Naskh", "B" if b else "", size)
                        drawn[idx] = [new, b, self.get_string_width(new)]
                    total2 = sum(i[2] for i in drawn) + sp * (len(line) - 1)
                    rem = w - total2
                    if rem > 0:
                        spacing = sp + min(rem / (len(line) - 1), 1.0)
            wrapped.append((drawn, spacing))
        return wrapped

    def draw_para(self, text, opts, next_need=0.0):
        small = opts.get("small", False)
        lh = SMALL_LH if small else BODY_LH
        size = 11.5 if small else 13
        indent = 8.0 if (opts.get("num") or opts.get("bullet") or opts.get("indent")) else 0.0
        w = TEXT_W - indent
        lines = self._wrap(text, w, size)
        h = len(lines) * lh
        gap = 1.4 if opts.get("bullet") else 2.0
        if opts.get("first_gap"):
            gap = 3.0
        if h <= 4 * lh + 0.1:
            # bloc court : ne pas separer le paragraphe de son verset suivant
            self.ensure(h + next_need + (gap if self.y > TOP_Y + 0.1 else 0))
        else:
            # bloc long : coupure intra-paragraphe autorisee
            self.ensure(2 * lh + (gap if self.y > TOP_Y + 0.1 else 0))
        if self.y > TOP_Y + 0.1:
            self.y += gap
        # marqueurs (zone liberee a droite, depart RTL)
        if opts.get("num"):
            cx, cy = self.x1 - indent / 2 - 0.5, self.y + 3.9
            self.set_draw_color(*ORANGE)
            self.set_line_width(0.5)
            diamond(self, cx, cy, 3.3)
            self.set_font("Kufi", "B", 10)
            self.set_text_color(*BLACK)
            self.set_xy(cx - 3.3, cy - 2.2)
            self.cell(w=6.6, h=4.4, text=str(opts["num"]), align="C")
            self.set_text_color(*BLACK)
        elif opts.get("bullet"):
            self.set_draw_color(*ORANGE)
            self.set_line_width(0.4)
            diamond(self, self.x1 - indent / 2 - 0.5, self.y + 3.9, 1.5, fill=True)
        old_cm = self.c_margin
        self.c_margin = 0
        for drawn, spacing in lines:
            if self.y + lh > BOT_Y:
                self.new_content_page()
            cx = self.x0 + w
            for core, b, ww in drawn:
                cx -= ww
                self.set_font("Naskh", "B" if b else "", size)
                self.set_text_color(*BLACK)
                self.set_xy(cx, self.y)
                self.cell(w=ww, h=lh, text=core, align="L")
                cx -= spacing
            self.y += lh
        self.c_margin = old_cm

    def _verse_height(self, text, below):
        self.set_font("Scheh", "", 16)
        h = float(self.multi_cell(w=TEXT_W - 10, h=VERSE_LH, text=text, align="C",
                                  dry_run=True, output="HEIGHT"))
        return h + 10.2 + (5.0 if below else 0.0)

    def _verse_rule(self, y, fx0, fx1):
        """Filet orange interrompu au centre, losange plein au centre."""
        cx = (fx0 + fx1) / 2
        self.set_draw_color(*ORANGE)
        self.set_line_width(0.38)
        self.line(fx0, y, cx - 3.2, y)
        self.line(cx + 3.2, y, fx1, y)
        diamond(self, cx, y, 1.45, fill=True)

    def draw_verse(self, text, ref=None, below=True, frame=False, kind="quran"):
        """Bloc de verset (noir 100 % K) ou de hadith (orange), filets orange.
        Dessine ligne par ligne : coupure entre pages propre. Un saut de ligne
        explicite ("\n") force une rupture (numeros de versets conserves)."""
        color = ORANGE if kind == "hadith" else BLACK
        self.set_font("Scheh", "", 16)
        lines = []
        for seg in text.split("\n"):
            lines.extend(self.multi_cell(w=TEXT_W - 10, h=VERSE_LH, text=seg,
                                         align="C", dry_run=True, output="LINES"))
        fx0, fx1 = self.x0 + 9, self.x1 - 9
        need = 16.0
        if len(lines) == 1:
            need = 19.4 + (5.0 if (below and ref) else 0.0)
        self.ensure(need)
        self.y += 1.4
        self._verse_rule(self.y, fx0, fx1)
        self.y += 2.8
        for line in lines:
            if self.y + VERSE_LH > BOT_Y:
                self.new_content_page()
                self.y += 1.0
            self.set_xy(self.x0 + 5, self.y)
            self.set_font("Scheh", "", 16)
            self.set_text_color(*color)
            self.multi_cell(w=TEXT_W - 10, h=VERSE_LH, text=line, align="C")
            self.y = self.get_y()
        self.set_text_color(*BLACK)
        self.y += 1.0
        if below and ref:
            if self.y + 5.0 > BOT_Y:
                self.new_content_page()
                self.y += 1.0
            self.set_xy(self.x0, self.y)
            self.set_font("Kufi", "", 9)
            self.set_text_color(*ORANGE)
            self.multi_cell(w=TEXT_W, h=5.0, text=ref, align="C")
            self.y = self.get_y()
            self.set_text_color(*BLACK)
        self.y += 1.8
        if self.y + 3.2 > BOT_Y:
            self.new_content_page()
            self.y = TOP_Y + 1.8
        self._verse_rule(self.y, fx0, fx1)
        self.y += 3.2

    def draw_reflabel(self, text):
        self.set_font("Kufi", "", 11)
        h = float(self.multi_cell(w=TEXT_W, h=6.2, text=text, align="R",
                                  dry_run=True, output="HEIGHT"))
        self.ensure(h + 9)
        self.y += 1.6
        self.set_xy(self.x0, self.y)
        self.set_font("Kufi", "", 11)
        self.set_text_color(*BLACK)
        self.multi_cell(w=TEXT_W, h=6.2, text=text, align="R")
        self.y = self.get_y() + 0.4


# ----------------------------------------------------------------------------
# صفحة العنوان / Page de titre
# ----------------------------------------------------------------------------
def title_page(pdf: Book):
    pdf.page_index = 1
    pdf.add_page()
    W, H = PAGE_W, PAGE_H
    # double cadre
    pdf.set_draw_color(*BLACK); pdf.set_line_width(0.35)
    pdf.rect(8, 8, W - 16, H - 16)
    pdf.set_draw_color(*ORANGE); pdf.set_line_width(0.22)
    pdf.rect(10.6, 10.6, W - 21.2, H - 21.2)
    # étoiles aux coins
    pdf.set_line_width(0.4)
    for cx, cy in ((8, 8), (W - 8, 8), (8, H - 8), (W - 8, H - 8)):
        pdf.set_draw_color(*BLACK)
        star8(pdf, cx, cy, 2.8)
        pdf.set_draw_color(*ORANGE)
        star8(pdf, cx, cy, 1.4)

    # médaillon géométrique central haut
    cx, cy, r = W / 2, 48, 16
    pdf.set_draw_color(*ORANGE); pdf.set_line_width(0.5)
    octagon(pdf, cx, cy, r)
    pdf.set_draw_color(*BLACK); pdf.set_line_width(0.35)
    octagon(pdf, cx, cy, r - 2.6, rot=0)
    pdf.set_draw_color(*ORANGE); pdf.set_line_width(0.45)
    star8(pdf, cx, cy, r - 5.2)
    pdf.set_draw_color(*BLACK); pdf.set_line_width(0.3)
    star8(pdf, cx, cy, r - 8.6)
    # anneau de petits losanges
    import math
    pdf.set_line_width(0.35)
    for k in range(16):
        a = math.radians(22.5 * k)
        diamond(pdf, cx + (r - 1.3) * math.cos(a), cy + (r - 1.3) * math.sin(a), 0.85,
                fill=(k % 2 == 0))
    diamond(pdf, cx, cy, 2.1, fill=True)

    # titre
    pdf.set_font("Kufi", "B", 46)
    pdf.set_text_color(*BLACK)
    pdf.set_xy(15, 86)
    pdf.cell(w=W - 30, h=20, text="صلاتي", align="C")
    # séparateur ornemental
    sy = 108
    pdf.set_draw_color(*ORANGE); pdf.set_line_width(0.5)
    pdf.line(W / 2 - 30, sy, W / 2 - 4, sy)
    pdf.line(W / 2 + 4, sy, W / 2 + 30, sy)
    diamond(pdf, W / 2, sy, 2.2, fill=True)
    diamond(pdf, W / 2 - 34, sy, 1.3)
    diamond(pdf, W / 2 + 34, sy, 1.3)
    pdf.set_font("Kufi", "", 25)
    pdf.set_text_color(*ORANGE)
    pdf.set_xy(15, 113)
    pdf.cell(w=W - 30, h=13, text="راحتي وسعادتي", align="C")

    # auteur
    pdf.set_font("Kufi", "", 12)
    pdf.set_text_color(*ORANGE)
    pdf.set_xy(15, 146)
    pdf.cell(w=W - 30, h=7, text="إعداد", align="C")
    pdf.set_font("Kufi", "B", 21)
    pdf.set_text_color(*BLACK)
    pdf.set_xy(15, 154)
    pdf.cell(w=W - 30, h=11, text="د. محمد بولوز", align="C")
    pdf.set_text_color(*BLACK)

    # bandeau géométrique bas : étoiles et losanges alternés entre deux filets
    by = H - 26
    pdf.set_draw_color(*BLACK); pdf.set_line_width(0.3)
    pdf.line(18, by - 3.4, W - 18, by - 3.4)
    pdf.line(18, by + 3.4, W - 18, by + 3.4)
    n = 9
    step = (W - 44) / (n - 1)
    for i in range(n):
        x = 22 + i * step
        if i % 2 == 0:
            pdf.set_draw_color(*ORANGE); pdf.set_line_width(0.4)
            star8(pdf, x, by, 2.5)
        else:
            pdf.set_draw_color(*BLACK); pdf.set_line_width(0.4)
            diamond(pdf, x, by, 2.0, fill=True)


# ----------------------------------------------------------------------------
# التجميع / Assemblage
# ----------------------------------------------------------------------------
def build():
    pdf = Book()
    pdf.add_font("Naskh", "", os.path.join(FONTS, "NotoNaskh-Regular.ttf"))
    pdf.add_font("Naskh", "B", os.path.join(FONTS, "NotoNaskh-Bold.ttf"))
    pdf.add_font("Kufi", "", os.path.join(FONTS, "NotoKufi-SemiBold.ttf"))
    pdf.add_font("Kufi", "B", os.path.join(FONTS, "NotoKufi-Bold.ttf"))
    pdf.add_font("Scheh", "", os.path.join(FONTS, "ScheherazadeNew-Regular.ttf"))
    pdf.add_font("Scheh", "B", os.path.join(FONTS, "ScheherazadeNew-Bold.ttf"))
    pdf.set_text_shaping(True)

    title_page(pdf)
    pdf.new_content_page()

    for i, (kind, text, opts) in enumerate(CONTENT):
        nxt = CONTENT[i + 1] if i + 1 < len(CONTENT) else None
        # réserve si le bloc suivant est un verset (éviter "قال تعالى:" orphelin)
        reserve = 0.0
        if kind == "p" and nxt and nxt[0] in ("verse", "hadith") and text.rstrip().endswith(":"):
            reserve = max(16.0, pdf._verse_height(nxt[1], nxt[2].get("below", True)) * 0.35)
        if kind == "h1":
            pdf.draw_h1(text)
        elif kind == "h2":
            pdf.draw_h2(text)
        elif kind == "h3":
            pdf.draw_h3(text)
        elif kind == "verse":
            pdf.draw_verse(text, ref=opts.get("ref"), below=opts.get("below", True))
        elif kind == "hadith":
            if nxt and nxt[0] == "p":
                pdf.ensure(34)  # hadith + paragraphe de reference solidaires
            pdf.draw_verse(text, ref=opts.get("ref"), below=False, kind="hadith")
        elif kind == "reflabel":
            pdf.draw_reflabel(text)
        else:
            pdf.draw_para(text, opts, next_need=reserve)

    os.makedirs(os.path.dirname(OUT_PDF), exist_ok=True)
    pdf.output(OUT_PDF)
    apply_spot_color(OUT_PDF)
    print(f"Pages: {pdf.page_index}")
    print(f"PDF: {OUT_PDF}")
    return OUT_PDF


def apply_spot_color(pdf_path):
    """Convertit l'orange RGB de previsualisation en couleur directe
    PANTONE 144 C (espace Separation, teinte pleine, alternative CMYK
    0/29/100/0) directement dans le PDF. Deux tons reels pour l'offset :
    Noir 100 % K + Pantone 144 C. Sans effet sur le rendu ecran (l'alternative
    CMYK est utilisee par les lecteurs)."""
    try:
        import pikepdf
    except ImportError:
        print("Avertissement : pikepdf absent, l'orange reste en RGB equivalent.")
        return
    orange_rgb = b"0.949 0.6627 0 rg"
    orange_rg = b"0.949 0.6627 0 RG"
    with pikepdf.open(pdf_path, allow_overwriting_input=True) as pdf:
        func = pdf.make_indirect(pikepdf.Dictionary(
            FunctionType=2, Domain=[0, 1], Range=[0, 1, 0, 1, 0, 1, 0, 1],
            C0=[0, 0, 0, 0], C1=[0, 0.29, 1, 0], N=1))
        cs = pikepdf.Array([
            pikepdf.Name("/Separation"),
            pikepdf.Name("/PANTONE#20144#20C"),
            pikepdf.Name("/DeviceCMYK"),
            func,
        ])
        for page in pdf.pages:
            data = page.Contents.read_bytes()
            if orange_rgb not in data and orange_rg not in data:
                continue
            data = data.replace(orange_rgb, b"/P144CS cs 1 scn")
            data = data.replace(orange_rg, b"/P144CS CS 1 SCN")
            page.Contents = pdf.make_stream(data)
            if "/ColorSpace" not in page.Resources:
                page.Resources.ColorSpace = pikepdf.Dictionary()
            page.Resources.ColorSpace.P144CS = pdf.make_indirect(cs)
        pdf.save(pdf_path)
    print("Spot PANTONE 144 C applique (2 tons directs).")

def previews(pdf_path):
    """Aperçus PNG (contrôle visuel uniquement, non destinés à l'impression)."""
    try:
        import pymupdf
    except ImportError:
        return
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    doc = pymupdf.open(pdf_path)
    for i, page in enumerate(doc, start=1):
        pix = page.get_pixmap(dpi=130)
        pix.save(os.path.join(PREVIEW_DIR, f"page-{i}.png"))
    print(f"Aperçus: {PREVIEW_DIR}")


if __name__ == "__main__":
    previews(build())
