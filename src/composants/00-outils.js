// Outils partagés. Tout le contenu vient de data/ ; ici, seulement des libellés d'interface.
const D = JSON.parse(document.getElementById("donnees").textContent);
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const ech = t => String(t).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
/* Langue de la page. dit(libellé anglais, valeur…) le rend dans cette langue ; les traductions sont dans src/fr.json. */
const FR = document.documentElement.lang === "fr", LOCALE = FR ? "fr-FR" : "en-US";
const dit = (t, ...v) => (D.libelles?.[t] ?? t).replace(/\{(\d)\}/g, (_, i) => v[i]);
const jour = (iso, an = true) => new Date(iso + "T12:00:00").toLocaleDateString(LOCALE, { month: "long", day: "numeric", ...(an && { year: "numeric" }) }).replace(/^1 (?=\p{L})/u, FR ? "1er " : "1 ");
const par = (f, id) => D[f].find(x => x.id === id);
const POIDS = { forte: 0, moyenne: 1, faible: 2 };
const toutes = D.nouvelles.filter(n => n.statut === "publie").sort((a, b) => POIDS[a.importance] - POIDS[b.importance] || a.date_evenement.localeCompare(b.date_evenement));
const lundiDe = iso => { const d = new Date(iso + "T12:00:00"); d.setDate(d.getDate() - (d.getDay() + 6) % 7);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };
const lundi = lundiDe(toutes.map(n => n.date_collecte).sort().at(-1));
/* Ordre de la semaine : l'important d'abord, mais une région ou un domaine qui vient de passer attend son tour. */
const alterner = liste => { const reste = [...liste], suite = [], vus = {}, recent = (n, cle, k) => suite.slice(-k).filter(x => x[cle] === n[cle]).length;
  const cout = n => 2 * POIDS[n.importance] + 3 * recent(n, "region", 3) + 2 * recent(n, "domaine", 3) + .5 * (vus[n.region] ?? 0) + .3 * (vus[n.domaine] ?? 0);
  while (reste.length) { let k = 0; reste.forEach((n, i) => { if (cout(n) < cout(reste[k])) k = i; });
    const [n] = reste.splice(k, 1); suite.push(n); vus[n.region] = (vus[n.region] ?? 0) + 1; vus[n.domaine] = (vus[n.domaine] ?? 0) + 1; }
  return suite; };
const news = alterner(toutes.filter(n => lundiDe(n.date_collecte) === lundi)); // la semaine en cours ; les autres sont dans les archives
const maj = Object.entries(D).filter(([k]) => !["valeurs", "fichiers", "dessins", "collecte", "libelles"].includes(k)).flatMap(([, v]) => v).map(x => x.maj_le).sort().at(-1);
const sobre = matchMedia("(prefers-reduced-motion:reduce)").matches;
const trait = (d, t = 22, e = 1.9) => `<svg width="${t}" height="${t}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${e}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const ICONES = {
  semaine: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 8.5h5v4H7zM15 8.5h2.5M15 12.5h2.5M7 16.3h10.5"/>',
  archives: '<rect x="3" y="4" width="18" height="5" rx="1.5"/><path d="M5 9v9.5A1.5 1.5 0 0 0 6.5 20h11a1.5 1.5 0 0 0 1.5-1.5V9M10 13h4"/>',
  socle: '<path d="m12 3 9 5-9 5-9-5zM3 12.5l9 5 9-5M3 17l9 5 9-5"/>',
  modeles: '<path d="m12 2.5 8.5 4.8v9.4L12 21.5l-8.5-4.8V7.3zM3.5 7.3 12 12l8.5-4.7M12 12v9.5"/>',
  agents: '<circle cx="12" cy="5" r="2.5"/><circle cx="5" cy="18" r="2.5"/><circle cx="19" cy="18" r="2.5"/><path d="M10.8 7.2 6.2 15.8M13.2 7.2l4.6 8.6M7.5 18h9"/>',
  monde: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 2.6 4.2 5.6 4.2 9S15 18.4 12 21c-3-2.6-4.2-5.6-4.2-9S9 5.6 12 3z"/>',
  test: '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="m8 9 1.5 1.5L12 8M8 15.5 9.5 17l2.5-2.5M15 9.5h2M15 16h2"/>',
  sources: '<path d="M4 5.5C4 4.1 5.1 3 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5zM4 20.5C4 21 5 21 6.5 21H20v-3M8.5 7.5h7"/>',
  biologie: '<path d="M7 2c0 7 10 6.5 10 13 0 3-1.5 5-3 7M17 2c0 7-10 6.5-10 13 0 3 1.5 5 3 7M8.3 6h7.4M8.3 17h7.4"/>',
  cybersecurite: '<path d="M12 2.5 20 5.5v6c0 5-3.4 8.4-8 10-4.6-1.6-8-5-8-10v-6zM9 12l2.2 2.2L15.5 10"/>',
  cryptographie: '<circle cx="7.5" cy="15.5" r="4.5"/><path d="M10.8 12.2 20 3M15.5 7.5l3 3M18 5l2.5 2.5"/>',
  calcul: '<rect x="6" y="6" width="12" height="12" rx="1.5"/><path d="M10 10h4v4h-4zM9 2.5V6M15 2.5V6M9 18v3.5M15 18v3.5M2.5 9H6M2.5 15H6M18 9h3.5M18 15h3.5"/>',
  tout: '<path d="M4 5h16v11H10l-4.5 4v-4H4zM8 9h8M8 12h5"/>' };
const photo = (g, alt = g.alt) => `<img src="${D.fichiers[g.fichier]}" alt="${ech(alt)}" loading="lazy" decoding="async" style="object-position:${g.cadrage ?? "50% 50%"}">`;
/* Chaque page s'inscrit dans PAGES : { html() → texte, pret(zone) facultatif }. Chaque détail dans DETAILS : fichier → x => html. */
const PAGES = {}, DETAILS = {}, MAISON = { nouvelles: "semaine", fiches: "socle", modeles: "modeles" };
const publies = f => D[f].filter(x => x.statut === "publie"), prevus = f => D[f].filter(x => x.statut === "prevu");
const nom = x => x.titre ?? x.nom ?? `${x.famille} ${x.version}`;
/* Éléments à venir : même dessin partout. Le titre de section est facultatif. */
const carteprevue = x => `<li><em>${dit("Planned")}</em><h3>${ech(nom(x))}</h3><p>${ech(x.prevu.contenu)}</p><p class="petit">${ech(x.prevu.source_envisagee)}. ${ech(x.prevu.frequence)}.</p></li>`;
const suite = (xs, titre = dit("Coming later")) => xs.length ? `<section class="suite"><h2>${ech(titre)}</h2><ul class="prevus">${xs.map(carteprevue).join("")}</ul></section>` : "";
const blocsPrevus = page => D.blocs.filter(b => b.page === page && b.statut === "prevu").sort((a, b) => a.ordre - b.ordre);
const ligneSources = (x, lies = []) => { const s = x.sources.map(s => `<a href="${ech(s.url)}" target="_blank" rel="noopener">${ech(s.titre)}</a>`).join(", ");
  return `<p class="petit">${x.sources.length > 1 ? dit("Sources: {0}.", s) : dit("Source: {0}.", s)}${lies.length ? `<br>${dit("Related: {0}.", lies.map(l => `<a href="#${l.id}">${ech(nom(l))}</a>`).join(", "))}` : ""}</p>`; };
const figure = c => c ? `<figure class="image2"><figcaption>${ech(c.titre)}</figcaption>${IMAGES[c.genre](c)}</figure>` : "";
/* Blocs communs à plusieurs pages : des cas datés, un tableau de comparaison (empilé sur petit écran) */
const BLOCS = {
  texte: c => c.paragraphes.map(p => `<p>${ech(p)}</p>`).join(""),
  cas: c => `<p>${ech(c.introduction)}</p><ul class="cas">${c.cas.map(x => `<li><p class="date">${jour(x.date)}</p><div><h3>${ech(x.titre)}</h3><p>${ech(x.texte)}</p></div></li>`).join("")}</ul>`,
  tableau: c => `<p>${ech(c.introduction)}</p><table class="compare"><thead><tr><td></td>${c.colonnes.map(k => `<th scope="col">${ech(k)}</th>`).join("")}</tr></thead>
    <tbody>${c.lignes.map(l => `<tr><th scope="row">${ech(l.nom)}</th>${l.valeurs.map((v, i) => `<td data-k="${ech(c.colonnes[i])}">${ech(v)}</td>`).join("")}</tr>`).join("")}</tbody></table>${c.note ? `<p>${ech(c.note)}</p>` : ""}`,
};
/* Schémas, affichés seulement dans un article ouvert */
const IMAGES = {
  etapes(c) { return `<ol class="etapes" aria-label="${ech(c.alt)}">${c.donnees.etapes.map(e => `<li><strong>${ech(e.nom)}</strong><span>${ech(e.detail)}</span></li>`).join("")}</ol>`; },
  carte_europe(c) {
    const f = D.valeurs["valeurs/fond-europe.json"], v = Object.fromEntries(D.valeurs[c.donnees.fichier_valeurs].map(l => [l.code, l]));
    const SEUILS = [15, 25, 35, 45], rang = p => SEUILS.filter(s => p >= s).length + 1;
    return `<div class="europe"><svg viewBox="0 0 ${f.largeur} ${f.hauteur}" role="img" aria-label="${ech(c.alt)}">${f.pays.map(p => { const l = v[p.code];
      return `<path d="${p.d}" fill="var(--${l ? "r" + rang(+l.part) : "vide"})"${l ? ` data-v="${pourcent(l.part)}" data-n="${ech(l.pays)}"` : ""}/>`; }).join("")}${c.donnees.etiquettes.map(k => { const [x, y] = f.pays.find(p => p.code === k.code).centre; return `<path d="M${x} ${y}L${k.x} ${k.y}" style="stroke:var(--ink);stroke-width:2;pointer-events:none"/>`; }).join("")}</svg>
      ${c.donnees.etiquettes.map(k => `<span class="etq" data-c="${k.x},${k.y}"><b>${pourcent(v[k.code].part)}</b>${ech(v[k.code].pays)}</span>`).join("")}
      <div class="legende">${[dit("Under 15%"), dit("15 to 25%"), dit("25 to 35%"), dit("35 to 45%"), dit("Over 45%")].map((t, i) => `<span><i style="background:var(--r${i + 1})"></i>${t}</span>`).join("")}<span><i style="background:var(--vide)"></i>${dit("No data")}</span></div></div>`;
  },
  piles(c) {
    const max = Math.max(...c.donnees.piles.map(p => p.valeur)), E = 20, H = Math.ceil(max) * E + 62;
    const piece = (y, e) => `<path d="M10 ${y}v${e}a90 24 0 0 0 180 0v${-e}" fill="var(--hi)" stroke="var(--ink)" stroke-width="2"/><ellipse cx="100" cy="${y}" rx="90" ry="24" fill="var(--hi)" stroke="var(--ink)" stroke-width="2"/>`;
    return `<div class="piles" role="img" aria-label="${ech(c.alt)}">${c.donnees.piles.map(p => { const n = Math.floor(p.valeur), reste = p.valeur - n, h = p.valeur * E + 54; let y = h - 28, s = "";
      for (let i = 0; i < n; i++) s += piece(y -= E, E); if (reste > .02) s += piece(y -= E * reste, E * reste);
      s += `<ellipse cx="100" cy="${y}" rx="66" ry="16" fill="none" stroke="var(--ink)" stroke-width="1.5" opacity=".55"/><text x="100" y="${y + 8}" text-anchor="middle" font-size="24" font-weight="800" fill="var(--ink)">$</text>`;
      return `<div><b>${ech(p.affiche)}</b><svg viewBox="0 0 200 ${h}">${s}</svg><strong>${ech(p.nom)}</strong>${ech(p.detail)}</div>`; }).join("")}</div><p class="unite">${ech(c.donnees.unite)}.</p>`;
  },
  aiguillage(c) {
    const d = c.donnees, n = d.sujets.length, pas = 100 / (n + 1), b = (y1, y2, h, f) => `<path d="M0 ${y1}C50 ${y1} 50 ${y2} 100 ${y2}V${y2 + h}C50 ${y2 + h} 50 ${y1 + h} 0 ${y1 + h}Z" fill="var(--${f})"/>`;
    return `<div class="voies" role="img" aria-label="${ech(c.alt)}"><div class="g"><div>${trait(ICONES.tout)}${ech(d.garde.entree)}</div>${d.sujets.map(s => `<div>${trait(ICONES[s.icone])}${ech(s.nom)}</div>`).join("")}</div>
      <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">${b(4, 4, 10, "hi")}${d.sujets.map((s, i) => b(pas * (i + 1) + 5.5, 40 + i * 10.5, 9, "r2")).join("")}</svg>
      <div class="d"><div>${ech(d.garde.sortie)}</div><div>${ech(d.renvoi.sortie)}</div></div></div><p class="note">${ech(d.note)}</p>`;
  } };
const pourcent = v => FR ? String(v).replace(".", ",") + "\u00a0%" : v + "%";
const europe = () => $$(".europe").forEach(z => { const s = $("svg", z), f = D.valeurs["valeurs/fond-europe.json"];
  const pose = () => $$(".etq", z).forEach(t => { const [x, y] = t.dataset.c.split(","), r = s.getBoundingClientRect(), o = z.getBoundingClientRect(), e = r.width / f.largeur; t.style.left = r.left - o.left + x * e + "px"; t.style.top = r.top - o.top + y * e + "px"; });
  new ResizeObserver(pose).observe(z);
  const b = document.createElement("span"); b.className = "bulle"; b.hidden = true; z.append(b);
  z.addEventListener("pointermove", e => { const p = e.target.closest?.("[data-v]"); b.hidden = !p; if (p) { const r = z.getBoundingClientRect(); b.textContent = dit("{0}: {1}", p.dataset.n, p.dataset.v); b.style.left = Math.min(Math.max(e.clientX - r.left, 80), r.width - 80) + "px"; b.style.top = e.clientY - r.top + "px"; } });
  z.addEventListener("pointerleave", () => b.hidden = true); });

