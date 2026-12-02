# PROGRESS

## Phase actuelle
Chantier clos : stack IA locale active sur `ai/phase-d` (fusion `a7fae83`).

## Tâche actuelle
Aucune (maintenance seulement sur preuve nouvelle).

## Dernière tâche validée
E2.3 — reprise en session neuve (`claude -p`, 2026-12-02) : NEXT ACTION scientifique R1.5 retrouvée ; règle
`.claude/rules/experiments.md` chargée à la lecture de `docs/hypotheses.md` et appliquée.
Validation :
- `pytest tests -m "not network"` 37 verts ; `continuity-check.sh .` et `docs/ai-stack` OK ; `benchmark.md`.

## Décisions actives
- Configuration retenue = C (P0 + P1) ; aucun spécialiste P2 (variantes sur `bench-D1`, `bench-D2`) ; C1 rejeté.
- Rollback : `git revert -m 1 a7fae83` (ou supprimer `CLAUDE.md`, `.claude/`) ; branche `ai/science-stack` conservée.
- Réévaluer P2 seulement si une tâche réelle montre un manque d'expertise que les protocoles ne couvrent pas.
- Sorties brutes du banc hors dépôt : `~/Documents/stack-bench/` ; worktrees `~/vesuvius-work/wt/` supprimables.

## Blocage actif
Aucun.

## Fichiers / zones utiles
`docs/ai-stack/{plan,audit,benchmark}.md`, `docs/ai-stack/bench/`, `CLAUDE.md`, `.claude/`, `src/vesres/digest.py`.

## NEXT ACTION
E3.1 — à la prochaine conclusion d'hypothèse (EXP-031/H-036), vérifier que `scientific-reviewer` est invoqué via la règle et consigner son effet dans `benchmark.md`.
