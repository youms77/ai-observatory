/* Carte des douze domaines. photos(id) → nouveautés à montrer en photo ; auGroupe(id) → au-delà de deux nouveautés, une seule photo et un bouton avec leur nombre ; auClic(id) → rend les domaines cliquables ; choisi() → domaine ouvert */
function carteIA(z, { photos = () => [], auGroupe, auClic, choisi = () => "" } = {}) {
  const dessine = () => {
    const L = z.clientWidth, debout = L < 640, H = debout ? 920 : 590, R = debout ? 29 : 52; if (!L) return;
    const pos = Object.fromEntries(D.domaines.map(d => { const u = (d.position.x - 11) / 78, w = (d.position.y - 16) / 70; return [d.id, debout ? [(.17 + w * .66) * L, (.05 + u * .8) * H] : [(.1 + u * .8) * L, (.13 + w * .63) * H]]; }));
    let s = "", noms = "";
    D.domaines.forEach(d => d.liens.forEach(l => { const [a, b] = pos[d.id], [c, e] = pos[l]; s += `<path d="M${a} ${b}L${c} ${e}" stroke="var(--r2)" stroke-width="2"/>`; }));
    D.domaines.forEach(d => { const [x, y] = pos[d.id], tous = photos(d.id), groupe = auGroupe && tous.length > (debout ? 1 : 2), ns = groupe ? tous.slice(0, 1) : tous, ouvert = choisi() === d.id, r = auClic ? (ouvert ? 22 : 15) : 11;
      if (!ns.length) s += `<circle cx="${x}" cy="${y}" r="${r}" fill="var(--${ouvert ? "hi" : "r3"})" stroke="var(--${ouvert ? "ink" : "panel"})" stroke-width="${ouvert ? 3 : 4}"/>`;
      ns.forEach((n, k) => { const cx = x + (k - (ns.length - 1) / 2) * R * 1.7;
        s += `<clipPath id="c-${n.id}"><circle cx="${cx}" cy="${y}" r="${R}"/></clipPath><circle cx="${cx}" cy="${y}" r="${R + 6}" fill="var(--hi)"/><image href="${D.fichiers[n.images.grande.fichier]}" x="${cx - R * 1.6}" y="${y - R * 1.1}" width="${R * 3.2}" height="${R * 2.2}" preserveAspectRatio="xMidYMid slice" clip-path="url(#c-${n.id})"/>`; });
      noms += `<div class="nom${ns.length || ouvert ? " actif" : ""}" style="left:${x}px;top:${y + (ns.length ? R + 12 : r + 6)}px">${auClic ? `<button data-d="${d.id}" aria-pressed="${ouvert}" style="--haut:${r * 2 + 12}px">${ech(d.nom_court)}</button>` : `<span>${ech(d.nom_court)}</span>`}${groupe ? `<br><button class="groupe" data-groupe="${d.id}">${dit("{0} stories", tous.length)}</button>` : ns.map(n => `<br><a href="#${n.id}">${ech(n.titre_court)}</a>`).join("")}</div>`; });
    const foyer = z.contains(document.activeElement) && document.activeElement.dataset.d;
    z.innerHTML = `<svg width="${L}" height="${H}" aria-hidden="true">${s}</svg>${noms}`;
    if (foyer) $(`[data-d="${foyer}"]`, z)?.focus();
  };
  z.classList.add("carte-ia");
  if (auClic) z.onclick = e => { const b = e.target.closest("[data-d]"); if (b) { auClic(b.dataset.d); dessine(); } };
  if (auGroupe) z.addEventListener("click", e => { const b = e.target.closest("[data-groupe]"); if (b) auGroupe(b.dataset.groupe); });
  new ResizeObserver(dessine).observe(z); return dessine;
}
