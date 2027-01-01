// This week : carrousel, carte cachée, un paragraphe par nouveauté
const vue = (n, copie) => { const g = n.images.grande; return `<div class="vue"${copie ? ' aria-hidden="true" inert' : ` role="group" aria-label="${ech(n.titre)}"`}>
  <img src="${D.fichiers[g.fichier]}" alt="${ech(g.alt)}" style="object-position:${g.cadrage ?? "50% 50%"}">
  <a href="#${n.id}"><span class="rub">${ech(par("domaines", n.domaine).nom)}</span><strong>${ech(n.titre)}</strong></a></div>`; };
PAGES.semaine = { html: () => `<h1>${dit("What’s new in AI for the week of {0}", jour(lundi))}</h1>
<section class="une" aria-roledescription="${dit("carousel")}" aria-label="${dit("This week’s headlines")}"><div class="piste">${news.map(n => vue(n)).join("")}${vue(news[0], true)}</div>
  <div class="cmd"><div class="traits">${news.map((n, i) => `<button data-i="${i}" aria-label="${ech(n.titre)}"><i></i></button>`).join("")}</div>
  <button class="icone" id="avant" aria-label="${dit("Previous headline")}">${trait('<path d="m14.5 5-7 7 7 7"/>', 22, 2.4)}</button><button class="icone" id="apres" aria-label="${dit("Next headline")}">${trait('<path d="m9.5 5 7 7-7 7"/>', 22, 2.4)}</button></div></section>
<div class="ouvre"><button class="bouton" id="voir" aria-expanded="false" aria-controls="plan">${trait(ICONES.agents)}<span>${dit("See where this news fits in AI")}</span></button>
  <section class="plan" id="plan" hidden><h2>${dit("This week’s news across the fields of AI")}</h2><div id="reseau"></div></section></div>
${news.map(n => `<article class="sujet"><h2><a href="#${n.id}">${ech(n.titre)}</a></h2><p class="date">${jour(n.date_evenement)}</p>
  <a class="photo" href="#${n.id}" tabindex="-1" aria-hidden="true">${photo(n.images.seconde)}</a>
  <p class="resume">${ech(n.resume)} <a href="#${n.id}" aria-label="${dit("Read more: {0}", ech(n.titre))}">${dit("Read more")}</a></p>${boutonGarder(n.id)}</article>`).join("")}
${suite([...prevus("nouvelles"), ...blocsPrevus("semaine")])}`, pret() {
/* Carrousel : il avance tant que la souris est posée dessus */
{
  const une = $(".une"), piste = $(".piste"), N = news.length; let i = 0, minuterie;
  const place = (anime = true) => { piste.style.transition = anime && !sobre ? "" : "none"; piste.style.transform = `translateX(${-100 * i}%)`;
    $$(".traits button").forEach((b, k) => k === i % N ? b.setAttribute("aria-current", "true") : b.removeAttribute("aria-current"));
    $$(".vue:not([aria-hidden])").forEach((v, k) => v.inert = k !== i % N); };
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
  $(".traits").onclick = e => { const b = e.target.closest("button"); if (b) va(+b.dataset.i); };
  une.onkeydown = e => { if (e.key === "ArrowRight") va(i % N + 1); if (e.key === "ArrowLeft") va(i % N - 1); };
  let x0; une.addEventListener("touchstart", e => { x0 = e.touches[0].clientX; }, { passive: true });
  une.addEventListener("touchend", e => { const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 45) va(i % N + (dx < 0 ? 1 : -1)); });
  place(false);
}

const plan = $("#plan"), dessine = carteIA($("#reseau"), { photos: id => news.filter(n => n.domaine === id) });
$("#voir").onclick = e => { const b = e.currentTarget, o = plan.hidden; plan.hidden = !o; b.setAttribute("aria-expanded", o); $("span", b).textContent = o ? dit("Hide this view") : dit("See where this news fits in AI");
  if (o) { dessine(); plan.scrollIntoView({ block: "nearest", behavior: sobre ? "auto" : "smooth" }); } };
} };
DETAILS.nouvelles = n => `<div class="haut">${photo(n.images.grande)}</div><div class="corps"><h2>${ech(n.titre)}</h2><p class="date">${jour(n.date_evenement)}</p><p>${ech(n.article[0])}</p>${figure(n.images.schema)}<p>${ech(n.article[1])}</p>
  ${ligneSources(n, [...n.fiches_liees.map(i => par("fiches", i)), ...n.modeles_lies.map(i => par("modeles", i))])}${boutonGarder(n.id)}</div>`;
