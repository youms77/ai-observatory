// AI agents : qui décide de l'étape suivante, un cas réel, les fiches, puis ce qui reste à faire
{
const blocs = () => D.blocs.filter(b => b.page === "agents" && b.statut === "publie").sort((a, b) => a.ordre - b.ordre);
const DESSINS = {
  schema_agents: c => `<ol class="decide">${c.types.map(t => `<li><h3>${ech(t.nom)}</h3><p class="qui"><span>Next step</span>${ech(t.qui_decide)}</p>
    <dl><dt>Tools</dt><dd>${ech(t.outils)}</dd><dt>Example</dt><dd>${ech(t.exemple)}</dd><dt>Weak point</dt><dd>${ech(t.limite)}</dd></dl></li>`).join("")}</ol>`,
  texte: c => c.paragraphes.map(p => `<p>${ech(p)}</p>`).join(""),
};
PAGES.agents = { html: () => { const page = par("pages", "agents"), fiches = publies("fiches").filter(f => f.domaine === "agents");
  return `<h1>${ech(page.nom)}</h1>
    ${blocs().filter(b => DESSINS[b.genre]).map(b => `<section class="bloc ${b.genre}"><h2>${ech(b.titre)}</h2>${DESSINS[b.genre](b.contenu)}${b.sources.length ? ligneSources(b) : ""}</section>`).join("")}
    <section class="bloc"><h2>Go further</h2><ul class="lire">${fiches.map(f => `<li><a href="#${f.id}">${ech(f.titre)}</a><p>${ech(f.resume)}</p></li>`).join("")}</ul></section>
    ${suite(blocsPrevus("agents"))}`; } };
}
