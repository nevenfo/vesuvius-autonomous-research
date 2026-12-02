# PROGRESS

## Phase actuelle
Phase R (découvertes réelles), branche `ai/phase-d`. R1.1, R1.2, R1.4, R1.5, R1.6 faits.

## Tâche actuelle
R1.7 — classifieur d'orientation locale recalibré, avec contrôle positif indépendant.

## Dernière tâche validée
R1.6 / EXP-032 — cartes de signe par blocs + axe par tranche : **contrôle positif échoué → H-037 indéterminée** (0841 ×3 : majorité 0,87–0,90 < seuil 0,90 ; contrôle par permutation non discriminant sur cartes quasi uniformes). Exploratoire : l'axe par tranche ne lève pas l'ambiguïté de p2/p7 ; p2/p4/p7 34–38 % de blocs ambigus → encre ininterprétable ; p0 à régions cohérentes. Avant : R1.5 / EXP-031, H-036 réfutée (fidélité 0,71 ; 46,35 cm² ; aucune lettre candidate sur ≈ 27 cm² orientés nets).
Validation :
- `experiments/EXP-032/results.json` + README §Résultat ; `experiments/EXP-031/results.json` + §Revue ; `continuity-check.sh` OK.

## Décisions actives
- Objectif = tout lire, technologie neutre ; métriques pixel = diagnostics ; mesures glyphe (`src/vesres/reading.py`), couverture (`src/vesres/coverage.py`).
- Toute métrique porte sa classe de référence (R0–R4, `ref_class` du registre) ; provenance `docs/data/provenance.csv`.
- 5 segments historiques = rétrospectifs ; test scellé T-1667-READ (`docs/data/sealed_test.md`) ; 1667 est vu par nos modèles (P3.2 si nécessaire).
- Goulot des découvertes = segmentation (EXP-024) ; VC3D `a7d4f88` (Windows natif, GPL-3.0, non redistribué) sous `vesuvius-work/third_party/vc3d/`.
- Rendu propre : `vc_render_tifxyz --scale 1 -g 0 -n 31` **+ `--flip-normals` si normale de grille sortante** (`experiments/EXP-030/orientation.py <tifxyz> <cy> <cx>`) → `tifs_to_sv.py` → infer ; sans flip la chaîne est aveugle. ink_9um : artefact de cadre en bord de rendu (marge 1 mm).
- Tests : `vesuvius-work/.venv` (pytest) ; inférence : `.venv-koine` (zarr 2).
- Exploration sans quota, arbitrée à chaque revue ; génératif = statut max `Probable` ; I-002 suspendue.
- Suspendus : K4/K5 ; opportuniste : N1.1 EXP-021.
- Stack IA locale active (`CLAUDE.md`, `.claude/` : 3 skills, `scientific-reviewer`, règle `experiments/**`) ; chantier `docs/ai-stack/` (benchmark : `benchmark.md`). Écart de registre à traiter : Q1.1.
- `vc_grow_seg_from_seed` a7d4f88 ignore `--segment-name` (tifxyz écrit dans `-t`) ; axe d'orientation 1218 = centroïde à z 11620 seulement (réserve EXP-031 §Revue 4).
- Aucune image d'encre, coordonnée de texte, transcription ou label publié. Prix : aucune éligibilité déclarée ; questions écrites prêtes (matrice §6).

## Blocage actif
Aucun. Décisions humaines (non bloquantes) : M1.4 e-mail des commits ; envoi des questions L1.3/T1.2 ; annotateur P4.2.

## Fichiers / zones utiles
- `plan.md` (phases X, V, W, P, T, R, Y), `docs/research-review-2026-11-27.md` (§4–7), `docs/hypotheses.md`, `experiments/registry.csv`
- `experiments/EXP-02{2..9}/`, `experiments/EXP-03{0,1,2}/`, `src/vesres/{reading,coverage,eval_ink,watch}.py`
- Runs `vesuvius-work/runs/EXP-0{25,29,30,31,32}/` (EXP-031 : `p<i>/{seg,an,orientation.txt,fidelity.json,analysis.json}`) (EXP-029 valide : `flip/private/`) (graines, params, logs) ; références privées `vesuvius-work/refs/PHerc1667/`

## NEXT ACTION
R1.7 — préenregistrer EXP-033 (skill experiment-design) : choisir un rouleau publié ≠ 0841 avec tifxyz + surface-volume publiés (inventaire `docs/data/corpus_inventory.csv`), fixer seuils de majorité/ambigus sur 0841 ×3 + out4 et un contrôle négatif par décalage spatial, puis contrôle positif indépendant (orientation vérifiée par rendu flip/non-flip vs SV publié) avant d'appliquer `experiments/EXP-032/signmap.py` modifié à p0–p8.
