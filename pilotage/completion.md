# Compléter le site : journal

> Réécrit après chaque lot. Avancement réel : `python -m agents --reste`. Procédure : `.claude/skills/complete-le-site/SKILL.md`.

## Lots finis
| Lot | Résultat |
|---|---|
| quiz-et-sources | 5 modules publiés ; 3 textes corrigés après vérification |
| pilote | 2 fiches et 2 questions publiées ; 2 textes corrigés après vérification |
| monde-1 | 4 mesures : recherche par habitant, investissement, énergie, usage dans les entreprises |
| monde-2 | 2 mesures : préparation des États, opinion publique |
| fiches-1 | 4 fiches et 4 questions publiées |
| agents | 4 blocs publiés ; la comparaison des outils corrigée deux fois |
| modeles | 2 blocs publiés ; modèles ouverts corrigés deux fois (taille de DeepSeek, dates retirées) |
| fiches-2 | 4 fiches et 4 questions publiées ; une fiche corrigée une fois |
| fiches-3 | 4 fiches et 4 questions publiées ; deux fiches corrigées une fois |
| fiches-4 | 4 fiches et 4 questions publiées, acceptées du premier coup |
| fiches-5 | 4 fiches et 4 questions publiées ; `plusieurs-agents` acceptée à la troisième lecture |
| fiches-6 | 4 fiches et 4 questions publiées ; la fiche santé corrigée une fois |
| fiches-7 | 4 fiches et 4 questions publiées ; trois fiches corrigées une fois |
| fiches-8 | 4 fiches et 4 questions publiées ; deux fiches et une question corrigées une fois |

**Test du vérificateur :** réussi du premier coup, cinq erreurs trouvées sur cinq (nombre, date, nom, cause inventée, affirmation d'éditeur).
**Consommation du pilote :** rédacteur 69 000 tokens, chaque passage du vérificateur 30 000. Soit environ 130 000 par lot de deux fiches.
**Consommation d'un lot de quatre fiches :** rédacteur 110 000 à 145 000, relectures 190 000 à 660 000 selon la longueur des sources.
**Contrôle final :** un vérificateur neuf a relu deux fiches, une mesure et un bloc déjà publiés, sans trouver d'écart. Les 8 pages et toutes les fiches ont été parcourues à 1280 et 360 px.

## Restés « Planned »
Aucun. Une carte a été retirée, le bilan du mois : raison dans « Pas maintenant » de `plan-completion.md`.

## Décisions à relire
- Bleu des liens et du menu plus foncé, à l'essai. Pour revenir : `--accent:#1b4fc4` dans `src/styles/00-base.css`.
- Comparaison par tâche : votes d'internautes sur Arena. C'est une préférence, pas une mesure d'exactitude, et le texte le dit.
- GPT-6.3 Astra : première version refusée deux fois (annonces d'OpenAI non attribuées), acceptée à la troisième lecture.
- Google a déplacé la documentation de Gemini de `ai.google.dev` vers `aistudio.google.com`. Sa licence ne s'affiche pas dans la page lue par script : le site n'est pas ajouté à `agents/config.toml`. Ces pages se lisent une à une dans le navigateur.
- Quiz : une question manquée revient après 3 jours, puis 21. Les 20 dernières notes sont gardées.

- Préparation des États (Oxford Insights) : tous droits réservés. Seuls les 19 pays du G20 sont repris, en points et non en carte complète.
- Énergie : la question a été reformulée pour coller à la source, et s'affiche en barres.
- Usage dans les entreprises : Eurostat ne couvre que l'Europe, la carte aussi.
- Opinion publique (Pew) : valeurs recopiées à la main depuis le graphique, puis relues.
- Comparaison des outils d'agents : uniquement les pages des quatre éditeurs, aucun test extérieur. Gemini CLI, prévu au plan, est remplacé par Antigravity CLI : Google a cessé de servir les particuliers sur l'ancien outil le 18 juin 2026.
- Modèles ouverts : tailles et promesses tirées des pages des éditeurs sur Hugging Face.
- Droit d'auteur : les règles de l'Union européenne, du Japon et du Royaume-Uni sont tirées du rapport américain de mai 2025, pas des lois elles-mêmes. Les jugements rendus depuis ne sont pas couverts ; la fiche le dit.

## Points fragiles
- Plusieurs notions de la V1 citent des sites que le projet n'ouvre pas par script (NVIDIA, OMS, Anthropic). Elles n'ont pas été relues pendant ce travail.
- Les prix des modèles et des outils sont datés du 1er janvier 2027 : à revoir à chaque mise à jour.
- La page des tarifs de Gemini CLI ne disait pas que le service était fermé aux particuliers. C'est le vérificateur qui l'a signalé : une source officielle peut être périmée.
- fiches-1 repose presque uniquement sur les cours de Google. Certaines photos (neurones, dérive) illustrent l'idée de façon indirecte.
- Deux vérificateurs lisant presque le même texte n'ont pas relevé les mêmes écarts : l'un a laissé passer un conseil sans source. Un texte accepté peut garder un petit écart.
- Les réponses du réseau sont irrégulières : une lecture qui échoue (URLError) réussit souvent au second essai.
