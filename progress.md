# PROGRESS

## Phase actuelle
Phase R (découvertes réelles), branche `ai/phase-d`. R1.1, R1.2, R1.4–R1.7 faits.

## Tâche actuelle
R1.8 — vérité physique d'orientation par l'encre (H-039, EXP-034 à préenregistrer).

## Dernière tâche validée
R1.7 / EXP-033 — classifieur recalibré (axe centroïde CT ; MAJ 0,9445, AMB 0,0672 par règle sur 0841 ×3 + out4) testé sur 18 segments PHerc1447 : **H-038 indéterminée** (n/N 0,556, k/n 0,90). Vérité 18/18 `flip` quel que soit le signe de normale → SV publié = rendu VC3D par défaut inversé (convention, déjà 3/3 sur 0841) : test non discriminant ; aucune application à 1218. Revue PASS.
Validation :
- `experiments/EXP-033/results.json` + README §Résultat/§Revue (préenregistrement 970dd25, exécution 7b251d5) ; `continuity-check.sh` OK.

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
Aucun. Décisions humaines (non bloquantes) : M1.4 e-mail des commits ; envoi des questions L1.3/T1.2 ; annotateur P4.2.

## Fichiers / zones utiles
- `plan.md` (phases X, V, W, P, T, R, Y), `docs/research-review-2026-11-27.md` (§4–7), `docs/hypotheses.md`, `experiments/registry.csv`
- `experiments/EXP-02{2..9}/`, `experiments/EXP-03{0,1,2}/`, `src/vesres/{reading,coverage,eval_ink,watch}.py`
- `experiments/EXP-033/{truth,orient}.py` ; cache tifxyz 1447 `vesuvius-work/cache/segments/PHerc1447/`
- Runs `vesuvius-work/runs/EXP-0{25,29,30,31,32,33}/` (EXP-031 : `p<i>/{seg,an,orientation.txt,fidelity.json,analysis.json}`) (EXP-029 valide : `flip/private/`) (graines, params, logs) ; références privées `vesuvius-work/refs/PHerc1667/`

## NEXT ACTION
R1.8 — préenregistrer EXP-034 (skill experiment-design) : vérifier dans `docs/data/provenance.csv` un détecteur figé sans 1447 ; définir la statistique d'encre sans label et sa marge sur 0841 w00 (ordre connu), puis rendus flip/noflip de 3 segments 1447 rentrants + 2 témoins sortants ; prédicteurs « toujours flip » vs signe radial ; gradients sur sommets valides.
