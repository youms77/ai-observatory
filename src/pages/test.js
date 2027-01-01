// My quiz : dix questions tirées au sort, l'explication après la réponse, la note à la fin.
// Les questions manquées reviennent après quelques jours, puis quelques semaines. Tout reste dans le navigateur du visiteur.
{
  const TIRAGE = 10, DELAIS = [3, 21]; // nombre de questions par quiz ; jours avant le retour d'une question manquée, puis avant sa seconde vérification
  const NOTES_GARDEES = 20;
  const qs = publies("test"), blocs = () => D.blocs.filter(b => b.page === "test" && b.statut === "publie").sort((a, b) => a.ordre - b.ordre);
  const aujourdhui = () => new Date().toLocaleDateString("en-CA");
  const dans = n => { const d = new Date(); d.setDate(d.getDate() + n); return d.toLocaleDateString("en-CA"); };
  const date = v => typeof v === "string" && /^\d{4}-\d{2}-\d{2}$/.test(v);
  const noteValable = n => n && Number.isInteger(n.note) && Number.isInteger(n.sur) && n.sur > 0 && n.note >= 0 && n.note <= n.sur && date(n.date);

  /* suivi = { manquees: { identifiant: { etape, revient } }, notes: [{ note, sur, date }] } */
  let memoire = null; // prend le relais si le navigateur refuse d'enregistrer
  const json = t => { try { return JSON.parse(t ?? "null"); } catch { return null; } };
  const lire = () => { const v = json(garde.lire("quiz-suivi") ?? memoire), ancienne = json(garde.lire("quiz")); // « quiz » : la seule note gardée par la première version du site
    return { manquees: Object.fromEntries(Object.entries(v?.manquees ?? {}).filter(([id, m]) => qs.some(q => q.id === id) && date(m?.revient) && [0, 1].includes(m.etape))),
      notes: (Array.isArray(v?.notes) ? v.notes : [ancienne]).filter(noteValable).slice(-NOTES_GARDEES) }; };
  const ecrire = s => garde.ecrire("quiz-suivi", memoire = JSON.stringify(s));
  const noter = (id, juste) => { const s = lire(), m = s.manquees[id];
    if (!juste) s.manquees[id] = { etape: 0, revient: dans(DELAIS[0]) };
    else if (m && m.revient <= aujourdhui()) { if (m.etape === 0) s.manquees[id] = { etape: 1, revient: dans(DELAIS[1]) }; else delete s.manquees[id]; }
    ecrire(s); };
  const melange = xs => { const t = [...xs]; for (let i = t.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [t[i], t[j]] = [t[j], t[i]]; } return t; };
  /* D'abord les questions dont la date est venue, puis les autres au hasard ; celles qui attendent leur date ne servent qu'à compléter. */
  const tirer = () => { const m = lire().manquees, dues = q => m[q.id] && m[q.id].revient <= aujourdhui();
    return [...melange(qs.filter(dues)), ...melange(qs.filter(q => !m[q.id])), ...melange(qs.filter(q => m[q.id] && !dues(q)))].slice(0, TIRAGE); };

  const rappels = () => { const m = Object.entries(lire().manquees).sort((a, b) => a[1].revient.localeCompare(b[1].revient)), dues = m.filter(([, x]) => x.revient <= aujourdhui()).length;
    if (!m.length) return `<p>${dit("No question is waiting for you at the moment.")}</p>`;
    return `<p>${m.length === 1 ? dit("One question is on your list.") : dit("{0} questions are on your list.", m.length)} ${dues === m.length ? dit("Ready for your next quiz.") : dues ? dit("{0} ready for your next quiz.", dues) : dit("The next one comes back on {0}.", jour(m[0][1].revient))}</p>
      <ul class="rappels">${m.map(([id, x]) => `<li><span>${ech(par("test", id).enonce)}</span><span>${x.revient <= aujourdhui() ? dit("Ready now") : jour(x.revient, false)}</span></li>`).join("")}</ul>`; };
  const courbe = () => { const ns = lire().notes; if (!ns.length) return `<p>${dit("Your first score will appear here when you finish a quiz.")}</p>`;
    const L = 640, H = 220, g = 50, x = i => ns.length === 1 ? (L + g) / 2 : g + 12 + i * (L - g - 36) / (ns.length - 1), y = n => 16 + (1 - n.note / n.sur) * (H - 40);
    return `<svg class="courbe" viewBox="0 0 ${L} ${H}" role="img" aria-label="${dit("Share of right answers in each finished quiz, {0} in all. The table below has the same figures.", ns.length)}">
      ${[0, .5, 1].map(v => { const h = 16 + (1 - v) * (H - 40); return `<path d="M${g} ${h}H${L}" class="grille"/><text x="${g - 10}" y="${h + 5}">${pourcent(v * 100)}</text>`; }).join("")}
      ${ns.length > 1 ? `<path class="ligne" d="M${ns.map((n, i) => `${x(i)} ${y(n)}`).join("L")}"/>` : ""}${ns.map((n, i) => `<circle cx="${x(i)}" cy="${y(n)}" r="6"/>`).join("")}</svg>
      <table><thead><tr><th scope="col">${dit("Date")}</th><th scope="col">${dit("Score")}</th></tr></thead><tbody>${[...ns].reverse().map(n => `<tr><td>${jour(n.date)}</td><td>${dit("{0} out of {1}", n.note, n.sur)}</td></tr>`).join("")}</tbody></table>`; };
  const ouvertes = c => `<p>${ech(c.introduction)}</p>${c.questions.map((q, i) => { const f = par("fiches", q.fiche_liee);
    return `<div class="ouverte"><label for="ouverte-${i}">${ech(q.enonce)}</label><textarea id="ouverte-${i}" rows="4"></textarea>
      <button class="bouton" aria-expanded="false" aria-controls="modele-${i}">${dit("Show a model answer")}</button><div id="modele-${i}" class="modele" hidden><p>${ech(q.reponse)}</p><p><a href="#${f.id}">${ech(f.titre)}</a></p></div></div>`; }).join("")}`;
  const VIVANTS = { "rappels-espaces": rappels, "suivi-des-progres": courbe };
  const section = b => b.genre === "etapes" ? `<section class="essai"><h2>${ech(b.titre)}</h2>${b.contenu.introduction ? `<p>${ech(b.contenu.introduction)}</p>` : ""}<ol>${b.contenu.etapes.map(e => `<li>${ech(e)}</li>`).join("")}</ol></section>`
    : b.genre === "questions" ? `<section class="essai"><h2>${ech(b.titre)}</h2>${ouvertes(b.contenu)}</section>`
    : VIVANTS[b.id] ? `<section class="essai"><h2>${ech(b.titre)}</h2>${b.contenu.paragraphes.map(p => `<p>${ech(p)}</p>`).join("")}<div class="vivant" data-bloc="${b.id}"></div></section>` : "";

  PAGES.test = {
    html: () => `<h1>${ech(par("pages", "test").nom)}</h1><section class="quiz" aria-live="polite"></section>
      ${blocs().map(section).join("")}
      ${suite(blocsPrevus("test"))}`,
    pret(zone) {
      const vivants = () => $$(".vivant", zone).forEach(v => v.innerHTML = VIVANTS[v.dataset.bloc]());
      vivants();
      $$(".ouverte .bouton", zone).forEach(b => b.onclick = () => { const m = b.nextElementSibling; m.hidden = !m.hidden; b.setAttribute("aria-expanded", !m.hidden); b.textContent = m.hidden ? dit("Show a model answer") : dit("Hide the model answer"); });
      const z = $(".quiz", zone); let i = 0, note = 0, serie = [], ratees = [];
      if (!qs.length) return z.remove();
      const question = () => { const q = serie[i], f = par("fiches", q.fiche_liee);
        z.innerHTML = `<p class="rang">${dit("Question {0} of {1}", i + 1, serie.length)}</p><h2 tabindex="-1">${ech(q.enonce)}</h2>
          <div class="choix">${q.choix.map((c, k) => `<button data-k="${k}">${ech(c)}</button>`).join("")}</div><div class="suite-q"></div>`;
        $(".choix", z).onclick = e => { const b = e.target.closest("button"); if (!b || b.disabled) return; const k = +b.dataset.k, juste = k === q.bonne_reponse; note += juste; if (!juste) ratees.push(q);
          noter(q.id, juste); vivants();
          $$(".choix button", z).forEach((x, n) => { x.disabled = true; if (n === q.bonne_reponse) x.className = "bon"; else if (n === k) x.className = "faux"; });
          $(".suite-q", z).innerHTML = `<p><strong>${juste ? dit("That’s right.") : dit("Not quite.")}</strong> ${ech(q.explication)} <a href="#${f.id}">${ech(f.titre)}</a></p><button class="bouton">${i + 1 < serie.length ? dit("Next question") : dit("See my score")}</button>`;
          $(".bouton", z).onclick = () => { i++; i < serie.length ? (question(), $("h2", z).focus()) : fin(); }; $(".bouton", z).focus(); }; };
      const fin = () => { const s = lire(); s.notes = [...s.notes, { note, sur: serie.length, date: aujourdhui() }].slice(-NOTES_GARDEES); ecrire(s); vivants();
        z.innerHTML = `<h2 tabindex="-1">${dit("You got {0} out of {1}", note, serie.length)}</h2><p>${ratees.length ? dit("These pages explain the questions you missed.") : dit("You have these pages down.")}</p>
          <ul>${[...new Set((ratees.length ? ratees : serie).map(q => q.fiche_liee))].map(f => `<li><a href="#${f}">${ech(par("fiches", f).titre)}</a></li>`).join("")}</ul><button class="bouton">${dit("Start again")}</button>`;
        $(".bouton", z).onclick = () => { debut(); $("h2", z).focus(); }; $("h2", z).focus(); };
      const debut = () => { i = note = 0; ratees = []; serie = tirer(); question(); };
      const derniere = lire().notes.at(-1); debut();
      if (derniere) $(".rang", z).insertAdjacentHTML("beforeend", dit(". Your last score was {0} out of {1}, on {2}.", derniere.note, derniere.sur, jour(derniere.date)));
    } };
}
