# PROGRESS

## Phase actuelle
Phase E — fusion et reprise (benchmark A/B/C/D terminé et documenté).

## Tâche actuelle
E2.1 — fusion `ai/science-stack` → `ai/phase-d`.

## Dernière tâche validée
E1.2 — jugement aveugle complet (10 tâches, 9 configurations, 2 passes) ; synthèse `docs/ai-stack/benchmark.md`.
Validation :
- `python docs/ai-stack/bench/compare.py A B C C1` et `compare.py C C0 C1 C1r D1 D1f D2` ; `pytest tests -m "not network"` 37 verts.

## Décisions actives
- Configuration retenue D = C (P0 + P1) ; aucun spécialiste P2 ; C1 rejeté ; reviewer déclenché par
  `.claude/rules/experiments.md` (statuts soutenue/réfutée/confirmée, lecture candidate).
- Worktree `~/vesuvius-work/wt/stack` (branche `ai/science-stack`) ; Git sur worktrees locaux :
  `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0=*`.
- Variantes du banc conservées sur `bench-*` ; sorties brutes `~/Documents/stack-bench/` (hors dépôt public).
- Incohérence projet relevée : `registry.csv` EXP-030 = R2 vs `independence.md` §2 → tâche scientifique Q1.1.
- `docs/data/provenance.csv` sans l'arête reader-v2-LO `initialized_from` ink_9um s43 (EXP-018) → idem Q1.1.
- fable exclu (crédits payants).

## Blocage actif
Aucun.

## Fichiers / zones utiles
`docs/ai-stack/{plan,audit,benchmark}.md`, `docs/ai-stack/bench/`, `CLAUDE.md`, `.claude/`, `src/vesres/digest.py`.

## NEXT ACTION
E2.1 — fusionner `ai/science-stack` dans `ai/phase-d` sans toucher aux changements non commités d'EXP-031, ajouter Q1.1 au plan scientifique, pousser, puis E2.2.
