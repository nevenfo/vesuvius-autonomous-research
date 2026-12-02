# PROGRESS

## Phase actuelle
Phase R (découvertes réelles), branche `ai/phase-d`. R1.1, R1.2, R1.4–R1.8 faits.


## Tâche actuelle
R1.9 — vérité physique d'orientation par segments étiquetés à normale rentrante (EXP-035 à préenregistrer).


## Dernière tâche validée
R1.8 / EXP-034 — face encrée par contraste de queue reader-v2-LO (flip vs noflip, 3 segments 1447 rentrants + 2 témoins) : **contrôle positif échoué → H-039 indéterminée** (0841 w00 ρ 1,33 < 1,5 malgré AUC 0,83 vs 0,49 ; plancher inter-volumes élimine tous les 1447). Exploratoire : ρ 1,8–3,1 vers `flip` sur les 3 rentrants. Avant : R1.7 / EXP-033, H-038 indéterminée (vérité 18/18 flip = convention de rendu), revue PASS.
Validation :
- `experiments/EXP-034/results.json` + README §Résultat ; `experiments/EXP-033/results.json` + §Revue ; `continuity-check.sh` OK.


## Décisions actives
- Objectif = tout lire, technologie neutre ; métriques pixel = diagnostics ; mesures glyphe (`src/vesres/reading.py`), couverture (`src/vesres/coverage.py`).
- Toute métrique porte sa classe de référence (R0–R4, `ref_class` du registre) ; provenance `docs/data/provenance.csv`.
- 5 segments historiques = rétrospectifs ; test scellé T-1667-READ (`docs/data/sealed_test.md`) ; 1667 est vu par nos modèles (P3.2 si nécessaire).
- Goulot des découvertes = segmentation (EXP-024) ; VC3D `a7d4f88` (Windows natif, GPL-3.0, non redistribué) sous `vesuvius-work/third_party/vc3d/`.
- Rendu propre : `vc_render_tifxyz --scale 1 -g 0 -n 31` **+ `--flip-normals` si normale de grille sortante** (`experiments/EXP-030/orientation.py <tifxyz> <cy> <cx>`) → `tifs_to_sv.py` → infer ; sans flip la chaîne est aveugle. ink_9um : artefact de cadre en bord de rendu (marge 1 mm). « Flip » reproduit toujours l'ordre publié (0841 3/3, 1447 18/18) ; justesse physique non établie sur segments à normale rentrante (EXP-033).
- Tests : `vesuvius-work/.venv` (pytest) ; inférence : `.venv-koine` (zarr 2).
- Exploration sans quota, arbitrée à chaque revue ; génératif = statut max `Probable` ; I-002 suspendue.
- Suspendus : K4/K5 ; opportuniste : N1.1 EXP-021.
- Stack IA locale active (`CLAUDE.md`, `.claude/` : 3 skills, `scientific-reviewer`, règle `experiments/**`) ; chantier `docs/ai-stack/` (benchmark : `benchmark.md`). Écart de registre à traiter : Q1.1.
- `vc_grow_seg_from_seed` a7d4f88 ignore `--segment-name` (tifxyz écrit dans `-t`) ; axe d'orientation 1218 = centroïde à z 11620 seulement (réserve EXP-031 §Revue 4).
- Aucune image d'encre, coordonnée de texte, transcription ou label publié. Prix : aucune éligibilité déclarée ; questions écrites prêtes (matrice §6).

## Blocage actif
Aucun. Décisions humaines (non bloquantes) : jugement à l'aveugle des cartes EXP-034 (facultatif) ; M1.4 e-mail des commits ; envoi des questions L1.3/T1.2 ; annotateur P4.2.

## Fichiers / zones utiles
- `plan.md` (phases X, V, W, P, T, R, Y), `docs/research-review-2026-11-27.md` (§4–7), `docs/hypotheses.md`, `experiments/registry.csv`
- `experiments/EXP-02{2..9}/`, `experiments/EXP-03{0,1,2}/`, `src/vesres/{reading,coverage,eval_ink,watch}.py`
- `experiments/EXP-033/{truth,orient}.py`, `experiments/EXP-034/{inkside.py,run.sh}` ; cartes à l'aveugle `vesuvius-work/runs/EXP-034/blind/` ; cache tifxyz 1447 `vesuvius-work/cache/segments/PHerc1447/`
- Runs `vesuvius-work/runs/EXP-0{25,29,30,31,32,33}/` (EXP-031 : `p<i>/{seg,an,orientation.txt,fidelity.json,analysis.json}`) (EXP-029 valide : `flip/private/`) (graines, params, logs) ; références privées `vesuvius-work/refs/PHerc1667/`

## NEXT ACTION
R1.9 — préenregistrer EXP-035 (skill experiment-design) : lister les segments étiquetés publiés avec tifxyz (`docs/data/corpus_inventory.csv`), les classer avec `experiments/EXP-033/orient.py` (gradients sur sommets valides), puis pour les rentrants AUC reader-v2-LO contre labels en rendu flip vs noflip ; déclarer la contamination (ρ EXP-034 vus) et la parenté reader-v2.
