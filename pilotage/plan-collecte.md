# La collecte, source par source

Réglages : `agents/sources.toml`. Accès testés et conditions d'utilisation lues le 2027-01-01.

## Lues par le code à chaque mise à jour
| Source | Flux | Ouverture des articles |
|---|---|---|
| Google, Google DeepMind, Mistral, Hugging Face, MCP | RSS | Script |
| Our World in Data, Spotify, Oxford Insights | RSS ou Atom, filtre sur l'IA | Script |
| Articles de recherche | API « papers » de Hugging Face, les 10 plus recommandés | Script, sur arxiv.org |
| Eurostat | Page des actualités, filtre sur l'IA | Script |
| Stanford AI Index | Page surveillée : signale un nouveau rapport annuel | Script |
| OpenAI | RSS | Navigateur, une page à la fois : les conditions interdisent l'extraction par programme |
| Pew Research | RSS, filtre sur l'IA | Navigateur : les conditions n'autorisent que le flux |
| Ipsos | RSS, filtre sur l'IA | Navigateur : conditions introuvables, [à vérifier] |

## Lues à la main
L'utilisateur ouvre la page et en colle le texte.

| Source | Raison |
|---|---|
| Anthropic | Les conditions interdisent les robots et les scripts |
| Artificial Analysis | Les conditions interdisent les requêtes automatiques |
| Epoch AI, lettre Substack | Les conditions de Substack interdisent la collecte. Les fichiers de données d'epoch.ai restent utilisés |
| Forum économique mondial | Le site répond 403 |
| OCDE | Conditions illisibles par script (403), [à vérifier] |

## Limites
- La page d'Eurostat ne montre que les 4 dernières actualités : une annonce peut passer entre deux mises à jour.
- Ipsos ne garde que 20 éléments, soit environ 25 jours.
- La fenêtre est de 10 jours. Après une absence plus longue, augmenter `FENETRE` dans `agents/collecte.py`.
- La liste d'arXiv n'est pas lue : 334 articles par jour, et son API est fermée aux robots.
