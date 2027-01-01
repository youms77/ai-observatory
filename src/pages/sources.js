// Sources and method : registre, règles, crédits des photos
{
  const ETATS = { accessible: "Open to read", partiel: "Partly open", refuse: "Read by hand" };
  const fichiers = ["nouvelles", "fiches", "notions", "modeles", "indicateurs", "test", "blocs"];
  const total = s => fichiers.flatMap(f => D[f]).filter(x => x.statut === s).length;
  const images = [...publies("nouvelles").flatMap(n => [n.images.grande, n.images.seconde]), ...["modeles", "fiches", "domaines"].flatMap(f => publies(f).map(x => x.image))].filter((g, i, t) => g && t.findIndex(h => h.page === g.page) === i);
  const regles = D.blocs.filter(b => b.page === "sources" && b.statut === "publie").sort((a, b) => a.ordre - b.ordre);
  PAGES.sources = { html: () => `<h1>Sources and method</h1>
    ${regles.map(b => `<section><h2>${ech(b.titre)}</h2>${(b.contenu.paragraphes ?? b.contenu.points).map(p => `<p>${ech(p)}</p>`).join("")}</section>`).join("")}
    <section><h2>Where the information comes from</h2><ul class="registre">${publies("sources").map(s => `<li><div><a href="${ech(s.url)}" target="_blank" rel="noopener">${ech(s.nom)}</a>${s.remarque ? `<p>${ech(s.remarque)}</p>` : ""}</div><p>${ETATS[s.etat]}<br>Checked ${jour(s.derniere_verification)}</p></li>`).join("")}</ul></section>
    ${prevus("sources").length ? `<section><h2>Sources to add</h2><p>${prevus("sources").map(s => `<a href="${ech(s.url)}" target="_blank" rel="noopener">${ech(s.nom)}</a>`).join(", ")}.</p></section>` : ""}
    <section><h2>What is in the site</h2><p>${total("publie")} items are published and ${total("prevu")} are planned. The last update was on ${jour(maj)}.</p></section>
    <section><h2>Photo credits</h2><ul class="credits">${images.map(g => `<li>${photo(g, "")}<p>${ech(g.legende)}.<br>Photo by ${ech(g.auteur)}. <a href="${ech(g.page)}" target="_blank" rel="noopener">Original</a>, <a href="${ech(g.licence_url)}" target="_blank" rel="noopener">${ech(g.licence)}</a>. Cropped and resized for this site.</p></li>`).join("")}</ul></section>
    ${suite(blocsPrevus("sources"))}` };
}
