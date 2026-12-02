# EXP-036 — R1.10 : relevé des prédictions d'encre officielles PHerc1447 et PHerc0800 (exploratoire)

**Statut : préenregistré le 2026-12-02** avant tout téléchargement ou visualisation des prédictions officielles de ces
rouleaux. Étude **exploratoire** (aucune hypothèse testée) : elle produit des zones candidates qui seront testées dans
une expérience confirmatoire séparée (EXP-037), préenregistrée après le relevé et avant toute mesure de confirmation.

## 1. Obstacle, priorité, gain de lecture
EXP-029/031 : aucune lettre sur ≈ 27 cm² de nos propres surfaces 1218 ; orientation non résolue (EXP-032–035). Veille
2026-12-02 (scrollprize.org/data_browser) : 1447 (18 segments) et 0800 (6 segments) ont désormais des prédictions
officielles (ink9um, reader-v3, argus-v3, reader-v4 du 2026-11-28) **sans aucune lettre annoncée**. Inspecter ces cartes
est le moyen le moins cher de savoir s'il existe sur ces rouleaux de l'encre structurée (lignes, glyphes) non encore
identifiée. 0800 est éligible First Letters ; 1447 est cible Grand Prize (non éligible First Letters).
Connaissance même en échec : densité d'encre structurée par cm² sur ces scans 8,64 µm, accord inter-modèles.

## 2. Sorties (pas de critère de succès : exploratoire)
Par segment : surface (cm²), accord inter-modèles (Spearman par blocs 64 px sur pixels valides, 6 paires), et liste de
**zones candidates** (boîte, cm², modèles concernés, description). Une zone est candidate si, sur l'aperçu à 1/4 :
(i) structures de largeur de trait 0,15–0,8 mm et de hauteur 1,5–6 mm ; (ii) visibles dans ≥ 3 des 4 modèles ;
(iii) ≥ 3 structures alignées en rangée (ligne d'écriture plausible) ; (iv) ne suivant pas une fibre, fissure, bord de
segment ou couture de rendu sur > 1 cm. Le jugement est visuel (chercheur), consigné avant toute inférence de notre
propre détecteur sur la zone.

## 3. Données et parentés
`PHerc1447/segments/*/ink-detection/*.tif` (18) et `PHerc0800/segments/*/ink-detection/*.tif` (6), pleine résolution
8,64 µm, CC BY-NC 4.0, copie privée `vesuvius-work/refs/official/` (hors Git). Lignées : ink9um (scrollprize, sans
1447/0800), reader-v3/v4, argus-v3 (lignées non documentées ici : **ne pas présumer qu'aucun n'a vu 1447/0800** — les
labels raffinés communautaires w058/w060/w062 existent, HF `YoussefMoNader/ink-8um-pherc1447-surfaces`).
Contamination déclarée : 5 segments 1447 déjà inférés par reader-v2-LO (EXP-034, cartes non jugées).

## 4. Contrôles
- Négatif : chaque aperçu est aussi examiné tourné de 180° et en miroir, mêlé aux originaux à l'aveugle de la
  transformation (graine 0) pour la décision (iii) ; une zone dont la structure « se lit » autant en miroir n'est
  candidate que comme encre, pas comme lettre.
- Bords : marge 1 mm exclue (artefact de cadre EXP-030/ink_9um).

## 5. Suite (EXP-037, à préenregistrer avant exécution)
Pour chaque zone candidate : notre détecteur figé reader-v2-LO (jamais entraîné sur 1447/0800) sur le SV publié, ordre
publié et inversé ; accord local avec les officiels contre un nul de décalages circulaires ; jugement de lettres à
l'aveugle par un évaluateur indépendant (agent sans contexte, crops mêlés de témoins tournés/miroir/fond).

## 6. Coût, reproductibilité
≈ 1 Go de téléchargement, CPU < 30 min. `experiments/EXP-036/survey.py` (déterministe) ; agrégats
`experiments/EXP-036/survey.json` ; aperçus privés `vesuvius-work/runs/EXP-036/` ; aucune image publiée.

## 7. Veille consultée : 2026-12-02
scrollprize.org/data_browser/PHerc1447, /PHerc0800, /PHerc1218, /prizes (First Letters : 10 lettres lisibles dans
4 cm², éligibles dont 1218 et 0800 ; ne rien publier avant annonce officielle).

## Résultat (2026-12-02, `survey.json`, préenregistrement f6f7853) — exploratoire
24 segments, 139,6 cm² valides sur 1447 (18) et 12,6 cm² sur 0800 (6). Accord inter-modèles (Spearman blocs 64 px) :
reader-v3|argus-v3 0,77–0,97 (lignées proches), reader-v4|autres 0,51–0,93, ink9um|autres 0,15–0,45 (ink9um diverge).
**Zones candidates (critères §2 i–iv remplis)** — uniquement sur 1447 :
| Segment | Zone (pleine rés., y×x) | Description |
|---|---|---|
| `20260928183145-w062` | y 2050–2950, x 1500–4400 | rangée de 4 formes nettes (coupe à hampe, Γ/Τ, Ο, Ι), reader-v4 + argus-v3 (+ ink9um partiel) ; ≥ 2 autres rangées au-dessus |
| `20250702235910-auto_grown_…292` | même séquence que w062 (aperçu) | **seconde segmentation indépendante de la même zone physique** (juil. 2025) |
| `20260928183143-w058` | y 2850–3750, x 500–4300 ; rangée médiane y ≈ 1700–2100 | rangées de formes Λ, α, Λ/Α… et « ΜΕ…Κ… » |
| `20260928183144-w060` | rangées y ≈ 1700–3200 | formes de type lettre moins nettes |
Aucune zone candidate sur 0800 (6) ni sur les 13 autres segments 1447 (motifs de fibres en grille, taches isolées ;
ex. structure isolée en « Y » de `…025628` : pas de rangée). Contrôle miroir : Γ orienté vers la droite et rangées
horizontales → rendu non miroir sur w062/w058.
Veille du même jour : la communauté sait que 1447 montre du texte et publie des **masques d'encre** w058/w060 (HF
`YoussefMoNader/ink-8um-pherc1447-surfaces`, sans identité de lettre) ; **aucune identification de lettre ni
transcription publiée trouvée** (substack, data browser, 3 dépôts GitHub ; Discord non vérifiable).
