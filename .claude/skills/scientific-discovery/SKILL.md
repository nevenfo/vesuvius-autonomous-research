---
name: scientific-discovery
description: Générer et trier des idées scientifiques originales pour la lecture des rouleaux Vesuvius — quand un obstacle stagne, qu'une anomalie ou un résultat négatif surprend, qu'une publication ouvre une piste, ou à chaque revue de cycle. Produit des fiches d'idées et l'expérience discriminante minimale, pas des conclusions.
effort: xhigh
---
# Découverte scientifique

Base : `docs/protocols/research-loop.md` §6 (audit d'hypothèses implicites, anomalies, suppression d'étape,
transfert interdisciplinaire, statuts I-NNN → H-NNN → … → méthode validée, garde-fou génératif). Ce skill en est
la procédure d'exécution ; pas de quota d'idées.

## 1. Partir des faits
Obstacle principal (`progress.md`, revue la plus récente `docs/research-review-*.md` §4) ; anomalies et négatifs
récents (`experiments/registry.csv` : réfutée, suspendue, indéterminée, « inattendu ») ; idées déjà ouvertes
(`rg -n "^\| I-" docs/hypotheses.md`) pour ne pas les réinventer.

## 2. Ouvrir l'espace (choisir les leviers utiles)
- **Hypothèse implicite** : quelle croyance non testée borne la recherche ? (ex. passées : « il faut aplatir »,
  « le masque contient tout le papyrus » → réfutée EXP-028 ; « le rendu par défaut est bien orienté » → faux EXP-030).
- **Anomalie → mécanisme** : quelle explication physique ou méthodologique prédit aussi d'autres observations testables ?
- **Supprimer une étape** plutôt que l'optimiser (ex. lire en 3D sans segmentation complète).
- **Transfert** (sismique, imagerie médicale, palimpsestes, cristallographie, OCR historique…) avec vérification écrite
  des hypothèses physiques : encre carbonée quasi iso-atténuante, relief de quelques µm, compression, voxels 2,4–9 µm.
- **Combinaison** inédite d'outils existants ; **inversion** radicale quand les approches classiques plafonnent.
- **Valeur d'information** : quelle expérience à faible coût change le plus la décision ?

## 3. Trier
Pour chaque piste retenue : nouveauté réelle (veille `docs/state-of-the-art/` ; si doute et enjeu, `web-research`),
plausibilité physique, potentiel pour la **lecture** (pas une métrique intermédiaire), coût, risque.
Une idée originale n'est pas bonne par défaut ; une idée improbable mais peu coûteuse et très informative mérite un test.

## 4. Sortie
Fiche par idée dans `docs/hypotheses.md` (Idées exploratoires) : problème, principe, différence avec l'existant,
hypothèses nécessaires, potentiel lecture, risques/coûts, **expérience minimale discriminante**, critères
réussite/réfutation. Statut explicite : idée · hypothèse plausible · résultat préliminaire · méthode validée.
La piste choisie passe par `experiment-design` ; prometteur → approfondir ; réfuté → consigner ce qu'on a appris
et l'hypothèse sous-jacente qui tombe ; arbitrer exploration/exploitation par écrit à chaque revue.
