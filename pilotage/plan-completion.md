# Plan pour compléter le site

Lancé par « complète le site ». Avancement réel, lu dans les données : `python -m agents --reste`. Lots : `agents/lots.toml`.

**À faire : 51 éléments en 14 lots.** Quatre autres attendent, avec leur raison, en bas de page.

## Les lots, dans l'ordre
| Lot | Contenu | Sources, accès testé le 2027-01-01 |
|---|---|---|
| `pilote` | 2 fiches, test du vérificateur, mesure de la consommation | Cours de machine learning de Google |
| `quiz-et-sources` | Questions manquées qui reviennent, suivi des notes, questions ouvertes ; état des sources, alerte | Aucune : code et données du site |
| `fiches-1` à `fiches-8` | 32 fiches, chacune avec sa photo et une question de quiz | Une source déjà repérée par notion |
| `monde-1` | Recherche par habitant, investissement, énergie, entreprises | Our World in Data (CSV), Eurostat déjà téléchargé |
| `monde-2` | Préparation des États ; opinion | Oxford Insights ; Pew |
| `agents` | Échecs documentés, sécurité, adoption, comparaison d'outils | AI Incident Database, OWASP, Spotify, arXiv, documentations officielles |
| `modeles` | Modèles ouverts, évolution des prix | Hugging Face, Mistral, page de prix de Google ; prix déjà relevés |

## Choix déjà faits, pour ne pas poser la question
| Sujet | Choix |
|---|---|
| Glossaire de Google | Trop long (344 000 caractères). Utiliser les pages du cours : `developers.google.com/machine-learning/crash-course/...` |
| Mémoire des agents | Anthropic se lit à la main : utiliser MemGPT, arxiv.org/abs/2310.08560 |
| Plusieurs agents | Même raison : AutoGen, arxiv.org/abs/2308.08155 |
| Fenêtre de contexte, coût d'une requête | Cours et page de prix de Google : `ai.google.dev/gemini-api/docs/pricing.md.txt` |
| IA en santé | L'OMS interdit les robots : chercher une revue d'études sur Frontiers ou arXiv |
| Cartes graphiques | NVIDIA interdit les robots : documentation de Google Cloud ou article sur arXiv |
| Recherche par habitant | `scholarly-publications-on-artificial-intelligence-per-million-people` : 189 pays, 2024, carte colorée |
| Investissement | `private-investment-in-artificial-intelligence` : 3 zones et le monde, barres. Dire que ce sont des régions |
| Énergie | `data-centers-share-electricity-demand` : zones de l'AIE et 2 pays. Barres, pas de carte |
| Entreprises | `data/valeurs/entreprises-ia-2026.csv` : Europe seulement, et la carte le dit |
| Quiz | 10 questions tirées au sort, les manquées d'abord |
| Élément sans source lisible | Il reste « Planned » et figure dans le compte rendu |

## Changements d'interface inclus
Dire « complète le site » vaut accord pour ceux-ci, et seulement ceux-ci :
- carte du monde : seuils et unités propres à chaque mesure, barres ;
- AI agents et Models : affichage des nouveaux blocs, dans le style des sections actuelles ;
- quiz : tirage de 10 questions, rappels, courbe des notes, questions ouvertes ;
- Sources and method : état de chaque source, alerte.

Les schémas peuvent recevoir les champs que ces affichages exigent. Rien d'existant n'est retiré.

## Pas maintenant
Réglé le 2027-01-01 : plus aucun élément « Planned ».

| Élément | Suite |
|---|---|
| GPT-6.3 Astra, en nouveauté | Publié |
| Comparison by task | Publié avec le jeu de données ouvert d'Arena (CC BY 4.0) |
| World Economic Forum report | Carte retirée. Le site refuse les robots ; à traiter si l'utilisateur colle le texte de la page |
| The month in review | Carte retirée. À proposer après un mois de nouveautés |

## Retiré : l'analyse spatiale
Décision de l'utilisateur, 2027-01-01. Un indice de Moran dépend entièrement de la matrice de voisinage. Pour l'IA, la contiguïté entre pays n'est pas le bon voisinage : les liens passent par la recherche commune, les puces, les entreprises, la langue. Sans matrice construite et justifiée pour l'IA, le résultat serait faux ou ne montrerait que les écarts de richesse entre régions. Ne pas la réintroduire sans son accord.
