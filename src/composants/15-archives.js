/* Archives : les choix du visiteur restent dans son navigateur, comme la note du quiz.
   - Une semaine où il garde des sujets n'archive que ceux-là. Sans choix, toute la semaine est archivée.
   - La semaine en cours n'entre dans les archives que pour les sujets gardés.
   - Un sujet supprimé ne revient pas, même si c'était le seul gardé de sa semaine. */
const archives = (() => {
  let memoire = null; // prend le relais si le navigateur refuse d'enregistrer
  const lire = () => { let v = null; try { v = JSON.parse(garde.lire("archives") ?? memoire); } catch { /* valeur illisible : on repart de zéro */ }
    const liste = x => Array.isArray(x) ? x.filter(i => typeof i === "string") : []; return { gardes: liste(v?.gardes), retires: liste(v?.retires) }; };
  const ecrire = e => garde.ecrire("archives", memoire = JSON.stringify(e));
  const sans = (xs, id) => xs.filter(x => x !== id);
  return { lire, ecrire,
    contient: id => { const e = lire(); return e.gardes.includes(id) && !e.retires.includes(id); },
    garder(id) { const e = lire(); ecrire({ gardes: [...sans(e.gardes, id), id], retires: sans(e.retires, id) }); },
    relacher(id) { const e = lire(); ecrire({ ...e, gardes: sans(e.gardes, id) }); },
    retirer(id) { const e = lire(); ecrire({ ...e, retires: [...sans(e.retires, id), id] }); },
    semaines() { const e = lire(), groupes = {};
      for (const n of toutes) (groupes[lundiDe(n.date_collecte)] ??= []).push(n);
      return Object.keys(groupes).sort().reverse().map(l => { const xs = groupes[l], choisie = xs.some(n => e.gardes.includes(n.id));
        return { lundi: l, choisie, sujets: xs.filter(n => !e.retires.includes(n.id) && (choisie ? e.gardes.includes(n.id) : l !== lundi)) }; }).filter(x => x.sujets.length); } };
})();
const boutonGarder = id => { const g = archives.contient(id);
  return `<button class="bouton garder" data-garder="${ech(id)}" aria-pressed="${g}">${trait(`<path d="M6 3.5h12v17l-6-4.5-6 4.5z"${g ? ' fill="currentColor"' : ""}/>`)}<span>${g ? dit("In my archive") : dit("Keep in my archive")}</span></button>`; };
{
  const avis = document.createElement("div"); avis.id = "avis"; avis.setAttribute("role", "status"); document.body.append(avis); let fin;
  const annonce = (texte, annule) => { ($("dialog[open]") ?? document.body).append(avis); avis.innerHTML = `<span>${ech(texte)}</span>${annule ? `<button>${dit("Undo")}</button>` : ""}`;
    if (annule) $("button", avis).onclick = () => { annule(); avis.replaceChildren(); };
    clearTimeout(fin); fin = setTimeout(() => avis.replaceChildren(), 12000); };
  const rafraichir = () => { $$("[data-garder]").forEach(b => { const actif = document.activeElement === b, t = document.createElement("template"); t.innerHTML = boutonGarder(b.dataset.garder); const n = t.content.firstChild; b.replaceWith(n); if (actif) n.focus(); });
    PAGES.archives.dessine(); };
  document.addEventListener("click", e => { const b = e.target.closest("[data-garder],[data-retirer]"); if (!b) return;
    const avant = archives.lire(), annule = () => { archives.ecrire(avant); rafraichir(); }, { garder, retirer } = b.dataset;
    if (retirer) { const tous = $$("[data-retirer]"), rang = tous.indexOf(b); archives.retirer(retirer); rafraichir();
      const reste = $$("[data-retirer]"); (reste[Math.min(rang, reste.length - 1)] ?? $("#contenu")).focus(); return annonce(dit("Removed from your archive."), annule); }
    if (archives.contient(garder)) { archives.relacher(garder); rafraichir(); return annonce(dit("No longer marked to keep.")); }
    archives.garder(garder); rafraichir(); annonce(dit("Kept. From that week, only the stories you keep stay in your archive."), annule); });
  addEventListener("storage", e => e.key === "archives" && rafraichir());
}
