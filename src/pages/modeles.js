// Models : un sujet par modèle, les prix en barres, et dans le détail l'avant et l'après
{
const recents = () => publies("modeles").sort((a, b) => b.date_sortie.localeCompare(a.date_sortie));
const dollars = v => "$" + (Number.isInteger(v) ? v : v.toFixed(2));
const barresPrix = ms => { const max = Math.max(...ms.map(m => m.prix.sortie));
  const barre = (v, sens) => `<div class="mbarre ${sens}"><span>${sens === "lu" ? "Read" : "Written"}</span><i><i style="width:${v / max * 100}%"></i></i><b>${dollars(v)}</b></div>`;
  return `<figure class="mprix"><figcaption>What a million tokens costs, read and written</figcaption>
    <p>A token is a piece of a word. “Read” is the text you send in, “written” is the answer that comes back.</p>
    ${ms.map(m => `<div class="mligne"><strong>${ech(nom(m))}</strong><div>${barre(m.prix.entree, "lu")}${barre(m.prix.sortie, "ecrit")}</div></div>`).join("")}
    <p class="petit">US dollars, API list prices announced by ${ms.map(m => `${ech(m.fournisseur)} (${jour(m.prix.date)})`).join(", ")}. Checked ${jour(ms.map(m => m.maj_le).sort().at(-1))}.</p></figure>`; };
/* Évolution des prix : une échelle par famille, car les écarts entre familles écraseraient les petites */
const DESSINS = { ...BLOCS,
  prix: c => `<p>${ech(c.introduction)}</p><div class="familles">${c.familles.map(f => { const max = Math.max(...f.versions.map(v => v.ecrit));
    return `<div class="famille"><h3>${ech(f.nom)}</h3>${f.versions.map(v => `<div class="mbarre ecrit"><span>${ech(v.nom)}</span><i><i style="width:${v.ecrit / max * 100}%"></i></i><b>${dollars(v.ecrit)}</b><span class="lu">${dollars(v.lu)} read</span></div>`).join("")}</div>`; }).join("")}</div><p class="petit">Each family has its own scale.</p><p>${ech(c.note)}</p>` };
const blocs = () => D.blocs.filter(b => b.page === "modeles" && b.statut === "publie" && DESSINS[b.genre]).sort((a, b) => a.ordre - b.ordre);
PAGES.modeles = { html: () => { const ms = recents();
  return `<h1>The latest models from Anthropic, Google and OpenAI</h1>
  ${barresPrix(ms)}
  ${ms.map(m => `<article class="sujet"><h2><a href="#${m.id}">${ech(nom(m))}</a></h2><p class="date">${ech(m.fournisseur)}, ${jour(m.date_sortie)}</p>
    <a class="photo" href="#${m.id}" tabindex="-1" aria-hidden="true">${photo(m.image)}</a>
    <p class="resume">${ech(m.resume)} <a href="#${m.id}" aria-label="Read more: ${ech(nom(m))}">Read more</a></p></article>`).join("")}
  ${blocs().map(b => `<section class="bloc"><h2>${ech(b.titre)}</h2>${DESSINS[b.genre](b.contenu)}${ligneSources(b)}</section>`).join("")}
  ${suite([...prevus("modeles"), ...blocsPrevus("modeles")])}`; } };

const tableau = (m, origine, legende) => { const l = (m.comparaison ?? []).filter(c => c.origine === origine);
  return l.length ? `<table class="mtable"><caption>${ech(legende)}</caption><thead><tr><td></td><th scope="col">${ech(m.version_precedente)}</th><th scope="col">${ech(nom(m))}</th></tr></thead>
    <tbody>${l.map(c => `<tr><th scope="row">${ech(c.critere)}</th><td>${ech(c.avant)}</td><td>${ech(c.apres)}</td></tr>`).join("")}</tbody></table>` : ""; };

DETAILS.modeles = m => { const g = m.image;
  return `<div class="haut">${photo(g)}</div><div class="corps"><h2>${ech(nom(m))}</h2><p class="date">${ech(m.fournisseur)}, ${jour(m.date_sortie)}</p>
  <p>${ech(m.article[0])}</p><p>${ech(m.article[1])}</p>
  <section class="mdit"><h3>What ${ech(m.fournisseur)} says</h3><ul>${m.annonces_editeur.map(a => `<li>${ech(a)}</li>`).join("")}</ul>
    ${tableau(m, "editeur", `Before and after, in ${m.fournisseur}’s figures`)}</section>
  <section class="mmesure"><h3>What outside testers measured</h3><ul>${m.mesures_independantes.map(x => `<li>${ech(x.nom)}: <b>${ech(x.valeur)}</b> <span class="petit">${ech(x.organisme)}, ${jour(x.date)}</span></li>`).join("")}</ul>
    ${tableau(m, "tiers", "Before and after, as measured by Artificial Analysis")}</section>
  <h3>Price and where to find it</h3>
  <dl class="minfos"><dt>Price per million tokens</dt><dd>${dollars(m.prix.entree)} read, ${dollars(m.prix.sortie)} written</dd>
    <dt>Where</dt><dd>${m.acces.map(ech).join("<br>")}</dd>
    <dt>Takes in</dt><dd>${ech(m.modalites.entree.join(", ").toLowerCase())}</dd><dt>Gives back</dt><dd>${ech(m.modalites.sortie.join(", ").toLowerCase())}</dd></dl>
  ${ligneSources(m, toutes.filter(n => n.modeles_lies.includes(m.id)))}</div>`; };
}
