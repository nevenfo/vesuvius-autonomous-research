# EXP-034 — R1.8 / H-039 : vérité physique d'orientation par l'encre sur PHerc1447

**Statut : préenregistré le 2026-12-02** (avant tout rendu `--flip-normals`, toute inférence et tout calcul de la
statistique d'encre sur PHerc1447 ; les prédictions EXP-030 de 0841 w00 ont déjà été vues en AUC, pas avec cette
statistique).

## 1. Obstacle, priorité, gain de lecture
EXP-033 : sur 1447 comme sur 0841, le SV publié est toujours le rendu VC3D par défaut inversé, quel que soit le signe
radial de la normale de grille. Deux explications (revue EXP-033) : (a) convention fixe par rapport au maillage, et
l'ordre publié est physiquement faux sur les segments à normale rentrante ; (b) l'enroulement est homogène et le signe
radial (axe centroïde CT, bords) est faux. Tant que ce n'est pas tranché, aucune règle d'orientation n'est applicable à
1218 et tout négatif d'encre y reste ininterprétable. Gain visé : une vérité **physique** (face qui porte l'encre).
Connaissance même en échec : si l'encre est trop rare sur ces segments, on sait qu'il faut une autre référence.

## 2. Hypothèse et critères
**H-039 (b ↔ a)** : sur les segments 1447 à normale nettement rentrante, la face encrée est celle prédite par le signe
radial (`noflip`) et non par la convention (`flip`).
Segments : rentrants R = `20250502185519-auto_grown_20250502164303733`, `20250502184845-auto_grown_20250502164121265`,
`20250502184201-auto_grown_20250502163549332` ; témoins sortants T = `20250502180748-auto_grown_20250502160748721`,
`20250502182142-auto_grown_20250502161324419` (même campagne de croissance, z proches).
Pour chaque segment, ordre encré = `flip`, `noflip` ou `indéterminé` (§4).
- **Contrôle positif** (préalable) : 0841 w00 classé `flip` par la statistique (EXP-030 : flip AUC 0,825, défaut 0,49)
  **et** ≥ 1 des 2 témoins T déterminé `flip`, aucun témoin déterminé `noflip`. Sinon : indéterminée, audit.
- **Soutenue (b)** : contrôle passé **et** ≥ 2 des 3 segments R déterminés `noflip`, aucun déterminé `flip`.
- **Réfutée (→ a)** : contrôle passé **et** ≥ 2 des 3 segments R déterminés `flip`, aucun déterminé `noflip`.
- **Indéterminée** : sinon (dont < 2 segments R déterminés, ou résultats mixtes = enroulement réellement mixte possible,
  rapporté tel quel).

## 3. Variables, données, parentés
- Manipulée : ordre des couches (`vc_render_tifxyz` sans / avec `--flip-normals`).
- Fixées : VC3D `a7d4f88`, `--scale 1 -g 0 -n 31`, segment entier (`--auto-crop` interdit : grille complète),
  `tifs_to_sv.py`, volume `PHerc1447/volumes/20250521151220-8.640um-1.2m-116keV-masked.zarr` (distant).
- Détecteur figé : reader-v2-LO (`vesuvius-work/runs/EXP-018/train/ckpt_040000.pth`, `.venv-koine`, mêmes options
  qu'EXP-030) — lignée reader-v2, aucun segment 1447 dans `docs/data/provenance.csv`. Pas d'autre modèle (une seule
  configuration, pas de meilleur-de-N).
- Objet = segment ; 5 segments 1447 + 0841 w00 (calibration de la statistique, déjà prédite en EXP-030 :
  `runs/EXP-030/pred_own.tif` = défaut, `runs/EXP-030/flip/pred_own.tif` = flip).

## 4. Statistique d'encre sans label (figée)
Sur les pixels valides communs aux deux rendus (couche 15 > 0 dans les deux), à 1 mm du bord du masque (érosion
1 mm / taille de pixel) :
- S = moyenne des prédictions des 1 % de pixels les plus hauts − médiane des prédictions (contraste de queue).
- Rapport ρ = S_flip / S_noflip. `flip` si ρ ≥ 1,5 ; `noflip` si ρ ≤ 1/1,5 ; sinon `indéterminé`.
- Plancher : si max(S_flip, S_noflip) < S_défaut(0841 w00) (le contraste du rendu faux de 0841, bruit de référence),
  `indéterminé` (pas d'encre détectable).
- Contrôle négatif : même statistique sur une permutation circulaire des colonnes de la carte de prédiction n'est pas
  pertinente (S invariant) ; on rapporte à la place la carte privée de chaque côté, inspectée **après** décision,
  à l'aveugle de l'ordre (noms de fichiers permutés par graine 0), comme description : traits non miroir oui/non.

## 5. Statistiques
Décisions par seuils sur 3 + 2 objets ; une hypothèse ; aucun test de significativité. Puissance faible assumée :
l'expérience vise à trancher qualitativement (a) vs (b) ; un résultat mixte est informatif et rapporté.

## 6. Biais et fuites
Pas de fuite d'entraînement (1447 absent de la lignée reader-v2). Le chercheur connaît la vérité de convention
(flip) et les signes radiaux ; la décision est mécanique (§4) avant toute inspection visuelle. Le choix des segments
R/T est fixé ici à partir d'EXP-033 (signes radiaux), pas de l'encre.

## 7. Coût
10 rendus de segments entiers (auto_grown, petits) en streaming CPU ; 10 inférences GPU (VRAM < 12 Go, ≈ 1–5 min
chacune) ; < 2 h au total ; aucun job lourd concurrent.

## 8. Reproductibilité
`experiments/EXP-034/inkside.py` (statistique, décision ; déterministe) ; commandes de rendu/inférence dans les logs
privés `vesuvius-work/runs/EXP-034/<seg>/{noflip,flip}/` ; sorties agrégées `results.json` (aucune image publiée).

## 9. Arrêt
Contrôle positif échoué → arrêt, audit de la statistique ; aucun second essai sur ρ ou le plancher.

## 10. Veille consultée : 2026-11-30
Aucune publication nouvelle sur l'orientation des segments ; PR villa #2449 (normales continues) non intégrée à
`a7d4f88`, sans effet attendu sur l'ordre global des couches.

## Résultat (2026-12-02, `results.json`, préenregistrement f2688e7)
**Contrôle positif échoué → H-039 indéterminée ; arrêt et audit (§9), aucun second essai sur ρ ou le plancher.**
| Objet | S_noflip | S_flip | ρ | Décision |
|---|---|---|---|---|
| 0841 w00 (calibration) | 87,24 | 115,60 | 1,325 | indéterminé (attendu `flip`) |
| R `…164303733` | 34,53 | 63,57 | 1,84 | indéterminé (plancher) |
| R `…164121265` | 39,47 | 74,63 | 1,89 | indéterminé (plancher) |
| R `…163549332` | 25,31 | 79,24 | 3,13 | indéterminé (plancher) |
| T `…160748721` | 24,14 | 50,58 | 2,10 | indéterminé (plancher) |
| T `…161324419` | 33,89 | 35,82 | 1,06 | indéterminé |
- Audit : (1) le contraste de queue n'est pas spécifique à la face : sur w00 le rendu faux (AUC 0,49) garde S = 87
  → ρ 1,33 malgré un écart d'AUC de 0,34 ; (2) le plancher compare des S entre volumes (0841 vs 1447) : non
  transposable, il élimine mécaniquement tous les 1447 ; (3) pixels communs après érosion 17–39 % sur 1447.
  Défaut de **méthode** (statistique sans label mal calibrée), pas de donnée.
- Exploratoire (non concluant, contrôle échoué ; le chercheur a désormais vu ces ρ) : ρ > 1,5 dans le sens `flip`
  pour les 3 segments rentrants et 1 témoin, ce qui irait vers la convention de publication (explication b de la revue
  EXP-033 : ordre publié correct, signe radial faux) ; ne vaut pas preuve.
- Cartes privées à l'aveugle (`vesuvius-work/runs/EXP-034/blind/`, clé séparée) non jugées : jugement humain
  facultatif.
- Rendus/inférences : 10 + 10 en ≈ 6 min, VRAM < 12 Go. Coût négligeable.
