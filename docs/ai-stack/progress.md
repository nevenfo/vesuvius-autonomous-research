# PROGRESS

## Phase actuelle
Phase E — benchmark comparatif (P0 validé en B, P1 implémenté en C/C1, variantes P2 D1/D1f/D2 prêtes).

## Tâche actuelle
E1.1 — compléments du banc lancés le 2026-12-01 (`~/Documents/stack-bench/rerun_20261201.sh`) : C1 complet
(10 tâches × 2), D1f (erreurs quota relancées), C1r (reviewer forcé, T06/T09 × 2).

## Dernière tâche validée
A1.2/B — baseline A et B, C complets (20/20 chacun, 0 erreur) ; runner corrigé : un essai `is_error` (quota 429)
est archivé dans `raw/<cfg>/_errors/` puis relancé, jamais sauté ni jugé.
Validation :
- `python docs/ai-stack/bench/summarize.py A B C C0 C1 D1 D1f D2` ; sorties brutes `~/Documents/stack-bench/raw/`.

## Décisions actives
- Worktree `~/vesuvius-work/wt/stack` (branche `ai/science-stack`) ; `ai/phase-d` et EXP-031 non touchés ; fusion en E2.1.
- Git sur worktrees locaux : `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0=*`.
- Variantes (branches locales, worktrees `~/vesuvius-work/wt/mk-*`) : A `8232fe4` ; B `f6d8786` (P0) ; C `550bce3` (P1) ;
  C0 `cea29c6` (sans model/effort) ; C1 `4915651` (déclencheurs explicites) ; D1 `9d3ceaf` (spécialistes agents ;
  D1f = D1 + délégation forcée) ; D2 `3bdf790` (spécialistes skills) ; C1r = C1 + reviewer forcé.
- Constat banc : en C, skills invoqués 2 fois / 10 essais tracés ; en C1, systématiquement (T03, T05, T09) ;
  `scientific-reviewer` et spécialistes jamais invoqués spontanément (C, C1, D1, D2).
- Juge : `judge.py A B C C0 C1 C1r D1 D1f D2 --passes 2` en une fois après les exécutions.
- À corriger après le banc : `docs/data/provenance.csv` sans l'arête reader-v2-LO `initialized_from` ink_9um s43 (EXP-018).
- fable refusé (crédits payants) : modèles opus/sonnet/haiku.

## Blocage actif
Aucun (risque : limite d'usage 5 h ; un essai 429 est relancé au passage suivant).

## Fichiers / zones utiles
`docs/ai-stack/{plan,audit}.md`, `docs/ai-stack/bench/{tasks.json,run_bench.py,judge.py,summarize.py}`, `CLAUDE.md`,
`.claude/`, `src/vesres/digest.py`.

## NEXT ACTION
E1.1 — à la fin de `rerun_20261201.sh` (`rerun_20261201.done`), vérifier 0 erreur avec `summarize.py C1 C1r D1f`, relancer le script si 429, puis E1.2 `judge.py A B C C0 C1 C1r D1 D1f D2 --passes 2`.
