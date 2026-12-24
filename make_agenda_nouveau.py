#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agenda ROA PRINT 2027 — NOUVELLE CONCEPTION (2 tons directs Pantone).

Conception entièrement nouvelle, inspirée uniquement du logo ROA PRINT
(le losange, motif central de la marque) : compositions épurées, grands
blancs, grille régulière, orange utilisé avec parcimonie.

Le fichier de référence n'est utilisé QUE comme source de contenu :
toutes les informations calendaires (dates, jours, mois, fêtes, mentions)
sont reprises fidèlement. Seules les formes de présentation arabes du
fichier source sont converties en arabe logique (rendu identique).
Les graphies du fichier source sont conservées verbatim
(ex. « Calendriel annuel 2027 », « Passepeort », « Nouvel AN »).

Technique : mise en page ReportLab avec les 2 tons directs
« Gris ROA » et « orange hbabi » (CMYKColorSep), logo vectoriel
importé depuis le PDF du logo (PyMuPDF show_pdf_page), puis
déduplication des espaces de séparation : le fichier final ne
contient que les 2 objets /Separation d'origine du logo.
Zéro quadricromie, zéro image matricielle, zéro gris RVB.

Usage :
    python3 make_agenda_nouveau.py
    (options : [fichier_base] [logo] [sortie])
"""
import calendar
import datetime
import os
import sys

import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.lib.colors import CMYKColorSep
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

MM = 72.0 / 25.4
PW, PH = 170 * MM, 240 * MM          # 481.89 x 680.32 pt (170 x 240 mm)
M = 34.0                              # marges latérales (12 mm)
CX = PW / 2
BASE = sys.argv[1] if len(sys.argv) > 1 else "work/build_nouveau_base.pdf"
LOGO = sys.argv[2] if len(sys.argv) > 2 else "assets/logo_roa_2024_2C_pantones.pdf"
SORTIE = sys.argv[3] if len(sys.argv) > 3 else "output/Agenda_ROAPRINT_2027_Nouvelle_Conception.pdf"

# ---------------------------------------------------------------- polices
FD = "assets/fonts"
pdfmetrics.registerFont(TTFont("Poppins", f"{FD}/Poppins-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Poppins-Medium", f"{FD}/Poppins-Medium.ttf"))
pdfmetrics.registerFont(TTFont("Poppins-SemiBold", f"{FD}/Poppins-SemiBold.ttf"))
pdfmetrics.registerFont(TTFont("Poppins-Bold", f"{FD}/Poppins-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Amiri", f"{FD}/Amiri-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Amiri-Bold", f"{FD}/Amiri-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Tifinagh", f"{FD}/NotoSansTifinagh-Regular.ttf"))
POP, POPM, POPSB, POPB = "Poppins", "Poppins-Medium", "Poppins-SemiBold", "Poppins-Bold"
AMI, AMIB, TIF = "Amiri", "Amiri-Bold", "Tifinagh"

# ---------------------------------------------------------------- couleurs (2 tons directs)
_spot_cache = {}
def GR(t):
    """Teinte du Gris ROA (t = densité de la séparation)."""
    if ("g", t) not in _spot_cache:
        _spot_cache[("g", t)] = CMYKColorSep(0.59, 0.47, 0.363281, 0.31,
                                             spotName="Gris ROA", density=t)
    return _spot_cache[("g", t)]

def OR(t):
    """Teinte de l'orange hbabi (alternative CMYK approchée ; l'objet
    /Separation du logo, avec son alternative RVB d'origine, est
    réutilisé dans le fichier final — voir post-traitement)."""
    if ("o", t) not in _spot_cache:
        _spot_cache[("o", t)] = CMYKColorSep(0.0, 0.354, 0.984, 0.102,
                                             spotName="orange hbabi", density=t)
    return _spot_cache[("o", t)]

# ---------------------------------------------------------------- arabe
_reshaper = arabic_reshaper.ArabicReshaper()
def AR(s):
    """Arabe logique -> formes présentation + ordre visuel (pour ReportLab)."""
    return get_display(_reshaper.reshape(s))

# ---------------------------------------------------------------- aides de dessin
def _fill(c, col):
    c.setFillColor(GR(col[1]) if col[0] == "g" else OR(col[1]))

def _stroke(c, col):
    c.setStrokeColor(GR(col[1]) if col[0] == "g" else OR(col[1]))

def T(c, s, x, y, font, size, col, align="l"):
    _fill(c, col)
    c.setFont(font, size)
    if align == "l":
        c.drawString(x, y, s)
    elif align == "r":
        c.drawRightString(x, y, s)
    else:
        c.drawCentredString(x, y, s)

def TAR(c, s, x, y, font, size, col, align="l"):
    """Texte arabe (s en arabe logique, mise en forme automatique)."""
    T(c, AR(s), x, y, font, size, col, align)

def W(s, font, size):
    return pdfmetrics.stringWidth(s, font, size)

def WAR(s, font, size):
    return pdfmetrics.stringWidth(AR(s), font, size)

def tracked(c, s, tracking=0.0, x=0.0, y=0.0, font=POPSB, size=12.0, col=("g", 1.0), align="l"):
    """Texte avec chasseurs (lettres espacées), pour les titres.
    Rendu en un seul Tj avec l'opérateur Tc (texte extractible d'un bloc)."""
    ink = W(s, font, size) + tracking * max(0, len(s) - 1)
    x0 = x if align == "l" else (x - ink if align == "r" else x - ink / 2)
    tobj = c.beginText(x0, y)
    tobj.setCharSpace(tracking)
    tobj.setFont(font, size)
    tobj.setFillColor(GR(col[1]) if col[0] == "g" else OR(col[1]))
    tobj.textOut(s)
    tobj.setCharSpace(0)   # Tc persiste après BT/ET : ne pas contaminer la suite
    c.drawText(tobj)
    return ink

def diamond(c, cx, cy, d, col=None, col_stroke=None, lw=1.0):
    """Losange (motif du logo ROA) centré en (cx, cy), diagonale d."""
    r = d / 2
    p = c.beginPath()
    p.moveTo(cx, cy + r)
    p.lineTo(cx + r, cy)
    p.lineTo(cx, cy - r)
    p.lineTo(cx - r, cy)
    p.close()
    if col is not None:
        _fill(c, col)
        c.setLineWidth(0)
        c.drawPath(p, stroke=0, fill=1)
    if col_stroke is not None:
        _stroke(c, col_stroke)
        c.setLineWidth(lw)
        c.drawPath(p, stroke=1, fill=0)

def trio(c, cx, cy, d_mid=10.0, col_mid=("o", 1.0), d_side=6.0, col_side=("g", 0.45), gap=17.0):
    diamond(c, cx - gap, cy, d_side, col_side)
    diamond(c, cx, cy, d_mid, col_mid)
    diamond(c, cx + gap, cy, d_side, col_side)

def hline(c, x0, x1, y, col, w=0.6):
    _stroke(c, col)
    c.setLineWidth(w)
    c.line(x0, y, x1, y)

def vline(c, x, y0, y1, col, w=0.5):
    _stroke(c, col)
    c.setLineWidth(w)
    c.line(x, y0, x, y1)

def bar(c, x, y, w, h, col):
    _fill(c, col)
    c.rect(x, y, w, h, stroke=0, fill=1)

def begin_page(c):
    _fill(c, ("g", 1.0))
    _stroke(c, ("g", 1.0))
    c.setLineWidth(0.6)
    _t = c.beginText(0, -1000)   # réinitialisation Tc/Tw en tête de page
    _t.setCharSpace(0)
    _t.setWordSpace(0)
    c.drawText(_t)

def header(c, titre, folio=None):
    """En-tête des pages de contenu : losange + titre chasseur + filet."""
    diamond(c, M + 5, PH - 56, 9, ("o", 1.0))
    tracked(c, titre.upper(), tracking=2.4, x=M + 22, y=PH - 61,
            font=POPSB, size=14.5, col=("g", 1.0))
    hline(c, M, PW - M, PH - 72, ("g", 0.30), 0.7)
    bar(c, M, PH - 73.1, 54, 2.2, ("o", 1.0))
    if folio is not None:
        footer(c, folio)

def footer(c, folio):
    """Pied discret : marque à gauche, folio à droite (pages de contenu)."""
    tracked(c, "ROA PRINT", tracking=2.0, x=M, y=38, font=POPM, size=7.5, col=("g", 0.5))
    diamond(c, PW - M - 26, 41.5, 5, ("g", 0.55))
    T(c, str(folio), PW - M, 38, POPM, 9, ("g", 0.6), "r")

# ---------------------------------------------------------------- données (contenu du modèle, verbatim)
MOIS_FR = ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
           "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"]
JOURS_IN = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
ABBR_FR = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
SEMAINE_AR = {"Lun": "الاثنين", "Mar": "الثلاثاء", "Mer": "الأربعاء", "Jeu": "الخميس",
              "Ven": "الجمعة", "Sam": "السبت", "Dim": "الأحد"}

FERIES_NAT = [
    ("1er Janvier", "Jour de l’An"), ("11 Janvier", "Manifeste de l’Indépendance"),
    ("14 Janvier", "Nouvel An Amazigh 2977"), ("1er Mai", "Fête du Travail"),
    ("30 Juillet", "Fête du Trône"), ("14 Août", "La libération d’Oued Eddahab"),
    ("20 Août", "Révolution du Roi et du Peuple"), ("21 Août", "Fête de la Jeunesse"),
    ("31 Octobre", "Fête de l’Unité"), ("6 Novembre", "Anniversaire de la Marche Verte"),
    ("18 Novembre", "Fête de l’Indépendance"),
]
FERIES_REL = [
    ("10 Mars", "Aïd Al Fitr"), ("17 Mai", "Aïd Al Adha"),
    ("6 Juin", "1er Moharram"), ("15 Août", "Aïd Al Maoulid"),
]
# jours fériés 2027 (mois, jour) pour le calendrier annuel
CAL_FERIES = {(1, 1), (1, 11), (1, 14), (3, 10), (5, 1), (5, 17), (6, 6), (7, 30),
              (8, 14), (8, 15), (8, 20), (8, 21), (10, 31), (11, 6), (11, 18)}

MEMENTO_1 = [
    ("Nom et Prénom", "الاسم الكامل"), ("Adresse personnelle", "العنوان الخاص"),
    ("Téléphone", "الهاتف الثابت"), ("Mobile", "الهاتف المحمول"),
    ("Adresse professionnelle", "عنوان العمل"), ("Fax", "الفاكس"),
    ("E-mail", "البريد الإلكتروني"), ("CIN", "رقم البطاقة الوطني"),
    ("Permis de conduire", "رقم رخصة السياقة"), ("Groupe sanguin", "فصيلة الدم"),
    ("Passepeort", "رقم جواز السفر"),
]
MEMENTO_2 = MEMENTO_1[:5]
MEMENTO_2_TITRE = "En cas d’urgence, prévenir"

# Pages journalières : 28 déc. 2026 – 3 janv. 2027 (données du modèle)
DAILY = [
    # (jour FR semaine, n° jour, mois, mois tifinagh, mois arabe, année G, année H, jour H, jour arabe, note)
    ("Lundi", 28, "Décembre", "ⴷⵓⵊⴰⵏⴱⵉⵔ", "رجب", 2026, 1448, 18, "الاثنين", None),
    ("Mardi", 29, "Décembre", "ⴷⵓⵊⴰⵏⴱⵉⵔ", "رجب", 2026, 1448, 19, "الثلاثاء", None),
    ("Mercredi", 30, "Décembre", "ⴷⵓⵊⴰⵏⴱⵉⵔ", "رجب", 2026, 1448, 20, "الأربعاء",
     ("Jour de l’An", "فاتح السنة الميلادية")),
    ("Jeudi", 31, "Décembre", "ⴷⵓⵊⴰⵏⴱⵉⵔ", "رجب", 2026, 1448, 21, "الخميس", None),
    ("Vendredi", 1, "Janvier", "ⵉⵏⵏⴰⵢⵔ", "رجب", 2027, 1448, 22, "الجمعة", None),
    ("Samedi", 2, "Janvier", "ⵉⵏⵏⴰⵢⵔ", "رجب", 2027, 1448, 23, "السبت", None),
    ("Dimanche", 3, "Janvier", "ⵉⵏⵏⴰⵢⵔ", "رجب", 2027, 1448, 24, "الأحد", None),
]
HEURES = list(range(8, 21))

# --- Planning annuel : données générées et validées sur le modèle ---
# Ancres : 1er janv. 2027 = 22 Rajab ; chaque bascule = 1er du mois hégirien.
HIJRI_TRANSITIONS = {
    (1, 10): "Chaâbane", (2, 8): "Ramadan", (3, 10): "Shawwal", (4, 9): "Dou Al-Kiâda",
    (5, 8): "Dou Al-Hijja", (6, 6): "Moharram", (7, 6): "Safar", (8, 4): "Rabiî I",
    (9, 3): "Rabiâ II", (10, 2): "Joumada I", (11, 1): "Joumada II",
    (11, 30): "Rajab", (12, 30): "Chaâbane",
}
HIJRI_AR = {"Rajab": "رجب", "Chaâbane": "شعبان", "Ramadan": "رمضان", "Shawwal": "شوال",
            "Dou Al-Kiâda": "ذو القعدة", "Dou Al-Hijja": "ذو الحجة", "Moharram": "محرم",
            "Safar": "صفر", "Rabiî I": "ربيع الأول", "Rabiâ II": "ربيع الآخر",
            "Joumada I": "جمادى الأولى", "Joumada II": "جمادى الآخرة"}
# Annotations des jours fériés dans le planning du modèle (FR verbatim / AR)
ANN_FERIES = {
    (1, 1): ("Nouvel AN", "فاتح السنة الميلادية"),
    (1, 11): ("Fête Nationale", "عيد وطني"),
    (1, 14): ("Nouvel An Amazigh 2977", "السنة الأمازيغية"),
    (3, 10): ("Aïd Al Fitr", "عيد الفطر"),
    (5, 1): ("Fête du Travail", "عيد الشغل"),
    (5, 17): ("Aîd Al-Adha", "عيد الأضحى"),
    (6, 6): ("1er Moharram", "فاتح محرم"),
    (7, 30): ("Fête du Trône", "عيد العرش"),
    (8, 14): ("Oued Dahab", "واد الذهب"),
    (8, 15): ("Almawlid Annabawi", "المولد النبوي"),
    (8, 20): ("R. du roi et du Peuple", "عيد ثورة الملك والشعب"),
    (8, 21): ("Fête de la Jeunesse", "عيد الشباب"),
    (10, 31): ("Fête de l’Unité", "عيد الوحدة"),
    (11, 6): ("Marche Verte", "المسيرة الخضراء"),
    (11, 18): ("F. Indépendance", "عيد الاستقلال"),
}

def planning_data():
    """365 jours de 2027 : (mois, jour, abrév., jour hégirien, mois hégirien)."""
    out = []
    hm, hd = "Rajab", 21
    d = datetime.date(2027, 1, 1)
    while d.year == 2027:
        if (d.month, d.day) in HIJRI_TRANSITIONS:
            hm, hd = HIJRI_TRANSITIONS[(d.month, d.day)], 1
        else:
            hd += 1
        out.append((d.month, d.day, ABBR_FR[d.weekday()], hd, hm))
        d += datetime.timedelta(days=1)
    return out

PLANNING = planning_data()

def hijri_span(mois):
    """Mois hégiriens couverts par le mois grégorien (noms arabes)."""
    noms = []
    for (m, _d, _a, _hd, hm) in PLANNING:
        if m == mois and HIJRI_AR[hm] not in noms:
            noms.append(HIJRI_AR[hm])
    return " – ".join(noms)

# ---------------------------------------------------------------- pages
def page_couverture(c):
    begin_page(c)
    diamond(c, CX, PH - 118, 10, ("o", 1.0))
    trio(c, CX, PH - 322, d_mid=11, col_mid=("o", 1.0), d_side=7, col_side=("g", 0.45), gap=19)
    tracked(c, "AGENDA", tracking=13, x=CX, y=PH - 368, font=POPSB, size=25,
            col=("g", 1.0), align="c")
    T(c, "2027", CX, PH - 468, POPB, 100, ("o", 1.0), "c")
    bar(c, CX - 55, PH - 490, 110, 2.2, ("o", 1.0))
    trio(c, CX, PH - 520, d_mid=9, col_mid=("o", 1.0), d_side=6, col_side=("g", 0.45), gap=16)

def page_garde(c):
    begin_page(c)
    cy = PH / 2 + 36
    for d, t, w in [(205, 0.09, 1.3), (152, 0.07, 1.1), (104, 0.055, 0.9)]:
        diamond(c, CX, cy, d, col_stroke=("g", t), lw=w)
    diamond(c, CX, cy, 16, ("g", 0.10))
    diamond(c, CX, cy, 9, ("o", 0.55))

def page_memento(c):
    begin_page(c)
    header(c, "MEMENTO", 3)
    pitch = 29.5
    y = PH - 116
    def field(fr, ar, yv):
        diamond(c, M + 2, yv + 3.5, 4.5, ("o", 1.0))
        T(c, fr, M + 14, yv, POPM, 10, ("g", 1.0))
        TAR(c, ar, PW - M, yv - 1, AMI, 12.5, ("g", 0.62), "r")
        hline(c, M, PW - M, yv - 9, ("g", 0.30), 0.6)
    for fr, ar in MEMENTO_1:
        field(fr, ar, y)
        y -= pitch
    y -= 12
    diamond(c, M + 4, y + 5, 8, ("o", 1.0))
    T(c, MEMENTO_2_TITRE, M + 18, y, POPSB, 12.5, ("g", 1.0))
    y -= 34
    for fr, ar in MEMENTO_2:
        field(fr, ar, y)
        y -= pitch

def _section_feries(c, titre, items, y_titre):
    diamond(c, M + 4, y_titre + 5, 8, ("o", 1.0))
    tracked(c, titre.upper(), tracking=1.6, x=M + 18, y=y_titre,
            font=POPSB, size=13, col=("g", 1.0))
    y = y_titre - 36
    for date, nom in items:
        T(c, date, M, y, POPSB, 11, ("g", 1.0))
        T(c, nom, M + 150, y, POP, 11, ("g", 0.85))
        hline(c, M, PW - M, y - 10, ("g", 0.15), 0.5)
        y -= 27
    return y

def page_feries(c):
    begin_page(c)
    header(c, "Jours Fériés 2027", 4)
    y = _section_feries(c, "Fêtes Nationales", FERIES_NAT, PH - 118)
    _section_feries(c, "Fêtes Religieuses", FERIES_REL, y - 18)
    trio(c, CX, 66, d_mid=8, col_mid=("o", 1.0), d_side=5.5, col_side=("g", 0.45), gap=14)

def page_calendrier(c):
    begin_page(c)
    header(c, "Calendriel annuel 2027", 5)   # graphie du modèle, conservée verbatim
    colW = (PW - 2 * M) / 3
    cellW = colW / 7
    rowH = 13.0
    y0 = PH - 116
    for idx in range(12):
        m = idx + 1
        col = idx % 3
        row = idx // 3
        x0 = M + col * colW
        ytop = y0 - row * 118
        T(c, MOIS_FR[m - 1], x0 + colW / 2, ytop, POPSB, 11.5, ("g", 1.0), "c")
        bar(c, x0 + colW / 2 - 12, ytop - 9, 24, 2.0, ("o", 1.0))
        for j, lab in enumerate(["Lu", "Ma", "Me", "Je", "Ve", "Sa", "Di"]):
            T(c, lab, x0 + (j + 0.5) * cellW, ytop - 24, POPM, 7, ("g", 0.55), "c")
        semaines = calendar.monthcalendar(2027, m)
        for wi, semaine in enumerate(semaines):
            by = ytop - 40 - wi * rowH
            for j, jour in enumerate(semaine):
                if not jour:
                    continue
                cx = x0 + (j + 0.5) * cellW
                ferie = (m, jour) in CAL_FERIES
                if ferie:
                    _fill(c, ("o", 1.0))
                    c.circle(cx, by + 3.2, 8.4, stroke=0, fill=1)
                    T(c, str(jour), cx, by, POPSB, 8.4, ("g", 0.0), "c")
                elif j == 6:
                    T(c, str(jour), cx, by, POPB, 8.6, ("o", 1.0), "c")
                else:
                    T(c, str(jour), cx, by, POP, 8.6, ("g", 0.88), "c")

def page_planning(c, mois_liste, folio):
    begin_page(c)
    header(c, "Planning annuel 2027", folio)
    colW = (PW - 60) / 3
    col_xs = [30, 30 + colW, 30 + 2 * colW]
    y_nom = PH - 106
    y_row0 = PH - 138
    y_plancher = 52
    fonds = []
    for k, m in enumerate(mois_liste):
        x0 = col_xs[k]
        T(c, MOIS_FR[m - 1], x0 + 2, y_nom, POPSB, 12, ("g", 1.0))
        TAR(c, hijri_span(m), x0 + colW - 2, y_nom - 1, AMI, 11, ("g", 0.55), "r")
        bar(c, x0 + 2, y_nom - 8.5, 26, 2.4, ("o", 1.0))
        lignes = [r for r in PLANNING if r[0] == m]
        # annotations jointes (fêtes prioritaires, sinon étiquette du mois hégirien)
        def ann(r):
            if (r[0], r[1]) in ANN_FERIES:
                return ANN_FERIES[(r[0], r[1])], True
            if r[3] == 1 and r[4] in HIJRI_TRANSITIONS.values():
                return (r[4], HIJRI_AR[r[4]]), False
            return None, False
        # hauteur nécessaire selon le pas
        def hauteurs(pas):
            tot = 0.0
            hs = []
            for r in lignes:
                a, _f = ann(r)
                h = pas
                if a:
                    fr_w = W(a[0].replace("’", "'"), POPM, 7.4)
                    ar_w = WAR(a[1], AMI, 10)
                    zone = (x0 + colW - 2) - (x0 + 2)
                    h += 8.8 if fr_w + ar_w + 10 <= zone else 17.6
                hs.append(h)
                tot += h
            return tot, hs
        dispo = (y_row0 - y_plancher) + 14.0
        pas = 14.2
        while pas > 13.0:
            tot, hs = hauteurs(pas)
            if tot - pas <= dispo:
                break
            pas -= 0.2
        y = y_row0
        for r, h in zip(lignes, hs):
            _m, jour, abbr, hj, _hm = r
            a, est_ferie = ann(r)
            T(c, abbr, x0 + 2, y, POPM, 8.4, ("g", 0.75))
            T(c, str(jour), x0 + 40, y, POPSB, 9.4,
              ("o", 1.0) if est_ferie else ("g", 1.0), "r")
            T(c, str(hj), x0 + 51, y, POP, 8.8, ("o", 1.0), "c")
            TAR(c, SEMAINE_AR[abbr], x0 + 94, y - 0.5, AMI, 11.5, ("g", 0.70), "r")
            if a:
                fr_txt = a[0]
                fr_w = W(fr_txt.replace("’", "'"), POPM, 7.4)
                ar_w = WAR(a[1], AMI, 10)
                zone_fin = x0 + colW - 2
                if fr_w + ar_w + 10 <= zone_fin - (x0 + 2):
                    T(c, fr_txt, x0 + 2, y - 9.6, POPM, 7.4, ("o", 1.0))
                    TAR(c, a[1], zone_fin, y - 10.1, AMI, 10.5, ("o", 1.0), "r")
                else:
                    T(c, fr_txt, x0 + 2, y - 9.6, POPM, 7.4, ("o", 1.0))
                    TAR(c, a[1], zone_fin, y - 18.4, AMI, 10.5, ("o", 1.0), "r")
            y -= h
        fonds.append(y)
    fond = min(fonds)
    for bx in (col_xs[1] - 0.4, col_xs[2] - 0.4):
        vline(c, bx, fond - 2, y_nom - 12, ("g", 0.16), 0.5)

def page_diviseur(c):
    begin_page(c)
    diamond(c, CX, PH - 118, 9, ("o", 1.0))
    trio(c, CX, PH - 336, d_mid=10.5, col_mid=("o", 1.0), d_side=6.5, col_side=("g", 0.45), gap=18)
    tracked(c, "Agenda", tracking=3.5, x=CX, y=PH - 386, font=POPSB, size=17,
            col=("g", 1.0), align="c")
    T(c, "2027", CX, PH - 448, POPB, 56, ("o", 1.0), "c")
    hline(c, CX - 60, CX + 60, PH - 468, ("g", 0.35), 0.8)
    diamond(c, CX, PH - 468, 7, ("o", 1.0))

def page_jour(c, donnees, logo_a_droite, folio):
    begin_page(c)
    (sem_fr, num, mois_fr, mois_tif, mois_ar, an_g, an_h, num_h, sem_ar, note) = donnees
    # --- en-tête : bloc français à gauche, bloc arabe à droite, tifinagh au centre ---
    T(c, sem_fr, M, PH - 64, POPSB, 16.5, ("g", 1.0))
    T(c, str(num), M + W(sem_fr, POPSB, 16.5) + 11, PH - 64, POPB, 29, ("o", 1.0))
    T(c, f"{mois_fr} {an_g}", M, PH - 87, POPM, 11, ("g", 0.65))
    ar_w = WAR(sem_ar, AMIB, 16)
    T(c, str(num_h), PW - M - ar_w - 12, PH - 64, POPB, 23, ("o", 1.0), "r")
    TAR(c, sem_ar, PW - M, PH - 64, AMIB, 16.5, ("g", 1.0), "r")
    TAR(c, f"{mois_ar} {an_h}", PW - M, PH - 87, AMI, 12.5, ("g", 0.65), "r")
    trio(c, CX, PH - 60, d_mid=9, col_mid=("o", 1.0), d_side=6, col_side=("g", 0.45), gap=16)
    T(c, mois_tif, CX, PH - 87, TIF, 11.5, ("g", 0.75), "c")
    hline(c, M, PW - M, PH - 102, ("g", 0.30), 0.7)
    bar(c, M, PH - 103.1, 54, 2.2, ("o", 1.0))
    if note:
        fr_note, ar_note = note
        fr_w = W(fr_note, POPM, 10.5)
        ar_w2 = WAR(ar_note, AMIB, 11.5)
        sep_w = W("  ·  ", POPM, 10.5)
        x0 = CX - (fr_w + sep_w + ar_w2) / 2
        T(c, fr_note, x0, PH - 124, POPM, 10.5, ("o", 1.0))
        T(c, "  ·  ", x0 + fr_w, PH - 124, POPM, 10.5, ("o", 1.0))
        TAR(c, ar_note, x0 + fr_w + sep_w, PH - 124, AMIB, 11.5, ("o", 1.0))
    # --- filigrane losanges (très léger) ---
    cy_wm = 352
    for d, t, w in [(168, 0.065, 1.2), (116, 0.05, 1.0), (72, 0.04, 0.9)]:
        diamond(c, CX, cy_wm, d, col_stroke=("g", t), lw=w)
    # --- horaires 8h-20h ---
    y = PH - 158
    for h in HEURES:
        T(c, str(h), 60, y, POPM, 10, ("g", 0.55), "r")
        hline(c, 68, PW - M, y - 3.5, ("g", 0.22), 0.6)
        y -= 27
    # --- bloc Notes (+ @) : symétrie selon le côté du logo (comme le modèle) ---
    ylab = 166
    if logo_a_droite:
        diamond(c, M + 4, ylab + 4, 7, ("o", 1.0))
        T(c, "Notes", M + 16, ylab, POPSB, 11, ("g", 1.0))
        T(c, "@", PW - M, ylab, POPM, 14, ("o", 1.0), "r")
    else:
        T(c, "@", M, ylab, POPM, 14, ("o", 1.0))
        T(c, "Notes", CX, ylab, POPSB, 11, ("g", 1.0), "c")
    for yy in (146, 124, 102):
        hline(c, M, PW - M, yy, ("g", 0.30), 0.6)
    # --- folio opposé au logo ---
    if logo_a_droite:
        diamond(c, M + 3, 41.5, 5, ("g", 0.55))
        T(c, str(folio), M + 13, 38, POPM, 9, ("g", 0.6))
    else:
        diamond(c, PW - M - 26, 41.5, 5, ("g", 0.55))
        T(c, str(folio), PW - M, 38, POPM, 9, ("g", 0.6), "r")

def page_notes(c, folio):
    begin_page(c)
    header(c, "Notes", folio)
    y = PH - 124
    while y >= 92:
        hline(c, M, PW - M, y, ("g", 0.26), 0.6)
        y -= 25.5

# ---------------------------------------------------------------- assemblage
def build_base(path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    c = canvas.Canvas(path, pagesize=(PW, PH))
    c.setTitle("Agenda ROA PRINT 2027 — Nouvelle conception")
    c.setAuthor("ROA PRINT")
    c.setSubject("Agenda 2027 ROA PRINT, nouvelle conception en 2 tons directs Pantone "
                 "(Gris ROA / orange hbabi)")
    c.setCreator("ROA PRINT — nouvelle conception")
    c.setKeywords("ROA PRINT, agenda 2027, Pantone, Gris ROA, orange hbabi, 2 tons")
    page_couverture(c); c.showPage()                                   # 1
    page_garde(c); c.showPage()                                        # 2
    page_memento(c); c.showPage()                                      # 3
    page_feries(c); c.showPage()                                       # 4
    page_calendrier(c); c.showPage()                                   # 5
    for i, trio_mois in enumerate(([1, 2, 3], [4, 5, 6], [7, 8, 9], [10, 11, 12])):
        page_planning(c, trio_mois, 6 + i); c.showPage()               # 6-9
    page_garde(c); c.showPage()                                        # 10
    page_diviseur(c); c.showPage()                                     # 11
    for i, d in enumerate(DAILY):
        page_jour(c, d, logo_a_droite=(i % 2 == 0), folio=12 + i); c.showPage()  # 12-18
    page_notes(c, 19); c.showPage()                                    # 19
    page_notes(c, 20); c.showPage()                                    # 20
    c.save()

# ---------------------------------------------------------------- post-traitement PyMuPDF
FULL_CLIP = fitz_clip = None  # rempli dans postprocess (évite l'import avant)
def postprocess(base_path, logo_path, out_path):
    import fitz
    doc = fitz.open(base_path)
    logo = fitz.open(logo_path)
    FULL = fitz.Rect(34, 9, 184, 71)        # logo complet (avec baseline)
    MAIN = fitz.Rect(34, 9, 184, 62.8)      # sans la ligne baseline
    def sep_xrefs(name_espace):
        hits = []
        for x in range(doc.xref_length()):
            try:
                o = doc.xref_object(x)
            except Exception:
                continue
            if "/Separation" in o and name_espace in o:
                hits.append(x)
        return hits
    rl_gris = sep_xrefs("/Gris#20ROA")
    rl_orange = sep_xrefs("/orange#20hbabi")
    # --- nettoyage : ReportLab émet une ligne d'état initial « BT /F1 Helvetica »
    # (aucun glyphe dessiné) et référence la police Helvetica dans Resources/Font.
    # On retire la ligne des flux et Helvetica des dictionnaires de polices
    # (partagés entre pages : reconstruction unique de l'union des références).
    import re as _re
    for page in doc:
        for xr in page.get_contents():
            s = doc.xref_stream(xr).decode("latin-1")
            s2 = _re.sub(r"BT /F1 12 Tf [\d.]+ TL ET\n?", "", s)
            if s2 != s:
                doc.update_stream(xr, s2.encode("latin-1"))
    font_refs = {}
    for pno in range(len(doc)):
        for f in doc.get_page_fonts(pno, full=True):
            if f[3] != "Helvetica":
                font_refs[f[4]] = f[0]
    fdict = "<< " + " ".join(f"/{n} {x} 0 R" for n, x in sorted(font_refs.items())) + " >>"
    seen_fonts = set()
    for page in doc:
        typ, val = doc.xref_get_key(page.xref, "Resources/Font")
        if typ == "xref":
            fx = int(val.split()[0])
            if fx in seen_fonts:
                continue
            seen_fonts.add(fx)
            doc.update_object(fx, fdict)
        elif typ == "dict":
            doc.xref_set_key(page.xref, "Resources/Font", fdict)
    def place(pno, clip, width, cx=None, left=None, right=None, top_y=None):
        h = width * clip.height / clip.width
        if cx is not None:
            x0 = cx - width / 2
        elif left is not None:
            x0 = left
        else:
            x0 = right - width
        rect = fitz.Rect(x0, top_y, x0 + width, top_y + h)
        doc[pno].show_pdf_page(rect, logo, 0, keep_proportion=True,
                               overlay=True, clip=clip)
    place(0, FULL, 300, cx=CX, top_y=178)                       # couverture
    place(1, MAIN, 110, cx=CX, top_y=PH - 118)                  # garde p2
    place(2, MAIN, 72, cx=CX, top_y=PH - 58)                    # mémento (pied)
    place(9, MAIN, 110, cx=CX, top_y=PH - 118)                  # garde p10
    place(10, FULL, 240, cx=CX, top_y=212)                      # intercalaire
    for i in range(7):
        pno = 11 + i
        if i % 2 == 0:   # logo à droite
            place(pno, MAIN, 52, right=PW - M, top_y=PH - 62)
        else:            # logo à gauche
            place(pno, MAIN, 52, left=M, top_y=PH - 62)
    place(18, MAIN, 64, cx=CX, top_y=PH - 58)                   # notes p19
    place(19, MAIN, 64, cx=CX, top_y=PH - 58)                   # notes p20
    # --- déduplication : réutiliser les seuls objets /Separation du logo ---
    all_gris, all_orange = sep_xrefs("/Gris#20ROA"), sep_xrefs("/orange#20hbabi")
    logo_gris = [x for x in all_gris if x not in rl_gris]
    logo_orange = [x for x in all_orange if x not in rl_orange]
    assert logo_gris and logo_orange, (all_gris, rl_gris, all_orange, rl_orange)
    lg, lo = logo_gris[0], logo_orange[0]
    cs_dict = f"<< /Gris#20ROA {lg} 0 R /orange#20hbabi {lo} 0 R >>"
    for page in doc:
        typ, val = doc.xref_get_key(page.xref, "Resources")
        if typ == "xref":
            doc.xref_set_key(int(val.split()[0]), "ColorSpace", cs_dict)
        else:
            doc.xref_set_key(page.xref, "Resources/ColorSpace", cs_dict)
    doc.set_metadata({
        "title": "Agenda ROA PRINT 2027 — Nouvelle conception",
        "author": "ROA PRINT",
        "subject": "Agenda 2027 ROA PRINT, nouvelle conception en 2 tons directs Pantone "
                   "(Gris ROA / orange hbabi)",
        "keywords": "ROA PRINT, agenda 2027, Pantone, Gris ROA, orange hbabi, 2 tons",
        "creator": "ROA PRINT — nouvelle conception",
        "producer": "",
    })
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    doc.save(out_path, garbage=4, deflate=True)
    doc.close()
    logo.close()
    # audit rapide
    d2 = fitz.open(out_path)
    seps = []
    for x in range(d2.xref_length()):
        try:
            o = d2.xref_object(x)
        except Exception:
            continue
        if "/Separation" in o:
            seps.append((x, o.replace("\n", " ")[:90]))
    print(f"Pages : {len(d2)} — objets /Separation : {len(seps)}")
    for s in seps:
        print("   ", s)
    d2.close()

def main():
    build_base(BASE)
    postprocess(BASE, LOGO, SORTIE)
    print("OK ->", SORTIE)

if __name__ == "__main__":
    main()
