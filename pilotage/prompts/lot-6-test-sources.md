Contexte : « AI Observatory », site statique privé de veille sur l'IA. La coquille et la page « This week »
sont finies et validées : elles fixent le ton et l'allure. Les textes affichés sont en anglais simple ;
le code et ta réponse sont en français. L'utilisateur a refusé deux versions jugées « trop robot » :
pas d'intertitres passe-partout, pas de badges, des phrases qu'un journaliste écrirait.
On est le 1er janvier 2027. Dossier de travail : observatoire-ia/.

Tâche : les pages « My quiz » (#test) et « Sources and method » (#sources), par la session principale, après les lots 3 à 5.

À lire : data/fiches.json (fiches publiées), schemas/test.schema.json, les listes de sources citées dans data/.
À ne pas ouvrir : pilotage/maquette-2/, pilotage/directions/, data/brut/.

My quiz, à publier : cinq questions sur les fiches publiées, une explication après chaque réponse, une note finale ; une expérience
pratique du mois en cinq étapes au plus. Prévu : spaced reminders, progress over time, open questions.
Résultats dans localStorage avec gestion des erreurs ; la page marche sans. Aucune durée.
Sources and method, à publier : le registre des sources avec leur date de vérification, les règles de rédaction, les crédits de toutes les photos.
Prévu : état de chaque collecte automatique, alerte quand une source ne répond plus.

Sources : aucune page web nouvelle.
Fichiers à écrire : data/test.json, data/sources.json, data/blocs.json, src/pages/test.js, src/pages/sources.js, src/styles/test.css, src/styles/sources.css.
Terminé quand : `python build.py` passe ; les deux pages sont regardées à 1280 et 360 px ; le test se fait au clavier.
