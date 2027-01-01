# Ce qu'il faut préparer

## Maintenant, avec l'abonnement
1. Python 3.12 ou plus récent, puis `python -m pip install -r requirements.txt`.
2. Claude Code, ouvert dans ce dossier, et `gh` connecté à GitHub.

Aucune clé et aucun paiement en plus. La mise à jour consomme l'abonnement.

## Plus tard, avec l'API
1. Un compte sur la Claude Platform (platform.claude.com), avec un moyen de paiement. Il est distinct de l'abonnement Claude.
2. Un plafond de dépense mensuel, réglé dans ce compte avant de créer la clé.
3. Une clé d'API, collée dans GitHub : dépôt, Settings, Secrets and variables, Actions, New repository secret, nom `ANTHROPIC_API_KEY`. Elle n'apparaît jamais dans le code ni dans une conversation.

## Coûts de l'API
| Poste | Prix | Vérifié |
|---|---|---|
| Claude Sonnet 5.6 | 2 $ par million de tokens lus, 10 $ par million écrits | Annonce d'Anthropic du 21 décembre 2026, lue le 1er janvier 2027 |
| Claude Opus 5.6 | 4 $ et 20 $ | Même source |

**Ordre de grandeur, par calcul et non mesuré :** une semaine qui lirait 400 000 tokens et en écrirait 40 000 avec Sonnet 5.6 coûterait 0,80 $ + 0,40 $ = 1,20 $, soit environ 5 $ par mois. Le vrai volume se mesurera à la première exécution.
