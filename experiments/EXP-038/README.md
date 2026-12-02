# EXP-038 — R1.11 / H-041 : réplication des identifications aveugles (panel 2) sur un détecteur indépendant net

**Statut : préenregistré le 2026-12-02**, avant toute inférence reader-v2 (officiel) sur PHerc1447 et avant tout
jugement du panel 2. Les prédictions viennent du consensus du panel 1 d'EXP-037 (≥ 2/3 juges, paquet A), pas du
chercheur.

## 1. Obstacle, priorité, gain de lecture
EXP-037 : formes reproduites par un détecteur indépendant (C1 8/8) mais identification non conclue : le détecteur
indépendant reader-v2-LO est trop flou (C3 0/8) et l'identification individuelle du chercheur est peu fiable, alors
que les juges aveugles convergent entre eux. Question : le consensus aveugle se **réplique-t-il** avec un nouveau panel,
y compris sur la carte d'un détecteur net jamais entraîné sur 1447 ? Gain : niveau 2b, statut `Reconnu`.
Connaissance même en échec : si reader-v2 est aussi flou, l'identification indépendante exige un détecteur à créer.

## 2. Hypothèse et critères
**Prédictions (figées, EXP-037 `results.json`)** : g1 Υ, g4 Ι, g5 Α, g6 Χ, g7 Λ, g8 Ω (boîtes de `EXP-037/sealed_ids.json`).
g2, g3 (sans consensus) restent dans les paquets comme glyphes de remplissage, hors critères.
**H-041** : au moins un des 6 glyphes prédits est (R1) identifié comme la lettre prédite par ≥ 2/3 juges du panel 2
sur la carte officielle reader-v4 recadrée (paquet D), **et** (R2) par ≥ 2/3 juges du panel 2 sur la carte reader-v2
(paquet C), **et** (R3) reader-v2 reproduit la forme : r(reader-v2, reader-v4) dans la boîte ≥ q99 du nul de 500 boîtes
(procédure C1 d'EXP-037, graine 0).
- Contrôle des juges (identique à EXP-037) : 8 fonds par paquet ; juge exclu du paquet s'il nomme une lettre de
  confiance ≥ 2 sur > 2/8 fonds ; < 2 juges valides → indéterminé pour le paquet.
- Glyphe **identifié (`Reconnu`, R0–R1)** ssi R1 ∧ R2 ∧ R3. **Soutenue** : ≥ 1 glyphe identifié. **Réfutée** : juges
  valides et aucun des 6 glyphes ne passe R1 (le consensus ne se réplique pas). **Indéterminée** : sinon.

## 3. Données, variables, parentés
- Paquet D : reader-v4 (officiel), boîte de 960 px centrée sur le glyphe, réduite à 640 px (contexte et échelle
  différents d'EXP-037) ; 8 fonds reader-v4 nouveaux (graine 7, mêmes segments sans zone candidate qu'EXP-037).
- Paquet C : reader-v2 officiel (`models/domenicor046_reader-v2/reader-v2-step040000.pth`, entraîné sur 0139, 1667,
  Paris4, 0814, 0009B, 0500P2, 0343P, 0172 — `train_config.json` sans 1447 ; `provenance.csv` l. 6–13), inféré sur les SV
  publiés w062 et w058 (ordre publié, options EXP-016 sans TTA) et sur 2 segments de fond (`…034159`, `…025628`) ;
  boîtes 640 px ; 8 fonds (graine 7, 4 par segment de fond).
- Panel 2 : 6 agents neufs (C/D × opus, sonnet, fable), consigne EXP-037 §4 verbatim, noms opaques, ordre mélangé
  (graines 4, 5, 6), dossier hors dépôt.

## 4. Statistiques
Seuils par glyphe ; 6 glyphes ; hasard d'une lettre précise par 2/3 juges ≈ 0,5 %. Les panels utilisent les mêmes
familles de modèles qu'au panel 1 : R1 mesure la stabilité au recadrage et au tirage, pas une indépendance humaine ;
R2 apporte l'indépendance du détecteur.

## 5. Biais et fuites
reader-v2 et reader-v2-LO partagent la recette et des données (pas 1447) ; reader-v4/argus/reader-v3 de lignée non
documentée (`provenance.csv` l. 28–29) — accord de modèles = R0. Les juges n'ont pas accès au dépôt ni aux prédictions.
Chercheur exposé aux cartes officielles (EXP-036/037). Aucune restitution linguistique.

## 6. Coût
2 SV de fond (≈ 1 Go) ; 4 inférences reader-v2 (< 10 min GPU) ; 6 agents.

## 7. Reproductibilité
`experiments/EXP-038/{run.sh,decks.py}` ; `EXP-037/boxes.py` adapté par argument modèle (`r3.json`) ; `EXP-037/score.py`
réutilisé avec la clé `runs/EXP-038/deck_key.json` ; sorties `results.json`, `judges/{C,D}_<modèle>.md`.

## 8. Arrêt
R3 échoue sur tous les glyphes → audit d'alignement avant conclusion. Pas de troisième panel sur ces mêmes glyphes.

## 9. Veille : voir EXP-036 (2026-12-02).
