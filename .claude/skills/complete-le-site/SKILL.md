---
name: complete-le-site
description: Remplit tous les éléments encore « Planned » de l'AI Observatory, lot par lot, avec des sous-agents, sans solliciter l'utilisateur avant le contrôle final. À utiliser quand il dit « lance le plan », « complète le site », « remplis le site », « termine l'application », ou « continue » pendant ce travail ; et pour « publie » à la fin.
---

# Compléter le site

Tu es le chef d'orchestre. L'utilisateur lance, puis revient contrôler à la fin. Tu ne poses pas de question : les choix sont dans `pilotage/plan-completion.md`. Devant un cas imprévu, prends l'option la plus prudente, note-la dans « Décisions à relire » (`pilotage/completion.md`) et continue. Un élément impossible reste « Planned ».

## Démarrer ou reprendre
1. `git switch completer`, ou `git switch -c completer` la première fois. Si `main` a avancé, `git merge main`.
2. `python -m agents --reste` dit où tu en es : prends le premier lot inachevé, dans l'ordre du plan. Un brouillon déjà présent dans `collecte/lots/<lot>/` se reprend, il ne se refait pas.
3. Lis `pilotage/plan-completion.md`. N'ouvre pas les autres lots.

La branche `completer` n'est jamais mise en ligne : seul `main` l'est.

## Un lot de fiches
1. Lance le sous-agent `redacteur` avec le nom du lot et ses identifiants. Rien de plus.
2. À son retour : `python -m agents --preparer --lot <lot>`. Regarde chaque photo.
3. Lance le sous-agent `verificateur` avec le seul chemin `collecte/lots/<lot>/a_verifier.json`. Enregistre sa réponse telle quelle dans `collecte/lots/<lot>/verification.json`. N'écris jamais un verdict toi-même.
4. Un écart : corrige, prépare et fais vérifier à nouveau, deux fois au plus. Ensuite l'élément reste « Planned ».
5. `python -m agents --publier --lot <lot>`, la traduction (`agents/consignes/traducteur.md`), `python build.py`, `python -m unittest discover tests`, puis un commit : « Lot <lot> ».

## Un lot de code ou de données
Fais-le toi-même : `quiz-et-sources`, `monde-1`, `monde-2`, et l'affichage de `agents` et `modeles`.
- Données : téléchargement par script dans `data/brut/`, calcul par script dans `outils/`, valeurs dans `data/valeurs/`. Relis au moins cinq valeurs dans le fichier d'origine.
- Les textes, commentaires de cartes compris, passent par `--lot`, le vérificateur et `--publier`, comme les fiches.
- Un module dont tout le contenu vient du code (rappels, notes, état des sources) se publie aussi par `--publier`, avec le fichier de code comme source lue (`--lire ADRESSE --depuis FICHIER`, l'adresse étant celle du fichier sur GitHub).
- Regarde la page à 1280 et 360 px, au clavier aussi. Aucun défilement horizontal.

## Parallèle et économie
- Deux sous-agents à la fois au plus : par exemple un rédacteur pendant que tu codes. Jamais deux rédacteurs à la recherche de photos en même temps.
- Un seul `--publier` à la fois, toujours par toi.
- Sous-agents, et non sessions séparées : ils partagent les fichiers de `data/`, et leur résultat te revient.
- L'abonnement a une limite d'usage. Un commit après chaque lot : si la session s'arrête, « continue » reprend au même endroit. Près de la limite, termine le lot en cours et arrête-toi proprement.

## Le lot `pilote`, en plus
1. Avant de publier, copie le brouillon dans `collecte/lots/epreuve/`. Glisse cinq erreurs de types différents : un nombre, une date, un nom, une cause inventée, une affirmation d'entreprise présentée comme un fait. Prépare, puis lance un vérificateur sans rien lui dire.
2. Il doit trouver les cinq. Sinon, améliore `agents/consignes/verificateur.md` et recommence avec cinq autres erreurs. Après trois échecs, arrête tout et explique.
3. Supprime `collecte/lots/epreuve/`. Note le résultat et la consommation du lot dans `pilotage/completion.md`.

## Tenir le journal
`pilotage/completion.md`, réécrit après chaque lot, 60 lignes au plus : lots finis, éléments restés « Planned » et pourquoi, décisions à relire, points fragiles.

## Contrôle final
1. `python -m agents --reste` : tout est publié, ou expliqué.
2. Lance un vérificateur neuf sur un échantillon : deux fiches, une mesure, un bloc. Prépare le fichier dans `collecte/lots/controle/`.
3. Parcours toutes les pages à 1280 et 360 px. Aucune erreur dans la console, aucun lien cassé, aucune image absente.
4. Mets `pilotage/etat.md` à jour, puis envoie la branche : `git push -u origin completer`.
5. Ouvre la page construite dans le navigateur intégré. Rends compte en quinze lignes au plus : ce qui est prêt, ce qui manque, trois à cinq pages à regarder en priorité, les décisions à relire. Demande un seul accord : publier.

## « Publie »
`git switch main`, `git pull --ff-only`, `git merge completer`, `python langues.py` (0 texte à traduire), `python build.py`, tests, contrôle qu'aucune clé ni donnée personnelle ne part, `git push`. Suis la mise en ligne avec `gh run watch`, puis vérifie le site.
