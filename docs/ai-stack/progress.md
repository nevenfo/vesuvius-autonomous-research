# PROGRESS

## Phase actuelle
Phase B (P0) implémentée ; baseline A en cours d'exécution ; P1 à implémenter.

## Tâche actuelle
C1 — skills scientifiques.

## Dernière tâche validée
B2.2 — `src/vesres/digest.py` : `runs/EXP-018/train/train_0.log` 4,8 Mo → ≈ 3 ko (progression 40000/40000,
loss 0,5748 → 0,555, débit it/s, 0 erreur).
Validation :
- `pytest tests -m "not network"` : 36 verts (worktree `ai/science-stack`).

## Décisions actives
- Travail dans le worktree `~/vesuvius-work/wt/stack` (branche `ai/science-stack`) : la branche scientifique
  `ai/phase-d` et EXP-031 (téléchargement actif) ne sont pas touchés ; fusion en E2.1.
- Git sur worktrees locaux d'un dépôt UNC : `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0=*`
  (aucune config globale modifiée).
- Banc : `docs/ai-stack/bench/` ; sorties brutes privées `~/Documents/stack-bench/` (hors Git) ; grille retirée des
  worktrees évalués ; modèles accessibles opus/sonnet/haiku 5.5 (fable refusé : crédits payants).
- Configurations : A = `8232fe4` ; B = commit P0 ; C = commit P1 ; D = commit P2 retenu.

## Blocage actif
Aucun.

## Fichiers / zones utiles
`docs/ai-stack/{plan,audit}.md`, `docs/ai-stack/bench/{tasks.json,run_bench.py}`, `CLAUDE.md`, `.claude/`,
`src/vesres/digest.py`.

## NEXT ACTION
C1.1 — écrire `.claude/skills/experiment-design/SKILL.md` (renvoi à `research-loop.md` §2 et `independence.md`), puis C1.2–C1.3.
