# Yakitate!! Japan : tomes 1 à 8, 15, 18, 19 et 21, page du site (état au 13 décembre 2026)

## TOME 8 (Monaco Cup, p.0-192, lu en entier, commit c2cf60126)
- Ja-pan 21 = castella aux œufs et à la farine de blé germé, sans sucre ni sel (chap. 61-63, p.28-85, info p.191) → fiche `pain-castella` (castella classique + variante blé germé non testée). Mise à jour de `ble-germe`.
- Pain d'épices de Suwabara (« Lu-Pan 3 », pas un Ja-pan) : 34 ingrédients tirés à la machine à sous, tous broyés à la main (chap. 64-67, liste p.105) → fiche `pain-d-epices-kai`. Le manga ne donne aucune quantité.
- Reste du tome : épreuves de la Monaco Cup, équipes de St. Pierre ; rien d'autre à reprendre. Notes dans `cuisine/collecte/yakitate/tome-8.md`. Vignettes y08-* (8 images, scan 933 x 1400).
- Le tome 9 doit suivre : finales de la Monaco Cup (épreuve de vitesse, chap. 70+).

## PIÈCE TROUVÉE : le pain-récipient est au TOME 15 (Ōma, chap. 129-133, p.116-188)
- Fiche `pain-oursin` (pain à l'oursin façon chawanmushi) : baguette collante enfermée dans un sac, évidée, croûte martelée, remplie d'un flan à l'œuf et à l'oursin ; mie sautée en croûtons. Quantités reconstituées (le manga n'en donne pas). Fiche `pate-nid-d-abeille` (tarte au thon saisi de Tsubozuka). Vignettes y15-*. Commit a33ab62ae.
- Absent des tomes 8, 18, 19, 21. Le numéro Ja-pan d'Ōma n'est pas relevé.
- Tome 15 = début de « Yakitate!! 25 » (panel battle : 25 villes, chaque match = Ja-pan régional). Matchs suivants (Kitakata, Sano ramen cités p.32-33, 81) dans les tomes 16 et suivants.

## Wiki Yakitate Fandom : accès par export
- Inaccessible directement. L'utilisateur exporte via `Special:Export` (XML). Voir `cuisine/collecte/yakitate-wiki-fandom.md` et `yakitate-wiki-chapitres.md`.

## RÈGLES DE TRAVAIL (priorité absolue)
1. **Lecture propre de chaque tome** : en entier, page par page. Tomes 1-7 traités avant cette règle : à relire. Tomes 8, 15, 18, 19, 21 lus proprement.
2. **Sources externes pour chaque recette** : fandom (export), aus2usa, pepperbento, japan.nusutto.jp, et recettes courantes pour les préparations réelles (chawanmushi : œuf:dashi 1:2,5 à 1:3 ; castella : 3 œufs, 100 g de sucre, 100 g de farine). Les citer dans `sources:`.
3. Les numéros de chapitre ne sont pas les numéros de Ja-pan.
4. **Vignettes (règle de l'utilisateur, comme sur Oishinbo)** : on ne SUPPRIME PAS une vignette parce qu'elle contient du texte : on la RECADRE autour de la nourriture/du geste ; un peu de texte restant est accepté. On retire seulement les vrais doublons (image identique à l'image du haut ou répétée à la suite). Une image sans aucune nourriture (portrait, dialogue pur) peut être retirée. On illustre un même aliment avec des images de tomes différents (croissants : tomes 1, 5, 7). Beaucoup de vignettes restent bienvenues.

## Règle de fond
Réel et faisable à la maison seulement ; gags écartés. Chaque Ja-pan doit avoir une image. Tableau : `cuisine/collecte/yakitate-japan-tomes.md`.
Cuisson : statique d'abord, tournante entre parenthèses (T−20 °C, durée −10 à 25 %).
Pas de petites fiches techniques à foison : à regrouper.

## Poussé sur GitHub (metarkrai/FicEnLivre, main)
- Tomes 1-7, 18, 21 ; `liste-ja-pan` ; tome 19 (b4afbf329) ; 66 vignettes tomes 1-7, 18, 21 (1b1a2b561) ; tome 15 (a33ab62ae) ; nettoyage des vignettes (bd02b9532) ; tome 8 (c2cf60126).
- **Nettoyage des vignettes** : 1re passe (61d8989f6) trop radicale ; corrigée dans bd02b9532 : vignettes restaurées, ~70 recadrées sur la nourriture, seuls les doublons retirés, 7 images sans nourriture retirées ; croissant-beurre-margarine illustré par 4 vrais croissants (t1 p.122 et 126, t5 p.164 et 166).
- Outil de découpe : feuilles de contact 4x2 avec quadrillage (466x700 par page), coordonnées × (largeur du scan / 466) : 2,0 pour 933 px, 1,717 pour le tome 6. Ne pas mettre « .jpg » dans le nom donné à apply.py. Recadrage d'une vignette existante : fractions de l'image (x0 y0 x1 y1). Toujours revoir la vignette découpée avant de la garder (les premiers essais sur le tome 8 manquaient la cible une fois sur trois).
- Avant chaque poussée : `python scripts/cuisine_vers_site.py`.

## À faire
- Scans à demander : tomes 9-14, 16, 17, 20, 22+ (choco-cornet, taiyaki, pain à la crème, micro-ondes, kamaboko, anguille-nori, matchs régionaux de « Yakitate!! 25 »).
- Ja-pan sans image : 3, 9, 12, 15, 22, 28, 51, 56, 61 (21 a maintenant son image).
- Fiches des tomes 2-7 encore à enrichir lors d'une relecture complète ; regrouper les fiches techniques ; numéro Ja-pan du rouleau de printemps au nori (tome 18).

## Points d'attention
- Allergie : lait de chèvre ; œuf, poisson, mollusques pour `pain-oursin` ; fruits à coque, alcool, gluten, œufs pour `pain-d-epices-kai`.
- Pas de vrai sac poubelle pour le pain.
- Scans : t1-5, 7, 8, 15, 18, 19, 21 en 933 x 1400 px, t6 en 800 x 1200. Vignettes 480 px au plus.
