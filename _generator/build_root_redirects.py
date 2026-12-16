"""Pages de redirection pour les dossiers de tonalite (fr/gammes/re/, en/chords-guitar/d-sharp/...).
Ces dossiers n'avaient pas d'index.html : Google les explorait et tombait sur une 404.
Chaque page renvoie vers la page principale de la section (noindex, canonique vers la section).
A relancer apres ajout d'une section. Ne touche pas au sitemap."""
import os
BASE = "https://scalabass.com"
SECTIONS = ["fr/gammes", "fr/gammes-guitare", "fr/accords-guitare", "fr/arpeges-basse", "fr/arpeges-guitare",
            "en/scales", "en/scales-guitar", "en/chords-guitar", "en/arpeggios-bass", "en/arpeggios-guitar"]
TPL = """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={url}">
<title>ScalaBass</title>
</head>
<body><p><a href="{url}">{txt}</a></p></body>
</html>
"""
n = 0
for sec in SECTIONS:
    lang = sec.split("/")[0]
    url = f"{BASE}/{sec}/"
    txt = "Voir toutes les pages" if lang == "fr" else "See all pages"
    for d in sorted(os.listdir(sec)):
        p = os.path.join(sec, d)
        if os.path.isdir(p) and not os.path.exists(os.path.join(p, "index.html")):
            with open(os.path.join(p, "index.html"), "w", encoding="utf-8") as f:
                f.write(TPL.format(lang=lang, url=url, txt=txt))
            n += 1
print(n, "pages de redirection ecrites")
