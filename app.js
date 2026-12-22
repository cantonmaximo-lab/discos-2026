"use strict";
{
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const norm = s => String(s ?? "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const safeUrl = u => /^https:\/\//.test(u) ? u : "#";
  const posTxt = (s, l) => s.pos ? s.pos + "° puesto" : (s.mencion ? "mención" : (l.tipo === "unranked" ? "sin orden" : "mención"));
  let COV = {};
  const PAISES = {GB:"Reino Unido",US:"Estados Unidos",AR:"Argentina",BO:"Bolivia",BR:"Brasil",CL:"Chile",CO:"Colombia",CR:"Costa Rica",CU:"Cuba",DO:"República Dominicana",EC:"Ecuador",ES:"España",GT:"Guatemala",HN:"Honduras",HT:"Haití",MX:"México",NI:"Nicaragua",PA:"Panamá",PE:"Perú",PR:"Puerto Rico",PT:"Portugal",PY:"Paraguay",SV:"El Salvador",UY:"Uruguay",VE:"Venezuela"};
  const paisTxt = d => (d.pais || "").split(",").filter(Boolean).map(c => PAISES[c] || c).join(" y ");
  const labTxt = d => [d.sello, paisTxt(d)].filter(Boolean).join(" · ");
  const key = d => d.artista + "|" + d.disco;
  const img = (d, lazy = true) => COV[key(d)]
    ? `<img src="${esc(COV[key(d)])}" alt="" ${lazy ? 'loading="lazy"' : ""}>`
    : `<span class="ph">${esc((d.disco || "?").trim().charAt(0).toUpperCase())}</span>`;

  function render(data) {
    const L = Object.fromEntries(data.listas.map(l => [l.id, l]));
    const D = data.discos;

    // bento: los tres primeros
    const t3 = D.slice(0, 3);
    const card = (d, i) => {
            return `<a class="c${i === 0 ? " top" : ""}" href="#d${i}">
        <span class="img">${img(d, false)}</span>
        <span class="tx"><span><span class="tag">#${esc(d.rank)} · ${esc(d.puntos)} puntos</span></span>
        <h3>${esc(d.artista)} - ${esc(d.disco)}</h3>
        <span class="by">${esc(d.listas)} listas${labTxt(d) ? " · " + esc(labTxt(d)) : ""}</span></span></a>`;
    };
    document.getElementById("bento").innerHTML = t3.map(card).join("");

    const q = document.getElementById("q"), qn = document.getElementById("qn"), rankEl = document.getElementById("rank");
    const P = new URLSearchParams(location.search);
    const pick = (v, ok, d) => ok.includes(v) ? v : d;
    const cuenta = {}; D.forEach(d => { (d.pais || "").split(",").filter(Boolean).forEach(c => { cuenta[c] = (cuenta[c] || 0) + 1; }); });
    const sel = document.getElementById("pais");
    Object.keys(cuenta).filter(c => PAISES[c]).sort((a, b) => PAISES[a].localeCompare(PAISES[b], "es")).forEach(c => { const o = document.createElement("option"); o.value = c.toLowerCase(); o.textContent = `${PAISES[c]} (${cuenta[c]})`; sel.appendChild(o); });
    const IBERO = new Set(Object.keys(PAISES).filter(c => c !== "GB" && c !== "US"));
    const lcuenta = {}; data.listas.forEach(l => { if (l.pais) lcuenta[l.pais] = (lcuenta[l.pais] || 0) + 1; });
    const lsel = document.getElementById("lpais");
    Object.keys(lcuenta).filter(c => PAISES[c]).sort((a, b) => PAISES[a].localeCompare(PAISES[b], "es")).forEach(c => { const o = document.createElement("option"); o.value = c.toLowerCase(); o.textContent = `${PAISES[c]} (${lcuenta[c]})`; lsel.appendChild(o); });
    const dv = (P.get("disco") || "").toLowerCase(), lv = (P.get("listas") || "").toLowerCase();
    const state = { disco: dv.length === 2 && cuenta[dv.toUpperCase()] ? dv : "todos",
      listas: lv === "ibero" || lv === "la" ? "ibero" : (lv.length === 2 && lcuenta[lv.toUpperCase()] ? lv : "todas") };
    const PASO = 25; let lim = PASO;
    q.value = (P.get("q") || "").slice(0, 100);
    document.querySelectorAll(".seg").forEach(g => g.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x.dataset.v === state[g.dataset.k]))));
    const syncSel = () => {
      const v = state.disco !== "todos" ? state.disco : ""; sel.value = v; sel.classList.toggle("on", !!v);
      const w = state.listas.length === 2 ? state.listas : ""; lsel.value = w; lsel.classList.toggle("on", !!w);
    };
    syncSel();
    let urlT;
    const syncUrl = () => { clearTimeout(urlT); urlT = setTimeout(() => {
      const u = new URLSearchParams();
      if (state.disco !== "todos") u.set("disco", state.disco);
      if (state.listas !== "todas") u.set("listas", state.listas);
      if (q.value.trim()) u.set("q", q.value.trim());
      const s = u.toString();
      history.replaceState(null, "", s ? "?" + s + location.hash : location.pathname + location.hash);
    }, 300); };
    const listaOk = l => state.listas === "todas" || (state.listas === "ibero" ? (l.origen === "AR" || l.origen === "LA" || IBERO.has(l.pais)) : l.pais === state.listas.toUpperCase());

    function view() {
      const rows = [];
      for (const d of D) {
        if (state.disco !== "todos" && !(d.pais || "").split(",").includes(state.disco.toUpperCase())) continue;
        const f = d.fuentes.filter(s => listaOk(L[s.lista]));
        if (!f.length) continue;
        rows.push({ ...d, fuentes: f, puntos: f.reduce((t, s) => t + s.pts, 0), listas: f.length, primeros: f.filter(s => s.pos === 1).length });
      }
      rows.sort((x, y) => y.puntos - x.puntos || y.listas - x.listas || y.primeros - x.primeros || norm(x.artista).localeCompare(norm(y.artista)));
      let r = 0;
      rows.forEach((d, i) => { const p = rows[i - 1]; if (!p || p.puntos !== d.puntos || p.listas !== d.listas || p.primeros !== d.primeros) r = i + 1; d.rank = r; });
      return rows;
    }

    function draw() {
      const rows = view(), max = rows.length ? rows[0].puntos : 1;
      rankEl.innerHTML = rows.map((d, i) => {
        const id = "x" + i;
        const src = d.fuentes.map(s => { const l = L[s.lista];
          return `<li><span class="pos">${esc(posTxt(s, l))}</span><span><a href="${esc(safeUrl(l.url))}" target="_blank" rel="noopener">${esc(l.medio)}</a> · ${esc(l.titulo)}</span><span class="p">+${esc(s.pts)}</span></li>`; }).join("");
        const hay = norm([d.disco, d.artista, d.sello, paisTxt(d), ...d.fuentes.map(s => L[s.lista].medio)].join(" "));
        return `<li class="row${d.rank === 1 ? " first" : ""}" id="d${i}" data-q="${esc(hay)}">
          <span class="rk">${esc(d.rank)}</span>
          <span class="cv">${img(d)}</span>
          <span class="t"><span class="al">${esc(d.disco)}</span><span class="ar">${esc(d.artista)}</span>${labTxt(d) ? `<span class="lab">${esc(labTxt(d))}</span>` : ""}</span>
          <span class="pts"><b>${esc(d.puntos)}<small>pts</small></b><span class="bar" style="--l:${(d.puntos / max).toFixed(3)}"><i></i></span><span>${esc(d.listas)} ${d.listas === 1 ? "lista" : "listas"}</span></span>
          <button class="tog" type="button" aria-expanded="false" aria-controls="${id}">Ver listas<span class="sr"> de ${esc(d.disco)}</span></button>
          <div class="det" id="${id}" hidden><ul>${src}</ul></div>
        </li>`;
      }).join("") + `<li class="empty" hidden>Ningún disco coincide con la búsqueda.</li>`;
      filter();
    }
    function filter() {
      const rows = [...rankEl.querySelectorAll(".row")], terms = norm(q.value).trim().split(/\s+/).filter(Boolean);
      let n = 0;
      for (const r of rows) { const ok = terms.every(t => r.dataset.q.includes(t)); r.classList.toggle("off", !ok); if (ok) n++; r.classList.toggle("cut", ok && !terms.length && n > lim); }
      rankEl.querySelector(".empty").hidden = n > 0;
      const resto = terms.length ? 0 : n - lim, mb = document.getElementById("more");
      mb.hidden = resto <= 0; if (resto > 0) mb.textContent = resto > PASO ? `Ver ${PASO} discos más (quedan ${resto})` : `Ver los ${resto} discos que faltan`;
      qn.textContent = `${n} ${n === 1 ? "disco" : "discos"}`;
    }
    q.addEventListener("input", () => { filter(); syncUrl(); });
    document.querySelectorAll(".seg").forEach(g => g.addEventListener("click", e => {
      const b = e.target.closest("button"); if (!b) return;
      g.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x === b)));
      state[g.dataset.k] = b.dataset.v; lim = PASO; syncSel(); draw(); syncUrl();
    }));
    [[sel, "disco"], [lsel, "listas"]].forEach(([s, k]) => s.addEventListener("change", () => {
      if (!s.value) return;
      state[k] = s.value; lim = PASO; syncSel();
      document.querySelectorAll(`.seg[data-k="${k}"] button`).forEach(x => x.setAttribute("aria-pressed", "false"));
      draw(); syncUrl();
    }));
    document.getElementById("more").addEventListener("click", () => {
      const first = rankEl.querySelector(".row.cut"); lim += PASO; filter();
      if (first) { const b = first.querySelector("button.tog"); if (b) b.focus({ preventScroll: true }); }
    });
    draw();

    document.getElementById("srcs").innerHTML = data.listas.slice()
      .sort((a, b) => a.region.localeCompare(b.region) || a.medio.localeCompare(b.medio))
      .map(l => `<li><a href="${esc(safeUrl(l.url))}" target="_blank" rel="noopener">${esc(l.medio)}</a> · ${esc(l.titulo)} · ${esc(l.region)} · ${esc(l.n)} discos${l.tipo === "unranked" ? ", sin orden" : ""}</li>`).join("");
    if (data.actualizado) document.getElementById("upd").textContent = "Actualizado el " + data.actualizado + ".";

    addEventListener("claude:export", e => e.detail.setRows("#rank", D.map(d => ({
      "#": d.rank, Disco: d.disco, Artista: d.artista, Sello: d.sello, País: paisTxt(d), Listas: d.listas, Puntos: d.puntos,
      Desglose: d.fuentes.map(s => `${L[s.lista].medio} ${posTxt(s, L[s.lista])} (+${s.pts})`).join("; ")
    }))));
  }

  document.getElementById("rank").addEventListener("click", e => {
    const btn = e.target.closest("button.tog"); if (!btn) return;
    const det = document.getElementById(btn.getAttribute("aria-controls")), open = det.hidden;
    det.hidden = !open; btn.setAttribute("aria-expanded", String(open)); btn.firstChild.textContent = open ? "Ocultar" : "Ver listas";
  });
  document.getElementById("goSearch").addEventListener("click", () => { const q = document.getElementById("q"); q.scrollIntoView({ block: "center" }); q.focus({ preventScroll: true }); });

  Promise.all([
    fetch("data/ranking.json", { cache: "no-cache" }).then(r => r.json()),
    fetch("data/portadas.json", { cache: "no-cache" }).then(r => r.json()).catch(() => ({}))
  ]).then(([data, cov]) => { COV = cov; render(data); }).catch(() => {
    document.getElementById("rank").innerHTML = '<li class="empty">No se pudo cargar el ranking.</li>';
  });
}
