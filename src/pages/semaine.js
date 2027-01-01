// This week : carrousel, carte cachée, un paragraphe par nouveauté. Au-delà de PLEIN nouveautés, une ligne par sujet, deux filtres et des pages de PLEIN sujets.
{
const PLEIN = 10, chargee = news.length > PLEIN;
const REGIONS = { afrique: dit("Africa"), chine: dit("China"), inde: dit("India"), asie: dit("Rest of Asia"), "moyen-orient": dit("Middle East"), "amerique-latine": dit("Latin America"), oceanie: dit("Oceania"), europe: dit("Europe"), "amerique-du-nord": dit("North America"), monde: dit("Worldwide") };
/* Seules la première photo du carrousel et ses voisines sont chargées ; les autres attendent leur tour. */
const vue = (n, i, copie) => { const g = n.images.grande; return `<div class="vue"${copie ? ' aria-hidden="true" inert' : ` role="group" aria-label="${ech(n.titre)}"`}>
  <img ${i && !copie ? "data-" : ""}src="${D.fichiers[g.fichier]}" alt="${ech(g.alt)}" style="object-position:${g.cadrage ?? "50% 50%"}">
  <a href="#${n.id}"><span class="rub">${ech(par("domaines", n.domaine).nom)}</span><strong>${ech(n.titre)}</strong></a></div>`; };
const sujet = n => `<article class="sujet" data-sujet="${n.id}"><h2><a href="#${n.id}">${ech(n.titre)}</a></h2><p class="date">${jour(n.date_evenement)}</p>
  <a class="photo" href="#${n.id}" tabindex="-1" aria-hidden="true">${photo(n.images.seconde)}</a>
  <p class="resume">${ech(n.resume)} <a href="#${n.id}" aria-label="${dit("Read more: {0}", ech(n.titre))}">${dit("Read more")}</a></p>${boutonGarder(n.id)}</article>`;
const choix = (id, libelle, tout, options) => `<label for="${id}">${libelle}<select id="${id}"><option value="">${tout}</option>${options.map(([v, t, k]) => `<option value="${v}">${ech(t)} (${k})</option>`).join("")}</select></label>`;
const compte = (cle, v) => news.filter(n => n[cle] === v).length;
PAGES.semaine = { html: () => `<h1>${dit("What’s new in AI for the week of {0}", jour(lundi))}</h1>
<section class="une" aria-roledescription="${dit("carousel")}" aria-label="${dit("This week’s headlines")}"><div class="piste">${news.map((n, i) => vue(n, i)).join("")}${vue(news[0], 0, true)}</div>
  <div class="cmd">${chargee ? `<div class="rang"><span></span><i><b></b></i></div>` : `<div class="traits">${news.map((n, i) => `<button data-i="${i}" aria-label="${ech(n.titre)}"><i></i></button>`).join("")}</div>`}
  <button class="icone" id="avant" aria-label="${dit("Previous headline")}">${trait('<path d="m14.5 5-7 7 7 7"/>', 22, 2.4)}</button><button class="icone" id="apres" aria-label="${dit("Next headline")}">${trait('<path d="m9.5 5 7 7-7 7"/>', 22, 2.4)}</button></div></section>
<div class="ouvre"><button class="bouton" id="voir" aria-expanded="false" aria-controls="plan">${trait(ICONES.agents)}<span>${dit("See where this news fits in AI")}</span></button>
  <section class="plan" id="plan" hidden><h2>${dit("This week’s news across the fields of AI")}</h2><div id="reseau"></div></section></div>
${chargee ? `<form class="filtres">${choix("f-region", dit("Region"), dit("All regions"), Object.entries(REGIONS).map(([v, t]) => [v, t, compte("region", v)]).filter(x => x[2]))}
  ${choix("f-domaine", dit("Field"), dit("All fields"), D.domaines.map(d => [d.id, d.nom, compte("domaine", d.id)]).filter(x => x[2]))}<p role="status"></p></form>` : ""}
<div id="sujets"${chargee ? ' class="serre"' : ""}>${news.map(sujet).join("")}</div>${chargee ? `<nav class="pages" aria-label="${dit("Pages of stories")}"></nav>` : ""}
${suite([...prevus("nouvelles"), ...blocsPrevus("semaine")])}`, pret() {
/* Carrousel : il avance tant que la souris est posée dessus */
{
  const une = $(".une"), piste = $(".piste"), N = news.length, vues = $$(".vue:not([aria-hidden])"); let i = 0, minuterie;
  const charge = k => { const g = $("img[data-src]", vues[(k + N) % N]); if (g) { g.src = g.dataset.src; g.removeAttribute("data-src"); } };
  const place = (anime = true) => { const k = i % N; [k, k + 1, k - 1].forEach(charge); piste.style.transition = anime && !sobre ? "" : "none"; piste.style.transform = `translateX(${-100 * i}%)`;
    if (chargee) { $(".rang span").textContent = dit("{0} of {1}", k + 1, N); $(".rang b").style.width = `${100 * (k + 1) / N}%`; }
    $$(".traits button").forEach((b, j) => j === k ? b.setAttribute("aria-current", "true") : b.removeAttribute("aria-current"));
    vues.forEach((v, j) => v.inert = j !== k); };
  const va = k => { if (i >= N) { i = 0; place(false); piste.offsetWidth; } if (k < 0) { i = N; place(false); piste.offsetWidth; k = N - 1; } i = k; place(); };
  piste.addEventListener("transitionend", e => { if (e.target === piste && i >= N) { i = 0; place(false); } });
  const arrete = () => { clearTimeout(minuterie); une.classList.remove("avance"); };
  const avance = ms => { clearTimeout(minuterie); if (sobre) return; une.style.setProperty("--duree", ms + "ms"); une.classList.remove("avance"); une.offsetWidth; une.classList.add("avance");
    minuterie = setTimeout(() => { va(i % N + 1); avance(3600); }, ms); };
  une.addEventListener("pointerenter", e => e.pointerType === "mouse" && avance(1100));
  une.addEventListener("pointerleave", arrete);
  $(".cmd").addEventListener("pointerenter", arrete);
  $(".cmd").addEventListener("pointerleave", e => e.pointerType === "mouse" && une.matches(":hover") && avance(2200));
  $("#apres").onclick = () => va(i % N + 1); $("#avant").onclick = () => va(i % N - 1);
  if (!chargee) $(".traits").onclick = e => { const b = e.target.closest("button"); if (b) va(+b.dataset.i); };
  une.onkeydown = e => { if (e.key === "ArrowRight") va(i % N + 1); if (e.key === "ArrowLeft") va(i % N - 1); };
  let x0; une.addEventListener("touchstart", e => { x0 = e.touches[0].clientX; }, { passive: true });
  une.addEventListener("touchend", e => { const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 45) va(i % N + (dx < 0 ? 1 : -1)); });
  place(false);
}
/* Semaine chargée : deux filtres, puis une page de PLEIN sujets à la fois */
let page = 1; const pages = $(".pages"), region = $("#f-region"), domaine = $("#f-domaine");
const liste = () => { const ok = news.filter(n => (!region.value || n.region === region.value) && (!domaine.value || n.domaine === domaine.value)), N = Math.ceil(ok.length / PLEIN), debut = (page - 1) * PLEIN, vus = new Set(ok.slice(debut, debut + PLEIN).map(n => n.id));
  $$("[data-sujet]").forEach(a => a.hidden = !vus.has(a.dataset.sujet)); pages.hidden = N < 2;
  const bouton = (p, texte, attributs) => `<button data-page="${p}" ${attributs}>${texte}</button>`;
  pages.innerHTML = bouton(page - 1, dit("Previous"), `class="pas"${page === 1 ? " disabled" : ""}`)
    + `<ol>${Array.from({ length: N }, (_, k) => `<li>${bouton(k + 1, k + 1, `aria-label="${dit("Page {0} of {1}", k + 1, N)}"${k + 1 === page ? ' aria-current="page"' : ""}`)}</li>`).join("")}</ol>`
    + bouton(page + 1, dit("Next"), `class="pas"${page >= N ? " disabled" : ""}`);
  $(".filtres [role=status]").textContent = !ok.length ? dit("No story matches both choices.") : N > 1 ? dit("Stories {0} to {1} of {2}", debut + 1, debut + vus.size, ok.length) : ok.length > 1 ? dit("{0} stories", ok.length) : dit("1 story"); };
const enHaut = () => $(".filtres").scrollIntoView({ block: "start", behavior: sobre ? "auto" : "smooth" });
if (chargee) {
  region.onchange = domaine.onchange = () => { page = 1; liste(); };
  $(".filtres").onsubmit = e => e.preventDefault();
  pages.onclick = e => { const b = e.target.closest("button"); if (!b) return; page = +b.dataset.page; liste(); $("[data-sujet]:not([hidden]) h2 a").focus({ preventScroll: true }); enHaut(); };
  liste();
}
const plan = $("#plan"), dessine = carteIA($("#reseau"), { photos: id => news.filter(n => n.domaine === id),
  auGroupe: chargee && (id => { region.value = ""; domaine.value = id; page = 1; liste(); enHaut(); domaine.focus({ preventScroll: true }); }) });
$("#voir").onclick = e => { const b = e.currentTarget, o = plan.hidden; plan.hidden = !o; b.setAttribute("aria-expanded", o); $("span", b).textContent = o ? dit("Hide this view") : dit("See where this news fits in AI");
  if (o) { dessine(); plan.scrollIntoView({ block: "nearest", behavior: sobre ? "auto" : "smooth" }); } };
} };
}
DETAILS.nouvelles = n => `<div class="haut">${photo(n.images.grande)}</div><div class="corps"><h2>${ech(n.titre)}</h2><p class="date">${jour(n.date_evenement)}</p><p>${ech(n.article[0])}</p>${figure(n.images.schema)}<p>${ech(n.article[1])}</p>
  ${ligneSources(n, [...n.fiches_liees.map(i => par("fiches", i)), ...n.modeles_lies.map(i => par("modeles", i))])}${boutonGarder(n.id)}</div>`;
