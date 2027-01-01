# Cahier des charges de la V2

## Ce que la V1 a fixé
- **L'interface.** La V2 n'y touche pas : elle écrit dans `data/`, puis `build.py` fabrique la page.
- **Les schémas.** `schemas/` refuse tout fichier mal formé. C'est le contrat entre les agents et le site.
- **Le ton.** Anglais simple, règles de `outils/regles/humanizer.md`, aucun intertitre passe-partout, aucune durée affichée. La version française viendra ensuite (`LANGUE` dans `build.py`).
- **Une nouveauté** = un titre, deux photos libres de droits, un paragraphe (`resume`), deux paragraphes au clic (`article`), un schéma facultatif. Cinq par semaine au plus.
- **Une notion de Basics** (`notions.json`) = un dessin, deux ou trois phrases, une source, et le lien vers sa fiche (`fiche`). Les 40 notions sont déjà écrites ; il reste à écrire les fiches. Une fiche publiée exige une photo (`image`), et la notion affiche alors seule « Read the article ».
- **Un élément prévu** devient publié en changeant `statut` et en retirant `prevu`. Une source doit avoir été ouverte.

## Le circuit
| Étape | Qui | Ce qui se passe |
|---|---|---|
| 1. Collecte | Code, `--collecte` | Lit les flux et les API. Note chaque échec. |
| 2. Doublons | Code | Écarte les adresses déjà vues et les titres presque identiques. |
| 3. Tri | Claude : trieur | Garde cinq sujets au plus et dit pourquoi en une phrase. |
| 4. Lecture | Code, `--lire`, ou navigateur | Enregistre le texte de chaque source. |
| 5. Rédaction | Claude : rédacteur | Écrit le titre, le résumé et l'article. |
| 6. Photos | Code, choix de Claude | Cherche sur Wikimedia Commons, garde auteur et licence. |
| 7. Vérification | Sous-agent : vérificateur | Compare chaque chiffre, nom et date à la source. Un écart bloque la publication. |
| 8. Publication | Code, `--publier` | Contrôle les schémas sur une copie, puis écrit dans `data/`. |
| 9. Mise en ligne | GitHub, à chaque envoi | Tests, `build.py`, puis GitHub Pages. |

Claude tient les rôles dans une session Claude Code ; plus tard, l'API prendra le relais avec les mêmes consignes. Le vérificateur ne voit pas les notes du rédacteur, seulement le texte et la source.

**Lancement :** l'utilisateur dit « mets à jour ». La procédure est dans `.claude/skills/mets-a-jour/SKILL.md`. Une source en panne lors de deux mises à jour hebdomadaires de suite déclenche une alerte. Si une étape échoue, la page précédente reste en ligne.

**Mise en ligne (décidé le 2027-01-01) :** dépôt public et GitHub Pages, à l'adresse https://youms77.github.io/ai-observatory/.

## Qui écrit chaque fichier
| Fichier | Écrit par | Source | Rythme |
|---|---|---|---|
| `nouvelles.json` | rédacteur, après vérification | registre des sources | chaque semaine |
| `images/` | code, choix du rédacteur | Wikimedia Commons | chaque semaine |
| `modeles.json` | rédacteur | site de l'éditeur, Artificial Analysis | à chaque nouvelle version |
| `fiches.json` | rédacteur, relu par toi | articles d'origine, documentation | une ou deux par mois |
| `notions.json`, `dessins/` | toi et Claude en session (`outils/dessins.py`) | glossaire de Google, organismes officiels | rarement |
| `test.json` | rédacteur | fiches publiées | avec chaque fiche |
| `indicateurs.json`, `valeurs/` | code (`outils/carte_monde.py`), commentaire du rédacteur | Our World in Data, Epoch AI | chaque trimestre |
| `sources.json` | code | réponse de chaque source | chaque semaine |
| `blocs.json`, `pages.json`, `domaines.json` | toi | choix éditoriaux | rarement |

## Éléments prévus, extraits des données
Mis à jour par `python passage-v2/extraire_prevus.py`.

<!-- PREVUS -->
- **Nouveautés (2)** : GPT-6.3 Astra ; World Economic Forum report on jobs.
  Sources et rythme : OpenAI and Artificial Analysis (once) ; World Economic Forum, read by hand (once).
- **Fiches (34)** : Fine-tuning ; RLHF ; Testing a model ; Agent security ; Training data ; Neural networks ; Overfitting ; Diffusion models ; Made-up answers ; Temperature and randomness ; Tokens ; The context window ; Recognizing images ; Speech recognition ; Face recognition ; Regression and classification ; Credit scoring ; Data drift ; Memory in agents ; Several agents together ; How a robot sees ; Learning by trial and error ; Training in simulation ; AI in health ; AI in farming ; Predicting protein shapes ; Writing a good prompt ; Watching an application in use ; Graphics chips ; What one request costs ; Energy and data centers ; Bias and fairness ; AI and jobs ; Copyright and training.
  Sources et rythme : Original papers and official documentation (reviewed every quarter).
- **Indicateurs (7)** : Government readiness ; Investment ; Research per person ; Public opinion ; Use by companies ; Energy ; Spatial analysis.
  Sources et rythme : Computed in Python from the data on this page (with the second version) ; Eurostat and OECD (every year) ; Ipsos or Pew Research (every year) ; Oxford Insights (every year) ; Stanford AI Index (every year) ; Stanford AI Index and OECD (every year) ; To be chosen (every year).
- **Blocs de page (14)** : Past weeks ; The month in review ; Documented failures ; Security ; Tool comparison ; Adoption ; Spaced reminders ; Progress over time ; Open questions ; State of each source ; Alert when a source stops ; Open models ; Comparison by task ; How prices change.
  Sources et rythme : Artificial Analysis (every month) ; Incident reports and company postmortems (every month) ; Official documentation and independent tests (every month) ; Published pages (every month) ; Security research and official guidance (reviewed every quarter) ; Surveys and public statistics (every year) ; The companies’ price pages (with each new version) ; The makers’ model pages (with each new version) ; The weekly collection log (every week) ; This week's pages, kept over time (every month) ; This week's pages, kept over time (every week) ; Your own answers, kept in the browser (after each quiz) ; Your own answers, kept in the browser (every week).
<!-- /PREVUS -->

## Ce que la V1 a appris
- Le site du Forum économique mondial refuse la lecture automatique : lecture à la main.
- Wikimedia et Openverse bloquent vite un script trop rapide : une requête toutes les trois secondes, et un nouvel essai plus tard. Passer par les catégories (`outils/commons_categorie.py`), car la recherche par mots est souvent saturée ; puis `outils/photo_commons.py` pour l'image et sa licence.
- Anthropic et Artificial Analysis interdisent la lecture automatique dans leurs conditions d'utilisation : lecture à la main.
- Un score cité par un éditeur reste une affirmation de l'éditeur, même si le test est extérieur.
- Un taux d'hallucination se lit avec sa définition : celui d'Artificial Analysis ne porte que sur les questions ratées.
