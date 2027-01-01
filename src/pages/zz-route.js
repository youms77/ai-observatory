// Navigation : #page affiche une page, #identifiant ouvre le détail par-dessus la page et se ferme pour revenir au même endroit
{
  const boite = $("#article"), zone = $("#contenu"); let courante = "";
  const cherche = id => { for (const f in MAISON) { const x = D[f].find(y => y.id === id); if (x) return [f, x]; } };
  const affiche = id => { if (courante === id) return; courante = id; const p = par("pages", id);
    zone.innerHTML = `<div id="page-${id}">${PAGES[id] ? PAGES[id].html() : `<h1>${ech(p.nom)}</h1>`}</div>`; PAGES[id]?.pret?.(zone); scrollTo(0, 0);
    $$("#menu a").forEach(a => a.hash === "#" + id ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
    document.title = `${p.nom} | ${dit("AI Observatory")}`; document.body.classList.remove("menu-ouvert"); etatBarre(); };
  /* Basics : #field-<domaine> ouvre un domaine, l'identifiant d'une notion ouvre son domaine et descend jusqu'à elle */
  const socle = id => { const n = D.notions.find(x => x.id === id), d = n ? n.domaine : id.startsWith("field-") && par("domaines", id.slice(6))?.id;
    if (!d) return false; if (boite.open) boite.close(); affiche("socle"); PAGES.socle.ouvre(d, n && id); document.body.classList.remove("menu-ouvert"); etatBarre(); return true; };
  const route = () => { const id = location.hash.slice(1), t = cherche(id);
    if (socle(id)) return;
    if (!t) { if (boite.open) boite.close(); return affiche(D.pages.some(p => p.id === id) ? id : courante || "semaine"); }
    const [f, x] = t; if (!courante) affiche(MAISON[f]);
    boite.setAttribute("aria-label", nom(x));
    boite.innerHTML = `<button class="icone fermer" aria-label="${dit("Close")}">${trait('<path d="M6 6l12 12M18 6 6 18"/>', 24, 2.2)}</button>${x.statut === "publie" ? DETAILS[f](x) : `<div class="corps"><ul class="prevus seul">${carteprevue(x)}</ul></div>`}`;
    $(".fermer", boite).onclick = () => boite.close();
    if (!boite.open) boite.showModal(); boite.scrollTop = 0; document.body.classList.add("lecture"); europe(); };
  let profondeur = 0;
  document.addEventListener("click", e => { const a = e.target.closest("a[href^='#']"); if (a && cherche(a.getAttribute("href").slice(1))) profondeur++; });
  boite.addEventListener("click", e => { if (e.target === boite) boite.close(); });
  boite.addEventListener("close", () => { document.body.classList.remove("lecture"); const n = profondeur; profondeur = 0;
    if (!cherche(location.hash.slice(1))) return; if (n) history.go(-n); else history.replaceState(null, "", "#" + courante); });
  addEventListener("hashchange", route); addEventListener("popstate", () => { if (!cherche(location.hash.slice(1))) profondeur = 0; }); route();
}
