# صلاتي: راحتي وسعادتي — د. محمد بولوز
## Maquette éditoriale — Version 2 (6 pages représentatives)

Seconde version réalisée à la suite des remarques de validation de la V1 :
justification arabe par **kashida**, corps agrandi et aéré, versets en noir,
titres allégés, corrections du texte et des références coraniques.

### Livrables

| Fichier | Contenu |
|---|---|
| `output/salati_maquette_6pages_140x210.pdf` | **Maquette V2 — 6 pages**, texte réel sélectionnable, polices incorporées |
| `output/preview/page-1.png … page-6.png` | Aperçus PNG |
| `generate_maquette.py` | **Source modifiable complète** (contenu + moteur de composition) |
| `fonts/` | Polices libres (OFL) |

### Composition de l'extrait (pages représentatives)

1. Titre — cadre allégé, médaillon réduit.
2. Introduction — hamdala, « لماذا أصلي؟ », item 1 (verset طه في **noir**).
3. Items 2–3 (versets العنكبوت والبقرة en noir, références orange).
4. Item 4 (المؤمنون : (1) et (2) chacun sur sa ligne — plus de ligne orpheline)
   puis « المقاصد الشرعية للصلاة ».
5. Hadith « بين الرجل وبين الشرك والكفر ترك الصلاة » **maintenu avec sa
   référence** (« وهو حديث صحيح… »), puis الكليات الخمس (النفس، العقل،
   النسل، المال) avec références uniformisées.
6. « حكم الصلاة… » — unités 1–2 complètes (référence + verset noir + وجه الدلالة).

> Pages représentatives : pour tenir en 6 pages au corps 13 pt, trois passages
> ne sont pas reproduits dans cet extrait (ils seront composés selon la même
> grille dans le livre complet) : la synthèse en 4 puces après l'item 4, la
> liste introductive des cinq مقاصد, et la section « ثانياً: ثمرات الصلاة ».

### Spécifications V2

| Élément | Valeur |
|---|---|
| Format fermé | 140 × 210 mm |
| Tons | Noir 100 % K + **Pantone 144 C** en ton direct (Separation dans le PDF) |
| Corps | Noto Naskh Arabic **13 pt**, interligne **18 pt** (6,35 mm), justifié |
| **Justification** | **Kashida (tatweel)** : l'excédent est absorbé par l'allongement des mots extensibles (plafond 7 mm/mot) + résidu d'espacement plafonné — aucun étirement excessif des espaces inter-mots |
| Versets coraniques | Scheherazade New **16 pt en noir 100 % K** ; filets, losanges et références en Pantone 144 C |
| Hadiths | Scheherazade New 16 pt en Pantone 144 C, filets orange |
| Titres | Noto Kufi Arabic **SemiBold** — H1 16 pt, H2 13 pt, H3 11,5 pt (graisse réduite, hiérarchie par corps et filetage) |
| Marges | Intérieure 17 mm / extérieure 13 mm (inchangées), miroir pair/impair |
| Références | Corps réduit (Kufi 9–11 pt), orange pour les renvois sous les versets |

### Corrections du texte appliquées

- « له.، والصلاة » → « له، والصلاة »
- « الايمان » → « الإيمان » · « المومن » → « المؤمن » · « لـ خمس » → « لخمس »
- المؤمنون : « (2﴾ » → « (2)﴾ » (saut de ligne entre les versets 1 et 2)
- النساء : « تَقُولُونَ)، » → « تَقُولُونَ﴾ »

### Références coraniques — contrôle selon le المصحف المحمدي الشريف
(رواية ورش عن نافع، العدّ المدني الأخير)

Références du manuscrit **corrigées** : طه 13 → **14** ·
العنكبوت 44 → **45** · البقرة 44 (واستعينوا) → **45** ·
المدثر « 43 و44 » → **42 و43**.
Références **ajoutées** pour uniformité : النساء **43** (لا تقربوا الصلاة) ·
العنكبوت **45** (إن الصلاة تنهى) · المعارج **19–22** (هلوعاً).
Vérifiées conformes : الرعد 28 · المؤمنون 1–2 · البقرة 43 و110.

### Régénérer / contrôle technique (ROA PRINT)

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python generate_maquette.py
```

- ✅ Format 140 × 210 mm · ✅ Noir 100 % K · ✅ Pantone 144 C ton direct
  (espace Separation, alternative CMYK 0/29/100/0) · ✅ Polices incorporées
- ⚠ **PDF/X-1a :** le fichier contient uniquement noir + ton direct avec
  polices incorporées (compatible PDF/X dans son principe), mais le profil
  de sortie ICC et la certification PDF/X-1a devront être finalisés par le
  prépresse/imprimeur selon les exigences du RIP de ROA PRINT.
- Fond perdu et traits de coupe : à ajouter par l'imprimeur (fichier au
  format fermé).

### Licences des polices (dossier `fonts/`)

Noto Naskh Arabic, Noto Kufi Arabic, Amiri — SIL Open Font License 1.1.
Scheherazade New — © SIL International, SIL Open Font License 1.1.
