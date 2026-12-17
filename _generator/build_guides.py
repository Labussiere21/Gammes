"""Guides editoriaux FR (fr/guides/<slug>/index.html) + page d'index fr/guides/.
Contenu : _generator/guides/<slug>.html. Habillage (styles, nav, pied de page) repris de fr/gammes/index.html.
Lancer apres generate.py. Ajoute ses URLs au sitemap (prefixe /fr/guides/)."""
import os, re, json, datetime
BASE = "https://scalabass.com"
HERE = os.path.dirname(__file__)
TODAY = datetime.date.today().isoformat()
GUIDES = [
    {"slug": "gammes-basse-debutant",
     "title": "Gammes de basse pour débuter : lesquelles apprendre et dans quel ordre",
     "h1": "Les gammes de basse pour débuter",
     "desc": "Quelles gammes apprendre en premier à la basse : pentatonique, majeure, mineure, blues, modes. L’ordre conseillé, les tablatures à écouter et comment les travailler."},
    {"slug": "gamme-majeure-basse",
     "title": "La gamme majeure à la basse : formule, doigté, tab et exercices",
     "h1": "La gamme majeure à la basse : le guide complet",
     "desc": "Tout pour jouer la gamme majeure à la basse : formule, doigté sur une octave, tablature à écouter, accords de la gamme, 5 exercices et erreurs à éviter. Gratuit."},
]
EXTRA_CSS = """
    .guide{max-width:760px}
    .guide h2{font-size:21px;font-weight:700;letter-spacing:0;text-transform:none;color:var(--text);margin:36px 0 12px}
    .guide h3{font-size:16px;margin:20px 0 6px}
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

def page(url, title, desc, body, ld):
    esc = lambda s: s.replace('"', "&quot;")
    return f"""<!DOCTYPE html><html lang="fr">
<head>
{head_start}<meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{esc(desc)}">
  <link rel="canonical" href="{url}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{BASE}/og-image.png">
  <meta property="og:site_name" content="ScalaBass">
  <meta property="og:locale" content="fr_FR">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#1a1a20">
  <link rel="icon" href="/favicon.png">
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
  {style}
</head>
<body>
{nav}
<main class="guide">
{body}
</main>
{foot}"""

urls = []
for g in GUIDES:
    url = f"{BASE}/fr/guides/{g['slug']}/"
    content = open(os.path.join(HERE, "guides", g["slug"] + ".html"), encoding="utf-8").read().replace("{{FB_MAJOR}}", fb_major)
    body = (f'<p class="crumbs"><a href="{BASE}/">ScalaBass</a> › <a href="{BASE}/fr/guides/">Guides</a></p>\n'
            f'<h1>{g["h1"]}</h1>\n{content}')
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": g["h1"], "description": g["desc"],
           "inLanguage": "fr", "dateModified": TODAY, "mainEntityOfPage": url,
           "publisher": {"@type": "Organization", "name": "ScalaBass", "url": BASE + "/"}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "ScalaBass", "item": BASE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Guides", "item": BASE + "/fr/guides/"},
              {"@type": "ListItem", "position": 3, "name": g["h1"], "item": url}]}]
    os.makedirs(f"fr/guides/{g['slug']}", exist_ok=True)
    open(f"fr/guides/{g['slug']}/index.html", "w", encoding="utf-8").write(page(url, g["title"] + " | ScalaBass", g["desc"], body, ld))
    urls.append(url)

idx_url = f"{BASE}/fr/guides/"
items = "".join(f'<a href="{BASE}/fr/guides/{g["slug"]}/">{g["h1"]}<small>{g["desc"]}</small></a>' for g in GUIDES)
body = f'<h1>Guides de basse</h1>\n<p class="lead">Des guides pas à pas pour apprendre les gammes et la théorie à la basse, avec tablatures à écouter.</p>\n<div class="glist">{items}</div>'
open("fr/guides/index.html", "w", encoding="utf-8").write(page(idx_url, "Guides de basse : gammes et théorie pas à pas | ScalaBass",
     "Guides gratuits pour apprendre la basse : quelles gammes apprendre en premier, la gamme majeure, doigtés, tablatures et exercices.", body,
     {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Guides de basse", "url": idx_url}))
urls.insert(0, idx_url)

sm = open("sitemap.xml", encoding="utf-8").read()
sm = "\n".join(l for l in sm.split("\n") if "/fr/guides/" not in l)
sm = sm.replace("</urlset>", "".join(f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>")
open("sitemap.xml", "w", encoding="utf-8").write(sm)
print(len(urls), "pages guides")
