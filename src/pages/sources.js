// Sources and method : registre, règles, crédits des photos
{
  const ETATS = { accessible: "Open to read", partiel: "Partly open", refuse: "Read by hand" };
  const fichiers = ["nouvelles", "fiches", "notions", "modeles", "indicateurs", "test", "blocs"];
  const total = s => fichiers.flatMap(f => D[f]).filter(x => x.statut === s).length;
  const images = [...publies("nouvelles").flatMap(n => [n.images.grande, n.images.seconde]), ...["modeles", "fiches", "domaines"].flatMap(f => publies(f).map(x => x.image))].filter((g, i, t) => g && t.findIndex(h => h.page === g.page) === i);
  const regles = D.blocs.filter(b => b.page === "sources" && b.statut === "publie").sort((a, b) => a.ordre - b.ordre);
  /* État de la collecte hebdomadaire. Tout se compte à la date de la dernière collecte, et non à celle de la visite :
     un site que personne n'a mis à jour n'accuse pas ses sources. */
  const ALERTE = 14; // jours sans lecture réussie
  const passage = Object.values(D.collecte).flatMap(e => [e.derniere_reussite, e.panne_depuis]).filter(Boolean).sort().at(-1);
  const silence = e => e.panne_depuis ? Math.round((new Date(passage) - new Date(e.panne_depuis)) / 864e5) : -1;
  const suivies = Object.entries(D.collecte).map(([id, e]) => ({ ...e, nom: par("sources", id)?.nom ?? id })).sort((a, b) => silence(b) - silence(a) || a.nom.localeCompare(b.nom));
  const VIVANTS = {
    "etat-des-collectes": () => `<table class="collecte"><thead><tr><th scope="col">Source</th><th scope="col">Last read</th><th scope="col">Latest attempt</th></tr></thead>
      <tbody>${suivies.map(e => `<tr><th scope="row">${ech(e.nom)}</th><td>${e.derniere_reussite ? jour(e.derniere_reussite) : "Never"}</td><td>${e.panne_depuis ? `Not readable since ${jour(e.panne_depuis)}` : "Worked"}</td></tr>`).join("")}</tbody></table>`,
    "alerte-source": () => { const xs = suivies.filter(e => silence(e) >= ALERTE);
      return xs.length ? `<ul class="alerte">${xs.map(e => `<li><strong>${ech(e.nom)}</strong> could not be read since ${jour(e.panne_depuis)}.</li>`).join("")}</ul>` : `<p>No warning at the last collection, on ${jour(passage)}.</p>`; },
  };
  PAGES.sources = { html: () => `<h1>Sources and method</h1>
    ${regles.map(b => `<section><h2>${ech(b.titre)}</h2>${(b.contenu.paragraphes ?? b.contenu.points).map(p => `<p>${ech(p)}</p>`).join("")}${VIVANTS[b.id]?.() ?? ""}</section>`).join("")}
    <section><h2>Where the information comes from</h2><ul class="registre">${publies("sources").map(s => `<li><div><a href="${ech(s.url)}" target="_blank" rel="noopener">${ech(s.nom)}</a>${s.remarque ? `<p>${ech(s.remarque)}</p>` : ""}</div><p>${ETATS[s.etat]}<br>Checked ${jour(s.derniere_verification)}</p></li>`).join("")}</ul></section>
    ${prevus("sources").length ? `<section><h2>Sources to add</h2><p>${prevus("sources").map(s => `<a href="${ech(s.url)}" target="_blank" rel="noopener">${ech(s.nom)}</a>`).join(", ")}.</p></section>` : ""}
    <section><h2>What is in the site</h2><p>${total("publie")} items are published and ${total("prevu")} are planned. The last update was on ${jour(maj)}.</p></section>
    <section><h2>Photo credits</h2><ul class="credits">${images.map(g => `<li>${photo(g, "")}<p>${ech(g.legende)}.<br>Photo by ${ech(g.auteur)}. <a href="${ech(g.page)}" target="_blank" rel="noopener">Original</a>, <a href="${ech(g.licence_url)}" target="_blank" rel="noopener">${ech(g.licence)}</a>. Cropped and resized for this site.</p></li>`).join("")}</ul></section>
    ${suite(blocsPrevus("sources"))}` };
}
