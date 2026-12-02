# EXP-032 — R1.6 / H-037 : orientation locale des patchs EXP-031 (axe par tranche, cartes de signe)

**Statut : préenregistré le 2026-12-02** (critères écrits avant tout calcul de carte de signe ou d'axe par tranche).

## 1. Obstacle, priorité, gain de lecture
EXP-031 : sur 46,35 cm² produits, seuls ≈ 27 cm² ont une orientation nette ; p2 et p7 (médiane du cosinus ≈ 0) ont
reçu un `--flip-normals` à pile ou face, p0 et p4 ont ≈ 30 % de normales opposées. Une face inversée rend la chaîne
d'encre aveugle sans signe visible (EXP-030, AUC 0,49) : tant que l'orientation n'est pas locale et fiable, aucun
négatif ni positif de lecture n'est interprétable sur ces patchs, ni sur les futurs patchs plissés.
Gain visé : rendre interprétable (ou exclure proprement) ≈ 19 cm² supplémentaires et fixer une règle d'orientation
locale réutilisable par toute croissance future. Niveau de lecture visé : aucun directement (préalable aux zones/lettres).
Connaissance obtenue même en échec : l'ambiguïté vient-elle de l'axe (fixé à z 11620, appliqué à z 5992 et 17192)
ou de la géométrie (plis, sauts de feuillet, écrasement) ?

## 2. Hypothèse et critères
**H-037** : (a) l'ambiguïté de p2 et p7 vient de l'axe hors tranche — avec l'axe recalculé à leur tranche, leur
|médiane du cosinus| ≥ 0,30 ; (b) l'orientation de p0, p2, p4, p7 est **localement cohérente** : chacun est classé
« uniforme » ou « régions » (définitions §4) par la carte de signe avec axe par tranche.
- **Soutenue** : contrôle positif passé (§3) **et** (a) vraie pour p2 et p7 **et** (b) vraie pour ≥ 3 des 4 patchs.
- **Réfutée** : contrôle positif passé **et** ((a) fausse pour p2 et p7 **ou** (b) vraie pour ≤ 1 des 4 patchs).
- **Indéterminée** : contrôle positif échoué (→ audit de la méthode, aucune conclusion sur 1218), ou cas intermédiaires
  ((a) vraie pour un seul des deux ; (b) vraie pour exactement 2 patchs).

## 3. Variables, objets, contrôles
- Manipulées : axe (fixe EXP-031 `4252, 3943` vs par tranche) ; agrégation (patch entier vs blocs).
- Fixées : tifxyz EXP-031 (`vesuvius-work/runs/EXP-031/p<i>/seg`, inchangés), `out4` (EXP-025), formule de normale
  `cross(du, dv)` d'`EXP-030/orientation.py`.
- Axe par tranche : centroïde (y, x) du masque de la prédiction m7 (`…-surface-m7-L0-th0.2.zarr`, niveau 3, > 0) sur la
  tranche niveau 3 la plus proche du z médian du patch, × 8 → niveau 0 ; même procédure que `EXP-025` seed2.json.
- Objet = patch (pas de pseudo-réplication par bloc pour les conclusions ; les blocs ne servent qu'à la classification).
- **Contrôle positif** (avant toute conclusion sur 1218) : les 3 segments publiés PHerc0841 d'EXP-030 (orientation
  connue : sortante, 83–85 % > 0) avec l'axe d'EXP-030, et `out4` (0,956 ; 99 %) : les 4 doivent être classés
  « uniforme », signe sortant. Sinon : indéterminé, audit.
- Contrôle négatif : pour chaque patch, mêmes cartes avec le signe de bloc permuté aléatoirement (rng 0, 200
  permutations) : la fraction couverte par les composantes ≥ 0,5 cm² doit tomber sous le seuil « régions » dans ≥ 95 %
  des permutations, sinon le critère « régions » est jugé non discriminant pour ce patch (→ indéterminé pour ce patch).
- Référence descriptive : p1, p3, p5, p6, p8 (orientation nette en EXP-031) classés de la même façon.

## 4. Méthode et définitions (figées)
- Cosinus par sommet valide = `cross(du, dv)` normalisé · direction radiale sortante horizontale (comme `orientation.py`).
- Blocs de 8 × 8 nœuds de grille (pas 20 vx → ≈ 1,4 mm) ; bloc valide si ≥ 50 % de sommets valides ; signe du bloc =
  signe de la médiane si |médiane| ≥ 0,20, sinon « ambigu ».
- **Uniforme** : blocs ambigus ≤ 20 % des blocs valides **et** ≥ 90 % des blocs non ambigus ont le même signe.
- **Régions** : non uniforme, ambigus ≤ 20 %, et les composantes 4-connexes de même signe d'aire ≥ 0,5 cm²
  couvrent ≥ 80 % des blocs non ambigus (contrôle négatif passé).
- **Incohérent** : sinon → patch exclu de l'analyse d'encre.
- Suite conditionnelle (descriptive, n'entre pas dans H-037) : patch « uniforme » → rendu avec le flip du signe
  majoritaire ; « régions » → rendu sans et avec `--flip-normals`, inférence LO et ink_9um sur les deux, cartes
  composées par masque de région (bloc → pixels × 20) ; `EXP-029/analyze.py` par région ≥ 0,5 cm² ; inspection privée.
- Descriptifs : fidélité à 4 vx par patch (`EXP-025/fidelity.py … 1000 4`) ; surface unique recalculée avec dilatation
  26-voisins des cellules de 20 vx (réserve 5 d'EXP-031).

## 5. Statistiques
4 objets cibles, 4 contrôles positifs, 5 références : décisions par seuils sur objets, aucun test de significativité ;
pas de correction multiple nécessaire (une seule hypothèse composite). Puissance : chaque patch ≈ 15 × 15 blocs
(≈ 225), suffisant pour les fractions ; aires minimales 0,5 cm² ≈ 25 blocs.

## 6. Biais et fuites
Aucun modèle ni label : pas de fuite d'entraînement. Biais du chercheur : le chercheur a vu les fractions globales
d'EXP-031 (pas de carte spatiale ni d'axe par tranche) ; seuils fixés ici avant calcul ; un seul jeu de seuils, aucune
recherche de seuils (cf. EXP-021). Les rendus/inférences conditionnels sont descriptifs.

## 7. Coût
CPU < 15 min (cartes, axes) ; conditionnel : ≤ 4 rendus supplémentaires + 8 inférences GPU (≈ 10 min chacune,
VRAM < 12 Go) ; aucun job lourd concurrent. Plus économique impossible : c'est la mesure directe.

## 8. Reproductibilité
`experiments/EXP-032/signmap.py` (déterministe, rng 0) ; VC3D `a7d4f88` ; sorties agrégées `results.json` ;
cartes et rendus privés sous `vesuvius-work/runs/EXP-032/`.

## 9. Arrêt
Contrôle positif échoué → arrêt, audit de la formule/axe. Aucun second essai sur les seuils.

## 10. Veille consultée : 2026-11-30
villa PR #2449 (`vc_render_tifxyz` : normales de sommet continues pour les couches décalées) — absent de `a7d4f88` ;
peut affecter le rendu des couches dans les plis : noté comme limite, pas de changement d'outil dans cette EXP.

## Résultat (2026-12-02, `results.json`, préenregistrement b34eda5)
**Contrôle positif échoué → H-037 indéterminée ; arrêt et audit (§9), aucun second essai sur les seuils.**
- Contrôle positif : `out4` uniforme (+) ✔ ; les 3 segments 0841 (médianes 0,418–0,434, 83–85 % > 0 : valeurs
  d'EXP-030 reproduites, axe = centre du volume 3851,5) ont 16–18 % de blocs ambigus et une majorité de 0,87–0,90
  (< 0,90) → non « uniformes » ; couverture par régions 0,97–0,98 mais le contrôle par permutation ne passe pas
  (0–2,5 % des permutations sous 0,80) → « indéterminé (contrôle négatif) ».
- Audit : (1) le seuil de majorité 0,90 est au-dessus de ce que donnent des segments publiés réputés bons ;
  (2) le contrôle négatif par permutation ne peut pas discriminer une carte dominée par un signe (une permutation
  garde de grandes composantes) — il n'est informatif que pour des cartes mixtes. Défaut de **méthode**, pas de donnée.
- Exploratoire (non concluant, contrôle échoué) : l'axe par tranche bouge de ≈ 200 à 560 vx selon z
  (z3 ≈ 750 : 4048, 3739 ; ≈ 1450 : 4248, 3962 ; ≈ 2150 : 3700, 3620) mais ne lève pas l'ambiguïté : p2 −0,034,
  p7 0,237 (< 0,30) → la partie (a) serait fausse pour les deux. p2, p4, p7 ont 34–38 % de blocs ambigus (normale
  presque perpendiculaire au rayon : saut ou croisement de feuillet, ou écrasement probable) ; p0 a des régions de
  signe cohérentes (permutations 100 % sous le seuil).
- Conséquence opérationnelle (prudente, indépendante d'H-037) : l'encre de p2, p4, p7 reste ininterprétable ;
  p0 n'est interprétable qu'après rendu par région.
