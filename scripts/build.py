#!/usr/bin/env python3
"""Lee data/listas/*.txt, suma puntos y escribe data/ranking.json.

Formato de cada lista:
  # medio: ...   # titulo: ...   # region: ...   # url: ...   # tipo: ranked|unranked
  N. Artista - Disco || Sello (sello opcional)        (ranked)
  Artista - Disco || Sello                            (unranked)
"""
import json, re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# Cada aparición suma una base de 3 puntos; el puesto agrega un bono.
BASE = 3
MENCION = 2  # mención de honor: menos que aparecer en la lista

def puntos_ranked(pos):
    if pos == 1: return BASE + 5
    if pos <= 5: return BASE + 3
    if pos <= 10: return BASE + 1
    return BASE

def puntos_unranked(n):
    return BASE + 1 if n <= 25 else BASE

def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", s)          # quita (Vol. I y II), (Deluxe)...
    s = re.sub(r"\s*(&|\+|\by\b|\band\b|\bx\b|\bvs\.?\b|,)\s*", " y ", s)
    s = re.sub(r"[^\w\s]", "", s)
    return re.sub(r"\s+", " ", s).strip()

def key(artist, album):
    return norm(artist) + "|" + norm(album)

def split_entry(text):
    sello = ""
    if "||" in text:
        text, sello = [t.strip() for t in text.split("||", 1)]
    # separador artista - disco: el primer " - " (o " – ")
    m = re.split(r"\s+[-–]\s+", text, maxsplit=1)
    if len(m) != 2:
        sys.exit(f"No puedo separar artista y disco: {text!r}")
    return m[0].strip(), m[1].strip(), sello

def load_alias():
    alias = {}
    p = DATA / "alias.txt"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                a, b = [t.strip() for t in line.split("=>")]
                alias[key(*split_entry(a)[:2])] = split_entry(b)[:2]
    return alias

def load_generos_fuente():
    g = {}
    p = DATA / "generos-fuente.txt"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                a, genero = [t.strip() for t in line.split("||")]
                artist, album, _ = split_entry(a)
                g[key(artist, album)] = genero
    return g

def load_meta():
    """data/discos.txt: 'Artista - Disco || género || sello' para completar lo que las listas no dicen."""
    meta = {}
    p = DATA / "discos.txt"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                parts = [t.strip() for t in line.split("||")]
                artist, album, _ = split_entry(parts[0])
                meta[key(artist, album)] = {"genero": parts[1] if len(parts) > 1 else "",
                                            "sello": parts[2] if len(parts) > 2 else ""}
    return meta

def is_shouty(s):
    letters = [c for c in s if c.isalpha()]
    return letters and sum(c.isupper() for c in letters) / len(letters) > 0.8

def pick_name(variants):
    """La grafía más repetida, prefiriendo las que no están todas en mayúsculas ni en Title Case forzado."""
    from collections import Counter
    def score(v):
        words = [w for w in v.split() if w[:1].isalpha()]
        forced_title = len(words) > 3 and all(w[0].isupper() for w in words)
        return (not is_shouty(v), not forced_title, c[v])
    c = Counter(variants)
    return max(c, key=score)

def main():
    alias, meta, gfuente = load_alias(), load_meta(), load_generos_fuente()
    listas, discos = [], {}
    for f in sorted((DATA / "listas").glob("*.txt")):
        head, items, menc = {}, [], False
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line: continue
            if line.lower().startswith("# menciones"):
                menc = True; continue  # lo que sigue son menciones de honor: 1 punto, no cuentan para el largo
            if line.startswith("#"):
                k, _, v = line[1:].partition(":"); head[k.strip()] = v.strip(); continue
            m = re.match(r"^(\d+)[\.\)]\s+(.*)$", line)
            pos, text = (int(m.group(1)), m.group(2)) if m else (None, line)
            items.append((None if menc else pos, *split_entry(text), menc))
        tipo = head.get("tipo", "ranked")
        genero_lista = head.get("genero", "")
        lista = {"id": f.stem, "medio": head.get("medio", f.stem), "titulo": head.get("titulo", ""),
                 "region": head.get("region", ""), "url": head.get("url", ""), "tipo": tipo, "origen": head.get("origen", ""), "pais": head.get("pais", ""), "n": int(head["total"]) if head.get("total","").isdigit() else sum(1 for it in items if not it[-1])}
        listas.append(lista)
        for pos, artist, album, sello, es_mencion in items:
            k = key(artist, album)
            if k in alias:
                artist, album = alias[k]; k = key(artist, album)
            # en una lista sin orden, un disco con número explícito (p. ej. el destacado como 1°) suma como puesto
            # en una lista con orden, un disco sin número (mención de honor) suma como "cualquier otra cosa": 1 punto
            if es_mencion: pts = MENCION
            elif pos: pts = puntos_ranked(pos)
            elif tipo == "ranked": pts = MENCION
            else: pts = puntos_unranked(lista["n"])
            if any(f["lista"] == lista["id"] for f in discos.get(k, {}).get("fuentes", [])):
                continue  # el mismo disco repetido dentro de una lista cuenta una vez
            d = discos.setdefault(k, {"artista": artist, "disco": album, "sello": "", "genero": "", "fuentes": []})
            d.setdefault("_a", []).append(artist); d.setdefault("_d", []).append(album)
            if sello and not d["sello"]: d["sello"] = sello
            if genero_lista and not d["genero"]: d["genero"] = genero_lista
            fuente = {"lista": lista["id"], "pos": pos, "pts": pts}
            if es_mencion or (tipo == "ranked" and not pos): fuente["mencion"] = True
            d["fuentes"].append(fuente)
    origen = {}
    of = DATA / "origen.txt"
    if of.exists():
        for line in of.read_text(encoding="utf-8").splitlines():
            if "||" in line and not line.startswith("#"):
                a, _, o = line.partition("||"); origen[norm(a.strip())] = o.strip()
    pais = {}
    pf_pais = DATA / "pais.txt"
    if pf_pais.exists():
        for line in pf_pais.read_text(encoding="utf-8").splitlines():
            if "||" in line and not line.startswith("#"):
                a, _, c = line.partition("||"); c = c.split("||")[0].strip()
                cs = [x.strip() for x in c.split(",")]
                if cs and all(re.fullmatch(r"[A-Z]{2}", x) for x in cs): pais[norm(a.strip())] = cs
    sin_origen = []
    for k, d in discos.items():
        d["artista"], d["disco"] = pick_name(d.pop("_a")), pick_name(d.pop("_d"))
        d["origen"] = origen.get(norm(d["artista"]), "")
        if not d["origen"]: sin_origen.append(d["artista"]); d["origen"] = "?"
        ps = ([d["origen"]] if d["origen"] in ("AR", "ES", "PT") else []) + pais.get(norm(d["artista"]), [])
        d["pais"] = ",".join(dict.fromkeys(ps))
        if k in gfuente: d["genero"] = gfuente[k]
        if k in meta:
            d["genero"] = meta[k]["genero"] or d["genero"]
            d["sello"] = meta[k]["sello"] or d["sello"]
        d["puntos"] = sum(s["pts"] for s in d["fuentes"])
        d["listas"] = len(d["fuentes"])
        d["primeros"] = sum(1 for s in d["fuentes"] if s["pos"] == 1)
        d["fuentes"].sort(key=lambda s: (-s["pts"], s["pos"] or 999))
    # Solo entran discos de Latinoamérica, España y Portugal; X = resto del mundo
    fuera = [d for d in discos.values() if d["origen"] == "X"]
    discos = {k: d for k, d in discos.items() if d["origen"] != "X"}
    print(f"Fuera del ranking por origen: {len(fuera)} discos")
    dudas = sorted({d["artista"] for d in discos.values() if d["origen"] == "?"})
    if dudas: print("Origen dudoso (entran hasta confirmar):", "; ".join(dudas))
    ranking = sorted(discos.values(), key=lambda d: (-d["puntos"], -d["listas"], -d["primeros"], norm(d["artista"])))
    rank = 0
    for i, d in enumerate(ranking):
        prev = ranking[i - 1] if i else None
        if not prev or (prev["puntos"], prev["listas"], prev["primeros"]) != (d["puntos"], d["listas"], d["primeros"]):
            rank = i + 1
        d["rank"] = rank
    if sin_origen: print("Sin origen en data/origen.txt:", "; ".join(sorted(set(sin_origen))))
    import datetime
    # Portadas: data/portadas.txt ("Artista - Disco || url || OK|DUDA|MANUAL|NO"), imágenes en covers/
    import hashlib
    pf = DATA / "portadas.txt"
    portadas = {}
    if pf.exists():
        for line in pf.read_text(encoding="utf-8").splitlines():
            if line.startswith("#") or "||" not in line: continue
            parts = [x.strip() for x in line.split("||")]
            sp = split_entry(parts[0])
            if sp and len(parts) >= 3: portadas[key(sp[0], sp[1])] = parts[2]
    sin_portada, cov = [], {}
    for d in ranking:
        k = key(d["artista"], d["disco"])
        f = "covers/" + hashlib.md5(k.encode()).hexdigest()[:12] + ".jpg"
        if portadas.get(k) in ("OK", "MANUAL") and (DATA.parent / f).exists(): cov[d["artista"] + "|" + d["disco"]] = f
        else: sin_portada.append(d["artista"] + " - " + d["disco"])
    print(f"Sin portada: {len(sin_portada)} discos")
    # la página lee data/portadas.json: {"Artista|Disco": "covers/xxx.jpg"}
    (DATA / "portadas.json").write_text(json.dumps(cov, ensure_ascii=False), encoding="utf-8")
    for d in ranking: d.pop("genero", None)  # Max (18/12): no mostrar género
    out = {"actualizado": datetime.date.today().strftime("%d/%m/%Y"), "listas": listas, "discos": ranking}
    (DATA / "ranking.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(listas)} listas, {len(ranking)} discos")
    for d in ranking[:25]:
        print(d["rank"], d["puntos"], d["listas"], d["artista"], "—", d["disco"])

if __name__ == "__main__":
    main()
    # versión estática del ranking dentro de index.html (SEO, vistas previas) + sitemap.xml
    import subprocess, sys
    subprocess.run([sys.executable, str(ROOT / "scripts" / "prerender.py")], check=True)
