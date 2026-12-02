# PROGRESS

## Phase actuelle
Phase R (découvertes réelles), branche `ai/phase-d`. R1.1, R1.2, R1.4–R1.10 faits.

## Tâche actuelle
R1.11 — EXP-037 / H-040 (préenregistré `8cc875d`, identifications scellées `sealed_ids.json` sha256 af99802…) : 8 glyphes PHerc1447 (w062 g1–g4, w058 g5–g8) ; C1 reader-v2-LO vs reader-v4 (nul 500 boîtes), C2/C3 jugement aveugle 3 juges (opus, sonnet, fable ; agent neuf par paquet) sur cartes officielles (A) et nos cartes (B).

## Dernière tâche validée
R1.10 / EXP-036 — relevé exploratoire des prédictions officielles : rangées de formes de type lettre sur 1447 w062 (même séquence sur la segmentation indépendante `20250702235910`), w058, w060 ; rien sur 0800 ni sur les 13 autres segments 1447 ; aucune identification de lettre publiée trouvée (veille 2026-12-02, Discord non vérifiable).
Validation :
- `experiments/EXP-036/{README.md,survey.json}` ; commit `8cc875d` poussé.

## Décisions actives
- Objectif = tout lire, technologie neutre ; métriques pixel = diagnostics ; mesures glyphe (`src/vesres/reading.py`), couverture (`src/vesres/coverage.py`).
- Toute métrique porte sa classe de référence (R0–R4, `ref_class` du registre) ; provenance `docs/data/provenance.csv`.
- 5 segments historiques = rétrospectifs ; test scellé T-1667-READ (`docs/data/sealed_test.md`) ; 1667 est vu par nos modèles (P3.2 si nécessaire).
- Prédictions officielles 1447/0800 (reader-v4 2026-11-28) publiques, aucune lettre annoncée ; First Letters : 10 lettres lisibles / 4 cm², éligibles 1218 et 0800 (pas 1447) ; ne rien publier avant annonce.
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
R1.11 — exécuter EXP-037 : `bash experiments/EXP-037/run.sh` (si `pred_lo.tif` manquants), `boxes.py` (C1), `judge_decks.py <work> <scratch>/decks`, 6 agents juges neufs (consigne README §4 verbatim, réponses copiées dans `experiments/EXP-037/judges/{A,B}_<modèle>.md`), `score.py`, puis revue `scientific-reviewer`.
