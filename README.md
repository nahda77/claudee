# صلاتي: راحتي وسعادتي — د. محمد بولوز
## Maquette éditoriale professionnelle (Première étape — 6 pages)

Nouvelle conception éditoriale du livre, réalisée à partir du texte intégral
fourni (aucun mot supprimé, reformulé ni ajouté ; seuls les retours de ligne
et la ponctuation typographique sont normalisés).

### Livrables

| Fichier | Contenu |
|---|---|
| `output/salati_maquette_6pages_140x210.pdf` | **Maquette PDF 6 pages** — texte réel sélectionnable (non vectorisé en image), polices incorporées |
| `output/preview/page-1.png … page-6.png` | Aperçus PNG pour validation rapide à l'écran |
| `generate_maquette.py` | **Source modifiable complète** — contenu textuel verbatim + moteur de composition (à réutiliser pour le livre entier) |
| `fonts/` | Polices libres (OFL) utilisées |

### Contenu des 6 pages (extrait représentatif et continu)

1. **Page de titre** — médaillon géométrique islamique vectoriel, double cadre,
   titre en Kufi, auteur.
2. **Introduction** — hamdala, « لماذا أصلي؟ », items numérotés 1–2 avec versets.
3. **Suite** — items 3–4, synthèse en puces à losange.
4. **المقاصد الشرعية للصلاة** — مقاصد أصلية وتابعة + الكليات الخمس + حديث
   « بين الرجل وبين الشرك والكفر ترك الصلاة » en bloc orange.
5. **ثمرات الصلاة النفسية والاجتماعية** — حديث « أرحنا بها يا بلال » et verset
   المعارج en blocs orange.
6. **حكم الصلاة ومنزلتها…** — rubrique « الآيات الدالة على وجوب الصلاة »,
   première unité complète (référence + verset + وجه الدلالة) en guise de
   modèle pour la suite du chapitre (unités 2–22 du manuscrit).

> L'extrait s'arrête à la fin de l'unité 1 de la rubrique « أ ». Après
> validation graphique, la même grille et le même script s'appliqueront au
> livre entier (le flux se poursuit automatiquement page après page).

### Spécifications techniques

- **Format fermé :** 140 × 210 mm.
- **Deux tons directs uniquement :** Noir 100 % K + **Pantone 144 C**.
  Le PDF livré contient l'orange en espace **Separation « PANTONE 144 C »**
  (teinte pleine, alternative CMYK 0/29/100/0 pour le rendu écran) : il est
  directement séparable en offset deux plaques. Aucun autre ton (pas de gris,
  pas de RVB résiduel — vérifié par script).
- **Grille :** marges miroir pour livre arabe relié à droite — intérieur
  (reliure) 17 mm / extérieur 13 mm, largeur de justification 110 mm ;
  en-têtes avec filet, étoile à huit branches discrète et losanges centraux ;
  folios dans un losange orange, côté extérieur, alternance pair/impair ;
  titre courant : nom du livre au recto, titre de section au verso.
- **Typographie :**
  - Corps : **Noto Naskh Arabic** 11,5 pt, justifié, interlignage 5,65 mm,
    noir 100 % K ; amorces en gras (Noto Naskh Bold) via markdown `**…**`.
  - Versets et hadiths : **Scheherazade New** 14 pt orange Pantone 144 C,
    centrés entre deux filets orange à losange central ; référence de sourate
    en petit corps Kufi orange sous le verset.
  - Titres : **Noto Kufi Arabic** (SemiBold/Bold), noir, avec filet et
    losange orange ; références (réf. de versets) en corps réduit.
  - ﷺ, ﴿ ﴾, vocalisation complète (tradition Warsh conservée telle que
    fournie) : composition HarfBuzz (ligatures, diacritiques, sens RTL).
- **Motifs :** géométriques islamiques fins (étoiles à huit branches,
  octogones, losanges) dessinés en vectoriel natif dans le script — aucune
  image raster.

### Régénérer la maquette

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python generate_maquette.py
# → output/salati_maquette_6pages_140x210.pdf (+ aperçus PNG)
```

Prérequis : Python 3.11+, `fpdf2`, `uharfbuzz` (mise en forme arabe),
`pikepdf` (conversion spot), `PyMuPDF` optionnel (aperçus).

### Notes d'impression offset

- Fichier prêt pour séparation deux tons (Noir K + spot Pantone 144 C) ;
  fond perdu et traits de coupe à ajouter par l'imprimeur selon son flux
  (maquette au format fermé, sans fond perdu).
- L'interlignage du corps (5,65 mm) est optimisé pour tenir l'extrait en
  6 pages ; pour le livre complet, il pourra être légèrement augmenté
  (pagination libre) sans changer la grille.

### Licences des polices (dossier `fonts/`)

Noto Naskh Arabic, Noto Kufi Arabic — © Google, SIL Open Font License 1.1.
Scheherazade New — © SIL International, SIL Open Font License 1.1.
