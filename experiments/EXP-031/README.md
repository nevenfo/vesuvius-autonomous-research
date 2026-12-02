# EXP-031 — R1.5 / H-036 : étendre la surface propre sur PHerc1218 et y appliquer la chaîne d'encre orientée

**Statut : préenregistré le 2026-11-27** (critères écrits avant toute croissance).

## Question
Un seul patch de 4,11 cm² sans lettre (EXP-029) ne dit rien du rouleau. La chaîne automatique (EXP-025) passe-t-elle
à l'échelle — plusieurs spires, plusieurs hauteurs — sans intervention, et la chaîne d'encre orientée (EXP-030) y
trouve-t-elle des lettres candidates ?

## Protocole
1. Graines : `seeds.py` (déterministe, rng 0) dans la fenêtre des normal-grids déjà locales (centre = graine EXP-025
   4324 5292 11620, demi-côté 1 300, marge 500) ; 3 tranches z = 11020, 11620, 12220 ; 3 graines par tranche ;
   rayon 40–70 % ; support local ≥ p90 ; séparation ≥ 700 voxels ; graine dans le CT érodé.
2. Croissance : `vc_grow_seg_from_seed` avec `experiments/EXP-025/params4.json` inchangé (mode `default`,
   60 générations, normal-grids locales), volume masqué distant, une graine à la fois, limite 20 min par graine.
3. Par patch : surface (`meta.json`), temps, fidélité (`EXP-025/fidelity.py`, 1 000 sommets, 2 voxels) ; orientation
   (`EXP-030/orientation.py`, axe = centroïde de la prédiction) ; rendu 31 couches (`--flip-normals` si normale
   sortante) ; inférence reader-v2-LO et ink_9um ; `EXP-029/analyze.py` (zones candidates, accord, contrôles).
4. Surface unique cumulée : union des sommets valides voxélisés à 20 voxels (pas de la grille), patch `out4` inclus ;
   aire = Σ aires × (cellules uniques / cellules totales).

## Amendement avant toute croissance (2026-11-27)
La fenêtre locale (±800 voxels utiles) ne laissait que 2 graines admissibles (bande de rayon × séparation). Un fichier
`.grid` couvrant un plan entier, toutes les normal-grids de 1218 sont téléchargées (cache évictable, ≈ 38 000 fichiers) ;
la fenêtre devient le volume entier (`seeds.py … 3800 3800 11623 11700 6000,11620,17200 3 0 700`), tranches z = 6000,
11620, 17200 (≈ 25/50/75 % de la hauteur). Graines obtenues : 9 (rayon 0,43–0,70), `vesuvius-work/runs/EXP-031/seeds.json`.
Aucun résultat de croissance n'était connu lors de l'amendement.

## Hypothèse et critères
**H-036** : sans intervention, ces 9 graines + `out4` donnent ≥ 40 cm² de surface **unique** cumulée, avec une fidélité
médiane ≥ 85 % à 2 voxels, en ≤ 3 h machine au total.
Réfutée si l'une des trois conditions échoue ; attribuer (graines, données, outil, chevauchements).

Lecture (descriptif, pas une hypothèse) : nombre de zones candidates par patch, accord inter-modèles par patch ;
**R1.3 déclenché** seulement si l'inspection privée trouve ≥ 10 formes de lettres candidates dans 4 cm² d'un même
patch (critère du plan).

## Limites connues
Fenêtre unique (≈ 2 600³ voxels, un quadrant du rouleau) ; graines sur la prédiction m7 (peut sauter de feuillet) ;
pas de détection de saut de feuillet dédiée (W2.2) ; deux patchs peuvent couvrir le même feuillet (comptés une fois).

## Confidentialité
Rendus, cartes, zones : `vesuvius-work/runs/EXP-031/` (hors dépôt) ; agrégats seuls versionnés.

## Écarts (2026-12-02, après les croissances, avant toute analyse aval)
- Lanceur : `\r` Windows retirés des sorties Python ; `vc_grow_seg_from_seed` (a7d4f88) ignore `--segment-name` et écrit
  le tifxyz dans `-t` → rangé sous `p<i>/seg/`. Aucun critère, paramètre ni graine modifié.
- p0 : une relance interrompue (18 s) a écrasé `grow.log` ; surface d'origine (2026-11-30) intacte, `grow.meta`
  restauré à la valeur observée avant écrasement (`exit=0 wall=562`).

## Résultat (2026-12-02, `results.json`, commit 9f572a7)
| critère | seuil | mesuré | |
|---|---|---|---|
| surface unique | ≥ 40 cm² | 46,35 cm² (unique_frac 1,0 au pas de 20 vx) | ✔ |
| fidélité médiane (2 vx) | ≥ 0,85 | 0,71 (out4 0,867 ; p0–p8 0,53–0,81) | ✘ |
| temps machine | ≤ 3 h | 1,32 h (croissances) | ✔ |

**H-036 réfutée** (fidélité). Encre (descriptif) : accord ρ(LO, i9) > nul p95 sur 9/9 patchs ; 0–3 zones par patch
(≤ 1,43 mm²) ; inspection privée (planche des cartes moyennes, 2026-12-02) : texture vermiculaire homogène, aucune ligne
ni forme de lettre, pli diagonal sur p0 → **aucune lettre candidate, R1.3 non déclenché**. Classe **R0**.

## Revue (`scientific-reviewer`, 2026-12-02) — PASS « réfutée » ; INCONCLUSIVE encre p2/p7
1. Attribution de l'échec (graines / données / outil) non déterminable par ces données ; seuls les chevauchements sont exclus.
2. p2 (médiane 0,005, frac>0 0,504) et p7 (0,001, 0,502) : orientation indéterminée, flip décidé sans zone morte
   préenregistrée ; une face inversée rend la chaîne aveugle (EXP-030) → leurs métriques d'encre et le négatif sont
   ininterprétables. Seuls ≈ 27 cm² (p1, p3, p5, p6, p8, out4) ont une orientation nette.
3. p0 et p4 : ≈ 30 % de normales opposées (plis / sauts de feuillet probables) ; un flip global inverse une partie du rendu.
4. Axe d'orientation fixé à z = 11620 appliqué aussi à z = 6000 et 17200.
5. Surface unique : cellules de 20 vx aveugles aux patchs décalés ≳ 10 vx (impact improbable, marge 6,35 cm²).
6. params4 retenu au 4e essai sur la graine d'out4 → 0,867 optimiste ; masque CT ≈ 49 % de la prédiction exclue (EXP-025).
7. Écarts commités avec les résultats (antériorité invérifiable) ; `grow.meta` p0 restauré à la main (sans effet, marge 1,68 h).
8. R0 : modèles apparentés (LO initialisé depuis ink_9um, Q1.1), fidélité mesurée contre m7 (sortie de modèle).
Suite : R1.6 / EXP-032 (cartes de signe par tranche, rendu par région ou exclusion, fidélité 4 vx, chevauchements dilatés).
