# PROGRESS

## Phase actuelle
P0 validé (B), P1 implémenté (C, `550bce3`) en attente de validation par le banc ; variantes P2 prêtes.

## Tâche actuelle
E1.1 — exécution du banc B/C (2 essais lancés, peut-être incomplète), puis C0, D1, D2.

## Dernière tâche validée
B — P0 : `pytest tests -m "not network"` 36 verts ; contexte initial A 31 573 → B/C 32 630 tokens (+1 057, mesure `claude -p`) ;
baseline A : 20/20 sessions, 186 k tokens d'entrée moy., 0,27 $ moy. (estimation client).
Validation :
- `python docs/ai-stack/bench/summarize.py A B C` ; sorties brutes `~/Documents/stack-bench/raw/`.

## Décisions actives
- Worktree `~/vesuvius-work/wt/stack` (branche `ai/science-stack`) ; `ai/phase-d` et EXP-031 non touchés ; fusion en E2.1.
- Git sur worktrees locaux : `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0=*`.
- Variantes du banc (branches locales, worktrees `~/vesuvius-work/wt/mk-*`) : A `8232fe4` ; B `f6d8786` (P0 seul) ;
  C `550bce3` ; C0 `cea29c6` (sans model/effort) ; D1 `9d3ceaf` (spécialistes agents) ; D2 `3bdf790` (spécialistes skills).
  Corps des spécialistes : `.claude/agents/*-specialist.md` de D1.
- Le banc trace désormais skills/agents (stream-json) : relancer un essai 3 pour A, B, C afin de vérifier l'invocation des skills.
- Juge : `judge.py A B C C0 D1 D2 --passes 2` en une fois (notes comparables), après toutes les exécutions.
- Constat à corriger après le banc : `docs/data/provenance.csv` n'a pas l'arête reader-v2-LO `initialized_from` ink_9um s43 (EXP-018).
- fable refusé (crédits payants) : modèles utilisés opus/sonnet/haiku.

## Blocage actif
Aucun (limite d'usage atteinte le 2026-11-30 : reprendre quand le quota est rétabli).

## Fichiers / zones utiles
`docs/ai-stack/{plan,audit}.md`, `docs/ai-stack/bench/{tasks.json,run_bench.py,judge.py,summarize.py}`, `CLAUDE.md`,
`.claude/`, `src/vesres/digest.py`.

## NEXT ACTION
E1.1 — compléter B et C (`run_bench.py B f6d8786 --trials 3`, `run_bench.py C 550bce3 --trials 3` ; les fichiers existants sont sautés), puis C0 (`--tasks T05,T06,T09 --trials 2`), D1/D2 (`--tasks T05,T07,T08,T09 --trials 2`), A essai 3.
