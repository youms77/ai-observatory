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

## Ajoutées le 2027-01-01 : 52 sources
Pour chacune : flux ouvert et daté, `robots.txt` lu, conditions d'utilisation lues. « Une page à la fois » : le flux est lu par le code, puis `--lire` n'ouvre que les articles retenus.
Sauf mention contraire, un filtre ne garde que les titres qui parlent d'IA, en anglais, français, espagnol, portugais, arabe, chinois et japonais.

| Région | Source | Thème principal | Ouverture des articles |
|---|---|---|---|
| Afrique | TechCabal | Entreprises | Script |
| Afrique | Disrupt Africa | Entreprises | Une page à la fois |
| Afrique | Tech In Africa | Entreprises | Une page à la fois |
| Afrique | CIO Africa | Entreprises | Script |
| Afrique | ITWeb | Services publics | Une page à la fois |
| Afrique | TechCentral | Droit et politiques publiques | Une page à la fois |
| Afrique | Afrique IT News | Services publics | Une page à la fois |
| Afrique | Digital Business Africa | Services publics | Une page à la fois |
| Afrique | Research ICT Africa | Droit et politiques publiques | Script |
| Afrique | Deep Learning Indaba | Langues peu dotées | Une page à la fois |
| Chine | Pandaily | Robotique | Une page à la fois |
| Chine | QbitAI | Autres sujets | Une page à la fois |
| Chine | Solidot | Autres sujets | Script |
| Inde | The Hindu | Autres sujets | Une page à la fois |
| Reste de l'Asie | VnExpress International | Autres sujets | Script |
| Reste de l'Asie | ITmedia AI+ | Autres sujets | Script |
| Moyen-Orient | Anadolu Agency | Autres sujets | Une page à la fois |
| Moyen-Orient | Wamda | Entreprises | Script |
| Amérique latine | g1 | Autres sujets | Script |
| Amérique latine | Convergência Digital | Droit et politiques publiques | Une page à la fois |
| Amérique latine | Pesquisa FAPESP | Science | Une page à la fois |
| Amérique latine | LatAm Republic | Entreprises | Une page à la fois |
| Amérique latine | Impacto TIC | Langues peu dotées | Script |
| Amérique latine | CENIA | Science | Une page à la fois |
| Amérique latine | SciELO in Perspective | Science | Script |
| Océanie | iTnews | Services publics | Script |
| Océanie | The Conversation (Australia and New Zealand) | Autres sujets | Une page à la fois |
| Europe | European Commission, digital policy | Droit et politiques publiques | Script |
| Europe | CNIL | Droit et politiques publiques | Script |
| Europe | UK government | Services publics | Script |
| Europe | European Central Bank blog | Emploi | Script |
| Amérique du Nord | MIT News | Science | Script |
| Amérique du Nord | The Hechinger Report | Éducation | Une page à la fois |
| Amérique du Nord | NIST | Sécurité | Script |
| Amérique du Nord | Center for Security and Emerging Technology | Sécurité | Script |
| Amérique du Nord | Tech Policy Press | Droit et politiques publiques | Une page à la fois |
| Amérique du Nord | 404 Media | Échecs et incidents | Une page à la fois |
| Monde entier | IEEE Spectrum, AI | Science | Une page à la fois |
| Monde entier | IEEE Spectrum, robotics | Robotique | Une page à la fois |
| Monde entier | The Robot Report | Robotique | Script |
| Monde entier | Robohub | Robotique | Script |
| Monde entier | Rest of World | Services publics | Une page à la fois |
| Monde entier | Global Voices | Langues peu dotées | Script |
| Monde entier | Nature news | Science | Une page à la fois |
| Monde entier | ScienceDaily | Santé | Script |
| Monde entier | AgFunderNews | Agriculture | Script |
| Monde entier | Semiconductor Engineering | Puces et énergie | Script |
| Monde entier | Data Center Dynamics | Puces et énergie | Une page à la fois |
| Monde entier | METR | Sécurité | Une page à la fois |
| Monde entier | AI Incident Database | Échecs et incidents | Une page à la fois |
| Monde entier | Indeed Hiring Lab | Emploi | Une page à la fois |
| Monde entier | Hugging Face, new open models | Modèles et outils | Script |

## Recherches web
`agents/recherches.toml` contient 36 recherches fixes, affichées avec leurs dates par `python -m agents --recherches`. Elles comblent ce que les flux ne couvrent pas : les sites sans flux, les langues locales, les éditeurs fermés aux robots.
- Mode `extended` obligatoire : à l'essai, le mode ordinaire ramenait surtout des articles anciens.
- Une requête s'écrit comme une phrase. Une suite de mots-clés ramène des pages de contexte.
- `--page --lire` ouvre une page repérée, après lecture du `robots.txt` de son site. La liste `refuses` de `agents/config.toml` n'est jamais ouverte par le code.

## Lues à la main
L'utilisateur ouvre la page et en colle le texte.

| Source | Raison |
|---|---|
| Anthropic | Les conditions interdisent les robots et les scripts |
| Artificial Analysis | Les conditions interdisent les requêtes automatiques |
| Epoch AI, lettre Substack | Les conditions de Substack interdisent la collecte. Les fichiers de données d'epoch.ai restent utilisés |
| Forum économique mondial | Le site répond 403 |
| OCDE | Conditions illisibles par script (403), [à vérifier] |

## Refusées, avec la raison
Testées le 2027-01-01. Ne pas les essayer de nouveau sans raison, ne jamais contourner un refus.

| Raison | Sources |
|---|---|
| Les conditions interdisent les robots | MIT Technology Review, SCMP, CGTN, Analytics India Magazine, Livemint, YourStory, e27, RNZ, AI Forum NZ, STAT, EdSurge, Quanta, The Guardian, New Scientist, Times of Israel, MediaNama, lettres Substack (ChinAI, Concordia, Middle East AI News, Africa AI News) |
| `robots.txt` bloque les outils de Claude ou tous les robots | Nikkei Asia, Ars Technica, The Verge, Wired, Le Monde, Indian Express, Rappler, Folha, Núcleo, NDTV, Gadgets 360 |
| `robots.txt` refuse notre programme | MyBroadband, Tech in Asia, Japan Times, Arab News, CSIRO, OMS, Digital Health, CGIAR, Banque africaine de développement, Leiphone, MBZUAI, Mobile Time, El País, BNamericas, OpenGov Asia, NIH, UNESCO, Conseil de l'Europe, The Register, Medias24, Le Matin, Business Standard, France 24 |
| Le site répond 403 | Techpoint, MobiHealthNews, Healthcare IT News, Daily Maverick, Euractiv, InnovationAus, Geekzone, Android Authority, K-12 Dive |
| Aucun flux utilisable | Masakhane, Lelapa AI, IndiaAI, SciDev.Net, 36Kr, Jiqizhixin, Xinhua, TechNode, agence FAPESP |
| Flux sans date | Sixth Tone, NBER |
| Flux trop court pour une semaine | ITHome, Korea Herald, Yonhap, Antara, CNA, Agência Brasil |
| Bloque les robots d'entraînement ; non gardée par prudence | Inc42, We Are Tech Africa, Next, Dawn, Gulf Business, Olhar Digital, Future Farming, TechCrunch, Ventureburn |
| Texte écrit par une IA, sans auteur | blog.perivis.com |

## Essai sur 30 jours (2 décembre au 1er janvier)
643 sujets trouvés par les flux.

| Région | Sujets | | Thème | Sujets |
|---|---|---|---|---|
| Monde entier | 206 | | Modèles et outils | 121 |
| Amérique du Nord | 148 | | Science | 67 |
| Amérique latine | 83 | | Droit et politiques publiques | 56 |
| Afrique | 50 | | Robotique | 48 |
| Reste de l'Asie | 40 | | Échecs et incidents | 42 |
| Chine | 33 | | Entreprises | 38 |
| Inde | 29 | | Services publics | 33 |
| Europe | 22 | | Puces et énergie | 18 |
| Moyen-Orient | 20 | | Sécurité | 16 |
| Océanie | 12 | | Langues peu dotées | 12 |
| | | | Santé | 10 |
| | | | Agriculture | 5 |
| | | | Éducation | 3 |
| | | | Emploi | 1 |
| | | | Autres sujets | 173 |

**Zones faibles :** Europe, Océanie, santé, éducation, agriculture, emploi. Un thème est celui de la source par défaut ; le tri le corrige.

| Exemple de l'utilisateur | Trouvé en 30 jours |
|---|---|
| Robot chinois qui imite un humain | Oui : NORA, d'AgiBot |
| Modèle sud-africain pour une langue locale, utilisé par l'État | Pas exactement. Le plus proche : modèle de darija de Mistral avec un ministère marocain. L'Inde oriente ses fonctionnaires vers des modèles nationaux |
| Entreprise africaine de conseil en IA bâtie sur un nouveau modèle | Pas exactement. Le plus proche : Unifunl (Tunisie), agents commerciaux en darija |

Deux recherches visent chaque semaine ces deux derniers cas.

## Limites
- La page d'Eurostat ne montre que les 4 dernières actualités : une annonce peut passer entre deux mises à jour.
- Ipsos ne garde que 20 éléments, soit environ 25 jours.
- La fenêtre est de 10 jours. Après une absence plus longue, augmenter `FENETRE` dans `agents/collecte.py`.
- La liste d'arXiv n'est pas lue : 334 articles par jour, et son API est fermée aux robots.
