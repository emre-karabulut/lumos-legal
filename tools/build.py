#!/usr/bin/env python3
"""playlumos.com üreticisi: _src/ şablonlarından EN ve TR statik sayfaları yazar.

Kaynak sayfalarda her metin `<span lang="tr">..</span><span lang="en">..</span>` çifti olarak durur.
Üretici her dil için yalnız o dilin metnini bırakır, meta etiketlerini, hreflang'ı, JSON-LD'yi ve
sitemap.xml'i yazar. İngilizce sayfalar mevcut adreslerde kalır (mağazalara girilmiş bağlantılar bozulmaz),
Türkçe sayfalar /tr/ altına gider.

Çalıştır:  python3 -I tools/build.py        (repo kökünden; çıktı repoya yazılır, commit edilir)
Gizlilik sayfaları (washguy/privacy.html, deliveryguy/privacy.html) çift dilli kalır, üretilmez.
"""
import datetime
import hashlib
import json
import pathlib
import importlib.util
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_src"
SITE = "https://playlumos.com"
APP_STORE_ID = "6805503670"
APP_STORE_URL = f"https://apps.apple.com/app/id{APP_STORE_ID}"
DELIVERY_NAME = {"en": "Delivery Guy: Courier Rush", "tr": "Delivery Guy: Kurye Oyunu"}
TODAY = datetime.date.today().isoformat()

# --- Sayfalar: kaynak dosya, her dildeki adres, her dildeki meta ------------------------------------
PAGES = {
    "home": {
        "src": "index.html",
        "url": {"en": "/", "tr": "/tr/"},
        "og_type": "website",
        "title": {
            "en": "Lumos Studios — Small Mobile Games, Big Smiles",
            "tr": "Lumos Studios — Küçük Mobil Oyunlar, Büyük Keyif",
        },
        "description": {
            "en": "Independent mobile game studio from Türkiye making warm, simple, one-handed games: Delivery Guy: Courier Rush and Wash Guy (car wash game).",
            "tr": "Türkiye'den bağımsız mobil oyun stüdyosu. Tek elle oynanan, sıcak ve sade oyunlar: Delivery Guy: Kurye Oyunu ve Wash Guy (oto yıkama oyunu).",
        },
        "og_title": {"en": "Lumos Studios — Small games, big smiles", "tr": "Lumos Studios — Küçük oyunlar, büyük keyif"},
        "og_description": {
            "en": "Download Delivery Guy: Courier Rush for free on the App Store and discover Wash Guy.",
            "tr": "Delivery Guy: Kurye Oyunu’nu App Store’dan ücretsiz indir, Wash Guy’ı keşfet.",
        },
        "og_image_alt": {
            "en": "Lumos Studios: Small games, big smiles. Delivery Guy and Wash Guy icons.",
            "tr": "Lumos Studios: Küçük oyunlar, büyük keyif. Delivery Guy ve Wash Guy ikonları.",
        },
    },
    "support": {
        "src": "destek.html",
        "url": {"en": "/destek.html", "tr": "/tr/destek.html"},
        "og_type": "website",
        "title": {"en": "Support and FAQ — Lumos Studios", "tr": "Destek ve Sık Sorulanlar — Lumos Studios"},
        "description": {
            "en": "Get help with Delivery Guy: Courier Rush and Wash Guy. Write to destek@playlumos.com and read the answers to common questions.",
            "tr": "Delivery Guy: Kurye Oyunu ve Wash Guy için yardım al. destek@playlumos.com adresine yaz, sık sorulan soruların yanıtlarını oku.",
        },
        "og_title": {"en": "Support and FAQ — Lumos Studios", "tr": "Destek ve Sık Sorulanlar — Lumos Studios"},
        "og_description": {
            "en": "Get help with Delivery Guy: Courier Rush and Wash Guy.",
            "tr": "Delivery Guy: Kurye Oyunu ve Wash Guy için yardım al.",
        },
        "og_image_alt": {"en": "Lumos Studios support", "tr": "Lumos Studios destek"},
    },
    "presskit": {
        "src": "presskit.html",
        "url": {"en": "/presskit/", "tr": "/tr/presskit/"},
        "og_type": "website",
        "title": {"en": "Press Kit — Lumos Studios", "tr": "Basın Kiti — Lumos Studios"},
        "description": {
            "en": "Press kit for Lumos Studios, maker of Delivery Guy: Courier Rush and Wash Guy: fact sheet, descriptions, logos, icons and screenshots to download.",
            "tr": "Delivery Guy: Kurye Oyunu ve Wash Guy'ın yapımcısı Lumos Studios basın kiti: künye, tanıtım metinleri, logolar, ikonlar ve indirilebilir ekran görüntüleri.",
        },
        "og_title": {"en": "Press Kit — Lumos Studios", "tr": "Basın Kiti — Lumos Studios"},
        "og_description": {
            "en": "Fact sheet, logos, icons and screenshots for Delivery Guy: Courier Rush and Wash Guy.",
            "tr": "Delivery Guy: Kurye Oyunu ve Wash Guy için künye, logolar, ikonlar ve ekran görüntüleri.",
        },
        "og_image_alt": {"en": "Lumos Studios press kit", "tr": "Lumos Studios basın kiti"},
    },
    "washguy": {
        "src": "washguy.html",
        "url": {"en": "/washguy/", "tr": "/tr/washguy/"},
        "og_type": "website",
        "title": {
            "en": "Wash Guy — Car Wash Game for iOS & Android | Lumos Studios",
            "tr": "Wash Guy — iOS ve Android Oto Yıkama Oyunu | Lumos Studios",
        },
        "description": {
            "en": "Wash Guy is a one-finger car wash game coming to iOS and Android. Scrub muddy cars until they shine, collect cash, hire workers and grow a car wash chain.",
            "tr": "Wash Guy, iOS ve Android'e geliyor: tek parmakla oynanan bir oto yıkama oyunu. Çamurlu arabaları parlat, nakdi topla, işçi tut ve yıkama zincirini büyüt.",
        },
        "og_title": {"en": "Wash Guy — the car wash game", "tr": "Wash Guy — oto yıkama oyunu"},
        "og_description": {
            "en": "Scrub muddy cars until they shine, collect cash and grow a car wash chain. Coming soon to iOS and Android.",
            "tr": "Çamurlu arabaları parlat, nakdi topla, yıkama zincirini büyüt. Yakında iOS ve Android'de.",
        },
        "og_image_alt": {"en": "Wash Guy and Delivery Guy icons by Lumos Studios", "tr": "Lumos Studios'tan Wash Guy ve Delivery Guy ikonları"},
    },
    "deliveryguy": {
        "src": "deliveryguy.html",
        "url": {"en": "/deliveryguy/", "tr": "/tr/deliveryguy/"},
        "og_type": "website",
        "title": {
            "en": "Delivery Guy: Courier Rush | Lumos Studios",
            "tr": "Delivery Guy: Kurye Oyunu | Lumos Studios",
        },
        "description": {
            "en": "Download Delivery Guy: Courier Rush for free on the App Store. Deliver parcels across five Turkish cities and grow your own courier company.",
            "tr": "Delivery Guy: Kurye Oyunu’nu App Store’dan ücretsiz indir. Antalya’dan İstanbul’a beş şehirde teslimat yap, kendi kurye şirketini büyüt.",
        },
        "og_title": DELIVERY_NAME,
        "og_description": {
            "en": "Deliver parcels across five Turkish cities and grow your courier company. Free on the App Store.",
            "tr": "Beş Türk şehrinde koli teslim et, kurye şirketini büyüt. App Store’dan ücretsiz indir.",
        },
        "og_image_alt": {"en": "Delivery Guy and Wash Guy icons by Lumos Studios", "tr": "Lumos Studios'tan Delivery Guy ve Wash Guy ikonları"},
    },
}

# Dile göre sabit metinler
UI = {
    "en": {"locale": "en_US", "other": "tr", "other_label": "TR", "lang_aria": "Türkçe", "nav_label": "Main", "prev": "Previous", "next": "Next"},
    "tr": {"locale": "tr_TR", "other": "en", "other_label": "EN", "lang_aria": "English", "nav_label": "Ana menü", "prev": "Önceki", "next": "Sonraki"},
}

# Hikaye şeridi kareleri ve alt metinleri
GAMES = {
    "washguy": {
        "warm": False,
        "shots": ["01_hero", "02_sira", "03_kopuk", "04_durula", "05_para", "06_ekip"],
        "alt": {
            "01_hero": {"en": "Wash Guy: a busy car wash with muddy cars waiting at every bay", "tr": "Wash Guy: her peronda çamurlu arabanın beklediği işlek bir oto yıkama"},
            "02_sira": {"en": "Wash Guy: a queue of muddy cars lined up at the car wash", "tr": "Wash Guy: oto yıkamada sıra bekleyen çamurlu arabalar"},
            "03_kopuk": {"en": "Wash Guy: covering a car in foam at the wash bay", "tr": "Wash Guy: yıkama peronunda arabayı köpüğe boğmak"},
            "04_durula": {"en": "Wash Guy: rinsing the foam off a car until it shines", "tr": "Wash Guy: arabayı parlayana kadar durulamak"},
            "05_para": {"en": "Wash Guy: a shiny car and stacks of cash next to the bay", "tr": "Wash Guy: parlayan araba ve peronun yanında nakit desteleri"},
            "06_ekip": {"en": "Wash Guy: your crew of washers and vacuum workers at the lounge", "tr": "Wash Guy: yıkayıcı ve vakumcu işçilerden oluşan ekibin"},
        },
    },
    "deliveryguy": {
        "warm": True,
        "shots": ["dg_01_teslimat", "dg_02_gece", "dg_03_yagmur", "dg_04_market", "dg_05_filo", "dg_06_sehirler"],
        "alt": {
            "dg_01_teslimat": {"en": "Delivery Guy — a courier delivering parcels in a pickup truck", "tr": "Delivery Guy — kamyonetiyle koli teslim eden kurye"},
            "dg_02_gece": {"en": "Delivery Guy — night deliveries through the city", "tr": "Delivery Guy — şehirde gece teslimatları"},
            "dg_03_yagmur": {"en": "Delivery Guy — delivering parcels in the rain", "tr": "Delivery Guy — yağmurda koli teslimatı"},
            "dg_04_market": {"en": "Delivery Guy — grocery store deliveries", "tr": "Delivery Guy — market teslimatları"},
            "dg_05_filo": {"en": "Delivery Guy — grow your own courier fleet", "tr": "Delivery Guy — kendi kurye filonu büyüt"},
            "dg_06_sehirler": {"en": "Delivery Guy — five Turkish cities from Antalya to İstanbul", "tr": "Delivery Guy — Antalya'dan İstanbul'a beş Türk şehri"},
        },
    },
}

GAME_LD = {
    "washguy": {
        "name": {"en": "Wash Guy", "tr": "Wash Guy"},
        "page": "washguy",
        "icon": "/assets/washguy-icon.png",
        "description": {
            "en": "Start with a single bay and a sponge, end with a car wash chain.",
            "tr": "Tek peron ve bir süngerle başla, bir oto yıkama zinciriyle bitir.",
        },
    },
    "deliveryguy": {
        "name": DELIVERY_NAME,
        "download": APP_STORE_URL,
        "page": "deliveryguy",
        "icon": "/assets/deliveryguy-icon.png",
        "description": {
            "en": "Grow your own courier company across five Turkish cities, from Antalya to İstanbul.",
            "tr": "Antalya'dan İstanbul'a beş Türk şehrinde kendi kurye şirketini büyüt.",
        },
    },
}


def out_path(url):
    """/tr/washguy/ -> tr/washguy/index.html ; /destek.html -> destek.html"""
    rel = url.lstrip("/")
    if rel == "" or rel.endswith("/"):
        rel += "index.html"
    return ROOT / rel


def file_size(rel):
    f = ROOT / rel
    if not f.exists():
        return "?"
    kb = f.stat().st_size / 1024
    return f"{kb / 1024:.1f} MB" if kb >= 1024 else f"{round(kb)} KB"


def story(game, lang, eager):
    g = GAMES[game]
    ui = UI[lang]
    imgs = []
    for i, key in enumerate(g["shots"]):
        attrs = 'loading="eager" fetchpriority="high"' if (eager and i == 0) else 'loading="lazy"'
        imgs.append(
            f'<img src="/assets/shots/{lang}_{key}.webp" alt="{g["alt"][key][lang]}" width="810" height="1752" {attrs}>'
        )
    warm = " warm" if g["warm"] else ""
    return (
        f'<div class="story{warm}" data-story>\n'
        f'      <button class="story-nav prev" type="button" aria-label="{ui["prev"]}"><span aria-hidden="true">‹</span></button>\n'
        f'      <div class="story-track">\n        ' + "\n        ".join(imgs) + "\n      </div>\n"
        f'      <button class="story-nav next" type="button" aria-label="{ui["next"]}"><span aria-hidden="true">›</span></button>\n'
        f"    </div>"
    )


def jsonld(page, lang):
    p = PAGES[page]
    url = SITE + p["url"][lang]
    org = {
        "@type": "Organization", "@id": SITE + "/#org", "name": "Lumos Studios", "url": SITE + "/",
        "logo": SITE + "/assets/lumos-logo.png", "email": "hello@playlumos.com", "areaServed": "TR",
        "contactPoint": {"@type": "ContactPoint", "contactType": "customer support", "email": "destek@playlumos.com", "availableLanguage": ["en", "tr"]},
    }
    site = {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "Lumos Studios", "inLanguage": ["en", "tr"], "publisher": {"@id": SITE + "/#org"}}

    def game_ld(key, full):
        g = GAME_LD[key]
        d = {
            "@type": "VideoGame", "@id": SITE + PAGES[g["page"]]["url"]["en"] + "#game", "name": g["name"][lang],
            "description": g["description"][lang], "url": SITE + PAGES[g["page"]]["url"][lang],
            "image": SITE + g["icon"], "gamePlatform": ["iOS", "Android"], "applicationCategory": "GameApplication",
            "genre": "Simulation", "inLanguage": ["en", "tr"], "publisher": {"@id": SITE + "/#org"},
        }
        if "download" in g:
            d["downloadUrl"] = g["download"]
        if full:
            d["screenshot"] = [f"{SITE}/assets/shots/{lang}_{k}.webp" for k in GAMES[key]["shots"]]
        return d

    def crumbs(name):
        return {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Lumos Studios", "item": SITE + PAGES["home"]["url"][lang]},
            {"@type": "ListItem", "position": 2, "name": name, "item": url},
        ]}

    if page == "home":
        graph = [org, site, game_ld("deliveryguy", False), game_ld("washguy", False)]
    elif page == "presskit":
        graph = [org, {"@type": "WebPage", "@id": url + "#page", "url": url, "name": p["title"][lang], "inLanguage": lang, "isPartOf": {"@id": SITE + "/#site"}}, crumbs(p["title"][lang])]
    elif page == "support":
        graph = [org, {"@type": "ContactPage", "@id": url + "#page", "url": url, "name": p["title"][lang], "inLanguage": lang, "isPartOf": {"@id": SITE + "/#site"}}, crumbs(p["title"][lang])]
    else:
        graph = [org, game_ld(page, True), crumbs(GAME_LD[page]["name"][lang])]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))


def render(page, lang):
    p = PAGES[page]
    ui = UI[lang]
    other = ui["other"]
    text = (SRC / p["src"]).read_text(encoding="utf-8")
    text = re.sub(r"\s*</html>\s*$", "\n", text)

    # 1. parçalar
    def include(m):
        return (SRC / "partials" / (m.group(1) + ".html")).read_text(encoding="utf-8").rstrip("\n")

    text = re.sub(r"\{\{> (\w+)\}\}", include, text)
    # head'i sar
    text = (
        '<!doctype html>\n<html lang="{{lang}}" data-lang="{{lang}}">\n<head>\n'
        + (SRC / "partials" / "head.html").read_text(encoding="utf-8").rstrip("\n")
        + "\n</head>\n<body>\n"
        + text.lstrip("\n")
    )
    if not text.rstrip().endswith("</body>"):
        text = text.rstrip() + "\n</body>"
    text = text.rstrip() + "\n</html>\n"

    # 2. diğer dilin metinlerini at
    def keep(m):
        return m.group(0) if m.group(1) == lang else ""

    text = re.sub(r'<span lang="(tr|en)">(.*?)</span>', keep, text, flags=re.S)
    text = re.sub(r"[ \t]+\n", "\n", text)

    # 3. Türkçe sayfada çevrilmiş sayfalara giden bağlantılar /tr/ altına gider
    if lang == "tr":
        def tr_href(m):
            u = m.group(1)
            if re.match(r"^/(#.*)?$", u) or re.match(r"^/(destek\.html|washguy/|deliveryguy/|presskit/)(#.*)?$", u):
                return f'href="/tr{u}"'
            return m.group(0)

        text = re.sub(r'href="(/[^"]*)"', tr_href, text)

    # 4. yer tutucular
    ctx = {
        "lang": lang, "other": other, "other_label": ui["other_label"], "lang_aria": ui["lang_aria"], "nav_label": ui["nav_label"],
        "alt_url": p["url"][other],
        "delivery_name": DELIVERY_NAME[lang], "app_store": APP_STORE_URL,
        "canonical": SITE + p["url"][lang],
        "title": p["title"][lang], "description": p["description"][lang],
        "og_title": p["og_title"][lang], "og_description": p["og_description"][lang], "og_image_alt": p["og_image_alt"][lang],
        "og_type": p["og_type"], "og_locale": ui["locale"], "og_locale_alt": UI[other]["locale"],
        "cur_support": ' aria-current="page"' if page == "support" else "",
        "hreflang": "\n".join(
            [f'<link rel="alternate" hreflang="{l}" href="{SITE}{p["url"][l]}">' for l in ("en", "tr")]
            + [f'<link rel="alternate" hreflang="x-default" href="{SITE}{p["url"]["en"]}">']
        ),
        # Kayıtlı tercih TR ise İngilizce sayfadan Türkçeye geçir (tarayıcılarda localStorage yoktur: arama botları etkilenmez)
        "redirect": (
            "<script>try{if(localStorage.getItem('lang')==='tr')location.replace('" + p["url"]["tr"] + "'+location.hash)}catch(e){}</script>"
            if lang == "en" else ""
        ),
        "jsonld": jsonld(page, lang),
        "palette_label": "Palette" if lang == "en" else "Renk paleti",
        "size_dg": file_size("presskit/delivery-guy-assets.zip"),
        "size_wg": file_size("presskit/wash-guy-assets.zip"),
        "size_logos": file_size("presskit/lumos-studios-logos.zip"),
    }

    def sub(m):
        key = m.group(1)
        if key.startswith("story:"):
            parts = key.split(":")
            return story(parts[1], lang, len(parts) > 2 and parts[2] == "eager")
        if key not in ctx:
            raise KeyError(f"{page}/{lang}: bilinmeyen yer tutucu {{{{{key}}}}}")
        v = ctx[key]
        if key in ("title", "description", "og_title", "og_description", "og_image_alt"):
            v = v.replace("&", "&amp;").replace('"', "&quot;")
        return v

    text = re.sub(r"\{\{([\w:]+)\}\}", sub, text)
    # CSS/JS adreslerine içerik özeti: GitHub Pages dosyaları 10 dk önbelleğe alır, HTML ile CSS ayrı sürümlerde kalmasın
    def versioned(m):
        f = ROOT / m.group(1).lstrip("/")
        return f'{m.group(0)[:-1]}?v={hashlib.md5(f.read_bytes()).hexdigest()[:8]}"'

    text = re.sub(r'(?<=["=])(/(?:site\.css|lang\.js|story\.js))"', lambda m: versioned(m), text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text


def read_lastmods():
    f = ROOT / "sitemap.xml"
    if not f.exists():
        return {}
    return dict(re.findall(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", f.read_text(encoding="utf-8")))


def load_emreships():
    """Emre Ships bağlantı sayfası ayrı üreticide (tools/emreships.py); -I kipinde dosya yoluyla yüklenir."""
    spec = importlib.util.spec_from_file_location("emreships", ROOT / "tools" / "emreships.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    old = read_lastmods()
    mods = {}
    for page, p in PAGES.items():
        for lang in ("en", "tr"):
            html = render(page, lang)
            path = out_path(p["url"][lang])
            path.parent.mkdir(parents=True, exist_ok=True)
            changed = not path.exists() or path.read_text(encoding="utf-8") != html
            if changed:
                path.write_text(html, encoding="utf-8")
            loc = SITE + p["url"][lang]
            mods[loc] = TODAY if (changed or loc not in old) else old[loc]
            print(("yazıldı  " if changed else "değişmedi"), path.relative_to(ROOT))

    # Emre Ships (/emreships, /tr/emreships): yapılandırmadan üretilir
    ep_urls = {}

    def ep_write(path, text):
        changed = not path.exists() or path.read_text(encoding="utf-8") != text
        if changed:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        print(("yazıldı  " if changed else "değişmedi"), path.relative_to(ROOT))
        loc = SITE + "/" + str(path.relative_to(ROOT)).removesuffix(".html")
        mods[loc] = TODAY if (changed or loc not in old) else old[loc]

    ep_urls = load_emreships().build(ep_write)

    # sitemap: hreflang karşılıklı bağlı, gizlilik sayfaları çift dilli tek adres
    rows = []
    for page, p in PAGES.items():
        for lang in ("en", "tr"):
            loc = SITE + p["url"][lang]
            alts = "".join(
                f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{p["url"][l]}"/>' for l in ("en", "tr")
            ) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{p["url"]["en"]}"/>'
            prio = "1.0" if page == "home" and lang == "en" else ("0.9" if page == "home" else ("0.8" if page in ("washguy", "deliveryguy") else "0.5"))
            rows.append(f"  <url><loc>{loc}</loc><lastmod>{mods[loc]}</lastmod><changefreq>weekly</changefreq><priority>{prio}</priority>{alts}</url>")
    for lang in ("en", "tr"):
        loc = SITE + ep_urls[lang]
        alts = "".join(
            f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{ep_urls[l]}"/>' for l in ("en", "tr")
        ) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{ep_urls["en"]}"/>'
        rows.append(f"  <url><loc>{loc}</loc><lastmod>{mods[loc]}</lastmod><changefreq>weekly</changefreq><priority>0.7</priority>{alts}</url>")
    for path, default in (("/washguy/privacy.html", "2026-12-09"), ("/deliveryguy/privacy.html", "2026-12-03")):
        loc = SITE + path
        rows.append(f"  <url><loc>{loc}</loc><lastmod>{old.get(loc, default)}</lastmod><changefreq>yearly</changefreq><priority>0.3</priority></url>")
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(rows) + "\n</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")
    print("sitemap.xml yazıldı")


if __name__ == "__main__":
    main()
