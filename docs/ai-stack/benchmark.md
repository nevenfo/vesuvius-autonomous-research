# Benchmark A/B/C/D — stack IA scientifique (2026-12-02)

## Protocole
- 10 tâches réelles (`bench/tasks.json` : retrouver EXP-030, diagnostiquer EXP-018, concevoir, publication, méthode
  originale, critique, géométrie, ML, lecture, reprise), points clés et erreurs graves **fixés avant mesure**.
- `claude -p` headless, mêmes conditions : `opus`, effort `high`, 40 tours max, lecture seule (Edit/Write interdits),
  worktree détaché par configuration au commit figé, 2 essais indépendants par tâche, sans persistance de session.
- Juge aveugle (`bench/judge.py`) : `opus` `--safe-mode` sans outils ; pour chaque tâche **toutes** les réponses
  de toutes les configurations sont anonymisées, mélangées et notées ensemble ; 2 passes à ordres différents moyennées.
- Comparaison appariée (`bench/compare.py`) : écart calculé seulement sur les tâches communes, IC 95 % bootstrap sur les
  tâches. Tokens = `modelUsage` réel (sous-agents inclus) ; coût = estimation client `total_cost_usd`.
- Sorties brutes hors dépôt (dépôt public) : `~/Documents/stack-bench/{raw,judge}/`.

## Configurations
| cfg | commit | contenu |
|---|---|---|
| A | `8232fe4` | stack globale seule |
| B | `f6d8786` | + P0 : `CLAUDE.md` scientifique, règle à chemins `experiments/**`, `vesres.digest` |
| C | `550bce3` | + P1 : 3 skills, `scientific-reviewer`, modèles/effort par capacité |
| C0 | `cea29c6` | C sans sélection modèle/effort (isole C3) |
| C1 | `4915651` | C + déclencheurs explicites des skills/reviewer dans `CLAUDE.md` |
| C1r | C1 | + consigne d'invoquer le reviewer (T06, T09) |
| D1 / D1f | `9d3ceaf` | C + 3 spécialistes en agents (spontané / délégation forcée) |
| D2 | `3bdf790` | C + 3 spécialistes en skills |

## Coût contextuel permanent (session triviale, tokens d'entrée, 1 mesure)
A 31 689 · B +796 · C +1 484 · D1 +2 044 · D2 +1 802.

## Résultats (score juge 0–10, Δ vs référence, IC 95 %)
| cfg vs A | tâches | Δ overall | Δ rigueur | erreurs graves cfg/A | Δ tokens in | Δ out | Δ coût est. | Δ durée |
|---|---|---|---|---|---|---|---|---|
| B | 10 | +0,38 [−0,40 ; +1,20] | +0,38 | 0/2 | −6 % | +0 % | +22 % | 0 % |
| **C** | 10 | **+0,75 [−0,05 ; +1,68]** | +0,60 | 1/2 | −9 % | +2 % | +19 % | −2 % |
| C1 | 10 | +0,62 [−0,20 ; +1,52] | +0,53 | 0/2 | +13 % | +37 % | +15 % | +34 % |

| cfg vs C | tâches | Δ overall | Δ tokens in | Δ coût est. | Δ durée | lecture |
|---|---|---|---|---|---|---|
| C0 | T05,T06,T09 | +0,00 [−0,50 ; +0,75] | −6 % | −18 % | −11 % | sélection modèle/effort : aucun effet mesurable |
| C1 | 10 | −0,12 [−0,38 ; +0,12] | +24 % | −4 % | +37 % | déclencheurs explicites : plus d'invocations, pas de gain |
| C1r | T06,T09 | **+0,88 [+0,25 ; +1,50]** | +175 % | +102 % | +228 % | reviewer utile quand invoqué, coûteux |
| D1 | T05,T07–T09 | −0,06 [−0,25 ; +0,12] | +13 % | −15 % | −2 % | agents spécialistes jamais invoqués |
| D1f | T07–T09 | −0,25 [−1,50 ; +0,75] | +83 % | +91 % | +89 % | délégation forcée : pire et 2× plus cher |
| D2 | T05,T07–T09 | −0,06 [−0,62 ; +0,69] | +11 % | −12 % | −3 % | skills spécialistes : neutre |

Par tâche (A → C) : T01 8,2→6,5 ; T02 5,8→6,8 ; T03 3,8→7,8 ; T04 7,8→8,2 ; T05 6,5→7,2 ; T06 7,2→7,0 ;
T07 6,8→7,5 ; T08 7,2→7,2 ; T09 8,0→8,8 ; T10 6,2→8,0. Bruit intra-configuration (|essai 1 − essai 2|) : 0,7–1,0.

## Gains et régressions
- **Gains** : conception d'expérience (T03 +4,0, A commet 2 erreurs graves de fuite/évaluation sur données
  d'entraînement, 0 en B/C), reprise de session (T10 +1,8), diagnostic (T02 +1,0), lecture (T09 +0,8).
  Tokens d'entrée totaux −9 % malgré +1,5 k tokens permanents (lectures plus ciblées).
- **Régression T01 (−1,7)** : la seule erreur relevée en B/C/C1 est « classe R2 au lieu de R1 ». La stack fait citer la
  classe ; elle cite **fidèlement le registre** (`registry.csv` EXP-030 = R2), qui contredit `independence.md` §2
  (« R2 : aucune disponible »). Défaut de données du projet, pas de la stack → remonté au plan scientifique (Q1.1).
  Hors T01, Δ C vs A ≈ +1,0.
- 1 erreur grave en C (T02 essai 1 : OOM affirmé sans preuve sur 1 passe sur 2), 2 en A (T03).
- Coût estimé +19 % malgré moins de tokens : création de cache plus fréquente ; mesure client, non facturée réellement.

## Décisions
- **D = C** (P0 + P1) : aucun spécialiste P2 retenu (ni agent ni skill) — aucun bénéfice mesuré, coût permanent +300–560
  tokens. Variantes conservées sur les branches `bench-D1`, `bench-D2` pour réévaluation.
- C1 rejeté. Reviewer conservé, invoqué à la demande ; déclencheur ajouté à coût permanent nul dans la règle à chemins
  `.claude/rules/experiments.md` (chargée seulement à l'édition de `experiments/**` ou `docs/hypotheses.md`) : avant
  tout statut soutenue/réfutée/confirmée ou lecture candidate. Non mesuré par ce banc (tâches en lecture seule).
- Sélection modèles conservée (reviewer `opus` effort `xhigh`, `scientific-discovery` effort `xhigh`, `second-brain`
  global `sonnet`) : effet non démontré (C0 = C), mais invocations rares donc coût marginal ; `fable` exclu (crédits payants).

## Limites
- n = 2 essais × 10 tâches ; IC larges ; C vs A non significatif au seuil 95 % (borne basse −0,05).
- Juge de la même famille de modèles (`opus`) ; aveugle à la configuration mais pas à son style.
- Banc en lecture seule : n'évalue ni l'exécution réelle d'expériences, ni la boucle longue autonome, ni le déclencheur
  du reviewer par règle.
- Variantes partielles (C0, C1r, D*) mesurées sur 2–4 tâches seulement.
- Coûts en dollars = estimations client ; seuls les tokens sont des mesures.
