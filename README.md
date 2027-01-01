[Version française](README.fr.md)

# AI Observatory

A website that follows artificial intelligence week by week: the news, the basics, the main models, and how AI is used around the world. Every figure links to the source it comes from. The site is available in English and French.

**[Open the site](https://youms77.github.io/ai-observatory/)**

## How it works
Python code reads public feeds from every region of the world and removes duplicates. A fixed list of web searches in six languages fills the gaps. Claude sets aside advertising, duplicates and anything that can't be checked, then writes the rest. There is no limit per week. A second agent checks each figure, name and date against the source. Anything it rejects stays unpublished. The rest is translated into French, and the code checks that both versions carry the same numbers. GitHub rebuilds the site after each update. Readers keep the stories they want in their own archive, saved in their browser.

## Run it
```
python -m pip install -r requirements.txt
python build.py
```
Then open `dist/index.html`. The tests run with `python -m unittest discover tests`.

Data come from Eurostat, Our World in Data, Epoch AI and Arena. Photos come from Wikimedia Commons, credited in "Sources and method". The writing guide in `outils/regles/` is [Humanizer](outils/regles/humanizer-LICENSE.txt), by Siqi Chen (MIT).
