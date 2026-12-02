# EXP-037 — R1.11 / H-040 : identification de lettres sur PHerc1447 (détecteur indépendant + jugement aveugle)

**Statut : préenregistré le 2026-12-02**, avant toute inférence reader-v2-LO sur w058/w062/`…235910` et avant tout
jugement aveugle. Les identifications du chercheur sont scellées dans `sealed_ids.json`
(sha256 `af9980295ef1c9db18416b3152ac11cc94258e7f67969a969cf9e46b55a394a7`), établies sur les cartes officielles
reader-v4/argus-v3 (EXP-036, exploratoire).

## 1. Obstacle, priorité, gain de lecture
EXP-036 : rangées de formes de type lettre sur PHerc1447 (w062, w058, et la même séquence sur une seconde segmentation
`20250702235910`), visibles dans des prédictions officielles publiques, **sans identification de lettre publiée**.
Gain visé : niveau 2b (caractère) avec statut `Reconnu` sur ≥ 1 glyphe — première identification argumentée de lettres
sur ce rouleau. Connaissance même en échec : les formes ne sont pas reproduites par un détecteur indépendant, ou ne
sont pas identifiables de façon reproductible (pareidolie).

## 2. Hypothèse et critères
**H-040** : au moins un des 8 glyphes scellés (g1–g8) est (C1) reproduit par un détecteur figé jamais entraîné sur
1447 et (C2, C3) identifié à l'aveugle comme la lettre scellée.
Par glyphe :
- **C1 — détection indépendante** : r de Pearson, dans la boîte 640 px, entre la prédiction reader-v2-LO (SV publié,
  ordre publié) et reader-v4 ≥ quantile 99 % d'un nul de 500 boîtes reader-v2-LO tirées aléatoirement (graine 0, boîtes
  ≥ 95 % valides, centre à ≥ 1000 px de toute boîte scellée du même segment) comparées à la boîte reader-v4 du glyphe.
- **C2 — identification aveugle sur carte officielle** (reader-v4) : ≥ 2 des 3 juges donnent la lettre scellée
  (`letter`, pas `alt`). Équivalences déclarées : Σ=Ϲ, Ε=Є, Ω=ω (casse/forme lunaire).
- **C3 — identification aveugle sur notre détecteur** (reader-v2-LO, même boîte) : ≥ 2 des 3 juges donnent la lettre
  scellée.
- **Contrôle des juges** : 8 boîtes de fond reader-v4 (graine 0, segments sans zone candidate `…034159`, `…025628`,
  `…183421`, z_dbg ; ≥ 95 % valides) dans le paquet A, et 8 boîtes de fond reader-v2-LO (graine 0, sorties `flip`
  EXP-034 des 5 segments 1447) dans le paquet B. Un juge qui nomme une lettre avec confiance ≥ 2 sur > 2/8 fonds d'un
  paquet est exclu pour ce paquet ; si < 2 juges valides, C2/C3 = indéterminé pour ce paquet.
- Glyphe **identifié (`Reconnu`)** ssi C1 ∧ C2 ∧ C3. **H-040 soutenue** : ≥ 1 glyphe identifié. **Réfutée** : juges
  valides et 0 glyphe ne passe C2 (formes non identifiables de façon reproductible) ou 0 ne passe C1. **Indéterminée** :
  sinon (contrôles de juges échoués, ou C1 et C2 passés sans C3, etc.).
- Descriptif (non décisionnel) : présence de la séquence g1–g4 sur `20250702235910` (seconde segmentation), correspondance
  visuelle consignée.

## 3. Variables, données, parentés
- SV publiés `PHerc1447/segments/<id>/surface-volumes/8.64um-1.2m-116keV-volume-20250521151220.zarr` (31 couches,
  ordre publié) ; prédictions officielles EXP-036 (`refs/official/`).
- Détecteur indépendant : reader-v2-LO (`runs/EXP-018/train/ckpt_040000.pth`, `.venv-koine`, options EXP-030 :
  `--overlap 0.5 --blend-mode hann --batch-size 8 --no-compile --direction forward`), lignée sans 1447
  (`docs/data/provenance.csv`) ; initialisé depuis ink_9um (sans 1447). Lignées reader-v3/v4/argus-v3 inconnues :
  l'accord C1 est un accord de modèles (R0), d'autant plus faible si parenté (ink_9um commun possible).
- Juges : 3 agents neufs (modèles opus, sonnet, fable), sans accès au dépôt ni au contexte, consigne identique neutre
  (§4) ; images à noms opaques dans un dossier temporaire hors dépôt, ordre mélangé par juge (graines 1, 2, 3).
- Objet = glyphe ; 8 glyphes sur 2 segments.

## 4. Consigne des juges (figée)
« Chaque image est une carte en niveaux de gris (blanc = probabilité élevée d'encre) d'une petite zone de papyrus
carbonisé, environ 5,5 mm de côté. Certaines contiennent une lettre grecque manuscrite (écriture livresque, capitales,
formes lunaires possibles), d'autres seulement des fibres ou du bruit. Pour chaque image, indique la lettre grecque
majuscule la plus probable **au centre** de l'image, ou `aucune` si aucune lettre n'est identifiable, avec une
confiance 1 (faible) à 3 (forte) et une alternative éventuelle. Ne lis aucun autre fichier que les images listées.
Réponds par un tableau `fichier | lettre | confiance | alternative`. »

## 5. Statistiques
Décision par seuils par glyphe ; 8 glyphes, aucune correction (critère conjonctif à trois volets ; hasard d'accord
2/3 juges sur une lettre précise parmi ~24 ≈ 0,5 %). Puissance : 3 juges seulement, assumé.

## 6. Biais et fuites
- Contamination : glyphes et identifications choisis par le chercheur sur cartes officielles (sélection = biais
  assumé ; les juges ignorent les identifications scellées). Juges de la même famille de modèles que le chercheur
  (biais commun possible) : déclaré ; ce n'est pas une validation R4 (papyrologue).
- Aucune donnée 1447 dans l'entraînement de reader-v2-LO ; les formes ne peuvent pas venir de labels 1447 pour C3.
- Pas de modèle de langue : identification glyphe à glyphe, sans restitution.

## 7. Coût
3 SV (≈ 3,5 Go, réseau) ; 3 inférences GPU (< 15 min, VRAM < 12 Go) ; 3 agents juges.

## 8. Reproductibilité
`experiments/EXP-037/{run.sh,boxes.py,judge_decks.py,score.py}` ; sorties privées `vesuvius-work/runs/EXP-037/` ;
agrégats `results.json` ; réponses brutes des juges `judges/*.md` (texte, pas d'image) ; clé des paquets privée.

## 9. Arrêt
Si C1 échoue pour tous les glyphes : audit (alignement des grilles SV/prédiction officielle) avant toute conclusion ;
aucun second jeu de juges ni re-sélection de glyphes sur les mêmes données.

## 10. Veille consultée : 2026-12-02
Voir EXP-036 §Résultat (aucune identification publiée trouvée ; Discord non vérifié).

## Écarts
- 2026-12-02 : un agent juge **neuf par paquet** (6 sessions : A/B × opus, sonnet, fable) au lieu de 3 juges voyant les
  deux paquets — plus strict (C2 et C3 indépendants), décidé avant toute réponse ; critères inchangés.
- `score.py` exécuté avec `-I` : l'affichage console échoue (cp1252) après l'écriture de `results.json` ; sans effet.

## Résultat (2026-12-02, `results.json`, `c1.json`, préenregistrement 8cc875d)
**H-040 indéterminée** : 0 glyphe identifié (C1 ∧ C2 ∧ C3). Juges valides 3/3 par paquet (0 fausse lettre de
confiance ≥ 2 sur 8 fonds, pour chacun des 6).
| Glyphe | Scellé | C1 r (q99 nul) | Votes A (reader-v4) | C2 | Votes B (reader-v2-LO) | C3 |
|---|---|---|---|---|---|---|
| g1 w062 | Ψ (alt Υ) | 0,80 (0,30) ✔ | Υ, Υ, Ω | ✘ | aucune, aucune, Η | ✘ |
| g2 w062 | Γ (alt Τ) | 0,81 (0,27) ✔ | Υ, Ν, aucune | ✘ | Γ, Π, aucune | ✘ |
| g3 w062 | Ο (alt Θ) | 0,79 (0,26) ✔ | Σ, Ε, Ο | ✘ | Ε, Ε, aucune | ✘ |
| g4 w062 | Ι | 0,85 (0,25) ✔ | Ι, Ι, aucune | ✔ | Υ, aucune, Ε | ✘ |
| g5 w058 | Λ (alt Α) | 0,81 (0,28) ✔ | Α, Α, Λ | ✘ | Τ, Ζ, Ε | ✘ |
| g6 w058 | Α | 0,75 (0,30) ✔ | Χ, Χ, Χ | ✘ | Ν, Χ, Ε | ✘ |
| g7 w058 | Α (alt Λ, Δ) | 0,79 (0,27) ✔ | Λ, Λ, aucune | ✘ | aucune ×3 | ✘ |
| g8 w058 | Ω | 0,88 (0,32) ✔ | Ψ, Ω, Ω | ✔ | Ο, Ο, aucune | ✘ |
Attribution : (1) **C1 8/8** — un détecteur jamais entraîné sur 1447 reproduit chaque forme (r 0,75–0,88 vs nul
max 0,47) : l'encre structurée n'est pas un artefact propre aux modèles officiels. (2) **C3 0/8** — défaut de
**résolution du détecteur** (reader-v2-LO donne des taches ; descriptif : la seconde segmentation `…235910` ne montre
qu'un Ο flou), pas absence de lettres. (3) **C2 2/8** — l'identification scellée d'un seul chercheur diverge souvent
du consensus des juges, qui retombe sur les alternatives scellées (g1 Υ, g5 Α, g7 Λ) ou sur une autre lettre unanime
(g6 Χ 3/3) : le maillon faible est l'identification individuelle, pas la lisibilité.
Exploratoire (non concluant, critères non remplis) : consensus des juges A ≥ 2/3 sur g1 Υ, g4 Ι, g5 Α, g6 Χ, g7 Λ,
g8 Ω → prédictions pour un panel de réplication indépendant (EXP-038).
