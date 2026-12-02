# PLAN — Stack IA scientifique locale (chantier P0–P2)

Chantier d'outillage Claude Code, distinct de la recherche (`plan.md`/`progress.md` racine, non modifiés ici).
Contrôle : `bash ~/.agents/continuity-check.sh docs/ai-stack`.

## Objectif final
Faire de Claude un directeur de recherche autonome, créatif et critique pour ce projet : meilleure qualité
scientifique, contexte plus pertinent, moins de tokens totaux — mesurés par benchmark A/B/C/D, pas supposés.

## Invariants
- Stack globale (`~/.claude/`) inchangée ; aucun doublon local d'agent/skill global.
- Protocoles scientifiques (`docs/protocols/`) = source unique ; skills et agents y renvoient, ne les recopient pas.
- Aucune expérience active interrompue ; aucun changement utilisateur écrasé ; branche `ai/science-stack` (worktree).
- Dépôt public : rien de privé (coordonnées, images d'encre, transcriptions, sorties brutes de benchmark) dans Git.
- Qualité scientifique > économie de tokens ; mesures réelles distinguées des estimations.
- Aucune capacité P2 conservée sans bénéfice mesuré ; aucune permission élargie.

## Critères globaux de réussite
- [x] G1 Audit + baseline A mesurés (A0, A1).
- [x] G2 P0 en place et validé (B1–B3).
- [x] G3 P1 en place et validé (C1–C3).
- [x] G4 P2 évalué, variantes utiles seules retenues (D1).
- [x] G5 Benchmark A/B/C/D documenté, gains/régressions/limites explicites (E1).
- [x] G6 Fusion dans `ai/phase-d`, Second Brain, reprise scientifique vérifiée (E2).

# Phase A — Audit et baseline

## A0 — Audit
### Objectif
Établir l'existant (projet, stack globale, mécanismes Claude Code disponibles) sans rien modifier.
### Dépendances
Aucune.
### Tâches
- [x] A0.1 Audit projet + stack globale + doc officielle + Second Brain → `docs/ai-stack/audit.md`.
### Validation
- `docs/ai-stack/audit.md` présent ; `git -C ~/.claude` non concerné (aucun fichier global modifié).

## A1 — Banc de mesure et baseline A
### Objectif
Banc reproductible `claude -p` sur 10 tâches réelles, grille d'évaluation aveugle fixée avant mesure.
### Dépendances
A0.
### Tâches
- [x] A1.1 `docs/ai-stack/bench/` : tâches, grille, `run_bench.py`, `judge.py`, `summarize.py`.
- [x] A1.2 Baseline A (commit sans stack locale) : 10 tâches, 2 essais.
### Validation
- `stack-bench/raw/A/*.json` complets ; contexte initial A mesuré par `modelUsage`.

# Phase B — P0 Fondations et contexte

## B1 — CLAUDE.md scientifique minimal
### Objectif
Mission, principes, rôle, aiguillage et sources de vérité en ≤ ~600 tokens.
### Dépendances
A0.
### Tâches
- [x] B1.1 `CLAUDE.md` racine.
### Validation
- Mesure tokens (`claude -p` contexte initial B − A) ; chargement vérifié en session.

## B2 — Chargement ciblé et filtrage des sorties
### Objectif
Trouver hypothèse/EXP/protocole/échecs sans charger plan/registres entiers ; digérer les logs volumineux.
### Dépendances
B1.
### Tâches
- [x] B2.1 Règles `.claude/rules/` à chemins (chargées à la demande) si utiles.
- [x] B2.2 `src/vesres/digest.py` (logs : métriques, tendances, erreurs, références brutes) + tests.
### Validation
- `pytest tests -m "not network"` vert ; digest sur `runs/EXP-018/train/train_0.log` (4,6 Mo) sans perte des métriques finales.

## B3 — Aiguillage stack globale
### Objectif
Règles direct vs délégation (coût total), réutilisant `code-worker`, `web-research`, `Explore`, `second-brain`.
### Dépendances
B1.
### Tâches
- [x] B3.1 Section aiguillage dans `CLAUDE.md` (aucun agent global dupliqué).
### Validation
- Benchmark B : délégations observées (`subagent_stats`) cohérentes avec la règle.

# Phase C — P1 Capacités scientifiques

## C1 — Skills scientifiques
### Objectif
`experiment-design`, `scientific-discovery`, `reading-validation`, minces, renvoyant aux protocoles.
### Dépendances
B1.
### Tâches
- [x] C1.1 `experiment-design` (préenregistrement, anti-modification des critères).
- [x] C1.2 `scientific-discovery` (réutilise `research-loop.md` §6).
- [x] C1.3 `reading-validation` (réutilise `reading-evaluation.md`, `independence.md`, `coverage.md`).
### Validation
- Chaque skill invoqué dans le benchmark C sur sa tâche ; descriptions < 1 536 caractères.
- Résultat : invocations C 2/10 (T03, T09), C1 systématiques (T03, T05, T09) ; C vs A +0,75 ; C1 sans gain → C retenu.

## C2 — Agent scientific-reviewer
### Objectif
Revue adverse indépendante, lecture seule, sans CLAUDE.md du directeur.
### Dépendances
C1.
### Tâches
- [x] C2.1 `.claude/agents/scientific-reviewer.md`.
### Validation
- Tâche « défaut dans une conclusion » : défauts plantés détectés (benchmark C ≥ A).
- Résultat : jamais invoqué spontanément ; invoqué (C1r) +0,88 [+0,25 ; +1,50] vs C → déclencheur par règle à chemins.

## C3 — Sélection des modèles
### Objectif
Modèle proportionné à la tâche avec les modèles réellement accessibles.
### Dépendances
A0.
### Tâches
- [x] C3.1 Modèles par agent/skill + règle dans `CLAUDE.md` ; effet isolé (variante C sans/avec).
### Validation
- `modelUsage` par modèle dans le benchmark ; qualité non dégradée.

# Phase D — P2 Spécialistes

## D1 — Évaluation géométrie / ML / papyrologie
### Objectif
Comparer exécution directe, skill et agent pour chaque spécialité ; ne garder que le bénéfice mesuré.
### Dépendances
C1, C2, A1.
### Tâches
- [x] D1.1 Variantes candidates sur tâches T7/T8/T9 ; décision consignée.
### Validation
- Scores juge + tokens totaux D vs C sur T7–T9.

# Phase E — Benchmark, fusion, capitalisation

## E1 — Benchmark comparatif et optimisation
### Objectif
A/B/C/D mêmes conditions, juge aveugle, gains et régressions explicites.
### Dépendances
B1–B3, C1–C3, D1.
### Tâches
- [x] E1.1 Exécution B, C, D (+ essais répétés).
- [x] E1.2 Jugement aveugle, synthèse `docs/ai-stack/benchmark.md`, corrections éventuelles.
### Validation
- `docs/ai-stack/benchmark.md` avec mesures réelles et limites.

## E2 — Fusion et reprise
### Objectif
Rendre la stack active sur la branche scientifique sans perturber la recherche.
### Dépendances
E1.
### Tâches
- [x] E2.1 Fusion `ai/science-stack` → `ai/phase-d` (chemins disjoints), push.
- [x] E2.2 Page Second Brain (décisions durables).
- [x] E2.3 Reprise vérifiée : session neuve sur le dépôt retrouve la `NEXT ACTION` scientifique.
### Validation
- `git log ai/phase-d` contient la fusion ; test de reprise `claude -p` conforme.
- Résultat : fusion `a7fae83` ; source Second Brain `raw/inbox/2026-12-02_15-00-00__claude__decisions-stack-ia-vesuvius.md` ; reprise 2026-12-02 : NEXT ACTION R1.5 retrouvée, règle `experiments.md` chargée et appliquée.

## E3 — Suivi en usage réel
### Objectif
Vérifier en recherche réelle ce que le banc en lecture seule n'a pas mesuré (déclencheur du reviewer, boucle longue).
### Dépendances
E2.
### Tâches
- [ ] E3.1 Première conclusion d'hypothèse après fusion (EXP-031/H-036) : reviewer invoqué via la règle, verdict consigné.
### Validation
- README de l'EXP contient le verdict du reviewer ; observation ajoutée à `benchmark.md`.
