"""Guides editoriaux FR (fr/guides/<slug>/index.html) + page d'index fr/guides/.
Contenu : _generator/guides/<slug>.html. Habillage (styles, nav, pied de page) repris de fr/gammes/index.html.
Lancer apres generate.py. Ajoute ses URLs au sitemap (prefixe /fr/guides/)."""
import os, re, json, datetime
BASE = "https://scalabass.com"
HERE = os.path.dirname(__file__)
TODAY = datetime.date.today().isoformat()
GUIDES = [
    {"slug": "gammes-basse-debutant", "en": "bass-scales-for-beginners",
     "title": "Quelles gammes apprendre en premier à la basse ?", "date": "2026-12-23",
     "h1": "Quelles gammes apprendre en premier à la basse ?",
     "desc": "Quelles gammes apprendre en premier à la basse : pentatonique, majeure, mineure, blues, modes. L’ordre conseillé, les tablatures à écouter et comment les travailler."},
    {"slug": "gamme-majeure-basse", "en": "major-scale-bass", "date": "2026-12-17",
     "title": "La gamme majeure à la basse : formule, doigté, tab et exercices",
     "h1": "La gamme majeure à la basse : le guide complet",
     "desc": "Tout pour jouer la gamme majeure à la basse : formule, doigté sur une octave, tablature à écouter, accords de la gamme, 5 exercices et erreurs à éviter. Gratuit."},
    {"slug": "gamme-accord-m7-basse", "en": "scales-over-minor-7-chord-bass", "date": "2026-12-29",
     "title": "Quelle gamme jouer sur un accord m7 à la basse ?",
     "h1": "Quelle gamme jouer sur un accord m7 à la basse ?",
     "desc": "Pentatonique mineure, dorien, mineure naturelle ou phrygien : quelle gamme jouer sur un accord m7 à la basse, avec tablatures à écouter et une méthode pour choisir."},
    {"slug": "gamme-accord-7-basse", "en": "scales-over-dominant-7-chord-bass", "date": "2026-12-29",
     "title": "Quelle gamme jouer sur un accord 7 à la basse ?",
     "h1": "Quelle gamme jouer sur un accord 7 à la basse ?",
     "desc": "Mixolydien, pentatonique mineure ou phrygien dominant : quelle gamme jouer sur un accord 7 à la basse, avec tablatures à écouter et une méthode pour choisir."},
    {"slug": "gamme-accord-maj7-basse", "en": "scales-over-major-7-chord-bass", "date": "2026-12-29",
     "title": "Quelle gamme jouer sur un accord maj7 à la basse ?",
     "h1": "Quelle gamme jouer sur un accord maj7 à la basse ?",
     "desc": "Pentatonique majeure, gamme majeure ou lydien : quelle gamme jouer sur un accord maj7 à la basse, avec tablatures à écouter et une méthode pour choisir."},
    {"slug": "gamme-accord-demi-diminue-basse", "en": "scales-over-half-diminished-chord-bass", "date": "2026-12-29",
     "title": "Quelle gamme jouer sur un accord m7♭5 à la basse ?",
     "h1": "Quelle gamme jouer sur un accord m7♭5 à la basse ?",
     "desc": "Locrien ou locrien ♮2 : quelle gamme jouer sur un accord m7♭5 (demi-diminué) à la basse, avec tablatures à écouter et une ligne sur un II – V – I mineur."},
    {"slug": "modes-basse", "en": "bass-modes-explained", "date": "2026-12-29",
     "title": "Les modes à la basse : les 7 modes expliqués, avec tablatures",
     "h1": "Les modes à la basse, expliqués simplement",
     "desc": "Ionien, dorien, phrygien, lydien, mixolydien, éolien, locrien : formule, note caractéristique et tablature à écouter pour chaque mode à la basse, tous depuis La."},
    {"slug": "notes-manche-basse-5-cordes", "en": "5-string-bass-fretboard-notes", "date": "2026-12-29",
     "title": "Notes du manche d’une basse 5 cordes : tableau, cases 0 à 12",
     "h1": "Les notes du manche d’une basse 5 cordes",
     "desc": "Toutes les notes d’une basse 5 cordes (Si – Mi – La – Ré – Sol), cases 0 à 12 : tableau complet, ce que le Si grave apporte, trois repères et comment l’apprendre."},
]
GUIDES_EN = {
    "bass-scales-for-beginners": {"date": "2026-12-17", "title": "Bass Scales for Beginners: Which to Learn First (with Tabs & Audio)",
        "h1": "Bass scales for beginners",
        "desc": "Which scales to learn first on bass: minor pentatonic, major, natural minor, blues, modes. The recommended order, tabs you can listen to and how to practise them. Free."},
    "major-scale-bass": {"date": "2026-12-17", "title": "The Major Scale on Bass: Formula, Fingering, Tab & Exercises",
        "h1": "The major scale on bass: the complete guide",
        "desc": "Everything to play the major scale on bass: formula, one-octave fingering, tab with audio, the chords of the scale, 5 exercises and common mistakes. Free."},
    "scales-over-minor-7-chord-bass": {"date": "2026-12-29", "title": "What Scale to Play Over a Minor 7 Chord on Bass",
        "h1": "What scale to play over a minor 7 chord on bass",
        "desc": "Minor pentatonic, Dorian, natural minor or Phrygian: which scale fits a minor 7 chord on bass, with tabs you can listen to and a simple way to choose."},
    "scales-over-dominant-7-chord-bass": {"date": "2026-12-29", "title": "What Scale to Play Over a Dominant 7 Chord on Bass",
        "h1": "What scale to play over a dominant 7 chord on bass",
        "desc": "Mixolydian, minor pentatonic or Phrygian dominant: which scale fits a dominant 7 chord on bass, with tabs you can listen to and a simple way to choose."},
    "scales-over-major-7-chord-bass": {"date": "2026-12-29", "title": "What Scale to Play Over a Major 7 Chord on Bass",
        "h1": "What scale to play over a major 7 chord on bass",
        "desc": "Major pentatonic, major scale or Lydian: which scale fits a major 7 chord on bass, with tabs you can listen to and a simple way to choose."},
    "scales-over-half-diminished-chord-bass": {"date": "2026-12-29", "title": "What Scale to Play Over a m7♭5 Chord on Bass",
        "h1": "What scale to play over a m7♭5 chord on bass",
        "desc": "Locrian or Locrian ♮2: which scale fits a half-diminished (m7♭5) chord on bass, with tabs you can listen to and a line over a minor ii – V – i."},
    "bass-modes-explained": {"date": "2026-12-29", "title": "Bass Modes Explained: All 7 Modes with Tabs & Audio",
        "h1": "Bass modes explained",
        "desc": "Ionian, Dorian, Phrygian, Lydian, Mixolydian, Aeolian, Locrian: formula, characteristic note and a tab you can listen to for each mode on bass, all from A."},
    "5-string-bass-fretboard-notes": {"date": "2026-12-23",
        "title": "5-String Bass Fretboard Notes: Full Chart, Frets 0–12",
        "h1": "5-string bass fretboard notes",
        "desc": "Every note on a 5-string bass (B – E – A – D – G), frets 0 to 12: full chart, what the low B adds, three shortcuts and how to learn the B string."},
}
# Guides publiés dans une seule langue (pas de hreflang)
GUIDES_EN_ONLY = {
}
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
def byline(lang, d):
    y, m, j = map(int, d.split("-"))
    if lang == "fr":
        return f'<p class="crumbs">Par ScalaBass · Mis à jour le <time datetime="{d}">{j} {MOIS[m-1]} {y}</time></p>'
    return f'<p class="crumbs">By ScalaBass · Updated <time datetime="{d}">{datetime.date(y, m, j).strftime("%B")} {j}, {y}</time></p>'
EXTRA_CSS = """
    .guide{max-width:760px}
    .guide h2{font-family:"Barlow",system-ui,sans-serif;font-size:22px;font-weight:700;letter-spacing:0;text-transform:none;color:var(--text);margin:36px 0 12px}
    .guide h3{font-family:"Barlow",system-ui,sans-serif;font-size:16px;margin:20px 0 6px}
    .guide p{margin-bottom:12px;color:#d0d0dc}
    .guide .lead{font-size:16px;color:var(--text)}
    .guide .formula{margin:10px 0 14px}
    .guide pre.tab{margin:12px 0 4px}
    .guide .fb-wrap{margin:12px 0}
    .gtab{border-collapse:collapse;margin:10px 0 16px;font-size:14px;width:100%}
    .gtab th,.gtab td{border-bottom:1px solid var(--line);padding:7px 10px;text-align:left}
    .gtab th{color:var(--muted);font-weight:600}
    .cta{margin-top:36px;background:var(--panel);border:1px solid var(--brass);border-radius:10px;padding:16px 18px}
    .cta a{font-weight:700;font-size:16px;display:block}.cta span{color:var(--muted);font-size:13px}
    .guide ul{margin:0 0 14px 20px;color:#d0d0dc}.guide li{margin-bottom:6px}
    .crumbs{font-size:12px;color:var(--muted);margin-bottom:10px}
    .glist a{display:block;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin-bottom:10px}
    .glist small{display:block;color:var(--muted);font-size:13px}
"""
hub = open("fr/gammes/index.html", encoding="utf-8").read()
head_start = hub[:hub.index("<meta charset")]          # gtag + consentement
style = hub[hub.index("<style>"):hub.index("</style>")] + EXTRA_CSS + "  </style>"
nav = hub[hub.index('<nav class="topnav">'):hub.index("</nav>") + 6]
foot = hub[hub.index('<footer class="site-foot">'):]
fb_major = re.search(r'<div class="fb-wrap">.*?</div>', open("fr/gammes/do/major/index.html", encoding="utf-8").read(), re.S).group(0)

hub_en = open("en/scales/index.html", encoding="utf-8").read()
nav_en = hub_en[hub_en.index('<nav class="topnav">'):hub_en.index("</nav>") + 6]
foot_en = hub_en[hub_en.index('<footer class="site-foot">'):]
fb_major_en = re.search(r'<div class="fb-wrap">.*?</div>', open("en/scales/c/major/index.html", encoding="utf-8").read(), re.S).group(0)
L = {"fr": dict(nav=nav, foot=foot, fb=fb_major, locale="fr_FR", home="Guides", dir="fr/guides"),
     "en": dict(nav=nav_en, foot=foot_en, fb=fb_major_en, locale="en_US", home="Guides", dir="en/guides")}

def page(lang, url, title, desc, body, ld, alt):
    esc = lambda s: s.replace('"', "&quot;")
    hl = "".join(f'\n  <link rel="alternate" hreflang="{k}" href="{v}">' for k, v in alt.items())
    if alt: hl += f'\n  <link rel="alternate" hreflang="x-default" href="{alt["fr"]}">'
    return f"""<!DOCTYPE html><html lang="{lang}">
<head>
{head_start}<meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{esc(desc)}">
  <link rel="canonical" href="{url}">{hl}
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{BASE}/og-image.png">
  <meta property="og:site_name" content="ScalaBass">
  <meta property="og:locale" content="{L[lang]['locale']}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#15100c">
  <link rel="icon" href="/favicon.png">
  <link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Barlow:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
  {style}
</head>
<body>
{L[lang]['nav']}
<main class="guide">
{body}
</main>
{L[lang]['foot']}"""

def build(lang, slug, meta, src, alt):
    d = L[lang]
    url = f"{BASE}/{d['dir']}/{slug}/"
    content = open(src, encoding="utf-8").read().replace("{{FB_MAJOR}}", d["fb"])
    body = (f'<p class="crumbs"><a href="{BASE}/">ScalaBass</a> › <a href="{BASE}/{d["dir"]}/">Guides</a></p>\n'
            f'<h1>{meta["h1"]}</h1>\n{byline(lang, meta["date"])}\n{content}')
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": meta["h1"], "description": meta["desc"],
           "inLanguage": lang, "dateModified": meta["date"],
           "author": {"@type": "Organization", "name": "ScalaBass", "url": BASE + "/"}, "mainEntityOfPage": url,
           "publisher": {"@type": "Organization", "name": "ScalaBass", "url": BASE + "/"}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "ScalaBass", "item": BASE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Guides", "item": f"{BASE}/{d['dir']}/"},
              {"@type": "ListItem", "position": 3, "name": meta["h1"], "item": url}]}]
    os.makedirs(f"{d['dir']}/{slug}", exist_ok=True)
    open(f"{d['dir']}/{slug}/index.html", "w", encoding="utf-8").write(page(lang, url, meta["title"] + " | ScalaBass", meta["desc"], body, ld, alt))
    return url

urls = []
for g in GUIDES:
    fr_url, en_url = f"{BASE}/fr/guides/{g['slug']}/", f"{BASE}/en/guides/{g['en']}/"
    alt = {"fr": fr_url, "en": en_url}
    urls.append(build("fr", g["slug"], g, os.path.join(HERE, "guides", g["slug"] + ".html"), alt))
    urls.append(build("en", g["en"], GUIDES_EN[g["en"]], os.path.join(HERE, "guides", "en", g["en"] + ".html"), alt))

for sl, m in GUIDES_EN_ONLY.items():
    urls.append(build("en", sl, m, os.path.join(HERE, "guides", "en", sl + ".html"), {}))

# Pages hors /fr/guides/ mises en avant dans l'index français
MORE_FR = [("/fr/gammes/penta-min/", "Les 5 positions de la pentatonique mineure à la basse",
            "Les cases de chaque position, cinq tablatures à écouter et un exercice pour les enchaîner."),
           ("/fr/arpeges-basse/", "Les arpèges à la basse pour débutant",
            "Trois formes en tablature, une grille simple à accompagner et des exercices.")]
IDX = {"fr": ("Guides de basse", "Des guides pas à pas pour apprendre les gammes et la théorie à la basse, avec tablatures à écouter.",
              "Guides de basse : gammes et théorie pas à pas | ScalaBass",
              "Guides gratuits pour apprendre la basse : quelles gammes apprendre en premier, les modes, quelle gamme jouer sur chaque accord, tablatures et exercices.",
              [(g["slug"], g) for g in GUIDES]),
       "en": ("Bass guides", "Step-by-step guides to learn scales and theory on bass, with tabs you can listen to.",
              "Bass Guides: Scales and Theory Step by Step | ScalaBass",
              "Free guides to learn bass: which scales to learn first, the modes, what scale to play over each chord, tabs and exercises.",
              [(g["en"], GUIDES_EN[g["en"]]) for g in GUIDES] + list(GUIDES_EN_ONLY.items()))}
alt_idx = {"fr": f"{BASE}/fr/guides/", "en": f"{BASE}/en/guides/"}
for lang, (h1, lead, title, desc, items) in IDX.items():
    d = L[lang]; idx_url = f"{BASE}/{d['dir']}/"
    li = "".join(f'<a href="{idx_url}{sl}/">{m["h1"]}<small>{m["desc"]}</small></a>' for sl, m in items)
    if lang == "fr":
        li += "".join(f'<a href="{BASE}{u}">{t}<small>{x}</small></a>' for u, t, x in MORE_FR)
    body = f'<h1>{h1}</h1>\n<p class="lead">{lead}</p>\n<div class="glist">{li}</div>'
    os.makedirs(d["dir"], exist_ok=True)
    open(f"{d['dir']}/index.html", "w", encoding="utf-8").write(page(lang, idx_url, title, desc, body,
         {"@context": "https://schema.org", "@type": "CollectionPage", "name": h1, "url": idx_url}, alt_idx))
    urls.append(idx_url)

# Page « À propos » (contenu : extras/a-propos.html et extras/about.html). Changer la date avec le contenu.
ABOUT_DATE = "2026-12-29"
ABOUT = {"fr": ("fr/a-propos", "a-propos.html", "À propos de ScalaBass", "À propos de ScalaBass : le site et ses vérifications",
                "ScalaBass, théorie musicale gratuite pour basse et guitare : ce que propose le site, comment gammes et accords sont vérifiés, les sources et les limites."),
         "en": ("en/about", "about.html", "About ScalaBass", "About ScalaBass: The Site and How It Is Checked",
                "ScalaBass, free music theory for bass and guitar: what the site offers, how scales and chords are checked, sources and limits.")}
alt_ab = {l: f"{BASE}/{a[0]}/" for l, a in ABOUT.items()}
for lang, (path, src, h1, title, desc) in ABOUT.items():
    url = alt_ab[lang]
    content = open(os.path.join(HERE, "extras", src), encoding="utf-8").read()
    body = f'<p class="crumbs"><a href="{BASE}/{"en/" if lang == "en" else ""}">ScalaBass</a> › {h1}</p>\n<h1>{h1}</h1>\n{byline(lang, ABOUT_DATE)}\n{content}'
    ld = {"@context": "https://schema.org", "@type": "AboutPage", "name": h1, "description": desc, "url": url,
          "inLanguage": lang, "dateModified": ABOUT_DATE,
          "mainEntity": {"@type": "Organization", "name": "ScalaBass", "url": BASE + "/", "logo": BASE + "/favicon.png",
                         "email": "contact@scalabass.com", "description": desc}}
    os.makedirs(path, exist_ok=True)
    open(f"{path}/index.html", "w", encoding="utf-8").write(page(lang, url, title, desc, body, ld, alt_ab))
    urls.append(url)

sm = open("sitemap.xml", encoding="utf-8").read()
sm = "\n".join(l for l in sm.split("\n") if not any(k in l for k in ("/fr/guides/", "/en/guides/", "/fr/a-propos/", "/en/about/")))
sm = sm.replace("</urlset>", "".join(f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>")
open("sitemap.xml", "w", encoding="utf-8").write(sm)
print(len(urls), "pages guides")
import sitemap_dates; sitemap_dates.refresh()
