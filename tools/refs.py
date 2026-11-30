"""Referenz-Screenshots (Playwright-Aufnahmen) in WebP-Dateien für die Website umwandeln.

Aufruf: python3 tools/refs.py <ordner-mit-aufnahmen> [key …]
Ohne Angabe eines Schlüssels werden alle Referenzen neu erzeugt, sonst nur die genannten;
die Maße der übrigen bleiben in refs.json erhalten.
Erwartet je Referenz: <key>-d-hero.png (1440x900 @2x), <key>-m-hero.png (390x844 @3x),
<key>-d-full.png (1440 breit @1.5x), <key>-m-full.png (390 breit @2x).
Für die Referenz im Rampenlicht (BUEHNE) zusätzlich ein großes Bühnenbild und Detailaufnahmen
einzelner Bausteine: det-<name>.png → <key>-<name>.webp (Breite und Ausschnitt in DETAILS).
"""
import json
import sys
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
SRC = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent.parent / "src/assets/img/refs"
ALLE = ["fassadentrio", "rechnungsradar", "rubin", "ritz"]
KEYS = sys.argv[2:] or ALLE
BUEHNE = "fassadentrio"
# Name → (Zielbreite, Ausschnitt links/oben/rechts/unten als Anteil der Aufnahme)
DETAILS = {"galerie": (1400, None), "rechner": (1000, (.452, 0, 1, 1)), "sprache": (900, None), "anfrage": (900, None), "zeichnung": (900, None)}


def save(im, name, w, q=82, max_h=None):
    h = round(im.height * w / im.width)
    im2 = im.convert("RGB").resize((w, h), Image.LANCZOS)
    if max_h and h > max_h:
        im2 = im2.crop((0, 0, w, max_h))
    im2.save(OUT / name, "WEBP", quality=q, method=6)
    return im2.size


META = OUT / "refs.json"
meta = json.loads(META.read_text()) if META.exists() else {}
for k in KEYS:
    d_hero = Image.open(SRC / f"{k}-d-hero.png")
    m_hero = Image.open(SRC / f"{k}-m-hero.png")
    d_full = Image.open(SRC / f"{k}-d-full.png")
    m_full = Image.open(SRC / f"{k}-m-full.png")
    save(m_hero, f"{k}-mobile.webp", 600)
    long = save(d_full, f"{k}-long.webp", 1200, q=78, max_h=2400)
    save(d_full, f"{k}-long-sm.webp", 640, q=76, max_h=1280)
    full = save(d_full, f"{k}-full.webp", 1200, q=76, max_h=16000)
    mfull = save(m_full, f"{k}-mobile-full.webp", 520, q=76, max_h=16000)
    meta[k] = {"long_h": long[1], "full_h": full[1], "mobile_full_h": mfull[1]}
    if k == BUEHNE:
        meta[k]["stage"] = list(save(d_full, f"{k}-stage.webp", 1800, q=74, max_h=3600))
        meta[k]["details"] = {}
        for name, (w, box) in DETAILS.items():
            im = Image.open(SRC / f"det-{name}.png")
            if box:
                im = im.crop((round(box[0] * im.width), round(box[1] * im.height), round(box[2] * im.width), round(box[3] * im.height)))
            meta[k]["details"][name] = list(save(im, f"{k}-{name}.webp", min(w, im.width), q=80))
    print(k, meta[k])
META.write_text(json.dumps(meta, indent=1))
