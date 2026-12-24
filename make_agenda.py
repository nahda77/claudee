#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agenda ROAPRINT 2027 — reprise des 1ères pages du modèle
« 1ères pages Agenda matahin hbabi 2027.pdf » (format 170 × 240 mm, 20 pages),
avec remplacement des logos et des 2 couleurs par celles du logo ROAPRINT :

  * Couleur 1 — « Gris ROA »      (Séparation, source : logo_roa_2024_2C_pantones.pdf)
        /DeviceCMYK  C1 = [ .59 .47 .363281 .31 ]
  * Couleur 2 — « orange hbabi »  (Séparation, source : logo_roa_2024_2C_pantones.pdf)
        /DeviceRGB   C1 = [ .898039 .580392 .0156863 ]   (≈ RVB 229 / 148 / 4)

Correspondance des encres du modèle :
  * « dris seram »  (brun du modèle)   ->  « Gris ROA »    (mêmes teintes %)
  * « rouge SERAM » (doré du modèle)   ->  « orange hbabi » (mêmes teintes %)

Les logos « LH » du modèle (couverture, pied de page, bas des pages-jours,
filigrane) sont supprimés puis remplacés par le logo vectoriel ROA PRINT
d'origine, inséré en Form XObject (ses 2 séparations Pantone sont conservées).
Le filigrane est redessiné à partir des 4 formes du losange ROA, aux teintes
Pantone allégées (× 0,15), et les lignes d'horaires / de notes sont retracées
par-dessus dans les mêmes teintes Pantone que le modèle.

Personnalisation graphique légère (v2, toujours en 2 encres Pantone) :
  * cadre fin Gris ROA 28 % avec losanges orange centrés sur les bords haut/bas
    (couverture, gardes blanches p.2/p.10, page de garde p.11) ;
  * motif « filet + losanges » sous le logo (couverture et page de garde) ;
  * gardes p.2/p.10 : filigrane losange au centre + logo d'imprimeur en pied ;
  * onglets de mois verticaux (DÉC./JAN.) en bord extérieur des pages-jours.

Usage :
    python3 make_agenda.py [agenda_modele.pdf] [logo_roa.pdf] [agenda_sortie.pdf]

Valeurs par défaut : voir les constantes ci-dessous (dossier sources/ du dépôt,
ou fichiers déposés dans /tmp/arena-coding-uploads/).
"""
import pathlib
import re
import sys

import pymupdf  # PyMuPDF

REPO = pathlib.Path(__file__).resolve().parent
UPLOADS = pathlib.Path("/tmp/arena-coding-uploads")

# --- Définitions des 2 séparations, copiées verbatim du fichier logo -------
GRIS_CS = (
    "[ /Separation /Gris#20ROA /DeviceCMYK <<\n"
    "    /C0 [ 0 0 0 0 ]\n"
    "    /C1 [ .59 .47 .363281 .31 ]\n"
    "    /Domain [ 0 1 ]\n"
    "    /FunctionType 2\n"
    "    /N 1\n"
    "    /Range [ 0 1 0 1 0 1 0 1 ]\n"
    "  >> ]"
)
ORANGE_CS = (
    "[ /Separation /orange#20hbabi /DeviceRGB <<\n"
    "    /C0 [ 1 1 1 ]\n"
    "    /C1 [ .898039 .580392 .0156863 ]\n"
    "    /Domain [ 0 1 ]\n"
    "    /FunctionType 2\n"
    "    /N 1\n"
    "    /Range [ 0 1 0 1 0 1 ]\n"
    "  >> ]"
)

# --- Zones des logos du modèle (coordonnées page, origine haut-gauche) -----
COVER_RECT = pymupdf.Rect(145, 240, 360, 420)       # p.1  grand logo central
FOOTER_RECT = pymupdf.Rect(218, 613, 265, 653)      # p.3-9, 19-20 pied de page
DAILY_LOGO_RECT = pymupdf.Rect(40, 594, 108, 650)   # p.12,14,16,18 bas à gauche
DAILY_LOGO_RECT_R = pymupdf.Rect(369, 594, 436, 650)  # p.13,15,17 bas à droite (miroir)
WATERMARK_RECT = pymupdf.Rect(50, 180, 445, 462)    # p.12-20 filigrane LH

# --- Extraits du logo ROA (page source 212,375 × 77,419 pt) -----------------
# Encre du logo : x ≈ 36,7 → 181,5 ; y ≈ 11,5 → 68,5 (dont signature à y ≥ 63,2)
FULL_CLIP = pymupdf.Rect(34, 9, 184, 71)            # logo complet + signature
MAIN_CLIP = pymupdf.Rect(34, 9, 184, 62.8)          # sans la signature (petites tailles)
ICON_BBOX = (36.67, 11.48, 93.80, 68.61)            # losange seul (57,13 × 57,13 pt)

PAGE_W, PAGE_H = 481.89, 680.315                   # 170 × 240 mm
WATERMARK_SCALE_TINT = 0.15                        # teinte logo × 0,15

# Teintes du filigrane d'après les teintes du logo d'origine :
#   losange bas orange 100 % -> 15 % ; haut-gauche orange 75 % -> 11,25 %
#   haut-droit orange 31 % -> 4,65 % ; C central gris 56 % -> 8,4 %
WM_TINTS = {  # clé = RVB arrondi de la forme dans le logo source
    (229, 148, 4): ("orange", 1.00),
    (236, 175, 67): ("orange", 0.75),
    (247, 222, 177): ("orange", 0.31),
    (148, 150, 159): ("gris", 0.56),
}


def find_source(args):
    """Localise le modèle et le logo (arguments, dossier sources/, uploads)."""
    candidates_agenda = [
        REPO / "sources" / "agenda_modele_2027.pdf",
        REPO / "sources" / "1ères pages Agenda matahin hbabi 2027.pdf",
    ] + sorted(UPLOADS.glob("*Agenda*.pdf")) + sorted(UPLOADS.glob("*agenda*.pdf"))
    candidates_logo = [
        REPO / "assets" / "logo_roa_2024_2C_pantones.pdf",
        REPO / "sources" / "logo roa 2024 2C pantonnes.pdf",
    ] + sorted(UPLOADS.glob("*logo*.pdf")) + sorted(UPLOADS.glob("*Logo*.pdf"))

    def pick(cli, cands, label):
        if cli:
            p = pathlib.Path(cli)
            if not p.exists():
                raise SystemExit(f"Fichier introuvable ({label}) : {p}")
            return p
        for c in cands:
            if c.exists():
                return c
        raise SystemExit(f"Aucun fichier {label} trouvé. Passez-le en argument.")

    agenda = pick(args[0] if len(args) > 0 else None, candidates_agenda, "agenda modèle")
    logo = pick(args[1] if len(args) > 1 else None, candidates_logo, "logo ROA")
    out = pathlib.Path(args[2]) if len(args) > 2 else REPO / "output" / "Agenda_ROAPRINT_2027.pdf"
    return agenda, logo, out


def retint_spot_colors(doc):
    """Remplace les 2 séparations du modèle par Gris ROA / orange hbabi.

    Les teintes (%) utilisées dans les flux de contenu sont inchangées :
    toute la maquette (titres, filets, calendriers, textes) passe donc
    automatiquement du brun/doré d'origine au gris/orange ROAPRINT.
    Retourne (xref_gris, xref_orange).
    """
    gris_xref = orange_xref = None
    for xref in range(1, doc.xref_length()):
        obj = doc.xref_object(xref, compressed=False)
        if "/Separation" not in obj:
            continue
        if "dris#20seram" in obj:
            gris_xref = xref
        elif "rouge#20SERAM" in obj:
            orange_xref = xref
    if gris_xref is None or orange_xref is None:
        raise SystemExit(
            f"Séparations du modèle introuvables (gris={gris_xref}, orange={orange_xref})")
    doc.update_object(gris_xref, GRIS_CS)
    doc.update_object(orange_xref, ORANGE_CS)
    return gris_xref, orange_xref


def page_cs_names(doc, page, gris_xref, orange_xref):
    """Noms des espaces couleur (/CS0, /CS1…) du grisé et de l'orange sur la page.

    L'ordre CS0/CS1 varie selon les pages du modèle : on le lit dans les
    ressources de chaque page plutôt que de le supposer.
    """
    res = doc.xref_object(page.xref, compressed=False)
    mapping = {}
    for name, xref in re.findall(r"/(CS\d+)\s+(\d+)\s+0\s+R", res):
        mapping[int(xref)] = "/" + name
    return mapping.get(gris_xref), mapping.get(orange_xref)


def redact(doc, page, rect):
    """Supprime les tracés entièrement contenus dans `rect` (logo du modèle)."""
    page.add_redact_annot(rect, fill=False)
    page.apply_redactions(
        images=pymupdf.PDF_REDACT_IMAGE_NONE,
        graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,
        text=pymupdf.PDF_REDACT_TEXT_REMOVE,
    )


def daily_logo_side(page):
    """Côté du petit logo des pages-jours : les gabarits alternent
    (bas-gauche sur les pages paires, bas-droite sur les pages impaires).
    Détecté grâce au tracé plat du nom latin, en bas de page."""
    for d in page.get_drawings():
        r = d["rect"]
        if r.y0 > 630 and r.width > 50 and r.height < 5 and d.get("fill"):
            return "right" if r.x0 > 300 else "left"
    return "left"


def collect_lines(page, y_min, y_max):
    """Relève les lignes horizontales (filets horaires / de notes) à retracer."""
    lines = []
    for d in page.get_drawings():
        r = d["rect"]
        if d["type"] not in ("s", "fs"):
            continue
        if not (y_min <= r.y0 <= y_max) or (r.y1 - r.y0) > 1.0 or (r.x1 - r.x0) < 200:
            continue
        # ne garder que de vraies lignes (pas les points de fin de trait tireté)
        if d["items"] and abs(d["items"][0][1].x - d["items"][0][-1].x) < 1:
            continue
        lines.append((r.x0, r.x1, r.y0, d.get("width") or 0.5, d.get("dashes")))
    # dédoublonne (deux tracés superposés possibles selon les pages)
    seen, uniq = set(), []
    for ln in lines:
        key = (round(ln[0], 1), round(ln[1], 1), round(ln[2], 1))
        if key not in seen:
            seen.add(key)
            uniq.append(ln)
    return uniq


def logo_icon_paths(logo_doc):
    """Les 4 formes du losange ROA et leur teinte d'origine."""
    paths = []
    for d in logo_doc[0].get_drawings():
        r = d["rect"]
        if r.x0 >= ICON_BBOX[0] - 1 and r.x1 <= ICON_BBOX[2] + 1 \
                and r.y0 >= ICON_BBOX[1] - 1 and r.y1 <= ICON_BBOX[3] + 1 \
                and r.width >= 25 and r.height >= 25:
            paths.append(d)
    if len(paths) != 4:
        raise SystemExit(f"Losange ROA : {len(paths)} formes trouvées (4 attendues)")
    return paths


def fmt(v):
    return f"{v:.2f}"


def watermark_operators(page, icon_paths, cs_gris, cs_orange, centre, size):
    """Opérateurs PDF (séparations) du filigrane + retracée des lignes."""
    sx0, sy0, sx1, sy1 = ICON_BBOX
    s = size / (sx1 - sx0)
    cx, cy = centre

    def pt(x, y):
        tx = cx - size / 2 + (x - sx0) * s
        ty = cy - size / 2 + (y - sy0) * s          # repère haut-gauche
        return tx, PAGE_H - ty                       # repère PDF bas-gauche

    ops = ["q", ""]
    for d in icon_paths:
        fill = d.get("fill")
        key = tuple(round(c * 255) for c in fill) if fill else None
        # tolérance sur l'arrondi RVB de la source
        match = None
        for k, v in WM_TINTS.items():
            if key and all(abs(a - b) <= 3 for a, b in zip(key, k)):
                match = v
                break
        if match is None:
            continue
        which, tint0 = match
        tint = tint0 * WATERMARK_SCALE_TINT
        cs = cs_orange if which == "orange" else cs_gris
        ops.append(f"{cs} cs {tint:.4f} scn")
        cur = None
        for item in d["items"]:
            if item[0] == "l":
                _, p1, p2 = item
                if cur is None:
                    x, y = pt(p1.x, p1.y); ops.append(f"{fmt(x)} {fmt(y)} m"); cur = "m"
                x, y = pt(p2.x, p2.y); ops.append(f"{fmt(x)} {fmt(y)} l")
                cur = (p2.x, p2.y)
            elif item[0] == "c":
                _, p1, p2, p3, p4 = item
                if cur is None or (isinstance(cur, tuple) and (abs(cur[0]-p1.x) > 0.01 or abs(cur[1]-p1.y) > 0.01)):
                    x, y = pt(p1.x, p1.y); ops.append(f"{fmt(x)} {fmt(y)} m")
                x2, y2 = pt(p2.x, p2.y); x3, y3 = pt(p3.x, p3.y); x4, y4 = pt(p4.x, p4.y)
                ops.append(f"{fmt(x2)} {fmt(y2)} {fmt(x3)} {fmt(y3)} {fmt(x4)} {fmt(y4)} c")
                cur = (p4.x, p4.y)
        ops.append("h f")
    return ops


def lines_operators(lines, cs_gris, cs_orange, kind):
    """Retracée des filets : horaires en orange 100 % pointillés (pages-jours),
    notes en gris 62 % pleins (pages Notes) — teintes du modèle d'origine."""
    ops = []
    if kind == "daily":
        ops.append(f"{cs_orange} CS 1 scn".replace(" scn", " SCN"))
        ops.append("1 J 1 j 0.616 w [0 1.233] 0 d")
        for x0, x1, y, _w, _d in lines:
            py = PAGE_H - y
            ops.append(f"{fmt(x0)} {fmt(py)} m {fmt(x1)} {fmt(py)} l S")
    else:  # notes
        ops.append(f"{cs_gris} CS 0.62 SCN")
        ops.append("0 J 0.5 w [] 0 d")
        for x0, x1, y, _w, _d in lines:
            py = PAGE_H - y
            ops.append(f"{fmt(x0)} {fmt(py)} m {fmt(x1)} {fmt(py)} l S")
    return ops


def append_operators(doc, page, ops):
    """Ajoute un flux d'opérateurs en fin de flux de contenu de la page."""
    if not ops:
        return
    xref = page.get_contents()[0]
    old = doc.xref_stream(xref) or b""
    new = ("\n".join(ops) + "\nQ\n").encode("latin1")
    doc.update_stream(xref, old + b"\n" + new)


def place_logo(page, logo_doc, clip, centre_x, ink_bottom=None, centre_y=None, ink_width=None):
    """Insère le logo vectoriel ROA (clip source) en conservant ses séparations.

    Le `clip` (repère PyMuPDF, origine haut-gauche) est appliqué comme
    zone de rognage du Form XObject inséré : à petite taille, MAIN_CLIP
    exclut ainsi le filet et la signature « NOUVELLE FAÇON… », trop fins
    pour rester lisibles (vérifié au rendu).
    """
    scale = ink_width / clip.width
    w = clip.width * scale
    h = clip.height * scale
    if ink_bottom is not None:
        y1 = ink_bottom
        y0 = y1 - h
    else:
        y0 = centre_y - h / 2
        y1 = centre_y + h / 2
    rect = pymupdf.Rect(centre_x - w / 2, y0, centre_x + w / 2, y1)
    page.show_pdf_page(rect, logo_doc, 0, keep_proportion=True, overlay=True, clip=clip)
    return rect


# --- Personnalisation légère (v2) : décors en surimpression ----------------
# Les décors sont construits dans de petits PDF temporaires de la taille de la
# page (mêmes séparations Gris ROA / orange hbabi : CS0 = orange, CS1 = gris),
# puis posés en Form XObject sur les pages concernées. La déduplication
# existante ramène ensuite leurs espaces couleur sur les 2 objets d'origine.
FRAME_INSET = 24.0  # pt (≈ 8,5 mm, hors zone de massicotage)


def make_deco_doc(ops, with_font=False):
    """Page décorative vierge (481,89 × 680,315) portant les opérateurs `ops`."""
    deco = pymupdf.open()
    page = deco.new_page(width=PAGE_W, height=PAGE_H)
    res_xref = int(deco.xref_get_key(page.xref, "Resources")[1].split()[0])
    g = deco.get_new_xref()
    deco.update_object(g, GRIS_CS)
    o = deco.get_new_xref()
    deco.update_object(o, ORANGE_CS)
    deco.xref_set_key(res_xref, "ColorSpace/CS0", f"{o} 0 R")   # orange hbabi
    deco.xref_set_key(res_xref, "ColorSpace/CS1", f"{g} 0 R")   # Gris ROA
    if with_font:
        f = deco.get_new_xref()
        deco.update_object(f, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica "
                               "/Encoding /WinAnsiEncoding >>")
        deco.xref_set_key(res_xref, "Font/F1", f"{f} 0 R")
    xref = deco.get_new_xref()
    deco.update_object(xref, "<<>>")
    deco.update_stream(xref, ("\n".join(ops) + "\n").encode("latin1"))
    deco.xref_set_key(page.xref, "Contents", f"{xref} 0 R")
    return deco


def _diamond_ops(cx, cy_top, diag, cs, tint):
    """Losange (carré pivoté) centré en (cx, cy_top) repère haut-gauche."""
    r = diag / 2
    pts = [(cx, PAGE_H - (cy_top - r)), (cx + r, PAGE_H - cy_top),
           (cx, PAGE_H - (cy_top + r)), (cx - r, PAGE_H - cy_top)]
    path = f"{pts[0][0]:.2f} {pts[0][1]:.2f} m " + \
        " ".join(f"{x:.2f} {y:.2f} l" for x, y in pts[1:]) + " h f"
    return [f"{cs} cs {tint:.4f} scn", path]


def op_frame():
    """Cadre fin gris 28 % + losanges orange sur les bords haut et bas."""
    cx = PAGE_W / 2
    ops = ["q", "/CS1 CS 0.28 SCN 0.7 w [] 0 d",
           f"{FRAME_INSET:.2f} {FRAME_INSET:.2f} "
           f"{PAGE_W - 2 * FRAME_INSET:.2f} {PAGE_H - 2 * FRAME_INSET:.2f} re S"]
    ops += _diamond_ops(cx, FRAME_INSET, 11, "/CS0", 1.0)
    ops += _diamond_ops(cx, PAGE_H - FRAME_INSET, 11, "/CS0", 1.0)
    ops.append("Q")
    return ops


def op_divider(cy_top):
    """Filets gris 45 % + losange orange central, sous le logo."""
    cx = PAGE_W / 2
    y = PAGE_H - cy_top
    ops = ["q", "/CS1 CS 0.45 SCN 0.7 w [] 0 d",
           f"{cx - 100:.2f} {y:.2f} m {cx - 16:.2f} {y:.2f} l S",
           f"{cx + 16:.2f} {y:.2f} m {cx + 100:.2f} {y:.2f} l S"]
    ops += _diamond_ops(cx - 28, cy_top, 6, "/CS1", 0.65)
    ops += _diamond_ops(cx, cy_top, 12, "/CS0", 1.0)
    ops += _diamond_ops(cx + 28, cy_top, 6, "/CS1", 0.65)
    ops.append("Q")
    return ops


def op_tab(side, label):
    """Onglet de mois vertical (coins arrondis, texte blanc pivoté)."""
    size = 9
    tw = pymupdf.get_text_length(label, fontname="helv", fontsize=size)
    x0, x1, y0_top, y1_top, rad = (7.0, 23.0, 140.0, 225.0, 5.0) if side == "left" \
        else (PAGE_W - 23.0, PAGE_W - 7.0, 140.0, 225.0, 5.0)
    yb, yt = PAGE_H - y1_top, PAGE_H - y0_top  # bas / haut en repère PDF
    k = 0.5523 * rad
    rect = (
        f"{x0 + rad:.2f} {yb:.2f} m {x1 - rad:.2f} {yb:.2f} l "
        f"{x1 - rad + k:.2f} {yb:.2f} {x1:.2f} {yb + rad - k:.2f} {x1:.2f} {yb + rad:.2f} c "
        f"{x1:.2f} {yt - rad:.2f} l "
        f"{x1:.2f} {yt - rad + k:.2f} {x1 - rad + k:.2f} {yt:.2f} {x1 - rad:.2f} {yt:.2f} c "
        f"{x0 + rad:.2f} {yt:.2f} l "
        f"{x0 + rad - k:.2f} {yt:.2f} {x0:.2f} {yt - rad + k:.2f} {x0:.2f} {yt - rad:.2f} c "
        f"{x0:.2f} {yb + rad:.2f} l "
        f"{x0:.2f} {yb + rad - k:.2f} {x0 + rad - k:.2f} {yb:.2f} {x0 + rad:.2f} {yb:.2f} c h f"
    )
    cx, cy = (x0 + x1) / 2, PAGE_H - (y0_top + y1_top) / 2  # centre, repère PDF
    cap_half = size * 0.36
    if side == "left":   # lecture de bas en haut
        tm = f"0 1 -1 0 {cx + cap_half:.2f} {cy - tw / 2:.2f} Tm"
    else:                # lecture de haut en bas
        tm = f"0 -1 1 0 {cx - cap_half:.2f} {cy + tw / 2:.2f} Tm"
    return ["q", "/CS0 cs 1 scn", rect,
            f"0 0 0 0 k BT /F1 {size} Tf {tm} ({label}) Tj ET", "Q"]


def place_deco(page, deco_doc):
    """Pose un décor pleine page en surimpression, sans déformation."""
    page.show_pdf_page(pymupdf.Rect(0, 0, PAGE_W, PAGE_H), deco_doc, 0,
                       keep_proportion=False, overlay=True)


def dedupe_spot_objects(doc, gris_xref, orange_xref):
    """Ramène les logos insérés sur les 2 mêmes objets Séparation que les pages.

    L'insertion du logo (Form XObject) importe ses propres copies des espaces
    Gris ROA / orange hbabi : on réaffecte ses ressources CS0/CS1 aux objets
    d'origine, puis `garbage=4` à l'enregistrement supprime les doublons.
    Le fichier final ne contient donc que 2 définitions de séparation.
    """
    for xref in range(1, doc.xref_length()):
        obj = doc.xref_object(xref, compressed=False)
        if "/Subtype /Form" not in obj:
            continue
        for cs, xr in re.findall(r"/(CS\d+)\s+(\d+)\s+0\s+R", obj):
            target_obj = doc.xref_object(int(xr), compressed=False)
            if "Gris#20ROA" in target_obj and int(xr) != gris_xref:
                doc.xref_set_key(xref, f"Resources/ColorSpace/{cs}", f"{gris_xref} 0 R")
            elif "orange#20hbabi" in target_obj and int(xr) != orange_xref:
                doc.xref_set_key(xref, f"Resources/ColorSpace/{cs}", f"{orange_xref} 0 R")


def scrub_redaction_artefacts(doc):
    """Retire les réglages CMJN résiduels des redactions (sans effet visuel).

    PyMuPDF laisse, aux endroits des tracés supprimés, une séquence
    « .91 .785 .617 .973 k » encadrée par q/Q sans aucun tracé peint :
    invisible, mais on la retire pour ne garder que les 2 encres Pantone
    (les « 0 0 0 0 k » des textes blancs en réserve sont conservés).
    """
    pat = re.compile(rb"\.91 \.785 \.617 \.973 k(?=\s+Q\b)")
    for page in doc:
        for xref in page.get_contents():
            data = doc.xref_stream(xref)
            if not data:
                continue
            new = pat.sub(b"", data)
            if new != data:
                doc.update_stream(xref, new)


def main():
    agenda_path, logo_path, out_path = find_source(sys.argv[1:])
    print(f"Modèle : {agenda_path}")
    print(f"Logo   : {logo_path}")
    print(f"Sortie : {out_path}")

    doc = pymupdf.open(agenda_path)
    logo_doc = pymupdf.open(logo_path)
    if len(doc) != 20:
        print(f"Attention : {len(doc)} pages dans le modèle (20 attendues)")

    gris_xref, orange_xref = retint_spot_colors(doc)
    icon_paths = logo_icon_paths(logo_doc)

    # --- Lignes à retracer, relevées AVANT suppression du filigrane --------
    daily_lines = {i: collect_lines(doc[i], WATERMARK_RECT.y0, WATERMARK_RECT.y1)
                   for i in range(11, 18)}                       # p.12-18
    notes_lines = {i: collect_lines(doc[i], WATERMARK_RECT.y0, WATERMARK_RECT.y1)
                   for i in (18, 19)}                              # p.19-20

    # --- Page 1 : couverture ------------------------------------------------
    redact(doc, doc[0], COVER_RECT)
    place_logo(doc[0], logo_doc, FULL_CLIP, centre_x=PAGE_W / 2,
               centre_y=332, ink_width=300)

    # --- Pages 3-9 : pied de page ------------------------------------------
    for i in range(2, 9):
        redact(doc, doc[i], FOOTER_RECT)
        place_logo(doc[i], logo_doc, MAIN_CLIP, centre_x=PAGE_W / 2,
                   ink_bottom=641, ink_width=84)

    # --- Page 11 : page de garde « Agenda 2027 » (aucun logo au modèle) ----
    place_logo(doc[10], logo_doc, FULL_CLIP, centre_x=PAGE_W / 2,
               centre_y=320, ink_width=260)

    # --- Pages 12-18 : pages-jours (filigrane + logo bas-gauche) -----------
    daily_sides = {}
    for i in range(11, 18):
        page = doc[i]
        cs_gris, cs_orange = page_cs_names(doc, page, gris_xref, orange_xref)
        side = daily_logo_side(page)
        daily_sides[i] = side
        redact(doc, page, WATERMARK_RECT)        # supprime filigrane LH (+ filets horaires)
        if side == "right":
            redact(doc, page, DAILY_LOGO_RECT_R)
        else:
            redact(doc, page, DAILY_LOGO_RECT)   # supprime le petit logo LH
        ops = watermark_operators(page, icon_paths, cs_gris, cs_orange,
                                  centre=(PAGE_W / 2, 320), size=240)
        ops += lines_operators(daily_lines[i], cs_gris, cs_orange, "daily")
        append_operators(doc, page, ops)
        place_logo(page, logo_doc, MAIN_CLIP,
                   centre_x=402.5 if side == "right" else 73.5,
                   centre_y=622, ink_width=64)

    # --- Pages 19-20 : Notes (filigrane + pied de page) ---------------------
    for i in (18, 19):
        page = doc[i]
        cs_gris, cs_orange = page_cs_names(doc, page, gris_xref, orange_xref)
        redact(doc, page, WATERMARK_RECT)
        redact(doc, page, FOOTER_RECT)
        ops = watermark_operators(page, icon_paths, cs_gris, cs_orange,
                                  centre=(PAGE_W / 2, 340), size=240)
        ops += lines_operators(notes_lines[i], cs_gris, cs_orange, "notes")
        append_operators(doc, page, ops)
        place_logo(page, logo_doc, MAIN_CLIP, centre_x=PAGE_W / 2,
                   ink_bottom=641, ink_width=84)

    # --- Personnalisation légère (v2) ---------------------------------------
    # Cadre fin + losanges : couverture (p.1) et page de garde (p.11)
    deco_frame = make_deco_doc(op_frame())
    for i in (0, 10):
        place_deco(doc[i], deco_frame)
    # Motif « filets + losanges » sous le logo (couverture, page de garde)
    for i, cy in ((0, 445), (10, 440)):
        place_deco(doc[i], make_deco_doc(op_divider(cy)))
    # Gardes blanches (p.2, p.10) : cadre + filigrane losange + logo d'imprimeur
    wm_ops = watermark_operators(None, icon_paths, "/CS1", "/CS0",
                                 centre=(PAGE_W / 2, 335), size=175) + ["Q"]
    deco_garde = make_deco_doc(op_frame() + wm_ops)
    for i in (1, 9):
        place_deco(doc[i], deco_garde)
        place_logo(doc[i], logo_doc, MAIN_CLIP, centre_x=PAGE_W / 2,
                   ink_bottom=632, ink_width=84)
    # Onglets de mois en bord extérieur des pages-jours (p.12-18)
    for i in range(11, 18):
        label = "DÉC." if i <= 14 else "JAN."   # p.12-15 : déc. ; p.16-18 : janv.
        place_deco(doc[i], make_deco_doc(
            op_tab(daily_sides[i], label), with_font=True))

    # --- Nettoyage pré-presse : 2 séparations uniques, aucun résidu CMJN --
    scrub_redaction_artefacts(doc)
    dedupe_spot_objects(doc, gris_xref, orange_xref)

    doc.set_metadata({
        "title": "Agenda ROAPRINT 2027 — 2 couleurs Pantone : Gris ROA / orange hbabi",
        "author": "ROAPRINT",
        "subject": "1ères pages d'agenda (170 x 240 mm) rebrandées ROAPRINT, "
                   "2 séparations Pantone du logo : Gris ROA et orange hbabi",
        "keywords": "ROAPRINT, agenda 2027, Gris ROA, orange hbabi, Pantone, 2C",
        "creator": "make_agenda.py (PyMuPDF)",
    })

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out_path, garbage=4, deflate=True)
    print(f"OK -> {out_path}  ({len(doc)} pages)")


if __name__ == "__main__":
    main()
