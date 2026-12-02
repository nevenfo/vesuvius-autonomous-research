# EXP-035 — R1.9 : vérité d'orientation par labels — phase 0 de faisabilité (géométrie seule)

**Statut : phase 0 descriptive, non préenregistrée comme test** (aucune hypothèse testée ; aucun label, aucune image,
aucune prédiction lus). Le test flip/noflip contre labels (R1.9) n'était à préenregistrer **que si** des segments
étiquetés à normale nettement rentrante existaient.

## Question
Existe-t-il, parmi les segments publiés porteurs d'`ink-labels` et d'un tifxyz natif, des segments à normale de grille
nettement rentrante, sur lesquels l'AUC flip vs noflip donnerait une vérité physique d'orientation ?

## Méthode (figée avant exécution)
- `inventory.py` : liste S3 des segments avec `ink-labels/` et `mesh/*.tifxyz` natif sur 0841, 0139, 0814, 1667, Paris4,
  0009B, 0500P2 → `inventory.json` (27 segments).
- `classify.py` : classifieur EXP-033 figé (blocs 8×8, MAJ 0,9445, AMB 0,0672, axe = centroïde CT niveau 3), seule
  correction déclarée : gradients sur sommets valides à 8 voisins valides (réserve 5, revue EXP-033). tifxyz à 8–9 µm
  si un volume public correspondant existe, sinon ≈ 2,4 µm (1667, Paris4, 0009B : aucun volume 7,91 µm public).
  Sortie `classify.json`.

## Résultat (2026-12-02)
**0 / 27 segment étiqueté à normale rentrante.** 20 `uniforme sortant` (0139 ×8, 0814, 0841 ×3, 1667 ×6, Paris4
`20230929220926`), 7 `indéterminé` (Paris4 ×7 à majorité 0,73–0,84 et cos médian 0,52–0,78 = sortant majoritaire ;
0009B maj. 0,96 mais 32 % ambigus, cos médian 0,36 ; 0500P2 maj. 0,79, 51 % ambigus, cos médian −0,13).
→ **R1.9 infaisable tel que conçu** : aucun objet pour une vérité physique d'orientation par labels dans le cas
rentrant. Aucune hypothèse testée, aucun critère consommé.

## Apprentissage
- Tous les segments lus (étiquetés) ont une normale de grille majoritairement sortante, où `flip` = ordre publié =
  ordre encré (0841 w00 : AUC 0,83 vs 0,49, EXP-030). Le cas rentrant n'existe que sur des rouleaux non lus (1447).
- Le seul candidat partiellement rentrant (0500P2, hors lignée reader-v2-LO et ink_9um) a un axe radial peu défini
  (51 % ambigus) : test par régions possible mais faible, non prioritaire.
- Conséquence stratégique (revue de cycle, `docs/hypotheses.md`, plan R1.10) : PHerc1447 — cible Grand Prize, 15–18
  segments publiés (≈ 58 cm²), **aucune détection d'encre publiée** — devient la cible directe : inférence d'un
  détecteur figé jamais entraîné sur 1447 sur les SV publiés, **dans les deux ordres**, l'ordre étant tranché segment par
  segment par l'encre elle-même (lettres = preuve auto-portante), plutôt que d'attendre une règle d'orientation.

## Reproductibilité
`python -I experiments/EXP-035/inventory.py <inv.json>` puis `python -I experiments/EXP-035/classify.py <inv.json>
<out.json>` (`.venv-koine`) ; cache tifxyz `vesuvius-work/cache/segments/<roll>/<id>/`. Coût : < 30 min CPU, réseau.
