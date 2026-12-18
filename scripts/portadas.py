"""Baja las portadas de data/portadas.txt a covers/ (250x250 JPEG; 500x500 para los 10 primeros).

data/portadas.txt: "Artista - Disco || url de la imagen || estado"
estado: OK (coincidencia automática clara), MANUAL (confirmada a mano),
DUDA (candidata sin confirmar: no se muestra), NO (sin portada).
Solo baja las de estado OK o MANUAL que todavía no están en covers/.
Correr después: python3 scripts/build.py
"""
import hashlib
import io
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).parent))
from build import DATA, key, split_entry  # noqa: E402

OUT = DATA.parent / "covers"
SIZE, BIG, TOP = 250, 500, 10


def main():
    OUT.mkdir(exist_ok=True)
    import json
    discos = json.load(open(DATA / "ranking.json", encoding="utf-8"))["discos"]
    top = {key(d["artista"], d["disco"]) for d in discos if d["rank"] <= TOP}
    ok = fail = 0
    for line in (DATA / "portadas.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or "||" not in line:
            continue
        parts = [x.strip() for x in line.split("||")]
        if len(parts) < 3 or parts[2] not in ("OK", "MANUAL") or not parts[1].startswith("https://"):
            continue
        artist, album, _ = split_entry(parts[0])
        dest = OUT / (hashlib.md5(key(artist, album).encode()).hexdigest()[:12] + ".jpg")
        size = BIG if key(artist, album) in top else SIZE
        if dest.exists() and Image.open(dest).size[0] >= size:
            continue
        url = parts[1].replace("/250x250-", f"/{size}x{size}-") if "dzcdn" in parts[1] else parts[1]
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "discos-2026"})
            raw = urllib.request.urlopen(req, timeout=20).read()
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            if im.size != (size, size):
                im = ImageOps.fit(im, (size, size), Image.LANCZOS)
            im.save(dest, "JPEG", quality=82, progressive=True)
            ok += 1
        except Exception as e:  # noqa: BLE001
            print("Error:", parts[0], e)
            fail += 1
        time.sleep(0.05)
    print(f"Bajadas {ok}, errores {fail}")


if __name__ == "__main__":
    main()
