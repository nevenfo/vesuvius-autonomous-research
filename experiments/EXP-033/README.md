# EXP-033 — R1.7 / H-038 : classifieur d'orientation locale recalibré, contrôle positif indépendant sur PHerc1447

**Statut : préenregistré le 2026-12-02** (critères écrits avant tout calcul sur PHerc1447 et avant toute
nouvelle classification des patchs 1218 ; les données de calibration 0841 ×3 + `out4` ont déjà été vues en EXP-030/032).

## 1. Obstacle, priorité, gain de lecture
EXP-032 a échoué sur sa propre méthode (seuil de majorité 0,90 trop haut pour des segments publiés réputés bons ;
contrôle par permutation non discriminant sur cartes dominées par un signe). Sans règle d'orientation **validée hors
de 0841**, chaque négatif d'encre sur 1218 (EXP-029/031) reste ininterprétable et toute croissance future aussi.
Gain visé : une règle d'orientation sans label, fixée sur calibration puis testée sur un rouleau indépendant acquis
avec le même scanner que 1218, avant application gelée à 1218. Niveau de lecture visé : aucun directement (préalable).
Connaissance obtenue même en échec : la normale de grille + axe radial prédit-elle ou non l'ordre des couches publié
sur un autre rouleau ? (sinon la règle EXP-030 est propre à 0841).

## 2. Hypothèse et critères
**H-038** : le classifieur recalibré (§4, seuils fixés sur calibration seule), appliqué sans retouche aux segments
publiés de PHerc1447, prédit l'orientation de rendu qui reproduit l'ordre des couches du surface-volume publié.
Unité = segment (objet). Vérité terrain par segment (§3) : `flip`, `noflip` ou `indéterminée` (exclu).
Prédiction par segment : classe « uniforme » → signe majoritaire + → `flip`, − → `noflip` ; autre classe → aucune.
Soit N = segments à vérité déterminée, n = ceux qui reçoivent une prédiction, k = prédictions correctes.
- **Soutenue** : N ≥ 8 **et** n/N ≥ 0,60 **et** k/n ≥ 0,90 **et** contrôle négatif passé.
- **Réfutée** : N ≥ 8 **et** (k/n < 0,80 **ou** n/N < 0,40).
- **Indéterminée** : N < 8, contrôle négatif échoué, ou cas intermédiaires.
Si la vérité ne prend qu'une valeur sur les N segments, la conclusion porte la mention « testée dans un seul sens ».

## 3. Variables, objets, contrôles
- Calibration (déjà vue, déclarée) : PHerc0841 ×3 (`tifxyz_9.366`, cache EXP-030) et 1218 `out4` (EXP-025).
- Test indépendant : les 15 segments publiés de PHerc1447 ayant `mesh/<id>-on-20250521151220-8.64um.tifxyz` et
  `surface-volumes/8.64um-1.2m-116keV-volume-20250521151220.zarr` (31 couches), volume
  `PHerc1447/volumes/20250521151220-8.640um-1.2m-116keV-masked.zarr` (8,64 µm, 116 keV, ESRF : même acquisition
  que 1218). Segments listés par S3 au moment de l'exécution ; `raw/` et tout segment sans les deux fichiers exclus.
  Jamais utilisé par nous auparavant ; aucun modèle ni label n'intervient (pas de fuite d'entraînement possible).
- **Vérité par segment** : fenêtre de 1024 × 1024 px du SV (à l'échelle du SV) choisie déterministiquement comme la
  fenêtre (pas 256) de fraction valide maximale ; rendu VC3D `a7d4f88` **par défaut** (sans `--flip-normals`)
  `--scale 1 -g 0 -n 31` sur cette fenêtre (`--crop-*`), volume distant. Corrélation de Pearson couche publiée j ↔
  couche rendue k sur les pixels valides des deux ; r_same = moyenne_j corr(j, j), r_rev = moyenne_j corr(j, 30 − j).
  `noflip` si r_same − r_rev ≥ 0,20 et r_same ≥ 0,50 ; `flip` si r_rev − r_same ≥ 0,20 et r_rev ≥ 0,50 ;
  sinon `indéterminée`. Contrôle d'alignement : corrélation couche centrale publiée 15 ↔ rendue 15 (commune aux deux
  ordres) ≥ 0,50, sinon `indéterminée` (rendu non aligné dans le plan).
- Hypothèse auxiliaire déclarée : l'ordre publié est physiquement correct (vrai pour 0841, EXP-030 : AUC 0,83) ;
  le test valide donc la règle contre la convention publiée, pas contre l'encre.
- **Contrôle négatif (décalage spatial de l'axe)** : même classification avec l'axe déplacé de ±1,5 × la largeur du
  volume en x puis en y (4 décalages). Passé si l'exactitude moyenne k/n des 4 décalages ≤ 0,75 ou si leur
  couverture moyenne n/N ≤ 0,40 (la prédiction dépend de l'axe vrai). Si toutes les vérités sont identiques et que
  le décalage n'y change rien, le contrôle est déclaré non informatif → indéterminée.

## 4. Méthode (figée)
- Cosinus par sommet = `cross(du, dv)` normalisé · direction radiale sortante horizontale (`EXP-030/orientation.py`).
- **Axe** (tous objets, y compris 0841 et 1218) : centroïde (y, x) du masque CT > 0 érodé (2 itérations) sur la
  tranche niveau 3 la plus proche du z médian du segment, × 8 + 4 → niveau 0. (Remplace le centre du volume pour 0841
  et la prédiction m7 pour 1218 : règle unique applicable à tout rouleau.)
- Blocs 8 × 8 nœuds ; valide si ≥ 50 % de sommets valides ; signe = signe de la médiane si |médiane| ≥ 0,20, sinon
  ambigu (inchangé).
- **Seuils calibrés par règle** sur les 4 objets de calibration avec cet axe : `MAJ = max(0,75, min(majorité) − 0,05)`,
  `AMB = min(0,30, max(fraction ambiguë) + 0,05)`. Si un objet de calibration n'est pas classé uniforme de signe +
  avec ces seuils (ce qui ne peut arriver que si MAJ ou AMB est borné), arrêt : indéterminée.
- **Uniforme** : ambigus ≤ AMB et majorité ≥ MAJ.
- **Régions** (descriptif seulement, non testé ici) : non uniforme, ambigus ≤ AMB, signe minoritaire ≥ 10 % des
  blocs signés, fraction des blocs minoritaires dans des composantes 4-connexes ≥ 0,5 cm² ≥ 0,50, et cette
  fraction dépasse celle de ≥ 95 % de 200 permutations des signes (rng 0). La statistique porte sur le **signe
  minoritaire** seul (corrige le défaut d'EXP-032).
- **Incohérent** : sinon.
- Application à 1218 (seulement si H-038 soutenue) : classes et flip prescrit pour `out4`, p0–p8 avec seuils gelés ;
  patchs uniformes → flip du signe majoritaire, régions/incohérents → exclus de l'analyse d'encre (rendu par
  région = EXP ultérieure).

## 5. Statistiques
Décision par seuils sur ≤ 15 objets ; une seule hypothèse ; pas de correction multiple. Puissance : avec n = 10 et
10/10 correctes, borne inférieure de Wilson 95 % ≈ 0,72 (reportée) ; la décision reste celle du §2.

## 6. Biais et fuites
Aucune donnée 1447 vue avant ce commit (seuls la liste S3 des segments, un `meta.json` et un `.zarray` lus pour la
faisabilité). Seuils déterminés par règle écrite ici, non choisis après observation. Un seul jeu de paramètres ;
aucun second essai (cf. EXP-021). Les 6 contrôles d'`independence.md` §3 sont sans objet (aucun modèle) sauf la
contamination du chercheur, traitée par ce préenregistrement.

## 7. Coût
CPU < 30 min (cartes, axes) ; 15 rendus VC3D de 1024² × 31 couches en streaming (≈ 1–3 min chacun) ; téléchargement
≈ 15 × 32 Mo de SV + chunks de volume (≤ 5 Go cache évictable). Aucun GPU.

## 8. Reproductibilité
`experiments/EXP-033/orient.py` (déterministe, rng 0) et `truth.py` ; VC3D `a7d4f88` ; sorties agrégées
`results.json` ; rendus et fenêtres privés sous `vesuvius-work/runs/EXP-033/`.

## 9. Arrêt
Contrôle de calibration échoué → arrêt (indéterminée). N < 8 → indéterminée, pas d'ajout de rouleau a posteriori dans
cette EXP. Aucun second essai sur les seuils.

## 10. Veille consultée : 2026-11-30
villa PR #2449 (normales de sommet continues dans `vc_render_tifxyz`) absent de `a7d4f88` : sans effet sur l'ordre
des couches à l'échelle d'une fenêtre ; PR #2556 (`--flip` agit sur les pixels, distinct de `--flip-normals`).

## Résultat (2026-12-02, `results.json`, préenregistrement 970dd25, exécution 7b251d5)
**H-038 indéterminée (intermédiaire), testée dans un seul sens ; le test ne discrimine pas. Aucune application à 1218.**
- Calibration (axe = centroïde CT par tranche) : 0841 ×3 majorité 0,994–0,998, ambigus 0,004–0,017 ; `out4` 1,0 / 0
  → `MAJ` 0,9445, `AMB` 0,0672 ; 4/4 uniformes + (le nouvel axe lève l'essentiel des ambiguïtés d'EXP-032 sur 0841).
- PHerc1447 : 18 segments retenus par la règle S3 (15 attendus ; + w058/w060/w062). Vérité **18/18 `flip`**
  (r_rev 0,94–0,99, corrélation centrale ≥ 0,95). Classes : 10 uniformes, 2 régions, 6 incohérents.
  N = 18, n = 10 (n/N 0,556 < 0,60), k = 9 (k/n 0,90 ; Wilson 95 % inf. 0,60). Seule erreur : `…164303733`
  (uniforme, normale rentrante 0,959) prédit `noflip`.
- Contrôle négatif (axe décalé) : k/n moyen 0,52, n/N moyen 0,26 → passé selon §3.
- Écarts : 18 segments au lieu de 15 (règle appliquée telle quelle ; sans les 3 ajoutés : 6/7, n/N 7/15, même verdict) ;
  4 SV compressés blosc lus par `zarr.open_array` ; reprise réseau dans `orient.py` ; fenêtre de `…160708188` à 11,7 %
  valides (sans elle 10/17, même verdict). Aucun n'altère la conclusion.

## Revue (`scientific-reviewer`, 2026-12-02) : PASS
1. Critique : vérité constante, y compris pour des normales nettement rentrantes (`…164303733`, `…164121265`,
   `…163549332`) → le SV publié = rendu VC3D par défaut inversé, quel que soit le signe de la normale : c'est une
   **convention de rendu** (déjà 3/3 sur 0841), pas une vérité géométrique. « Toujours flip » ferait 18/18 ; k/n ne
   mesure que la part de normales sortantes.
2. Critique : hypothèse auxiliaire (ordre publié physiquement correct) et classifieur incompatibles sur les segments
   rentrants ; « vrai pour 0841 » ne repose que sur un segment étiqueté.
3. Majeur : le contrôle négatif par axe lointain fait chuter la couverture mécaniquement ; peu diagnostique.
4. Majeur : décision au bord (k/n = 0,90) ; pseudo-réplication (w058/w060/w062 voisins).
5. Risque : gradients calculés avec sommets invalides (`EXP-032/signmap.py`) ; centroïde CT ≠ umbilicus.
Conclusion admissible : ni le classifieur ni l'ordre publié ne sont validés physiquement ; deux explications restent
ouvertes — (a) convention fixe par rapport au maillage + enroulements mixtes (ordre publié physiquement faux sur les
segments rentrants) ; (b) enroulements homogènes, classifieur faussé (axe, bords). Expérience discriminante → R1.8.
