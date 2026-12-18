"""Busca en Deezer la portada de cada disco del ranking y escribe data/portadas.txt.

Respeta las líneas ya marcadas como MANUAL (o cualquier línea ya existente, salvo con --todo).
Estados: OK = artista y título coinciden; DUDA = título parecido (no se muestra);
NO = sin resultado. Después: python3 scripts/portadas.py && python3 scripts/build.py
"""
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build import DATA, key, split_entry  # noqa: E402


def n(s):
    s = unicodedata.normalize("NFD", str(s))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"\(.*?\)|\[.*?\]", "", s)
    return re.sub(r"[^a-z0-9]", "", s)


def toks(s):
    s = unicodedata.normalize("NFD", str(s))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    parts = re.split(r"\s*(?:&|,| y | e | x | feat\.?|\+| and )\s*", s)
    return [re.sub(r"[^a-z0-9]", "", p) for p in parts if re.sub(r"[^a-z0-9]", "", p)]


def get(q):
    url = "https://api.deezer.com/search/album?limit=10&q=" + urllib.parse.quote(q)
    for i in range(4):
        try:
            d = json.load(urllib.request.urlopen(url, timeout=20))
            if "error" in d:
                time.sleep(2 + i * 2)
                continue
            return d.get("data", [])
        except Exception:  # noqa: BLE001
            time.sleep(2 + i * 2)
    return []


def buscar(item):
    artist, album = item
    a1 = re.split(r" & |, | y | e ", artist)[0]
    best = None
    for q in (f'artist:"{a1}" album:"{album}"', f"{a1} {album}"):
        for h in get(q):
            tt, ht = n(album), n(h["title"])
            at, ha = toks(artist), toks(h["artist"]["name"]) + [n(h["artist"]["name"])]
            t_ok = 2 if tt == ht else (1 if len(tt) > 3 and len(ht) > 3 and (tt.startswith(ht) or ht.startswith(tt)) else 0)
            a_ok = any(x in ha for x in at) or n(artist) == n(h["artist"]["name"]) or any(len(x) > 3 and x in n(artist) for x in ha)
            sc = t_ok * 2 + (2 if a_ok else 0)
            if not best or sc > best["sc"]:
                best = {"sc": sc, "t": t_ok, "a": a_ok, "cover": h.get("cover_medium") or "", "m": f'{h["artist"]["name"]} / {h["title"]}'}
        if best and best["t"] == 2 and best["a"]:
            break
    if not best:
        return "NO", "", ""
    if best["t"] == 2 and best["a"]:
        return "OK", best["cover"], best["m"]
    if best["t"] >= 1 and best["a"]:
        return "DUDA", best["cover"], best["m"]
    return "NO", best["cover"], best["m"]


def main():
    todo = "--todo" in sys.argv
    pf = DATA / "portadas.txt"
    prev = {}
    if pf.exists():
        for line in pf.read_text(encoding="utf-8").splitlines():
            if "||" in line and not line.startswith("#"):
                sp = split_entry(line.split("||")[0])
                prev[key(sp[0], sp[1])] = line
    discos = json.load(open(DATA / "ranking.json", encoding="utf-8"))["discos"]
    pend = [(d["artista"], d["disco"]) for d in discos
            if todo and not prev.get(key(d["artista"], d["disco"]), "").rstrip().endswith("MANUAL")
            or key(d["artista"], d["disco"]) not in prev]
    with ThreadPoolExecutor(6) as ex:
        res = dict(zip(pend, ex.map(buscar, pend)))
    out = ["# Artista - Disco || url de la portada || OK|DUDA|MANUAL|NO || coincidencia en Deezer (solo DUDA/NO)"]
    for d in discos:
        k = key(d["artista"], d["disco"])
        if (d["artista"], d["disco"]) in res:
            st, url, m = res[(d["artista"], d["disco"])]
            line = f'{d["artista"]} - {d["disco"]} || {url} || {st}' + (f" || {m}" if st != "OK" and m else "")
        else:
            line = prev[k]
        out.append(line)
    pf.write_text("\n".join(out) + "\n", encoding="utf-8")
    from collections import Counter
    print(Counter(line.split("||")[2].strip() for line in out[1:]))


if __name__ == "__main__":
    main()
