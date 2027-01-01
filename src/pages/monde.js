// AI around the world : un indicateur à la fois, sur une carte colorée, avec des cercles, en barres ou en points.
// Le champ « affichage » d'un indicateur porte ses seuils, son unité et ses phrases ; sans lui, ce sont ceux de l'usage de l'IA générative.
{
  const DEFAUT = { seuils: [10, 15, 25, 35], classes: [dit("Under 10%"), dit("10 to 15%"), dit("15 to 25%"), dit("25 to 35%"), dit("35% and over")], apres: "%", phrase: dit("of people aged 15 to 64 used generative AI."), ensemble: dit("economies"), colonne: dit("Share"),
    egalite: dit("It may be a regional average.") };
  const signe = s => s && FR && !s.startsWith(" ") ? "\u00a0" + s : s ?? ""; // en français, % et $ suivent le nombre, après une espace
  const nombre = (v, a) => { const n = (+v).toLocaleString(LOCALE, { maximumFractionDigits: a.decimales ?? 1, minimumFractionDigits: a.decimales ?? 0 });
    return FR ? n + signe(a.apres) + signe(a.avant) : (a.avant ?? "") + n + (a.apres ?? ""); };
  const ordinal = n => FR ? n + (n === 1 ? "er" : "e") : n + (["th", "st", "nd", "rd"][(n % 100 > 10 && n % 100 < 14) ? 0 : n % 10] || "th");
  const pct = v => +v < .01 ? dit("under {0}", pourcent("0.01")) : pourcent((+v).toFixed(+v >= 1 ? 1 : 2));
  const milliers = n => (+n).toLocaleString(LOCALE);
  let choix = "usage-ia-generative";

  PAGES.monde = { html: () => `<h1>${ech(par("pages", "monde").nom)}</h1>
<div class="choix" role="group" aria-label="${dit("Measure shown on the map")}">${publies("indicateurs").map(i => `<button class="bouton" data-i="${i.id}" aria-pressed="false">${ech(i.nom)}</button>`).join("")}</div>
<div id="vue"></div>
${suite(prevus("indicateurs"), dit("Other measures to come"))}`,
  pret(zone) {
    const boutons = $$(".choix button", zone);
    const montre = id => { choix = id; boutons.forEach(b => b.setAttribute("aria-pressed", b.dataset.i === id)); (FORMES[par("indicateurs", id).representation] ?? dessine)($("#vue", zone), par("indicateurs", id)); };
    boutons.forEach(b => b.onclick = () => montre(b.dataset.i));
    montre(choix);
  } };

  const entete = ind => `<h2>${ech(ind.question)}</h2>${ind.avertissement ? `<p class="avert">${ech(ind.avertissement)}</p>` : ""}`;
  const mesure = ind => `<details><summary>${dit("How this was measured")}</summary><dl>${[[dit("Definition"), "definition"], [dit("Population"), "population"], [dit("Period"), "periode"], [dit("Method"), "methode"], [dit("Coverage"), "couverture"], [dit("Limits"), "limites"]]
    .map(([t, k]) => `<dt>${t}</dt><dd>${ech(ind[k])}</dd>`).join("")}</dl></details>`;
  const texte = (ind, tableau) => `<div class="texte"><p>${ech(ind.commentaire)}</p>${mesure(ind)}
<details><summary>${dit("All the figures in a table")}</summary><div class="tableau"><table><caption>${ech(ind.nom)}, ${ech(ind.unite)}</caption>${tableau}</table></div></details>
${ligneSources(ind)}</div>`;

  /* Barres (une par zone, avec l'année de comparaison au-dessous) et points (un par pays, sur une règle de 0 à 100 %) */
  const FORMES = {
    barres(z, ind) {
      const a = ind.affichage, ls = D.valeurs[ind.fichier_valeurs], max = Math.max(...ls.flatMap(l => [+l.avant, +l.valeur]));
      const barre = (v, an, genre) => `<div class="barre-m ${genre}"><span>${an}</span><i><i style="width:${Math.max(v / max * 100, .4)}%"></i></i><b>${nombre(v, a)}</b></div>`;
      z.innerHTML = `${entete(ind)}<figure class="barres-m">${ls.map(l => `<div class="zone-m${l.genre === "monde" ? " monde-m" : ""}"><strong>${ech(l.nom)}</strong><div>${barre(l.valeur, a.annees[1], "apres")}${barre(l.avant, a.annees[0], "avant")}</div></div>`).join("")}</figure>
${texte(ind, `<thead><tr><th scope="col">${dit("Place")}</th><th scope="col">${a.annees[0]}</th><th scope="col">${a.annees[1]}</th></tr></thead><tbody>${ls.map(l => `<tr><th scope="row">${ech(l.nom)}</th><td>${nombre(l.avant, a)}</td><td>${nombre(l.valeur, a)}</td></tr>`).join("")}</tbody>`)}`;
    },
    points(z, ind) {
      const a = ind.affichage, ls = D.valeurs[ind.fichier_valeurs];
      z.innerHTML = `${entete(ind)}<figure class="points-m"><div class="regle" aria-hidden="true">${[0, 25, 50, 75, 100].map(v => `<span style="left:${v}%">${nombre(v, { ...a, decimales: 0 })}</span>`).join("")}</div>
  <ol>${ls.map(l => `<li${l.genre === "monde" ? ' class="monde-m"' : ""}><strong>${ech(l.pays)}</strong><span class="rail"><i style="left:${l.valeur}%"></i></span><b>${nombre(l.valeur, a)}</b></li>`).join("")}</ol></figure>
${texte(ind, `<thead><tr><th scope="col">${dit("Country")}</th><th scope="col">${ech(a.colonne)}</th></tr></thead><tbody>${ls.map(l => `<tr><th scope="row">${ech(l.pays)}</th><td>${nombre(l.valeur, a)}</td></tr>`).join("")}</tbody>`)}`;
    },
  };
  /* Fond d'Europe : les pays sans code reçoivent leur nom comme identifiant */
  const fondEurope = () => { const f = D.valeurs["valeurs/fond-europe.json"]; return { ...f, ue: [], pays: f.pays.map(p => ({ code: p.code || "x-" + p.nom, nom: p.nom, d: p.d, c: p.centre })) }; };

  function dessine(z, ind) {
    const a = ind.affichage ?? DEFAUT, seule = a.zone === "europe", lignes = D.valeurs[ind.fichier_valeurs], cercles = ind.representation === "cercles";
    const classe = v => a.seuils.filter(s => v >= s).length + 1;
    const f = seule ? fondEurope() : { ...D.valeurs["valeurs/fond-monde.json"] };
    if (!cercles) { const connus = new Set(f.pays.map(p => p.code)); f.pays = [...f.pays, ...lignes.filter(l => l.code !== "WLD" && !connus.has(l.code)).map(l => ({ code: l.code, nom: l.pays }))]; } // trop petits pour la carte : dans la liste seulement
    const val = Object.fromEntries(lignes.map(l => [l.code, l])), rangs = lignes.filter(l => l.code !== "WLD");
    const ue = new Set(f.ue), forme = Object.fromEntries(f.pays.map(p => [p.code, p]));
    const pays = [...f.pays].sort((a, b) => a.nom.localeCompare(b.nom));
    const ligne = c => val[cercles && ue.has(c) ? "EU27" : c];
    const etiquette = p => { const l = ligne(p.code); if (!l) return cercles ? dit("{0}: no separate figure", p.nom) : dit("{0}: no data", p.nom);
      return cercles ? dit("{0}: {1}", ue.has(p.code) ? dit("{0} (European Union)", p.nom) : p.nom, pct(l.part)) : dit("{0}: {1}", p.nom, nombre(l.valeur, a)); };
    const fond = p => cercles ? (ue.has(p.code) ? "r2" : "vide") : val[p.code] ? "r" + classe(+val[p.code].valeur) : "vide";
    const attrs = p => `data-c="${p.code}" role="button" tabindex="-1" aria-label="${ech(etiquette(p))}"`;
    // rayon proportionnel à la racine de la part : la surface suit la part
    const rayon = part => 80 * Math.sqrt(part / 70);
    const centre = l => l.code === "EU27" ? f.centre_ue : forme[l.code].c;
    const carte = f.pays.filter(p => p.d).map(p => `<path class="pays" d="${p.d}" fill="var(--${fond(p)})" ${attrs(p)}/>`).join("")
      // très petits pays, absents du tracé : un point
      + f.pays.filter(p => !p.d && p.c && (cercles || val[p.code])).map(p => `<circle class="point" cx="${p.c[0]}" cy="${p.c[1]}" r="${cercles ? 3 : 5}" fill="var(--${cercles ? "vide" : fond(p)})" ${attrs(p)}/>`).join("");
    const disques = cercles ? rangs.map(l => `<circle class="disque" cx="${centre(l)[0]}" cy="${centre(l)[1]}" r="${rayon(+l.part).toFixed(2)}" data-d="${l.code}"/>`).join("") : "";

    z.innerHTML = `${entete(ind)}
<figure class="monde">
  <svg class="globe" viewBox="0 0 ${f.largeur} ${f.hauteur}" role="group" aria-label="${dit("{0}: {1}. Use the arrow keys to move between countries and Enter to open one.", seule ? dit("Map of Europe") : dit("World map"), ech(ind.nom))}">${carte}<g class="marque-choix"></g><g>${disques}</g></svg>
  <div class="cle">${cercles
    ? `<span>${dit("Circle area follows the share")}</span><svg class="tailles" aria-hidden="true"></svg><span><i style="background:var(--r2)"></i>${dit("European Union, one circle")}</span>`
    : a.classes.map((t, i) => `<span><i style="background:var(--r${i + 1})"></i>${t}</span>`).join("") + `<span><i style="background:var(--vide)"></i>${dit("No data")}</span>`}</div>
  <span class="bulle" hidden></span>
</figure>
<div class="pied"><label>${dit("Find a country")} <select><option value="">${dit("Choose…")}</option>${pays.map(p => `<option value="${p.code}">${ech(p.nom)}</option>`).join("")}</select></label>
  <div class="fiche" aria-live="polite"></div></div>
${texte(ind, `
<thead><tr><th scope="col">${dit("Rank")}</th><th scope="col">${cercles ? dit("Destination") : dit("Country")}</th><th scope="col">${ech(a.colonne)}</th></tr></thead>
<tbody>${rangs.map(l => `<tr><td>${l.rang}</td><th scope="row">${ech(l.pays)}</th><td>${cercles ? pct(l.part) : nombre(l.valeur, a)}</td></tr>`).join("")}</tbody>`)}`;

    const svg = $(".globe", z), fiche = $(".fiche", z), liste = $("select", z), marque = $(".marque-choix", z);
    const elements = Object.fromEntries($$("[data-c]", svg).map(e => [e.dataset.c, e]));
    const ordre = pays.map(p => p.code).filter(c => elements[c]);
    let courant = ordre[0]; elements[courant].setAttribute("tabindex", "0");
    const entoure = c => (cercles && ue.has(c) ? f.ue : [c]).map(k => { const p = forme[k]; if (!p || !p.d && !p.c) return "";
      return p.d ? `<path d="${p.d}"/>` : `<circle cx="${p.c[0]}" cy="${p.c[1]}" r="8"/>`; }).join("");
    const ouvre = c => {
      const p = forme[c], l = ligne(c), membre = cercles && ue.has(c);
      let h = `<h3>${ech(p.nom)}</h3>`;
      if (!l) h += cercles ? `<p>${dit("No separate figure. Epoch AI does not show one for places that received less than 1,000 H100e, or that are not in its file.")}</p>` : `<p>${dit("No data for this place in the source.")}</p>`;
      else if (cercles) h += `${membre ? `<p>${dit("Part of the European Union, which has one figure for its 27 countries.")}</p>` : ""}<p class="chiffre">${pct(l.part)}</p>
        <p>${dit("of the computing power delivered since 2022. {0} of {1} destinations with a separate figure.", ordinal(+l.rang), rangs.length)}</p>
        <p class="petit">${dit("About {0} H100e, with a range from {1} to {2}.", milliers(l.h100e), milliers(l.bas), milliers(l.haut))}</p>`;
      else { const memes = rangs.filter(x => x.valeur === l.valeur).length - 1;
        h += `<p class="chiffre">${nombre(l.valeur, a)}</p><p>${ech(a.phrase)} ${dit("{0} of {1} {2}.", ordinal(+l.rang), rangs.length, ech(a.ensemble))}${a.reference ? " " + ech(a.reference) : val.WLD ? " " + dit("The world figure is {0}.", nombre(val.WLD.valeur, a)) : ""}</p>
        ${a.egalite && memes >= 4 ? `<p class="petit">${dit("{0} other countries have exactly this figure.", memes)} ${ech(a.egalite)}</p>` : ""}`; }
      fiche.innerHTML = h; marque.innerHTML = entoure(c); liste.value = c;
    };
    const foyer = c => { elements[courant].setAttribute("tabindex", "-1"); courant = c; elements[c].setAttribute("tabindex", "0"); elements[c].focus(); };
    const cible = e => { const d = e.target.closest("[data-c],[data-d]"); if (!d) return;
      return d.dataset.c ?? (d.dataset.d === "EU27" ? "BEL" : d.dataset.d); };
    // le cercle de l'UE s'ouvre sur l'ensemble, sans nommer un pays
    const ouvreUE = () => { ouvre("BEL"); const l = val.EU27;
      $("h3", fiche).textContent = l.pays; $("h3 + p", fiche).textContent = dit("One figure for its 27 countries."); liste.value = ""; };
    svg.addEventListener("click", e => { const c = cible(e); if (!c) return; e.target.dataset.d === "EU27" ? ouvreUE() : ouvre(c); });
    svg.addEventListener("keydown", e => {
      const c = e.target.dataset.c; if (!c) return;
      const pas = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
      if (pas) { e.preventDefault(); foyer(ordre[(ordre.indexOf(c) + pas + ordre.length) % ordre.length]); }
      else if (e.key === "Enter" || e.key === " ") { e.preventDefault(); ouvre(c); }
    });
    svg.addEventListener("focusin", e => { const c = e.target.dataset.c; if (c) marque.innerHTML = entoure(c); });
    liste.onchange = () => liste.value && ouvre(liste.value);

    const bulle = $(".bulle", z), cadre = $(".monde", z);
    svg.addEventListener("pointermove", e => { if (e.pointerType !== "mouse") return; const c = cible(e); bulle.hidden = !c; if (!c) return;
      const r = cadre.getBoundingClientRect(), d = e.target.dataset.d;
      bulle.textContent = d ? dit("{0}: {1}", val[d].pays, pct(val[d].part)) : etiquette(forme[c]);
      bulle.style.left = Math.min(Math.max(e.clientX - r.left, 120), r.width - 120) + "px"; bulle.style.top = e.clientY - r.top + "px"; });
    svg.addEventListener("pointerleave", () => bulle.hidden = true);

    if (cercles) { // légende des tailles, à la même échelle que la carte
      const leg = $(".tailles", z);
      new ResizeObserver(() => { const k = svg.getBoundingClientRect().width / f.largeur; if (!k) return;
        let x = 2, s = ""; const H = 2 * rayon(10) * k + 2;
        for (const v of [1, 5, 10]) { const r = rayon(v) * k, l = Math.max(2 * r, 34);
          s += `<circle cx="${x + l / 2}" cy="${H - r - 1}" r="${r}"/><text x="${x + l / 2}" y="${H + 17}">${pourcent(v)}</text>`; x += l + 12; }
        leg.setAttribute("width", x); leg.setAttribute("height", H + 22); leg.innerHTML = s; }).observe(svg);
    }
  }
}
