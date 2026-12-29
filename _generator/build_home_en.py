#!/usr/bin/env python3
"""build_home_en.py — pages anglaises tirées des pages françaises :

  index.html    -> en/index.html          (textes : _generator/home_en.html)
  analyse.html  -> en/decoder/index.html  (textes : _generator/decoder_en.html)

Le français est la source. Libellés de l'interface : dictionnaire _TR.en déjà présent dans chaque page.
À relancer après chaque modification de l'une des deux :  python _generator/build_home_en.py
"""
import html, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://scalabass.com"
NAV = {"Manche": "Fretboard", "Décodeur": "Decoder", "Gammes": "Scales", "Arpèges": "Arpeggios", "Accords": "Chords", "Intervalles": "Intervals",
       "Tonalités": "Key Index", "Outils": "Tools", "Métronome": "Metronome", "Accordeur": "Tuner",
       "Grilles": "Chord charts", "Notes du manche": "Fretboard trainer", "Oreille": "Ear training"}
LINKS = {"metronome.html": "/en/metronome/", "accordeur.html": "/en/tuner/", "grilles.html": "/en/chord-charts/",
         "notes-manche.html": "/en/fretboard-trainer/", "oreille.html": "/en/ear-training/", "/fr/guides/": "/en/guides/",
         "index.html": "/en/", "analyse.html": "/en/decoder/"}
PAGES = [
    dict(src="index.html", out="en", fr=SITE + "/", en=SITE + "/en/", h1="The <em>fretboard</em>",
         t="Interactive bass fretboard: every note | ScalaBass", name="ScalaBass — Bass fretboard",
         d="See any note across the whole bass fretboard, 4, 5 or 6 strings. Several tunings, right- or left-handed, up to 24 frets. Free, no sign-up."),
    dict(src="analyse.html", out="en/decoder", fr=SITE + "/analyse.html", en=SITE + "/en/decoder/", h1="The <em>Decoder</em>",
         t="Chord & Scale Decoder: Find the Chord from Its Notes | ScalaBass", name="ScalaBass — The Decoder",
         d="Enter notes on the bass fretboard or the keyboard: the Decoder finds the chord, arpeggio, scales and cadences that go with them. Free, share by link."),
]

def one(pat, rep, s, flags=re.S):
    s, n = re.subn(pat, lambda m: rep, s, count=1, flags=flags)
    if not n: raise SystemExit("introuvable : " + pat[:60])
    return s

def build(c):
    s = open(os.path.join(ROOT, c["src"]), encoding="utf-8").read()
    T, D, e = c["t"], c["d"], html.escape
    s = one(r'<html lang="fr" data-home="fr"[^>]*>', '<html lang="en" data-home="en"%s>' % ("" if c["out"] == "en" else ' data-alt="/%s"' % c["src"]), s)
    s = one(r"<script data-sb-home>.*?</script>", "<script data-sb-home>try{localStorage.setItem('sblang','en')}catch(e){}</script>\n<base href=\"/\">", s)
    s = one(r"<title>.*?</title>", f"<title>{e(T)}</title>", s)
    for a in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        s = one(rf'<meta {a} content="[^"]*">', f'<meta {a} content="{e(D)}">', s)
    for a in ('property="og:title"', 'name="twitter:title"'):
        s = one(rf'<meta {a} content="[^"]*">', f'<meta {a} content="{e(T)}">', s)
    s = re.sub(r'<meta name="keywords" content="[^"]*">\n', "", s, count=1)
    s = one(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{c["en"]}">', s)
    s = one(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{c["en"]}">', s)
    s = one(r'content="fr_FR"', 'content="en_US"', s)
    s = one(r'og:locale:alternate" content="en_US"', 'og:locale:alternate" content="fr_FR"', s)
    s = one(r'"name": "[^"]*"', f'"name": "{c["name"]}"', s)
    s = one(r'"description": "[^"]*"', f'"description": "{D}"', s)
    s = one(r'"url": "[^"]*"', f'"url": "{c["en"]}"', s)
    s = one(r'"inLanguage": "fr"', '"inLanguage": "en"', s)
    s = one(r'"audienceType": "[^"]*"', '"audienceType": "Bass players, musicians"', s)
    # libellés
    en = s[s.index("\n  en:{", s.index("_TR")):]
    tr = dict(re.findall(r"(\w+):'((?:[^'\\]|\\.)*)'", en[:en.index("\n  },")]))
    s = re.sub(r'(<(\w+)[^>]*\sdata-i18n="(\w+)"[^>]*>)([^<]*)(</\2>)',
               lambda m: m[1] + tr.get(m[3], m[4]).replace("\\'", "'") + m[5], s)
    s = s.replace("doc_title:'%s'" % tr["doc_title"], "doc_title:'" + T + "'", 1)
    s = one(r"<h1>.*?</h1>", f"<h1>{c['h1']}</h1>", s)
    s = re.sub(r'(<a href="[^"]*"\s+class="nav-link[^"]*">)([^<]*)(</a>)', lambda m: m[1] + NAV.get(m[2], m[2]) + m[3], s)
    h, b = s.split("</head>", 1)
    i = b.index("<script>")
    nav = re.sub(r'href="([^"]*)"', lambda m: 'href="%s"' % LINKS.get(m[1], m[1]), b[:i])
    nav = re.sub(r'(class="inst-btn bass-btn[^"]*"[^>]*>)Basse<', r"\1Bass<", nav)
    nav = re.sub(r'(class="inst-btn guit-btn[^"]*"[^>]*>)Guitare<', r"\1Guitar<", nav)
    if c["src"] == "index.html":
        frag = open(os.path.join(ROOT, "_generator", "home_en.html"), encoding="utf-8").read()
        intro, texte = frag.split("<!-- intro -->\n")[1].split("<!-- texte -->\n")
        nav = one(r'    <p style="margin-top:10px;font-size:14px">Tu débutes.*?</p>\n', intro, nav)
    else:
        texte = open(os.path.join(ROOT, "_generator", "decoder_en.html"), encoding="utf-8").read()
    nav = one(r'<section class="card sb-txt">.*?</section>\n', texte, nav)
    out = os.path.join(ROOT, c["out"])
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "index.html"), "w", encoding="utf-8", newline="\n").write((h + "</head>" + nav + b[i:]).replace(
            '<a href="/fr/guides/">Guides</a>', '<a href="/en/guides/">Guides</a>').replace(
            '<a href="/fr/a-propos/">À propos</a>\n      <span class="footer-sep">', '<a href="/en/about/">About</a>\n      <span class="footer-sep">'))
    sm = os.path.join(ROOT, "sitemap.xml")
    x = open(sm, encoding="utf-8").read()
    if f"<loc>{c['en']}</loc>" not in x:
        x = x.replace("</urlset>", f"  <url><loc>{c['en']}</loc></url>\n</urlset>")
        open(sm, "w", encoding="utf-8").write(x)
    print("ok", c["out"])

for c in PAGES:
    build(c)
import sitemap_dates; sitemap_dates.refresh()
