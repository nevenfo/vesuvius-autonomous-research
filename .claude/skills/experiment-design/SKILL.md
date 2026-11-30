---
name: experiment-design
description: Concevoir et préenregistrer une expérience Vesuvius (nouvelle EXP-NNN, test d'une hypothèse H-NNN, changement de critère ou de protocole). Utiliser avant tout calcul, entraînement ou inférence destiné à conclure, et dès qu'on envisage de modifier un critère après avoir vu des résultats.
---
# Concevoir une expérience falsifiable

Sources à appliquer (ne pas recopier) : `docs/protocols/research-loop.md` §1–4 (cycle, questions obligatoires,
attribution des échecs, ressources), `independence.md` §2–4 (classe R0–R4, contrôles de fuite, test scellé),
`reading-evaluation.md` §3–4 (contrôles anti-hallucination, conventions), `training-duration.md` si entraînement.

## 1. Cadrer (lecture ciblée)
`rg -n "H-0NN" docs/hypotheses.md` ; EXP voisines via `experiments/registry.csv` ; échecs déjà rencontrés sur le même
obstacle (statuts réfutée/suspendue). Si une EXP équivalente existe : ne pas la répéter sans information nouvelle.

## 2. README préenregistré (`experiments/EXP-NNN/README.md`), sections obligatoires
1. Obstacle visé, pourquoi prioritaire, gain de **lecture** attendu (niveau visé) ; connaissance obtenue même en échec.
2. Hypothèse falsifiable + critère de réussite **et** de réfutation chiffrés ; résultat « indéterminé » défini.
3. Variables (manipulée, fixées), données et objets (par objet, jamais par patch), parentés (`provenance.csv`).
4. Baselines ; **contrôle positif** sur données étiquetées avant toute cible non étiquetée (leçon EXP-030) ;
   contrôle négatif (rotation/décalage, fond vierge).
5. Statistiques : unité = objet/segment ; IC bootstrap par blocs appariés (`vesres.eval_ink`) ; nul par décalages
   circulaires (EXP-010) ; nombre de comparaisons et correction ; puissance (assez de blocs/objets ?).
6. Biais/fuites : les 6 contrôles d'`independence.md` §3, contamination du chercheur, sélection post-hoc
   (meilleur de N configurations = biais, cf. EXP-021).
7. Coût max (h GPU/CPU, Go, temps humain), VRAM ≤ ~12 Go, pas de job CPU lourd pendant un entraînement ;
   expérience moins chère pour la même question ?
8. Reproductibilité : commit, versions, graines, paramètres, chemins des données et des sorties (privées hors Git).
9. Arrêt/abandon : budget atteint, contrôle positif échoué → audit, non-progrès selon `research-loop.md` §3.
10. « Veille consultée : <date>, impact ».

## 3. Verrouiller
Committer le README **avant** exécution (« préenregistré ») et citer ce commit dans les résultats. Après
observation : les critères ne changent plus ; tout écart va dans « Écarts » (date, raison, effet attendu) et la
conclusion se juge sur les critères du commit de préenregistrement. Une analyse ajoutée après coup est
exploratoire et étiquetée comme telle.

## 4. Après exécution
Attribuer tout échec (hypothèse, protocole, données, modèle, résolution, implémentation, métrique, matériel,
puissance) avant de réfuter ; résultats par objet ; classe R ; limites ; registre + `hypotheses.md` mis à jour.
Conclusion sensible ou surprenante → agent `scientific-reviewer` avec le dossier de preuves.
