const LOGO = `<svg width="34" height="34" viewBox="0 0 34 34" aria-hidden="true"><path d="M3 26a14 14 0 0 1 28 0z" fill="var(--hi)"/><path d="M15 27 22.5 5.5l5 1.8L21 27z" fill="currentColor"/><path d="M1 29h32" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>`;

/* Barre latérale rétractable ; le choix est gardé si le navigateur le permet */
const garde = { lire: k => { try { return localStorage.getItem(k); } catch { return null; } }, ecrire: (k, v) => { try { localStorage.setItem(k, v); } catch { /* sans mémoire, rien ne change */ } } };
const pages = [...D.pages].sort((a, b) => a.ordre - b.ordre);
$("#barre").innerHTML = `<div class="tete"><a class="marque" href="#semaine" aria-label="AI Observatory">${LOGO}<span>AI Observatory</span></a>
  <button class="icone" id="plier" aria-controls="menu"></button></div>
  <button class="cherche" id="cherche" title="Search">${trait('<circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/>')}<span>Search</span></button>
  <nav aria-label="Main"><ul id="menu">${pages.map((p, i) => `<li><a href="#${p.id}" title="${ech(p.nom)}">${trait(ICONES[p.id])}<span>${ech(p.nom)}</span></a></li>`).join("")}</ul></nav>
  <p class="maj">Updated ${jour(maj)}</p>`;
const petit = matchMedia("(max-width:760px)"), plier = $("#plier");
function etatBarre() {
  const ouvert = petit.matches ? document.body.classList.contains("menu-ouvert") : !document.body.classList.contains("replie");
  plier.setAttribute("aria-expanded", ouvert);
  plier.setAttribute("aria-label", ouvert ? "Collapse the menu" : "Expand the menu");
  plier.innerHTML = trait(petit.matches ? (ouvert ? '<path d="M6 6l12 12M18 6 6 18"/>' : '<path d="M4 7h16M4 12h16M4 17h16"/>')
    : `<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16"/><path d="${ouvert ? "m16 9.5-2.5 2.5 2.5 2.5" : "m13.5 9.5 2.5 2.5-2.5 2.5"}"/>`, 24);
}
if (garde.lire("barre") === "replie") document.body.classList.add("replie");
plier.onclick = () => { const r = document.body.classList.toggle(petit.matches ? "menu-ouvert" : "replie"); if (!petit.matches) garde.ecrire("barre", r ? "replie" : "ouverte"); etatBarre(); };
petit.onchange = etatBarre; etatBarre();

/* Recherche simple : tous les mots doivent se trouver dans le titre ou le texte */
{
  const SORTES = { nouvelles: "News", notions: "Basics", fiches: "Article", modeles: "Models", indicateurs: "World map" };
  const sansAccent = t => t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const textes = x => Object.entries(x).filter(([k]) => !["id", "statut", "historique", "sources", "images", "image", "dessin", "fiche", "importance", "preuve"].includes(k)).map(([, v]) => JSON.stringify(v)).join(" ");
  const index = Object.keys(SORTES).flatMap(f => D[f].filter(x => f !== "fiches" || x.statut === "publie").map(x => ({ x, f, titre: sansAccent(nom(x)), texte: sansAccent(textes(x)) })));
  const boite = $("#recherche");
  boite.innerHTML = `<form method="dialog"><label for="mot">Search</label><div><input id="mot" type="search" autocomplete="off"><button class="icone" aria-label="Close">${trait('<path d="M6 6l12 12M18 6 6 18"/>')}</button></div></form><div id="trouve" role="status"></div>`;
  const montre = () => { const mots = sansAccent($("#mot").value).split(/\s+/).filter(Boolean);
    const r = mots.length ? index.filter(i => mots.every(m => i.texte.includes(m) || i.titre.includes(m))).sort((a, b) => b.titre.includes(mots[0]) - a.titre.includes(mots[0]) || (a.x.statut === "prevu") - (b.x.statut === "prevu")) : [];
    $("#trouve").innerHTML = !mots.length ? "" : r.length ? `<ul>${r.slice(0, 12).map(({ x, f }) => `<li><a href="#${f === "indicateurs" ? "monde" : x.id}"><strong>${ech(nom(x))}</strong><span>${SORTES[f]}${x.statut === "prevu" ? ", planned" : ""}</span></a></li>`).join("")}</ul>` : "<p>Nothing found. Try a shorter word.</p>"; };
  $("#mot").oninput = montre;
  $("form", boite).onsubmit = e => { if (e.submitter?.ariaLabel !== "Close") { e.preventDefault(); $("#trouve a")?.click(); } };
  boite.onclick = e => { if (e.target === boite || e.target.closest("a")) boite.close(); };
  $("#cherche").onclick = () => { document.body.classList.remove("menu-ouvert"); etatBarre(); boite.showModal(); $("#mot").select(); };
}

