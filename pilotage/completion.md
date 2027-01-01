# Compléter le site : journal

> Réécrit après chaque lot. Avancement réel : `python -m agents --reste`. Procédure : `.claude/skills/complete-le-site/SKILL.md`.

## Lots finis
| Lot | Résultat |
|---|---|
| quiz-et-sources | 5 modules publiés ; 3 textes corrigés après vérification |
| pilote | 2 fiches et 2 questions publiées ; 2 textes corrigés après vérification |

**Test du vérificateur :** réussi du premier coup, cinq erreurs trouvées sur cinq (nombre, date, nom, cause inventée, affirmation d'éditeur).
**Consommation du pilote :** rédacteur 69 000 tokens, chaque passage du vérificateur 30 000. Soit environ 130 000 par lot de deux fiches.

## Restés « Planned »
Voir « Pas maintenant » dans `plan-completion.md`.

## Décisions à relire
- Google a déplacé la documentation de Gemini de `ai.google.dev` vers `aistudio.google.com`. Sa licence ne s'affiche pas dans la page lue par script : le site n'est pas ajouté à `agents/config.toml`. Ces pages se lisent une à une dans le navigateur.
- Quiz : une question manquée revient après 3 jours, puis 21. Les 20 dernières notes sont gardées.

## Points fragiles
- Deux vérificateurs lisant presque le même texte n'ont pas relevé les mêmes écarts : l'un a laissé passer un conseil sans source. Un texte accepté peut garder un petit écart.
- Les réponses du réseau sont irrégulières : une lecture qui échoue (URLError) réussit souvent au second essai.
