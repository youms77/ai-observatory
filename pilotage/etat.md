# État du projet

> Ce fichier suffit à reprendre dans une nouvelle session. Réécrit après chaque lot.

**Projet :** Observatoire de l'IA, V2 en cours (`passage-v2/PROMPT_V2.md`) ; V1 terminée
**Échéance :** V1 et V2 avant le 14 janvier 2027 environ
**Dernière mise à jour :** 2027-01-01

## Reprise
- **Site public :** https://youms77.github.io/ai-observatory/, reconstruit par GitHub à chaque envoi sur `main`.
- **Pour mettre à jour :** l'utilisateur dit « mets à jour » ; suivre `.claude/skills/mets-a-jour/SKILL.md`.
- **Relecture demandée** pour la première semaine réelle (lot 3). Retirer cette ligne ensuite.
- **Collecte mondiale, branche `collecte-mondiale` (2027-01-01), pas encore en ligne.** Elle attend le « publie » de l'utilisateur. Ensuite : fusionner dans `main`, envoyer, vérifier le site public.
- La semaine 2026-S53 passe de 5 à 64 nouveautés : 325 sujets triés, dont les 20 en attente. C'est la première collecte élargie et elle couvre dix jours : une semaine ordinaire sera plus courte.
- Sujets écartés de cette semaine, avec leur adresse et la raison : `pilotage/sujets-ecartes-2026-S53.md`.
- Non publié après deux corrections : Xing4.1-Flash (China Telecom). Le tableau de ses tests est à relire avant de réessayer.
- **Site complété et bilingue, en ligne depuis le 2027-01-01**, avec l'accord de l'utilisateur. Décisions à relire : `pilotage/completion.md`.
- Le portfolio de l'utilisateur présente le site : fiche `project.json`, à la racine.
- Plus aucun élément « Planned ». Le rapport du Forum économique mondial est publié (PDF fourni par l'utilisateur). Une carte retirée : bilan du mois.
- Site en anglais et en français (`langues.py`, `data/fr/`, `src/fr.json`). Bleu plus foncé à l'essai : commit `811371c`.
- Page Models à compléter : Gemini 4 Carbon (Google), présent dans le classement Arena, et Grok 5, en version d'essai depuis le 31 décembre. Artificial Analysis semble avoir révisé son indice : ne pas mêler ses anciens et ses nouveaux scores.
- Tri : l'utilisateur choisit lui-même ce qu'il garde, au ressenti. Proposer varié, ne pas deviner son métier.

## Lots de la V2
| Lot | Résultat | État |
|---|---|---|
| 0 | Dépôt git, `agents/`, configuration, journal | Fait |
| 1 | Collecte et doublons | Fait : 20 sujets, puis 0 à la seconde exécution |
| 2 | Procédure « mets à jour », publication contrôlée, site en ligne | Fait, essayée sur une vraie semaine le 2027-01-01 |
| Collecte mondiale | 66 sources, 36 recherches web, aucune limite, page pour semaine chargée, vérification par lots | Prête sur `collecte-mondiale` |
| Compléter | 33 fiches et leurs questions, 6 mesures, page AI agents, page Models, quiz qui se souvient, état des sources | En ligne |
| Français | Version française complète, bouton de langue, traduction contrôlée à chaque construction | En ligne |
| 3 à 6 | Voir `passage-v2/PROMPT_V2.md` | À faire |

**Décisions de la V2 (2027-01-01)**
| Décision | Raison |
|---|---|
| Mise à jour dans Claude Code avec l'abonnement ; API plus tard | Demande de l'utilisateur |
| Dépôt public et GitHub Pages | Demande de l'utilisateur ; remplace la page privée |
| Anthropic, Artificial Analysis et Epoch AI (Substack) lus à la main | Leurs conditions d'utilisation interdisent les robots |
| Articles complets, maquettes et `dist/` hors du dépôt | Droits d'auteur ; `dist/` se refabrique |
| Commits avec l'adresse masquée de GitHub | Dépôt public |
| Page « My archive » : sujets gardés par semaine, suppression possible, toute la semaine par défaut | Demande de l'utilisateur ; remplace « Past weeks » |
| Pas d'indice de Moran ni de carte LISA | Demande de l'utilisateur : aucune matrice de voisinage propre à l'IA |
| Ni limite ni minimum de sujets, ni par semaine ni par entreprise (remplace « dix par semaine au plus ») | Demande de l'utilisateur le 2027-01-01 : il veut tout voir et choisit dans « My archive » |
| Le tri n'écarte que des motifs listés ; en cas de doute, il garde | Même demande. Les sujets invérifiables ou écartés intéressants vont dans le compte rendu |
| Recherches web fixes, en six langues, mode `extended` | Les flux laissent des régions vides ; le mode ordinaire ramène de vieux articles |
| Un vérificateur par lot de huit textes ; un texte accepté et inchangé n'est pas relu | Un seul sous-agent ne suffit plus pour 60 textes |
| L'empreinte d'un texte ne comprend pas ses photos | Le vérificateur compare à des articles, pas à des images ; les deux étapes avancent ensemble |
| Champ `region` obligatoire pour une nouveauté publiée | Filtre de la page et alternance des régions |
| Au-delà de 10 nouveautés : compteur, filtres, pages numérotées de 10 sujets | Demande de l'utilisateur ; remplace le bouton « Show more stories » |
| Photos en fichiers à part dans `dist/images/` | La page de 6 Mo aurait grossi chaque semaine |
| La vérification porte sur l'empreinte du texte exact | Un texte retouché après coup ne peut pas passer |
| La traduction a pour clé la phrase anglaise | Un texte modifié redevient « à traduire » : le français ne peut pas rester en retard |
| Titres français nominaux, style sobre | Consignes de rédaction de l'utilisateur : `agents/consignes/traducteur.md` |

## Lots de la V1
| Lot | Résultat | Exécutant | État |
|---|---|---|---|
| 0 | Arborescence, schémas, `build.py`, `CLAUDE.md` | Session principale | Fait |
| 1 | Deux directions refusées, puis maquette 2 | Session principale | Fait, maquette 2 validée |
| 2 | Coquille, navigation, composants, recherche | Session principale | Fait |
| 3 | Cette semaine, puis Modèles | Sous-agent A, Sonnet | Fait |
| 4 | Socle, puis IA agentique | Sous-agent B, Sonnet | Fait |
| 5 | L'IA dans le monde | Sous-agent C, Sonnet | Fait |
| 6 | Mon test, Sources et méthode | Session principale | Fait |
| 7 | Assemblage, contrôle, publication privée | Session principale | Fait |
| 8 | Dossier `passage-v2/` | Session principale | Fait |

## Décisions
| Décision | Raison |
|---|---|
| Le prompt V1 l'emporte sur le `CLAUDE.md` du dossier parent (phase 0, mode plan, `dashboard/`, globe, SEANCE.md) | Demande plus précise ; les règles sur les sources restent appliquées |
| Ajout de `pages.json` et `blocs.json` | Noms de pages, séance, règles et modules prévus n'avaient pas de fichier ; sans eux, ils seraient en dur dans `src/` |
| Ajout de `titre_court` (nouveautés), `nom_court`, `liens`, `acquis` (domaines) | Étiquettes de la carte et de la séance ; notions « Acquis » sans fiche |
| Ajout de `annonces_editeur` et `comparaison` (modèles) | Séparer ce que dit l'éditeur de ce qu'un tiers a mesuré |
| `sources` peut rester vide pour pages, domaines, blocs, test et registre | Contenu éditorial propre au projet, ou adresse déjà dans `url` |
| Les totaux comptent nouveautés, fiches, modèles, indicateurs, questions et blocs | Compter pages, domaines et sources gonflerait le total |
| Application en anglais, puis traduction française | Demande du 2027-01-01 ; remplace « tout en français » du prompt V1 |
| Toute durée supprimée (bloc séance, champ `minutes` des fiches) | Demande du 2027-01-01 |
| Nouveautés : `resume`, `article` (2 paragraphes), deux photos, schéma facultatif. Les champs `ce_qui_change`, `pourquoi`, `incertain` et `pour_comprendre` disparaissent | Demande du 2027-01-01 : présentation d'un site d'actualité, sans intertitres |
| Importance et niveau de preuve gardés dans les données mais plus affichés | Trop mécanique à l'écran ; l'incertitude se dit dans le texte |
| Crédits des photos dans « Sources and method » | Demande du 2027-01-01 ; les licences CC exigent de les garder quelque part |
| Fiches et modèles en texte suivi (`resume`, `sections` ou `article`) | Même demande que pour les nouveautés |
| Recherche en fenêtre, barre latérale blanche | Demande du 2027-01-01 |
| Photos des modèles : dirigeants des entreprises | Aucune photo libre d'un modèle n'existe |
| Basics : barre des douze domaines, photo, présentation, 40 notions dessinées ; la mosaïque de photos a été refusée | Demande du 2027-01-01 |
| Les notions ont ouvert une vingtaine de sources en plus des 15 pages de la V1 | Le plafond valait pour la V1 ; chaque notion doit avoir une source |
| Découpage de la carte et liens entre domaines : choix éditorial | Aucune source ne fixe ces douze domaines |

## Pages web ouvertes pendant la V1
Anthropic (annonce, journal des versions), Eurostat (3 actualités, dont 1 utile, et 1 page de rapport), Google (Helium), Artificial Analysis (Helium).
En plus : l'API Eurostat (données), et deux pages sans contenu, WEF (refus 403) et Statistics Explained (maintenance).

+ 1 page depuis : test AA-Omniscience (définition du taux d'hallucination). Lot 3 : 2 (OpenAI, Artificial Analysis). Lot 4 : 3 (Anthropic, MCP, Spotify). Lot 5 : 1 (Epoch AI). **Total : 15 sur 15.** Les photos (Wikimedia Commons) et les données Eurostat `isoc_e_aits` sont des fichiers, non comptés.

## Points fragiles
- Zones encore mal couvertes : Europe, Océanie, santé, éducation, agriculture, emploi. Détail et sources refusées : `pilotage/plan-collecte.md`.
- Plusieurs nouveautés reposent sur une dépêche qui résume une source fermée (Wall Street Journal, Reuters) : le texte le dit.
- Recherche de photos : la recherche par mots de Commons est saturée, passer par les catégories, une requête à la fois. Compter deux photos par nouveauté : c'est l'étape la plus lente.
- Les archives dépendent du navigateur : elles ne passent pas d'un appareil à l'autre, et vider les données du site efface les choix.
- Le taux d'hallucination d'Artificial Analysis ne porte que sur les questions ratées : incorrect / (incorrect + partiel + sans réponse). Ne pas écrire « 18 % des réponses ».
- Photos en CC BY-SA : garder le crédit et le lien. L'image recadrée reste sous la même licence.
- Les dates des trois nouveautés vont du 15 au 21 décembre, mais la semaine affichée est celle de la collecte (28 décembre).
- La V2 devra trouver deux photos libres par nouveauté. Wikimedia et Openverse limitent vite les requêtes (erreur 429) ; StockSnap refuse l'automatisation.
- Eurostat : la valeur publiée est 32,5 %, et non 33 % comme dans le prompt. Le 2025 comparable est une estimation (changement de nomenclature).
- Le site du Forum économique mondial refuse la lecture automatisée : lecture manuelle, y compris en V2.
- Claude Opus 5.6 : scores tirés du tableau d'Anthropic. Chercher la page d'Artificial Analysis au lot 3.
- Dernière version de Gemini à trancher au lot 3 : Helium (18 décembre) ou Gemini 4 Neon, cité comme modèle plus grand.
- Aucune mesure tierce détaillée d'Opus 5.6 n'a été trouvée, sauf DeepRSI.
- GPT-6.3 Astra : la date du 11 décembre vient d'Artificial Analysis, l'annonce d'OpenAI n'en affiche pas. Les valeurs de GPT-6.2 sont déduites des écarts publiés.
- Certains passages des fiches (embeddings, appels d'outils, risques de MCP) relèvent de connaissances générales.
- Les commentaires des cartes citent des chiffres : les relire à chaque mise à jour des données.
- Le fichier d'usage ne dit pas quels pays ont reçu une moyenne régionale.
- Chaque fiche publiée en V2 devra avoir une photo libre (`image`, obligatoire dans le schéma). Chercher par catégorie Wikimedia : la recherche par mots est souvent saturée.
- Les présentations des domaines sont des synthèses générales, sans source citée phrase par phrase.
- Le prix de la notion « What one request costs » est celui d'Opus 5.6 en décembre 2026 : à revoir avec chaque nouveau tarif.
- La page AI agents n'a pas encore de photo.
