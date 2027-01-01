[Version française](README.fr.md)

# AI Observatory

A website that follows artificial intelligence week by week: the news, the basics, the main models, and how AI is used around the world. Every figure links to the source it comes from.

**[Open the site](https://youms77.github.io/ai-observatory/)**

## How it works
Python code reads public feeds and removes duplicates. Claude picks up to ten stories and writes them, then a second agent checks each figure, name and date against the source. Anything it rejects stays unpublished. GitHub rebuilds the site after each update. Readers keep the stories they want in their own archive, saved in their browser.

## Run it
```
python -m pip install -r requirements.txt
python build.py
```
Then open `dist/index.html`. The tests run with `python -m unittest discover tests`.

Data come from Eurostat, Our World in Data and Epoch AI. Photos come from Wikimedia Commons, credited in "Sources and method". The writing guide in `outils/regles/` is [Humanizer](outils/regles/humanizer-LICENSE.txt), by Siqi Chen (MIT).
