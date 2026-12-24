# Agenda ROAPRINT 2027 — 2 couleurs Pantone

Reprise des **1ères pages du modèle** « 1ères pages Agenda matahin hbabi 2027 »
(format **170 × 240 mm**, 20 pages), rebrandées aux couleurs et au logo de
**ROAPRINT**.

## Fichier livrable

**`output/Agenda_ROAPRINT_2027.pdf`** — PDF prêt à imprimer (100 % vectoriel,
aucune image RVB, polices du modèle incorporées).

Aperçu planche des 20 pages : `output/apercu_planche_20_pages.png`.

## Les 2 couleurs Pantone (définitions copiées du fichier logo)

Noms de séparations tels qu'ils figurent dans `assets/logo_roa_2024_2C_pantones.pdf` :

| # | Séparation (Pantone) | Valeur de repli | Teintes du logo |
|---|---|---|---|
| 1 | **Gris ROA** | DeviceCMYK `C .59 / M .47 / Y .363281 / K .31` (≈ RVB 89/96/107) | 100 % (texte « ROA PRINT »), 56 % (C central) |
| 2 | **orange hbabi** | DeviceRGB `.898039 / .580392 / .0156863` (≈ RVB 229/148/4) | 100 %, 75 %, 31 % (losanges) |

Le fichier final ne contient que **ces 2 objets de séparation** : les teintes
du modèle « dris seram » (brun) sont transférées à **Gris ROA** et celles de
« rouge SERAM » (doré) à **orange hbabi**, à pourcentage égal — toute la
maquette (titres, filets, calendriers, textes FR/AR, jours en teinte…) passe
donc automatiquement dans la palette ROAPRINT. Les textes blancs en réserve
(`0 0 0 0 k`) sont conservés tels quels, sans encre.

## Logos remplacés

Le logo vectoriel ROA PRINT d'origine (conservant ses 2 séparations) remplace
le logo « LH » du modèle :

- **p. 1 (couverture)** : logo complet avec signature, centré ;
- **p. 3–9 et p. 19–20 (pied de page)** : losange + « ROA PRINT » (sans la
  signature, trop fine à cette taille), au-dessus du filet à chevrons ;
- **p. 12–18 (pages-jours)** : petit logo en bas de page — à gauche sur les
  pages paires, à droite sur les pages impaires (gabarits miroirs du modèle) —
  et **filigrane** redessiné aux formes du losange ROA en teintes allégées
  (orange 15 % / 11,25 % / 4,65 %, gris 8,4 %), sous les filets horaires
  retracés en orange 100 % pointillé ;
- **p. 11 (page de garde « Agenda 2027 »)** : logo complet ajouté au centre
  (le modèle n'en comportait pas) ;
- **p. 19–20 (Notes)** : filigrane losange + filets retracés en gris 62 %.

## Personnalisation graphique légère (v2)

Quatre touches discrètes, toujours limitées aux 2 encres Pantone :

- **Cadre fin** Gris ROA 28 % (à 8,5 mm du bord, hors massicotage) avec un
  losange orange centré sur les bords haut et bas — couverture, gardes
  blanches (p. 2 et 10) et page de garde (p. 11) ;
- **Motif « filets + losanges »** sous le logo ROA PRINT (couverture et
  page de garde) : filets gris 45 %, losange central orange 100 % ;
- **Gardes p. 2 et 10** (vierges au modèle) : filigrane losange au centre
  et petit logo d'imprimeur en pied de page, dans le cadre ;
- **Onglets de mois** sur les pages-jours (p. 12–18) : pastille
  verticale orange en bord extérieur — « DÉC. » à gauche/droite selon la
  page, « JAN. » à partir du 1ᵉʳ janvier — texte blanc pivoté.

## Contenu des 20 pages (inchangé par rapport au modèle)

1. Couverture · 2. Page blanche · 3. Mémento · 4. Jours fériés 2027 ·
5. Calendrier annuel 2027 · 6–9. Planning annuel 2027 (FR/AR, mois hégiriens) ·
10. Page blanche · 11. Page de garde Agenda 2027 · 12–18. Pages-jours
du 28 décembre 2026 au 3 janvier 2027 (horaires 8 h–20 h, Notes, encadré @) ·
19–20. Notes lignées.

## Régénérer le fichier

```bash
pip install pymupdf
python3 make_agenda.py [agenda_modele.pdf] [logo_roa.pdf] [agenda_sortie.pdf]
```

Par défaut, le script prend `sources/agenda_modele_2027.pdf`,
`assets/logo_roa_2024_2C_pantones.pdf` et écrit
`output/Agenda_ROAPRINT_2027.pdf`. Voir les constantes commentées de
`make_agenda.py` pour le détail des zones de logo, des teintes et du
nettoyage pré-presse (suppression des résidus CMJN des redactions,
déduplication des séparations).

## Nouvelle conception (v3) — `make_agenda_nouveau.py`

Conception entièrement nouvelle, inspirée uniquement du logo ROA PRINT
(le **losange**, motif central de la marque) : compositions épurées,
grands blancs, grille régulière, orange utilisé avec parcimonie
(barres, chiffres clés, annotations de fêtes). Le fichier de référence
n'est utilisé **que comme source de contenu** — toutes les informations
calendaires sont reprises fidèlement (dates, jours, mois, fêtes
nationales et religieuses, mentions du planning, horaires 8 h–20 h) ;
seules les formes de présentation arabes du modèle sont converties en
arabe logique (rendu identique). Les graphies du modèle sont conservées
verbatim (« Calendriel annuel 2027 », « Passepeort »), de même que la
mention « Jour de l’An » sur la page du 30 décembre 2026, telle que
placée au modèle.

Mise en page par page :

- **Couverture** : losange central, grand logo ROA PRINT, « AGENDA »
  chasseurs, « 2027 » en grand orange, trios de losanges ;
- **Gardes** (p. 2 et 10) : losanges concentriques très clairs au centre,
  petit logo en pied ;
- **Mémento** : champs bilingues FR/AR avec filet d'écriture, bloc
  « En cas d'urgence, prévenir » ;
- **Jours fériés 2027** : sections Fêtes Nationales / Fêtes Religieuses ;
- **Calendriel annuel 2027** : 12 mois, dimanches en orange, jours
  fériés cerclés d'orange ;
- **Planning annuel 2027** (4 pages × 3 mois) : jour FR, jour hégirien
  en orange, jour arabe ; annotations de fêtes et étiquettes de mois
  hégiriens en orange sous la ligne ; mois hégiriens couverts indiqués
  en tête de chaque mois ;
- **Pages-jours** (28 déc. 2026 – 3 janv. 2027) : jour FR + n° orange à
  gauche, jour arabe + n° hégirien orange à droite, mois tifinagh au
  centre ; horaires 8–20, bloc Notes et « @ » en symétrie selon le côté
  (comme au modèle) ;
- **Notes** (p. 19–20) : pages lignées.

Technique : ReportLab avec tons directs `CMYKColorSep`
(« Gris ROA » / « orange hbabi »), logo vectoriel importé par PyMuPDF
(`show_pdf_page`), puis déduplication des séparations sur les objets
d'origine du logo. Polices libres embarquées en sous-ensembles
(`assets/fonts/`, licences OFL incluses) : Poppins (latin), Amiri
(arabe — couverture complète des formes de présentation), Noto Sans
Tifinagh. Audit du fichier généré : 20 pages 170 × 240 mm exactement,
**exactement 2 objets `/Separation`** (Gris ROA, orange hbabi), **0**
opération CMJN/RVB/gris non nulle, **0** image matricielle, polices
100 % embarquées.

```bash
pip install pymupdf reportlab arabic-reshaper python-bidi
python3 make_agenda_nouveau.py [base.pdf] [logo_roa.pdf] [sortie.pdf]
# défaut : work/build_nouveau_base.pdf + assets/logo_roa_2024_2C_pantones.pdf
#      -> output/Agenda_ROAPRINT_2027_Nouvelle_Conception.pdf
```

Aperçu : `output/apercu_planche_nouvelle_conception.png`.
