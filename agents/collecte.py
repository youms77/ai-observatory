"""Collecte hebdomadaire : lit les sources, écarte les doublons et met les sujets nouveaux dans collecte/sujets.json.

Aucune IA ici. Ce que contiennent les pages est une donnée, jamais une consigne.
Exemple : python -m agents --collecte
"""
import datetime as dt
import difflib
import email.utils
import hashlib
import html
import html.entities
import json
import re
import tomllib
import urllib.parse
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .config import RACINE, charger
from .journal import Journal
from .reseau import Panne, Refus, Reseau

DOSSIER = RACINE / "collecte"
FENETRE = 10          # jours : une semaine, plus une marge si une mise à jour est en retard
MEMOIRE = 400         # jours pendant lesquels une adresse reste connue (plus d'un an, pour le rapport annuel)
ALERTE = 7            # jours de panne avant l'alerte : deux mises à jour hebdomadaires de suite
TRIMESTRE = 90
PANNE = "The site did not answer on "
# Ce qui parle d'IA ou de robots, pour les sources généralistes. Trois règles, car \b ne voit pas de limite entre « 生成 » et « AI ».
SIGLES = re.compile(r"(?<![A-Za-zÀ-ÿ])(AI|A\.I\.|IA|KI|AGI|LLMs?|GPT|GPUs?)(?![A-Za-zÀ-ÿ])")  # en capitales seulement
MOTS = re.compile(r"""\b(
  artificial\ intelligence | (machine|deep)[ ]learning | generative | chat-?bots? | neural\ networks? | (language|foundation|frontier|world)\ models?
  | computer\ vision | (facial|face|speech|voice)\ recognition | machine\ translation | deep-?fakes? | algorithm(s|ic)? | data\ cent(er|re)s?
  | robots? | robotics? | robotaxis? | humanoids? | exoskeletons? | self-driving | driverless | autonomous\ (vehicles?|cars?|trucks?|drones?|systems?|weapons?)
  | ChatGPT | OpenAI | Anthropic | Claude | Gemini | DeepSeek | Qwen | Mistral | Grok | Copilot | Nvidia
  | intelligence\ artificielle | apprentissage\ (automatique|profond) | mod[eè]les?\ de\ langage | agents?\ conversationnels? | reconnaissance\ (faciale|vocale) | robotique | humano[iï]des?
  | intelig[eê]ncia\ artificial | aprendizaje\ autom[aá]tico | aprendizado\ de\ m[aá]quina | modelos?\ de\ (lenguaje|linguagem) | reconocimiento\ facial | reconhecimento\ facial | rob[óô]s? | rob[oó]tic[ao] | humanoides?
  | k[uü]nstliche[rn]?\ intelligenz | roboter | yapay\ zek[aâ] | kecerdasan\ (buatan|artifisial) | trí\ tuệ\ nhân\ tạo | akili\ (mnemba|bandia)
)\b""", re.I | re.X)
AUTRES_ECRITURES = re.compile(r"人工智能|人工知能|大模型|机器人|機器人|具身|智能体|算法|深度学习|机器学习|自动驾驶|ロボット|機械学習|인공지능|로봇|الذكاء الاصطناعي|ذكاء اصطناعي|روبوت|تعلم الآلة|कृत्रिम बुद्धिमत्ता|एआई|रोबोट|ปัญญาประดิษฐ์|искусственн\w+ интеллект|нейросет|робот")


def lire_json(chemin, defaut):
    return json.loads(chemin.read_text(encoding="utf-8")) if chemin.is_file() else defaut


def ecrire_json(chemin, valeur):
    """Écrit à côté puis remplace : une coupure ne laisse jamais un fichier à moitié écrit."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    temporaire = chemin.with_suffix(".tmp")
    temporaire.write_text(json.dumps(valeur, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    temporaire.replace(chemin)


def sources():
    return tomllib.loads(Path(__file__).with_name("sources.toml").read_text(encoding="utf-8"))


def parle_d_ia(texte):
    return bool(SIGLES.search(texte) or MOTS.search(texte) or AUTRES_ECRITURES.search(texte))


def net(texte, limite=300):
    """Texte simple, sans balises, sur une ligne."""
    texte = html.unescape(re.sub(r"<[^>]+>", " ", html.unescape(texte or "")))
    texte = re.sub(r"\s+", " ", texte).strip()
    return texte if len(texte) <= limite else texte[:limite].rsplit(" ", 1)[0] + "…"


def ancien(url, debut):
    """Vrai si l'adresse porte une date antérieure à la période : certains flux datent l'ajout, pas l'article."""
    m = re.search(r"(?<!\d)(20[12]\d)[/-]?(0[1-9]|1[0-2])(?:[/-]?(0[1-9]|[12]\d|3[01]))?(?!\d)", url)
    return bool(m) and (m[1], m[2], m[3] or "31") < tuple(debut.isoformat().split("-"))


def date(texte):
    """Date d'un flux (RSS ou ISO), ou None."""
    texte = (texte or "").strip()
    try:
        return email.utils.parsedate_to_datetime(texte).date()
    except (TypeError, ValueError):
        try:
            return dt.datetime.fromisoformat(texte.replace("Z", "+00:00")).date()
        except ValueError:
            return None


# --- Un lecteur par format : texte téléchargé -> [{titre, url, date, extrait}]

def reparer(texte):
    """Fautes courantes des flux : entités HTML inconnues en XML, « & » seul, caractères de contrôle."""
    texte = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]", "", texte.lstrip("\ufeff \r\n\t"))
    morceaux = re.split(r"(?s)(<!\[CDATA\[.*?\]\]>)", texte)  # un texte CDATA se garde tel quel
    def entite(m):
        nom = m[1]
        if nom.startswith("#") or nom in ("amp", "lt", "gt", "quot", "apos"):
            return m[0]
        return html.entities.html5.get(nom + ";", "&amp;" + nom + ";")
    for i in range(0, len(morceaux), 2):
        morceaux[i] = re.sub(r"&(?!#?\w+;)", "&amp;", re.sub(r"&(#?\w+);", entite, morceaux[i]))
    return "".join(morceaux)


def lire_flux(texte, **_):
    if "<!ENTITY" in texte:
        raise Panne("flux refusé : il déclare des entités XML")
    texte = reparer(texte)
    try:
        racine = ET.fromstring(re.sub(r"^<\?xml[^>]*\?>", "", texte).encode("utf-8"))  # déjà décodé : l'encodage annoncé ne compte plus
    except ET.ParseError as e:
        raise Panne(f"flux mal formé : {e}") from None
    nom = lambda e: e.tag.rsplit("}", 1)[-1]
    items = [e for e in racine.iter() if nom(e) in ("item", "entry")]
    if not items:
        raise Panne("flux vide")
    sorties = []
    for item in items:
        champs, lien = {}, ""
        for e in item:
            if nom(e) == "link":
                if e.get("rel", "alternate") == "alternate":
                    lien = lien or (e.get("href") or e.text or "").strip()
            else:
                champs.setdefault(nom(e), "".join(e.itertext()))
        sorties.append({"titre": net(champs.get("title")), "url": lien,
                        "date": date(champs.get("pubDate") or champs.get("published") or champs.get("date") or champs.get("updated")),
                        "extrait": net(champs.get("description") or champs.get("summary") or champs.get("content"))})
    return sorties


def lire_papiers(texte, garder=10, aujourd_hui=None, fenetre=FENETRE, **_):
    try:
        papiers = [x["paper"] | {"publishedAt": x.get("publishedAt") or x["paper"].get("publishedAt")} for x in json.loads(texte)]
    except (ValueError, TypeError, KeyError) as e:
        raise Panne(f"réponse inattendue : {type(e).__name__}") from None
    debut = aujourd_hui - dt.timedelta(days=fenetre)
    recents = [p for p in papiers if (date(p["publishedAt"]) or dt.date.min) >= debut]
    recents.sort(key=lambda p: -(p.get("upvotes") or 0))
    return [{"titre": net(p.get("title")), "url": f"https://arxiv.org/abs/{p['id']}", "date": date(p["publishedAt"]),
             "extrait": net(p.get("summary"))} for p in recents[:garder]]


DERIVES = re.compile(r"gguf|awq|gptq|mlx|[-_]quant|\b[1-8](\.\d)?bpw|uncensored|abliterat|heretic|comfyui|lora\b", re.I)


def lire_modeles(texte, garder=10, aujourd_hui=None, fenetre=FENETRE, **_):
    """Modèles ouverts créés depuis peu et les plus consultés sur Hugging Face, sans les copies converties ou débridées."""
    try:
        modeles = [(m["id"], date(m["createdAt"]), m.get("likes") or 0, m.get("pipeline_tag"), m.get("tags") or []) for m in json.loads(texte)]
    except (ValueError, TypeError, KeyError) as e:
        raise Panne(f"réponse inattendue : {type(e).__name__}") from None
    debut = aujourd_hui - dt.timedelta(days=fenetre)
    xs = [m for m in modeles if m[1] and m[1] >= debut and not DERIVES.search(m[0]) and not any(t.startswith("base_model:quantized") for t in m[4])]
    xs.sort(key=lambda m: -m[2])
    return [{"titre": ident.replace("/", " : "), "url": f"https://huggingface.co/{ident}", "date": j,
             "extrait": f"Open model, {genre or 'type not given'}, {likes} likes"} for ident, j, likes, genre, _ in xs[:garder]]


def lire_eurostat(texte, **_):
    sorties = []
    for chemin, jour, corps in re.findall(r'(?s)<a\b[^>]*href="(/eurostat/web/products-eurostat-news/w/ddn-(\d{8})-\d+)"[^>]*>(.*?)</a>', texte):
        titre = re.search(r'(?s)estat-title"[^>]*>(.*?)</span>', corps)
        if titre:
            sorties.append({"titre": net(titre[1]), "url": "https://ec.europa.eu" + chemin,
                            "date": dt.datetime.strptime(jour, "%Y%m%d").date(), "extrait": ""})
    if not sorties:
        raise Panne("aucune actualité reconnue : la page a changé")
    return sorties


def lire_annuel(texte, aujourd_hui=None, **_):
    """Le rapport de l'année la plus récente. Il ne sort qu'une fois : ensuite, son adresse est connue."""
    annees = [int(a) for a in re.findall(r'href="[^"]*/ai-index/(20\d\d)-ai-index-report"', texte)]
    if not annees:
        raise Panne("aucun rapport reconnu : la page a changé")
    a = max(annees)
    return [{"titre": f"AI Index Report {a}", "url": f"https://hai.stanford.edu/ai-index/{a}-ai-index-report",
             "date": aujourd_hui if a >= aujourd_hui.year else dt.date(a, 1, 1), "extrait": "Annual report"}]


LECTEURS = {"flux": lire_flux, "papiers": lire_papiers, "modeles": lire_modeles, "eurostat": lire_eurostat, "annuel": lire_annuel}


# --- Doublons

def adresse(url):
    """Adresse comparable : sans www, sans barre finale, sans ancre ni paramètres de suivi."""
    p = urllib.parse.urlsplit(url.strip())
    suivi = ("utm_", "fbclid", "gclid", "ref", "source")
    q = [(k, v) for k, v in urllib.parse.parse_qsl(p.query) if not k.lower().startswith(suivi)]
    return p.netloc.lower().removeprefix("www.") + p.path.rstrip("/") + ("?" + urllib.parse.urlencode(sorted(q)) if q else "")


def meme_titre(a, b):
    """Titres presque identiques. Deux titres aux nombres différents (GPT-6.2, GPT-6.3) restent distincts."""
    a, b = a.lower(), b.lower()
    if re.findall(r"\d+", a) != re.findall(r"\d+", b):
        return False
    m = difflib.SequenceMatcher(None, a, b)
    return m.real_quick_ratio() >= 0.9 and m.quick_ratio() >= 0.9 and m.ratio() >= 0.9


def deja_vus(vues, data):
    """Les adresses connues : celles des collectes passées, et les sources des articles publiés."""
    deja = dict(vues)
    for f in ("nouvelles", "modeles"):
        for x in lire_json(data / f"{f}.json", []):
            deja |= {adresse(s["url"]): {"titre": ""} for s in x["sources"]}
    return deja


def retenir(x, ident, jour, vues, deja, sujets, **zone):
    """Ajoute un sujet daté et nouveau. Renvoie True s'il a été ajouté."""
    if doublon(x, deja):
        return False
    cle = adresse(x["url"])
    vues[cle] = deja[cle] = {"titre": x["titre"], "vu": jour.isoformat()}
    sujets.append({"id": hashlib.sha256(cle.encode()).hexdigest()[:8], "source": ident, **x, "date": x["date"].isoformat(), **zone})
    return True


def ajouter(trouves, jour=None, dossier=DOSSIER, data=RACINE / "data", fenetre=FENETRE, journal=None):
    """Range les sujets des recherches web avec ceux de la collecte : même format, mêmes contrôles de date et de doublon.
    Renvoie (ajoutés, [(titre, raison du refus)])."""
    jour, journal = jour or dt.date.today(), journal or Journal()
    vues, sujets = lire_json(dossier / "vues.json", {}), lire_json(dossier / "sujets.json", [])
    deja, ajoutes, refuses = deja_vus(vues, data), 0, []
    for t in trouves:
        x = {"titre": net(t.get("titre")), "url": (t.get("url") or "").strip(), "date": date(t.get("date")), "extrait": net(t.get("extrait"))}
        zone = {k: t[k] for k in ("region", "theme", "recherche") if t.get(k)}
        if not x["titre"] or not x["url"].startswith("https://"):
            raison = "titre ou adresse absent"
        elif not x["date"] or not -1 <= (jour - x["date"]).days <= fenetre:
            raison = "date absente ou hors de la période"
        else:
            raison = None if retenir(x, "recherche-web", jour, vues, deja, sujets, **zone) else "déjà vu"
        if raison:
            refuses.append((x["titre"] or x["url"], raison))
        ajoutes += raison is None
    ecrire_json(dossier / "sujets.json", sujets)
    ecrire_json(dossier / "vues.json", vues)
    journal.noter("recherche", "sujets des recherches web", trouves=len(trouves), nouveaux=ajoutes)
    return ajoutes, refuses


def doublon(sujet, vues):
    return adresse(sujet["url"]) in vues or any(meme_titre(sujet["titre"], v["titre"]) for v in vues.values() if v["titre"])


# --- Registre affiché par le site

def noter_registre(registre, ident, jour, panne=None, refus=None):
    """Met à jour l'état d'une source dans data/sources.json. L'historique ne garde que les changements d'état."""
    x = next(s for s in registre if s["id"] == ident)
    avant = (x["statut"], x.get("etat"))
    a_nous = x.get("remarque", "").startswith((PANNE, "The site now refuses"))
    if panne or refus:
        if x["statut"] == "prevu":
            return
        x["etat"] = "refuse" if refus else "partiel"
        if refus:
            x["remarque"] = "The site now refuses automated reading, so a person has to read it."
        elif not x.get("remarque") or a_nous:
            x["remarque"] = f"{PANNE}{jour:%B} {jour.day}."
    else:
        x.update(statut="publie", derniere_verification=jour.isoformat())
        x.pop("prevu", None)
        if a_nous:
            del x["remarque"]
        if not x.get("remarque"):
            x["etat"] = "accessible"
        x.setdefault("etat", "accessible")
    x["maj_le"] = jour.isoformat()
    if (x["statut"], x["etat"]) != avant:
        x["historique"].append({"date": jour.isoformat(), "changement": {"accessible": "Read by the weekly collection", "partiel": "Did not answer", "refuse": "Refused automated reading"}[x["etat"]]})


def rappels(jour, data):
    """Ce que la collecte ne fait pas elle-même, et qui arrive à échéance."""
    sortie = []
    for x in lire_json(data / "indicateurs.json", []):
        age = (jour - dt.date.fromisoformat(x["maj_le"])).days
        if x["statut"] == "publie" and age >= TRIMESTRE:
            sortie.append(f"indicateur « {x['nom']} » : dernière mise à jour il y a {age} jours")
    return sortie


def telecharger(lire, url):
    """Le texte, ou l'exception : une source en panne n'arrête jamais les autres."""
    try:
        return lire(url)
    except Exception as e:
        return e


def collecter(jour=None, lire=None, dossier=DOSSIER, data=RACINE / "data", journal=None, liste=None, fenetre=FENETRE):
    jour, liste, journal = jour or dt.date.today(), liste or sources(), journal or Journal()
    lire = lire or Reseau(charger()["collecte"]).lire
    vues, etat = lire_json(dossier / "vues.json", {}), lire_json(dossier / "etat.json", {})
    sujets, registre = lire_json(dossier / "sujets.json", []), lire_json(data / "sources.json", [])
    vues = {u: v for u, v in vues.items() if (jour - dt.date.fromisoformat(v["vu"])).days <= MEMOIRE}
    deja, bilan = deja_vus(vues, data), []
    with ThreadPoolExecutor(16) as file:  # un site à la fois quand même : voir Reseau
        textes = list(file.map(lambda s: telecharger(lire, s["url"]), liste.values()))
    for (ident, s), texte in zip(liste.items(), textes):
        e = etat.setdefault(ident, {"derniere_reussite": None, "panne_depuis": None})
        try:
            if isinstance(texte, Exception):
                raise texte
            items = LECTEURS[s["format"]](texte, garder=s.get("garder", 10), aujourd_hui=jour, fenetre=fenetre)
        except Exception as ex:
            refus = isinstance(ex, Refus)
            message = str(ex) if isinstance(ex, (Refus, Panne)) else f"{type(ex).__name__} : {ex}"
            e["panne_depuis"] = e["panne_depuis"] or jour.isoformat()
            noter_registre(registre, ident, jour, panne=not refus, refus=refus)
            journal.noter("collecte", message, "erreur", source=ident)
            bilan.append((ident, None, message))
            if (jour - dt.date.fromisoformat(e["panne_depuis"])).days >= ALERTE:
                journal.noter("alerte", f"{ident} ne répond plus depuis le {e['panne_depuis']}", "alerte", source=ident)
            continue
        e.update(derniere_reussite=jour.isoformat(), panne_depuis=None)
        noter_registre(registre, ident, jour)
        nouveaux = 0
        for x in items:
            recent = x["date"] and -1 <= (jour - x["date"]).days <= fenetre
            if not (recent and x["titre"] and x["url"].startswith("https://")) or s.get("filtre") and not parle_d_ia(x["titre"] + " " + x["extrait"]):
                continue
            if s.get("date_adresse") and ancien(x["url"], jour - dt.timedelta(days=fenetre)):
                continue
            nouveaux += retenir(x, ident, jour, vues, deja, sujets, region=s.get("region", "monde"), theme=s.get("theme", "general"))
        journal.noter("collecte", "source lue", source=ident, elements=len(items), nouveaux=nouveaux)
        bilan.append((ident, nouveaux, f"{len(items)} éléments lus"))
    ecrire_json(dossier / "sujets.json", sujets)
    ecrire_json(dossier / "vues.json", vues)
    ecrire_json(dossier / "etat.json", etat)
    ecrire_json(data / "sources.json", registre)
    return bilan, sujets, [f"{i} ne répond plus depuis le {e['panne_depuis']}" for i, e in etat.items()
                           if e["panne_depuis"] and (jour - dt.date.fromisoformat(e["panne_depuis"])).days >= ALERTE], rappels(jour, data)
