#!/usr/bin/env python3
"""Basın kiti paketlerini (presskit/*.zip) üretir. Kaynaklar yerel depolardan okunur (salt okunur).

  python3 -I tools/presskit_zips.py ~/Developer/wash-guy ~/Developer/delivery-guy

Paketler:
  lumos-studios-logos.zip   logo (koyu/açık), amblem
  wash-guy-assets.zip       ikon (1024), sitedeki hikaye kareleri EN/TR (zaten herkese açık görseller)
  delivery-guy-assets.zip   ikon (1024), mağaza ekran görüntüleri EN/TR (JPG), feature graphic
"""
import io
import pathlib
import subprocess
import sys
import zipfile

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "presskit"
wg = pathlib.Path(sys.argv[1]).expanduser()
dg = pathlib.Path(sys.argv[2]).expanduser()
OUT.mkdir(exist_ok=True)


def jpg_bytes(path, quality=88):
    im = Image.open(path).convert("RGB")
    b = io.BytesIO()
    im.save(b, "JPEG", quality=quality, optimize=True)
    return b.getvalue()


def webp_to_jpg(path, quality=90):
    im = Image.open(path).convert("RGB")
    b = io.BytesIO()
    im.save(b, "JPEG", quality=quality, optimize=True)
    return b.getvalue()


def git_show(rev_path):
    return subprocess.run(["git", "-C", str(ROOT), "show", rev_path], capture_output=True, check=True).stdout


def write(name, files):
    p = OUT / name
    with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for arc, data in files:
            z.writestr(arc, data)
    print(name, round(p.stat().st_size / 1024), "KB,", len(files), "dosya")


# 1. Logolar
write("lumos-studios-logos.zip", [
    ("lumos-logo-dark.png", (ROOT / "assets/lumos-logo.png").read_bytes()),
    ("lumos-logo-white.png", git_show("d17f843:assets/lumos-logo-beyaz.png")),
    ("lumos-mark.png", git_show("d17f843:assets/lumos-amblem.png")),
])

# 2. Wash Guy: ikon + sitede zaten yayında olan hikaye kareleri
files = [("wash-guy-icon-1024.png", (wg / "Assets/_WashGuy/Sprites/AppIcon/AppIcon.png").read_bytes())]
for lang in ("en", "tr"):
    for key in ["01_hero", "02_sira", "03_kopuk", "04_durula", "05_para", "06_ekip"]:
        files.append((f"screenshots/{lang}/wash-guy-{key}.jpg", webp_to_jpg(ROOT / f"assets/shots/{lang}_{key}.webp")))
write("wash-guy-assets.zip", files)

# 3. Delivery Guy: ikon + mağaza ekran görüntüleri
files = [("delivery-guy-icon-1024.png", (dg / "Assets/_DeliveryGuy/Sprites/AppIcon.png").read_bytes())]
shots = dg / "docs/store/screenshots"
for lang in ("en", "tr"):
    for f in sorted((shots / lang).glob("0*.png")):
        files.append((f"screenshots/{lang}/delivery-guy-{f.stem}.jpg", jpg_bytes(f)))
files.append(("delivery-guy-feature-graphic.jpg", jpg_bytes(shots / "en/feature_graphic.png")))
write("delivery-guy-assets.zip", files)
