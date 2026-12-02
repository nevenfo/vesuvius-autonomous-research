# PROGRESS

## Phase actuelle
Phase R (découvertes réelles), branche `ai/phase-d`. Refonte 2026-11-27 (S1, J1, X1) faite ; R1.1, R1.2, R1.4, R1.5 faits.

## Tâche actuelle
R1.6 — orientation locale des patchs EXP-031 à orientation ambiguë (p0, p2, p4, p7).

## Dernière tâche validée
R1.5 / EXP-031 — 9 graines 1218 + out4 : 46,35 cm² uniques, 1,32 h, fidélité médiane 0,71 < 0,85 → **H-036 réfutée** (R0, revue PASS). Aucune lettre candidate sur ≈ 27 cm² orientés nets ; p2/p7 orientation indéterminée (encre ininterprétable), p0/p4 ≈ 30 % de normales opposées. R1.3 non déclenché.
Validation :
- `experiments/EXP-031/results.json`, README §Résultat/§Revue ; inspection privée de la planche (scratchpad, non versionnée) ; `continuity-check.sh` OK.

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
- `experiments/EXP-02{2..9}/`, `experiments/EXP-03{0,1}/`, `src/vesres/{reading,coverage,eval_ink,watch}.py`
- Runs `vesuvius-work/runs/EXP-0{25,29,30,31}/` (EXP-031 : `p<i>/{seg,an,orientation.txt,fidelity.json,analysis.json}`) (EXP-029 valide : `flip/private/`) (graines, params, logs) ; références privées `vesuvius-work/refs/PHerc1667/`

## NEXT ACTION
R1.6 — préenregistrer EXP-032 (skill experiment-design) : carte spatiale du signe de normale avec axe recalculé par tranche z + histogramme |cos| pour p0, p2, p4, p7 d'EXP-031 ; critère écrit avant pour « régions cohérentes » (rendu + inférence par région) vs exclusion ; descriptifs fidélité 4 vx et chevauchements dilatés 26-voisins.
