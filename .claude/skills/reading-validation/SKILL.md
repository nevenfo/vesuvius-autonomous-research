---
name: reading-validation
description: Qualifier un résultat de lecture Vesuvius — carte d'encre, zone ou glyphe candidat, caractère, mot, transcription, traduction ou couverture — avant de le conclure, l'inscrire ou l'annoncer. Fixe le niveau de preuve, le statut et ce qui manque ; contrôle artefacts, faux positifs, provenance et indépendance.
---
# Validation de lecture

Référentiel unique : `docs/protocols/reading-evaluation.md` (niveaux 1, 2a, 2b, 3–6 ; statuts Observé · Reconnu ·
Probable · Restitué · Inconnu · Validé ; contrôles §3), `independence.md` (R0–R4), `coverage.md`.
Correspondance avec une échelle 1–7 : technique/géométrie = préalable (pas un niveau de lecture) ; signal d'encre = 1 ;
glyphe candidat = 2a ; caractère = 2b ; mot/passage = 3–4 ; transcription corroborée = 6 (R3/R4) ;
lecture étendue = 6 + couverture mesurée.

## Contrôles (chacun : fait / manquant / non applicable)
1. **Provenance physique** : rouleau, scan, résolution, segment, coordonnées (privées), paramètres de rendu,
   commit, modèle et parentés. Sans provenance traçable, statut max `Probable`.
2. **Artefacts de reconstruction et de rendu** : orientation des couches (`experiments/EXP-030/orientation.py`,
   `--flip-normals`) et image miroir ; bords de rendu (ink_9um : marge 1 mm) ; coutures, sheet switches, étirement ;
   fibres et structures pseudo-lettres.
3. **Faux positifs** : taux sur fond vierge par cm² ; contrôle négatif (rotation 180°, décalage) ; la mesure doit
   séparer contrôles positif et négatif.
4. **Échelle et forme** : taille compatible avec l'écriture du manuscrit (lettres de quelques mm), traits et non
   taches ; cohérence de ligne avec les voisins.
5. **Indépendance** : classe R de la référence ; accord de modèles = R0, plus faible encore si apparentés (vérifier `docs/data/provenance.csv`) ;
   contamination du chercheur (zone revue de nombreuses fois).
6. **Couverture** : surface examinée vs totale connue ; non examiné ≠ vide ; aucune extrapolation par moyenne.
7. **Généralisation** : par rouleau et par région ; un seul patch ou rouleau ne généralise pas.
8. **Incertitude et abstention** : alternatives et probabilités ; s'abstenir vaut mieux qu'inventer.
9. **Couches de texte** : reconstruction physique ≠ transcription diplomatique ≠ normalisée ≠ traduction (fichiers
   distincts). Un modèle génératif ou de langue peut ordonner des alternatives, jamais prouver de l'encre ou une
   lettre : statut max `Probable`/`Restitué`.
10. **Diffusion** : images, coordonnées, texte lu = privés ; annonce = confirmation humaine + accord Vesuvius.

## Sortie
```
NIVEAU atteint : … (preuve) | STATUT : … | CLASSE R : …
Contrôles manquants : …
Explications alternatives : …
Prochaine preuve minimale : … (ex. annotation indépendante P4, papyrologue aveugle R4)
```
Doute sérieux ou découverte potentielle → `scientific-reviewer`.
