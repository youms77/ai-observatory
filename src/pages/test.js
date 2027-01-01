// My quiz : une question à la fois, l'explication après la réponse, la note à la fin
{
  const qs = publies("test"), bloc = D.blocs.find(b => b.page === "test" && b.genre === "etapes" && b.statut === "publie");
  PAGES.test = {
    html: () => `<h1>My quiz</h1><section class="quiz" aria-live="polite"></section>
      ${bloc ? `<section class="essai"><h2>${ech(bloc.titre)}</h2>${bloc.contenu.introduction ? `<p>${ech(bloc.contenu.introduction)}</p>` : ""}<ol>${bloc.contenu.etapes.map(e => `<li>${ech(e)}</li>`).join("")}</ol></section>` : ""}
      ${suite(blocsPrevus("test"))}`,
    pret(zone) {
      const z = $(".quiz", zone); let i = 0, note = 0;
      const dernier = () => { const v = JSON.parse(garde.lire("quiz") ?? "null"); return v && v.sur === qs.length ? v : null; };
      const question = () => { const q = qs[i], f = par("fiches", q.fiche_liee);
        z.innerHTML = `<p class="rang">Question ${i + 1} of ${qs.length}</p><h2 tabindex="-1">${ech(q.enonce)}</h2>
          <div class="choix">${q.choix.map((c, k) => `<button data-k="${k}">${ech(c)}</button>`).join("")}</div><div class="suite-q"></div>`;
        $(".choix", z).onclick = e => { const b = e.target.closest("button"); if (!b || b.disabled) return; const k = +b.dataset.k, juste = k === q.bonne_reponse; note += juste;
          $$(".choix button", z).forEach((x, n) => { x.disabled = true; if (n === q.bonne_reponse) x.className = "bon"; else if (n === k) x.className = "faux"; });
          $(".suite-q", z).innerHTML = `<p><strong>${juste ? "That’s right." : "Not quite."}</strong> ${ech(q.explication)} <a href="#${f.id}">${ech(f.titre)}</a></p><button class="bouton">${i + 1 < qs.length ? "Next question" : "See my score"}</button>`;
          $(".bouton", z).onclick = () => { i++; i < qs.length ? (question(), $("h2", z).focus()) : fin(); }; $(".bouton", z).focus(); }; };
      const fin = () => { garde.ecrire("quiz", JSON.stringify({ note, sur: qs.length, date: new Date().toLocaleDateString("en-CA") }));
        z.innerHTML = `<h2 tabindex="-1">You got ${note} out of ${qs.length}</h2><p>${note === qs.length ? "You have these pages down." : "The pages below are worth another look if a question caught you out."}</p>
          <ul>${[...new Set(qs.map(q => q.fiche_liee))].map(f => `<li><a href="#${f}">${ech(par("fiches", f).titre)}</a></li>`).join("")}</ul><button class="bouton">Start again</button>`;
        $(".bouton", z).onclick = () => { i = note = 0; question(); $("h2", z).focus(); }; $("h2", z).focus(); };
      if (!qs.length) return z.remove();
      let v = null; try { v = dernier(); } catch { /* valeur illisible : on l'ignore */ }
      question(); if (v) $(".rang", z).insertAdjacentHTML("beforeend", `. Your last score was ${+v.note} out of ${+v.sur}, on ${jour(v.date)}.`);
    } };
}
