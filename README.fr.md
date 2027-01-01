[English version](README.md)

# AI Observatory

Un site qui suit l'intelligence artificielle semaine après semaine : l'actualité, les bases, les principaux modèles et l'usage de l'IA dans le monde. Chaque chiffre renvoie à sa source. Le site est en anglais pour l'instant.

**[Ouvrir le site](https://youms77.github.io/ai-observatory/)**

## Fonctionnement
Un programme Python lit des flux publics et retire les doublons. Claude choisit dix sujets au plus et les rédige, puis un second agent compare chaque chiffre, nom et date à la source. Ce qu'il refuse n'est pas publié. GitHub reconstruit le site après chaque mise à jour. Chaque lecteur garde les sujets de son choix dans ses archives, enregistrées dans son navigateur.

## Lancer le projet
```
python -m pip install -r requirements.txt
python build.py
```
Ouvrez ensuite `dist/index.html`. Les tests se lancent avec `python -m unittest discover tests`.

Les données viennent d'Eurostat, d'Our World in Data et d'Epoch AI. Les photos viennent de Wikimedia Commons et sont créditées dans « Sources and method ». Le guide d'écriture dans `outils/regles/` est [Humanizer](outils/regles/humanizer-LICENSE.txt), de Siqi Chen (MIT).
