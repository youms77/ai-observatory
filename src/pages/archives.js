// My archive : les sujets gardés, semaine par semaine, avec un bouton pour supprimer
{
  const rangee = (n, choisie) => `<li><a class="vignette" href="#${n.id}" tabindex="-1" aria-hidden="true">${photo(n.images.grande, "")}</a>
    <div><h3><a href="#${n.id}">${ech(n.titre)}</a></h3><p class="date">${jour(n.date_evenement)}</p><p class="extrait">${ech(n.resume)}</p>
    <p class="actions">${choisie ? "" : boutonGarder(n.id)}<button class="retirer" data-retirer="${n.id}" aria-label="${dit("Remove: {0}", ech(n.titre))}">${trait('<path d="M4 7h16M9.5 7V4h5v3M6.5 7l1 13h9l1-13M10 11v5.5M14 11v5.5"/>', 20)}<span>${dit("Remove")}</span></button></p></div></li>`;
  const contenu = () => { const s = archives.semaines();
    return s.length ? s.map(x => `<section><h2>${dit("Week of {0}", jour(x.lundi))}</h2>${x.choisie ? "" : `<p class="petit">${dit("You didn’t choose any stories that week, so they were all saved.")}</p>`}<ul>${x.sujets.map(n => rangee(n, x.choisie)).join("")}</ul></section>`).join("")
      : `<p class="vide">${dit("Your archive is empty for now. Open {0} and keep the stories you want to find again.", `<a href="#semaine">${ech(par("pages", "semaine").nom)}</a>`)}</p>`; };
  PAGES.archives = { html: () => `<h1>${ech(par("pages", "archives").nom)}</h1><p class="chapeau">${dit("The stories you keep stay here. If a week goes by and you haven’t chosen any, all of that week’s stories are saved. Remove a story when you no longer need it.")}</p>
      <p class="petit">${dit("Your choices are saved in this browser, on this device.")}</p><div id="liste-archives">${contenu()}</div>`,
    dessine() { const z = $("#liste-archives"); if (z) z.innerHTML = contenu(); } };
}
