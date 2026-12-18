"""Emre Ships bağlantı sayfası üreticisi (build.py çağırır).

Girdi:  _src/emreships/config.json  (profil, sosyal bağlantılar, analitik, OYUNLAR)
        _src/emreships/page.css     (satır içi gömülen stil)
Çıktı:  emreships.html (EN, /emreships)  ve  tr/emreships.html (TR, /tr/emreships)

Yeni oyun eklemek = config.json'daki "games" listesine bir nesne eklemek, sonra `python3 -I tools/build.py`.
Ayrıntı: _src/emreships/README.md
"""
import hashlib
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_src" / "emreships"
SITE = "https://playlumos.com"

UI = {
    "en": {
        "locale": "en_US", "other": "tr", "other_label": "Türkçe", "lang_aria": "Türkçe",
        "app_store": "Download on the App Store", "app_store_sub": "Free",
        "app_store_alt": "Also on iPhone: App Store",
        "beta": "Join Android Beta", "beta_sub": "Closed beta · 2 quick steps",
        "beta_step1": "Join the test group with the Google account you use on Google Play.",
        "beta_step2_a": "Become a tester", "beta_step2_b": ", then install the game from Google Play.",
        "play": "Get it on Google Play", "android_soon": "Android version coming soon", "ios_soon": "iPhone version coming soon",
        "more": "More games", "coming_soon": "Coming soon", "open": "Open",
        "privacy": "Privacy", "studio": "A Lumos Studios page", "play_video": "Play video",
        "fine": "Anonymous, cookie-free analytics. Respects Do Not Track.",
    },
    "tr": {
        "locale": "tr_TR", "other": "en", "other_label": "English", "lang_aria": "English",
        "app_store": "App Store'dan indir", "app_store_sub": "Ücretsiz",
        "app_store_alt": "iPhone'da da var: App Store",
        "beta": "Android Beta'ya katıl", "beta_sub": "Kapalı beta · 2 kısa adım",
        "beta_step1": "Google Play'de kullandığın Google hesabıyla test grubuna katıl.",
        "beta_step2_a": "Testçi ol", "beta_step2_b": ", sonra oyunu Google Play'den yükle.",
        "play": "Google Play'den indir", "android_soon": "Android sürümü yakında", "ios_soon": "iPhone sürümü yakında",
        "more": "Diğer oyunlar", "coming_soon": "Yakında", "open": "Aç",
        "privacy": "Gizlilik", "studio": "Bir Lumos Studios sayfası", "play_video": "Videoyu oynat",
        "fine": "Anonim, çerezsiz ölçüm. Do Not Track'e uyar.",
    },
}

ICON_DL = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m-5-5 5 5 5-5M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3"/></svg>'
ICON_PLAY = '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M6 3.5v17a1 1 0 0 0 1.5.86l14-8.5a1 1 0 0 0 0-1.72l-14-8.5A1 1 0 0 0 6 3.5z"/></svg>'
ICON_ROBOT = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 11h14v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2zM8 4l1.5 2.5M16 4l-1.5 2.5M5 11a7 7 0 0 1 14 0"/><circle cx="9.5" cy="14.5" r=".6" fill="currentColor"/><circle cx="14.5" cy="14.5" r=".6" fill="currentColor"/></svg>'
SOCIAL_ICONS = {
    "x": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg>',
    "tiktok": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"/></svg>',
}


def e(s):
    return html.escape(str(s), quote=True)


def tx(obj, lang):
    """{'en':..,'tr':..} -> seçili dil (yoksa EN)."""
    if isinstance(obj, dict):
        return obj.get(lang) or obj.get("en") or ""
    return obj or ""


def load():
    return json.loads((SRC / "config.json").read_text(encoding="utf-8"))


def enabled_games(cfg):
    games = [g for g in cfg["games"] if g.get("enabled", True)]
    return sorted(games, key=lambda g: g.get("featured_order", 999))


def page_url(cfg, lang):
    return cfg["path"] if lang == "en" else "/tr" + cfg["path"]


def asset_version(rel):
    f = ROOT / rel.lstrip("/")
    return hashlib.md5(f.read_bytes()).hexdigest()[:8]


def cta_buttons(g, lang, big):
    """Bir oyunun mağaza düğmeleri. Durumlar: live | beta | coming_soon | hidden."""
    ui = UI[lang]
    name = e(g.get("analytics_name") or tx(g["name"], "en"))
    gid = e(g["id"])
    plat = g.get("platforms", {})
    out = []
    ios = plat.get("ios", {})
    if ios.get("status") == "live":
        cls = "btn store live big" if big else "btn store live"
        out.append(
            f'<a class="{cls}" href="{e(ios["url"])}" data-track="app_store_click" data-store="app_store" data-game="{name}" data-game-id="{gid}" data-platform="ios" data-placement="{"hero" if big else "list"}" rel="noopener">'
            f'{ICON_DL}<span class="t">{e(ui["app_store"])}<small>{e(ui["app_store_sub"])}</small></span></a>'
        )
    elif ios.get("status") == "coming_soon":
        out.append(f'<p class="soon store">{e(ui["ios_soon"])}</p>')
    an = plat.get("android", {})
    st = an.get("status")
    if st == "live":
        out.append(
            f'<a class="btn store play-store{" big" if big else ""}" href="{e(an["play_url"])}" data-track="google_play_click" data-store="google_play" data-game="{name}" data-game-id="{gid}" data-platform="android" rel="noopener">'
            f'{ICON_ROBOT}<span class="t">{e(ui["play"])}</span></a>'
        )
    elif st == "beta":
        out.append(
            '<div class="beta">'
            f'<a class="btn beta-btn" href="{e(an["beta_group_url"])}" data-track="android_beta_click" data-game="{name}" data-game-id="{gid}" data-platform="android" data-step="join-group" rel="noopener">'
            f'{ICON_ROBOT}<span class="t">{e(ui["beta"])}<small>{e(ui["beta_sub"])}</small></span></a>'
            '<ol class="steps">'
            f'<li><b>1</b><span>{e(ui["beta_step1"])}</span></li>'
            f'<li><b>2</b><span><a href="{e(an["beta_optin_url"])}" data-track="android_beta_click" data-game="{name}" data-game-id="{gid}" data-platform="android" data-step="become-tester" rel="noopener">{e(ui["beta_step2_a"])}</a>{e(ui["beta_step2_b"])}</span></li>'
            "</ol></div>"
        )
    elif st == "coming_soon":
        out.append(f'<p class="soon store">{e(ui["android_soon"])}</p>')
    return "\n        ".join(out)


def feature_card(g, lang):
    ui = UI[lang]
    m = g.get("media") or {}
    ar = f'{m.get("width", 5)}/{m.get("height", 4)}'
    name = tx(g["name"], lang)
    media = ""
    if m.get("video"):
        media = (
            f'<img class="poster" src="{e(m["poster"])}" alt="" width="{m["width"]}" height="{m["height"]}" fetchpriority="high" decoding="async">'
            f'<video data-hero data-game="{e(g.get("analytics_name") or name)}" muted playsinline loop preload="none" poster="{e(m["poster"])}" width="{m["width"]}" height="{m["height"]}" aria-label="{e(tx(m.get("alt"), lang))}">'
            f'<source src="{e(m["video"])}" type="video/mp4"></video>'
            f'<button class="play" type="button" aria-label="{e(ui["play_video"])}" hidden>{ICON_PLAY}</button>'
        )
    elif m.get("poster"):
        media = f'<img class="poster" src="{e(m["poster"])}" alt="{e(tx(m.get("alt"), lang))}" width="{m.get("width", 720)}" height="{m.get("height", 576)}" fetchpriority="high">'
    badge = f'<span class="badge">{e(tx(g.get("status_label"), lang))}</span>' if g.get("status_label") else ""
    chips = "".join(f"<span>{e(tx(c, lang))}</span>" for c in g.get("chips", []))
    chips = f'<div class="chips">{chips}</div>' if chips else ""
    title = f'<a href="{e(g["page"])}">{e(name)}</a>' if g.get("page") else e(name)
    return (
        f'<article class="game" data-game-id="{e(g["id"])}">\n'
        f'      <div class="media" style="--ar:{ar}">{media}{badge}{chips}</div>\n'
        f'      <div class="body">\n'
        f'        <div class="head"><img class="icon" src="{e(g["icon"])}" alt="" width="56" height="56">'
        f'<div><h2>{title}</h2><p class="tag">{e(tx(g.get("tagline"), lang))}</p></div></div>\n'
        f'        <div class="cta">\n        {cta_buttons(g, lang, True)}\n        </div>\n'
        f"      </div>\n    </article>"
    )


def mini_card(g, lang):
    ui = UI[lang]
    name = tx(g["name"], lang)
    st = g.get("status", "live")
    if st == "coming_soon":
        action = f'<span class="pill">{e(ui["coming_soon"])}</span>'
        # yayın öncesi oyunda mağaza düğmesi yok; sayfa bağlantısı varsa ad zaten bağlantı
    else:
        ios = g.get("platforms", {}).get("ios", {})
        action = ""
        if ios.get("status") == "live":
            action = (f'<a class="btn" href="{e(ios["url"])}" data-track="app_store_click" data-store="app_store" data-game="{e(g.get("analytics_name") or name)}" '
                      f'data-game-id="{e(g["id"])}" data-platform="ios" data-placement="list" rel="noopener">{e(ui["open"])}</a>')
    title = f'<a href="{e(g["page"])}" style="text-decoration:none">{e(name)}</a>' if g.get("page") else e(name)
    return (
        f'<div class="mini"><img class="icon" src="{e(g["icon"])}" alt="" width="48" height="48" loading="lazy">'
        f'<div class="txt"><h4>{title}</h4><p>{e(tx(g.get("tagline"), lang))}</p></div>{action}</div>'
    )


def jsonld(cfg, lang, games):
    url = SITE + page_url(cfg, lang)
    p = cfg["profile"]
    person = {
        "@type": "Person", "@id": SITE + cfg["path"] + "#person", "name": p["name"], "description": tx(p["bio"], lang),
        "image": SITE + p.get("avatar_og", p["avatar_2x"]), "url": url, "jobTitle": "Independent game developer",
        "sameAs": [s["url"] for s in p["socials"]], "worksFor": {"@id": SITE + "/#org"},
    }
    graph = [
        {"@type": "Organization", "@id": SITE + "/#org", "name": "Lumos Studios", "url": SITE + "/", "logo": SITE + "/assets/lumos-logo.png"},
        person,
        {"@type": "ProfilePage", "@id": url + "#page", "url": url, "name": tx(cfg["meta"]["title"], lang), "inLanguage": lang, "mainEntity": {"@id": person["@id"]}},
    ]
    for g in games:
        plat = g.get("platforms", {})
        d = {"@type": "VideoGame", "name": tx(g["name"], lang), "description": tx(g.get("tagline"), lang), "image": SITE + g["icon"],
             "applicationCategory": "GameApplication", "author": {"@id": person["@id"]}, "publisher": {"@id": SITE + "/#org"}}
        if g.get("page"):
            d["url"] = SITE + g["page"]
        if plat.get("ios", {}).get("status") == "live":
            d["downloadUrl"] = plat["ios"]["url"]
        graph.append(d)
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))


def render(cfg, lang):
    ui = UI[lang]
    other = ui["other"]
    m = cfg["meta"]
    p = cfg["profile"]
    games = enabled_games(cfg)
    url = SITE + page_url(cfg, lang)
    alt_url = page_url(cfg, other)
    css = (SRC / "page.css").read_text(encoding="utf-8").strip()
    js_ver = asset_version("emreships.js")

    # JS'e giden yapılandırma: yalnız herkese açık değerler
    js_cfg = {
        "analytics": cfg["analytics"],
        "featured_game": (games[0].get("analytics_name") or tx(games[0]["name"], "en")) if games else None,
        "games": [
            {"id": g["id"], "ios": {k: g["platforms"]["ios"].get(k) for k in ("url", "provider_token", "campaign_tokens")}}
            for g in games if g.get("platforms", {}).get("ios", {}).get("status") == "live"
        ],
    }
    js_cfg_json = json.dumps(js_cfg, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    featured = games[0] if games else None
    rest = games[1:]
    cards = feature_card(featured, lang) if featured else ""
    more = ""
    if rest:
        more = f'\n    <section class="more"><h3>{e(ui["more"])}</h3>\n      ' + "\n      ".join(mini_card(g, lang) for g in rest) + "\n    </section>"

    socials = "".join(
        f'<a href="{e(s["url"])}" aria-label="{e(s["label"])}" data-track="social_link_click" data-social="{e(s["id"])}" data-game="" rel="noopener me">{SOCIAL_ICONS[s["id"]]}</a>'
        for s in p["socials"]
    )
    hreflang = "\n".join(
        [f'<link rel="alternate" hreflang="{l}" href="{SITE}{page_url(cfg, l)}">' for l in ("en", "tr")]
        + [f'<link rel="alternate" hreflang="x-default" href="{SITE}{page_url(cfg, "en")}">']
    )
    # kayıtlı tercih TR ise İngilizce sayfadan Türkçeye (UTM'ler korunarak)
    redirect = (
        "<script>try{if(localStorage.getItem('lang')==='tr')location.replace('" + page_url(cfg, "tr") + "'+location.search+location.hash)}catch(e){}</script>"
        if lang == "en" else ""
    )
    preload_vid = ""
    og_img = SITE + m["og_image"]
    title, desc = e(tx(m["title"], lang)), e(tx(m["description"], lang))
    return f"""<!doctype html>
<html lang="{lang}" data-lang="{lang}" data-os="other">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
{hreflang}
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="profile">
<meta property="og:site_name" content="Lumos Studios">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(tx(m["og_title"], lang))}">
<meta property="og:description" content="{e(tx(m["og_description"], lang))}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(tx(m["og_image_alt"], lang))}">
<meta property="og:locale" content="{ui["locale"]}">
<meta property="og:locale:alternate" content="{UI[other]["locale"]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@emreships">
<meta name="twitter:title" content="{e(tx(m["og_title"], lang))}">
<meta name="twitter:description" content="{e(tx(m["og_description"], lang))}">
<meta name="twitter:image" content="{og_img}">
<meta name="theme-color" content="#FFC94D">
<link rel="icon" href="/assets/favicon.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/fredoka-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/nunito-latin.woff2" as="font" type="font/woff2" crossorigin>
{('<link rel="preload" as="image" href="' + e(featured["media"]["poster"]) + '" fetchpriority="high">') if featured and featured.get("media", {}).get("poster") else ""}
<link rel="preconnect" href="{e(cfg["analytics"]["posthog_host"])}" crossorigin>
<script>(function(){{var u=navigator.userAgent,h=document.documentElement;h.setAttribute('data-os',/Android/i.test(u)?'android':(/iPhone|iPod|iPad/i.test(u)||(/Macintosh/.test(u)&&navigator.maxTouchPoints>1))?'ios':'other')}})()</script>
{redirect}
<style>{css}</style>
<script type="application/ld+json">{jsonld(cfg, lang, games)}</script>
</head>
<body>
<div class="wrap">
  <header class="profile">
    <img class="avatar" src="{e(p["avatar"])}" srcset="{e(p["avatar"])} 1x, {e(p["avatar_2x"])} 2x" alt="{e(p["name"])}" width="68" height="68" fetchpriority="high">
    <div class="who"><h1>{e(p["name"])}</h1><p>{e(tx(p["bio"], lang))}</p></div>
    <nav class="social" aria-label="Social">{socials}</nav>
  </header>

  <main class="games">
    {cards}{more}
  </main>

  <footer>
    <div><a href="https://playlumos.com/">{e(ui["studio"])}</a> · <a href="/deliveryguy/privacy.html">{e(ui["privacy"])}</a> · <a class="lang" href="{alt_url}" hreflang="{other}" data-set-lang="{other}" aria-label="{e(ui["lang_aria"])}">{e(ui["other_label"])}</a></div>
    <div class="fine">{e(ui["fine"])} © 2026 Lumos Studios</div>
  </footer>
</div>
<script id="ep-config" type="application/json">{js_cfg_json}</script>
<script src="/emreships.js?v={js_ver}" defer></script>
</body>
</html>
"""


def build(write):
    """Her dil için HTML yazar. write(path, text) -> değişti mi. Sitemap için (url, lang) listesi döner."""
    cfg = load()
    urls = {}
    for lang in ("en", "tr"):
        path = page_url(cfg, lang).lstrip("/") + ".html"
        write(ROOT / path, render(cfg, lang))
        urls[lang] = page_url(cfg, lang)
    return urls
