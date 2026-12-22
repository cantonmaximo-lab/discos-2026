"""Escribe en index.html una versión estática del ranking (top 25, top 3, listas y JSON-LD)
para buscadores, vistas previas y navegadores sin JavaScript. El script de la página la reemplaza al cargar.
Uso: python3 scripts/prerender.py  (build.py lo llama al final)."""
import json, re, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.metalista.org/"
N = 25

def esc(s): return html.escape(str(s if s is not None else ""), quote=True)
def safe(u): return u if str(u).startswith("https://") else "#"

def put(s, tag, content):
    pat = re.compile(r"(<!--%s-->).*?(<!--/%s-->)" % (tag, tag), re.S)
    assert pat.search(s), f"falta el marcador {tag} en index.html"
    return pat.sub(lambda m: m.group(1) + content + m.group(2), s, count=1)

PAISES = {"AR":"Argentina","BO":"Bolivia","BR":"Brasil","CL":"Chile","CO":"Colombia","CR":"Costa Rica","CU":"Cuba","DO":"República Dominicana","EC":"Ecuador","ES":"España","GT":"Guatemala","HN":"Honduras","HT":"Haití","MX":"México","NI":"Nicaragua","PA":"Panamá","PE":"Perú","PR":"Puerto Rico","PT":"Portugal","PY":"Paraguay","SV":"El Salvador","UY":"Uruguay","VE":"Venezuela"}
def lab(d):
    pais = " y ".join(PAISES.get(c, c) for c in (d.get("pais") or "").split(",") if c)
    return " · ".join(x for x in (d.get("sello"), pais) if x)

def pos_txt(f, l):
    if f.get("pos"): return f"{f['pos']}° puesto"
    if f.get("mencion"): return "mención"
    return "sin orden" if l["tipo"] == "unranked" else "mención"

def main():
    data = json.loads((ROOT / "data/ranking.json").read_text(encoding="utf-8"))
    try: cov = json.loads((ROOT / "data/portadas.json").read_text(encoding="utf-8"))
    except FileNotFoundError: cov = {}
    L = {l["id"]: l for l in data["listas"]}
    D = data["discos"]
    def img(d, lazy=True):
        c = cov.get(d["artista"] + "|" + d["disco"])
        if c: return f'<img src="{esc(c)}" alt=""{" loading=\"lazy\"" if lazy else ""}>'
        return f'<span class="ph">{esc((d["disco"] or "?").strip()[:1].upper())}</span>'

    cards = "".join(f'''<a class="c{" top" if i == 0 else ""}" href="#d{i}"><span class="img">{img(d, False)}</span><span class="tx"><span><span class="tag">#{esc(d["rank"])} · {esc(d["puntos"])} puntos</span></span><h3>{esc(d["artista"])} - {esc(d["disco"])}</h3><span class="by">{esc(d["listas"])} listas{" · " + esc(lab(d)) if lab(d) else ""}</span></span></a>''' for i, d in enumerate(D[:3]))

    mx = D[0]["puntos"] if D else 1
    rows = []
    for i, d in enumerate(D[:N]):
        src = "".join(f'<li><span class="pos">{esc(pos_txt(f, L[f["lista"]]))}</span><span><a href="{esc(safe(L[f["lista"]]["url"]))}" target="_blank" rel="noopener">{esc(L[f["lista"]]["medio"])}</a> · {esc(L[f["lista"]]["titulo"])}</span><span class="p">+{esc(f["pts"])}</span></li>' for f in d["fuentes"])
        rows.append(f'''<li class="row{" first" if d["rank"] == 1 else ""}" id="d{i}"><span class="rk">{esc(d["rank"])}</span><span class="cv">{img(d)}</span><span class="t"><span class="al">{esc(d["disco"])}</span><span class="ar">{esc(d["artista"])}</span>{f'<span class="lab">{esc(lab(d))}</span>' if lab(d) else ""}</span><span class="pts"><b>{esc(d["puntos"])}<small>pts</small></b><span class="bar" style="--l:{d["puntos"] / mx:.3f}"><i></i></span><span>{esc(d["listas"])} {"lista" if d["listas"] == 1 else "listas"}</span></span><details class="det-ns"><summary>Ver listas</summary><ul>{src}</ul></details></li>''')

    srcs = "".join(f'<li><a href="{esc(safe(l["url"]))}" target="_blank" rel="noopener">{esc(l["medio"])}</a> · {esc(l["titulo"])} · {esc(l["region"])} · {esc(l["n"])} discos{", sin orden" if l["tipo"] == "unranked" else ""}</li>'
                   for l in sorted(data["listas"], key=lambda l: (l["region"], l["medio"])))

    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": SITE + "#web", "url": SITE, "name": "Metalista 2026", "inLanguage": "es",
         "description": "Los discos iberoamericanos que aparecen en las listas de fin de año de la crítica, sumados en un solo ranking.",
         "publisher": [{"@type": "Organization", "name": n} for n in ("Revista Urbe", "Revista Soja", "Lúcuma", "Ruido Criollo")]},
        {"@type": "ItemList", "name": "Metalista 2026: los discos iberoamericanos del año según la crítica",
         "url": SITE, "numberOfItems": len(D), "itemListOrder": "https://schema.org/ItemListOrderDescending",
         "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "MusicAlbum", "name": d["disco"],
             "byArtist": {"@type": "MusicGroup", "name": d["artista"]},
             **({"recordLabel": {"@type": "Organization", "name": d["sello"]}} if d.get("sello") else {}),
             **({"image": SITE + cov[d["artista"] + "|" + d["disco"]]} if d["artista"] + "|" + d["disco"] in cov else {})}}
             for i, d in enumerate(D[:N])]}]}
    ld_txt = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>"

    p = ROOT / "index.html"
    s = p.read_text(encoding="utf-8")
    s = put(s, "pre3", cards)
    s = put(s, "pre", "".join(rows))
    s = put(s, "srcs", srcs)
    s = put(s, "upd", f"Actualizado el {esc(data.get('actualizado', ''))}." if data.get("actualizado") else "")
    s = put(s, "ld", ld_txt)
    p.write_text(s, encoding="utf-8")

    # sitemap con la fecha de actualización
    d, m, y = (data.get("actualizado") or "01/01/2026").split("/")
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n  <url><loc>{SITE}</loc><lastmod>{y}-{m}-{d}</lastmod><changefreq>daily</changefreq></url>\n</urlset>\n', encoding="utf-8")
    print(f"prerender: top {min(N, len(D))}, {len(data['listas'])} listas")

if __name__ == "__main__":
    main()
