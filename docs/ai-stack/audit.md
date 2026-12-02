# Audit de l'existant (2026-11-30)

## Projet
- Branche `ai/phase-d`, HEAD `8232fe4` ; EXP-031 actif (téléchargement normal-grids, processus `fetch_normal_grids.py`) ;
  changements non commités de la veille (`watch/state.json`, `watch/reports/2026-11-30.md`) laissés intacts.
  EXP-030 (cité « en préparation » dans la demande) est en fait **terminé** (H-035 soutenue).
- Dépôt GitHub **public** (MIT) : toute config `.claude/` est publique.
- Aucun `CLAUDE.md` ni `.claude/` locaux avant ce chantier.
- Capacités scientifiques déjà présentes (à réutiliser, pas à recopier) : `docs/protocols/research-loop.md`
  (cycle 15 étapes, questions préalables, attribution des échecs, créativité §6, garde-fou génératif),
  `reading-evaluation.md` (niveaux 1–6, statuts Observé…Validé, contrôles anti-hallucination),
  `independence.md` (classes R0–R4, contrôles de fuite, test scellé), `coverage.md`, `training-duration.md` ;
  registres `docs/hypotheses.md` (22 ko) et `experiments/registry.csv` ; `src/vesres/` (reading, coverage, eval_ink).
- Volumétrie de contexte : `plan.md` 33 ko (≈ 9 k tokens), `hypotheses.md` 22 ko, `progress.md` 3,3 ko.
  Logs de runs hors dépôt (`vesuvius-work/runs/`), ex. `EXP-018/train/train_0.log` 4,6 Mo en 185 lignes (barres tqdm).

## Stack globale (inchangée)
- `~/.claude/CLAUDE.md` 10 ko ; modèle principal `opus`, `effortLevel: high`, profondeur sous-agents 1.
- Agents : `code-worker`, `web-research`, `second-brain` (sonnet), `Explore`, `desktop-control`, `network-owner`,
  `kicad-*`, `reverse-engineering`. Skill `project-continuity` + `continuity-check.sh`.
- Hooks : RTK sur Bash (filtrage générique), garde `WebSearch|WebFetch` → `web-research`, export SessionEnd.

## Mécanismes Claude Code vérifiés (doc officielle, CLI 2.1.332)
- Agents : `model` (sonnet/opus/haiku/fable/inherit), `effort`, `tools`, `disallowedTools`, `omitClaudeMd`, `skills`.
- Skills : descriptions = coût permanent (≤ 1 536 car.), corps chargé à l'invocation ; `model`, `effort`, `context: fork`.
- `.claude/rules/*.md` avec `paths` : chargées seulement quand un fichier correspondant est lu/édité.
- `claude -p --output-format json` : `modelUsage` inclut les sous-agents (`usage` non) ; `subagent_stats`.

## Modèles accessibles (testés)
opus 5.5, sonnet 5.5, haiku 5.5 : oui. fable 5.2 : refusé (« requires usage credits ») → exclu (dépense).

## Baseline mesurée
Contexte initial config A (session `-p` triviale, cwd projet) : 31 572 tokens (cache 14 758 lu + 16 812 créé + 2).
`--safe-mode` (sans CLAUDE.md/skills/agents) : ≈ 21,7 k → la stack globale pèse ≈ 10 k tokens permanents.

## Risques identifiés
Gaspillage : lecture intégrale de `plan.md`/`hypotheses.md`, logs tqdm bruts, délégations d'exploration pour des
faits localisés. Erreurs scientifiques récurrentes déjà rencontrées : rendu à couches inversées non contrôlé (EXP-030),
sélection post-hoc (EXP-021), circularité des labels R1, métrique pixel prise pour de la lecture.
