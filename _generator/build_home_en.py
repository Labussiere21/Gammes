#!/usr/bin/env python3
"""build_home_en.py — accueil anglais (en/index.html) à partir de index.html.

L'accueil français est la source. Textes anglais longs : _generator/home_en.html ;
libellés de l'interface : dictionnaire _TR.en déjà présent dans index.html.
À relancer après chaque modification de index.html :  python _generator/build_home_en.py
"""
import html, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = "Interactive bass fretboard: every note | ScalaBass"
D = "See any note across the whole bass fretboard, 4, 5 or 6 strings. Several tunings, right- or left-handed, up to 24 frets. Free, no sign-up."
NAV = {"Manche": "Fretboard", "Gammes": "Scales", "Arpèges": "Arpeggios", "Accords": "Chords", "Intervalles": "Intervals",
       "Analyse": "Analyse", "Tonalités": "Key Index", "Outils": "Tools", "Métronome": "Metronome", "Accordeur": "Tuner",
       "Grilles": "Chord charts", "Notes du manche": "Fretboard trainer", "Oreille": "Ear training"}
TOOLS = {"metronome.html": "/en/metronome/", "accordeur.html": "/en/tuner/", "grilles.html": "/en/chord-charts/",
         "notes-manche.html": "/en/fretboard-trainer/", "oreille.html": "/en/ear-training/", "/fr/guides/": "/en/guides/", "index.html": "/en/"}

s = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
frag = open(os.path.join(ROOT, "_generator", "home_en.html"), encoding="utf-8").read()
intro, texte = frag.split("<!-- intro -->\n")[1].split("<!-- texte -->\n")

def one(pat, rep, s, flags=re.S):
    s, n = re.subn(pat, lambda m: rep, s, count=1, flags=flags)
    if not n: raise SystemExit("introuvable : " + pat[:60])
    return s

s = s.replace('<html lang="fr" data-home="fr">', '<html lang="en" data-home="en">', 1)
s = one(r'<script data-sb-home>.*?</script>', "<script data-sb-home>try{localStorage.setItem('sblang','en')}catch(e){}</script>\n<base href=\"/\">", s)
e = html.escape
s = one(r'<title>.*?</title>', f"<title>{T}</title>", s)
for a in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
    s = one(rf'<meta {a} content="[^"]*">', f'<meta {a} content="{e(D)}">', s)
for a in ('property="og:title"', 'name="twitter:title"'):
    s = one(rf'<meta {a} content="[^"]*">', f'<meta {a} content="{e(T)}">', s)
s = one(r'<meta name="keywords" content="[^"]*">\n', "", s)
s = one(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="https://scalabass.com/en/">', s)
s = one(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="https://scalabass.com/en/">', s)
s = one(r'content="fr_FR"', 'content="en_US"', s)
s = one(r'og:locale:alternate" content="en_US"', 'og:locale:alternate" content="fr_FR"', s)
s = one(r'"name": "ScalaBass — Manche de basse"', '"name": "ScalaBass — Bass fretboard"', s)
s = one(r'"description": "Visualise[^"]*"', f'"description": "{D}"', s)
s = one(r'"url": "https://scalabass.com/"', '"url": "https://scalabass.com/en/"', s)
s = one(r'"inLanguage": "fr"', '"inLanguage": "en"', s)
s = one(r'"audienceType": "[^"]*"', '"audienceType": "Bass players, musicians"', s)
# libellés
en = s[s.index("\n  en:{", s.index("_TR")):]
tr = dict(re.findall(r"(\w+):'((?:[^'\\]|\\.)*)'", en[:en.index("\n  },")]))
s = re.sub(r'(<(\w+)[^>]*\sdata-i18n="(\w+)"[^>]*>)([^<]*)(</\2>)',
           lambda m: m[1] + tr.get(m[3], m[4]).replace("\\'", "'") + m[5], s)
s = s.replace("doc_title:'Bass Fretboard — ScalaBass'", "doc_title:'" + T + "'", 1)
s = one(r'<h1>.*?</h1>', "<h1>The <em>fretboard</em></h1>", s)
s = re.sub(r'(<a href="[^"]*"\s+class="nav-link[^"]*">)([^<]*)(</a>)', lambda m: m[1] + NAV.get(m[2], m[2]) + m[3], s)
h, b = s.split("</head>", 1)
i = b.index("<script>")
nav = re.sub(r'href="([^"]*)"', lambda m: 'href="%s"' % TOOLS.get(m[1], m[1]), b[:i])
nav = nav.replace('active">Basse<', 'active">Bass<').replace('guit-btn">Guitare<', 'guit-btn">Guitar<')
nav = one(r'    <p style="margin-top:10px;font-size:14px">Tu débutes.*?</p>\n', intro, nav)
nav = one(r'<section class="card sb-txt">.*?</section>\n', texte, nav)
s = h + "</head>" + nav + b[i:]
os.makedirs(os.path.join(ROOT, "en"), exist_ok=True)
open(os.path.join(ROOT, "en", "index.html"), "w", encoding="utf-8", newline="\n").write(s)
sm = os.path.join(ROOT, "sitemap.xml")
x = open(sm, encoding="utf-8").read()
if "<loc>https://scalabass.com/en/</loc>" not in x:
    x = x.replace("</urlset>", "  <url><loc>https://scalabass.com/en/</loc></url>\n</urlset>")
    open(sm, "w", encoding="utf-8").write(x)
print("ok en/index.html")
