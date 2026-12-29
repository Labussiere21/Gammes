"""Dates <lastmod> réelles du sitemap.

Une page ne change de date que si son contenu visible change (titre, description,
texte du <main>), pas quand on relance un générateur ou qu'on retouche le menu
ou le style. Les empreintes sont gardées dans sitemap_dates.json.

La même date est inscrite dans les fiches (« Mis à jour le … » et dateModified) : voir stamp().

Appelé à la fin de chaque générateur ; peut aussi se lancer seul :
    python _generator/sitemap_dates.py
"""
import datetime, hashlib, html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = Path(__file__).with_name("sitemap_dates.json")
BASE = "https://scalabass.com/"


def fingerprint(src):
    src = src.replace("\r\n", "\n")
    head = re.findall(r"<title>.*?</title>|<meta name=\"description\"[^>]*>", src, re.S)[:2]
    body = re.search(r"<main\b.*?</main>", src, re.S) or re.search(r"<body\b.*", src, re.S)
    body = body.group(0) if body else src
    plus = re.search(r"<!-- sb-extra -->.*?<!-- /sb-extra -->", src, re.S)   # carte des outils, parfois hors de <main>
    if plus and plus.group(0) not in body:
        body += plus.group(0)
    body = re.sub(r'<p class="upd".*?</p>', " ", body, flags=re.S)
    body = re.sub(r"<(script|style|nav|footer|header)\b.*?</\1>", " ", body, flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", " ", " ".join(head[:1]) + " " + body))
    desc = re.search(r'content="([^"]*)"', head[1]).group(1) if len(head) > 1 and 'content="' in head[1] else ""
    return hashlib.sha1(" ".join((desc + " " + text).split()).encode("utf-8")).hexdigest()[:12]


MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
MONTHS = "January February March April May June July August September October November December".split()


def stamp(src, p, d):
    """Inscrit la date d dans une fiche (JSON-LD Article + ligne en fin de <main>). Sans effet sur l'empreinte.
    Les guides gèrent leur propre date (build_guides.py)."""
    if "/guides/" in p or '"@type": "Article"' not in src:
        return src
    src = re.sub(r'\n *"dateModified": "[^"]*",', "", src)
    src = re.sub(r'\n *<p class="upd".*?</p>', "", src, flags=re.S)
    y, m, j = map(int, d.split("-"))
    if p.startswith("fr/"):
        txt = (f'Mis à jour le <time datetime="{d}">{"1er" if j == 1 else j} {MOIS[m-1]} {y}</time> · '
               f'<a href="{BASE}fr/a-propos/">Comment ces fiches sont vérifiées</a>')
    else:
        txt = (f'Updated <time datetime="{d}">{MONTHS[m-1]} {j}, {y}</time> · '
               f'<a href="{BASE}en/about/">How these pages are checked</a>')
    src = re.sub(r'(\n *"mainEntityOfPage": "[^"]*",)', lambda k: k[1] + f'\n    "dateModified": "{d}",', src, count=1)
    line = f'  <p class="upd" style="margin-top:32px;font-size:12px;color:var(--muted)">{txt}</p>\n'
    return src.replace("</main>", line + "</main>", 1)


def path_of(url):
    p = url[len(BASE):]
    return p + "index.html" if p == "" or p.endswith("/") else p


def refresh():
    sm = ROOT / "sitemap.xml"
    urls = list(dict.fromkeys(re.findall(r"<loc>(.*?)</loc>", sm.read_text(encoding="utf-8"))))
    old = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    today, new, changed = datetime.date.today().isoformat(), {}, 0
    for u in urls:
        p = path_of(u)
        f = ROOT / p
        if not f.exists():
            print("  ! page absente, retirée du sitemap :", u)
            continue
        src = f.read_text(encoding="utf-8")
        h = fingerprint(src)
        prev = old.get(p)
        if prev and prev[0] == h:
            new[p] = prev
        else:
            new[p] = [h, today]
            changed += 1
        out = stamp(src, p, new[p][1])
        if out != src:
            f.write_text(out, encoding="utf-8")
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    lines += [f"  <url><loc>{u}</loc><lastmod>{new[path_of(u)][1]}</lastmod></url>" for u in urls if path_of(u) in new]
    sm.write_text("\n".join(lines) + "\n</urlset>\n", encoding="utf-8")
    # Les pages d'autres sections, absentes du sitemap le temps d'un générateur, gardent leur date.
    old.update(new)
    keep = {k: v for k, v in sorted(old.items()) if (ROOT / k).exists()}
    STATE.write_text("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in keep.items()) + "\n}\n", encoding="utf-8")
    print(f"  sitemap : {len(new)} URL, {changed} page(s) au contenu modifié")


if __name__ == "__main__":
    refresh()
