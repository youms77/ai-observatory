// Basics : une barre avec les douze domaines. Chaque domaine : une photo, sa présentation, puis ses notions avec leur dessin.
{
let ouvert = D.domaines[0].id;
const notion = n => { const f = n.fiche && par("fiches", n.fiche);
  return `<article class="notion" id="${n.id}"><div class="dessin" role="img" aria-label="${ech(n.dessin.alt)}">${D.dessins[n.dessin.fichier]}</div>
    <div><h3>${ech(n.titre)}</h3><p>${ech(n.texte)}</p>${f ? (f.statut === "publie" ? `<p><a href="#${f.id}" aria-label="${dit("Read the article: {0}", ech(f.titre))}">${dit("Read the article")}</a></p>` : `<p class="petit">${dit("Article planned")}</p>`) : ""}</div></article>`; };
const domaine = () => { const d = par("domaines", ouvert), ns = publies("notions").filter(n => n.domaine === d.id);
  const sources = [...new Map(ns.flatMap(n => n.sources).map(s => [s.url, s])).values()];
  return `<div class="ouverture">${photo(d.image)}</div><h2>${ech(d.nom)}</h2><p class="presentation">${ech(d.presentation)}</p>
    <div class="notions">${ns.map(notion).join("")}</div>${ligneSources({ sources })}`; };

PAGES.socle = { html: () => `<h1>${ech(par("pages", "socle").titre)}</h1>
  <nav class="onglets" aria-label="${dit("Fields of AI")}"><ul>${D.domaines.map(d => `<li><a href="#field-${d.id}">${ech(d.nom_court)}</a></li>`).join("")}</ul></nav>
  <section class="domaine"></section>${suite(blocsPrevus("socle"))}`,
  pret() { this.ouvre(ouvert); },
  /* Affiche un domaine ; si une notion est demandée, descend jusqu'à elle */
  ouvre(id, cible) { ouvert = id; const zone = $("#page-socle .domaine"); const neuf = zone.dataset.d !== id; if (neuf) { zone.dataset.d = id; zone.innerHTML = domaine(); }
    const barre = $("#page-socle .onglets ul");
    $$("a", barre).forEach(a => { const ici = a.hash === "#field-" + id; ici ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current"); if (ici) barre.scrollLeft = a.offsetLeft - (barre.clientWidth - a.offsetWidth) / 2; });
    document.title = `${par("domaines", id).nom} | ${dit("AI Observatory")}`;
    if (cible) document.getElementById(cible)?.scrollIntoView({ block: "center" });
    else if (neuf) scrollTo({ top: 0, behavior: "instant" }); } };

DETAILS.fiches = f => { const lies = [...f.fiches_liees.map(i => par("fiches", i)), ...publies("nouvelles").filter(n => n.fiches_liees.includes(f.id))];
  const parties = f.sections.map(s => `${s.titre ? `<h3>${ech(s.titre)}</h3>` : ""}${s.paragraphes.map(p => `<p>${ech(p)}</p>`).join("")}`);
  // le schéma suit la partie qui l'explique
  if (f.schema) parties.splice(1, 0, figure(f.schema));
  return `<div class="haut">${photo(f.image)}</div><div class="corps fiche"><h2>${ech(f.titre)}</h2><p class="date">${dit("{0}. Updated {1}.", ech(par("domaines", f.domaine).nom), jour(f.maj_le))}</p><p class="entree">${ech(f.resume)}</p>${parties.join("")}${ligneSources(f, lies)}</div>`; };
}
