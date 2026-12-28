#!/usr/bin/env python3
"""scale_types.py — une page par gamme, toutes tonalités confondues.

  fr/gammes/<gamme>/   en/scales/<scale>/   fr/gammes-guitare/<gamme>/   en/scales-guitar/<scale>/

Répond aux recherches sans tonalité (« arabic scale bass », « gamme hijaz »).
Chaque page renvoie vers ses 12 fiches par tonalité.

    python _generator/scale_types.py            # les 98 gammes × 4
    python _generator/scale_types.py hijaz major   # seulement celles-ci

À lancer après generate.py et generate_guitar.py (ils réécrivent leur partie du sitemap).
"""
import datetime, re, sys
from jinja2 import Environment, FileSystemLoader
import generate as g
import generate_guitar as gg
import sb_common as sb
import scale_notes

BASE = g.BASE_URL
# Tonalité d'exemple : l'usage quand il existe, sinon La (mineures) ou Do (majeures)
EXAMPLE = {"hijaz": "D", "hijaz_kar": "C", "bayati": "D", "nahawand": "C", "rast": "C", "saba": "D", "kurd": "D", "nikriz": "C",
           "phryg_dom": "E", "altered": "G", "lydian": "F", "mixolydian": "G", "dorian": "D", "phrygian": "E", "locrian": "B"}
MODES = {"dorian", "phrygian", "lydian", "mixolydian", "locrian"}
MODE_WORDS = ("Dorien", "Phrygien", "Lydien", "Mixolydien", "Locrien", "Ionien", "Super Locrien", "Ultraphrygien")
PROPER = ("Hijaz", "Bayati", "Nahawand", "Rast", "Nikriz", "Saba", "Kurd", "Hirajoshi", "Insen", "Kumoi", "Iwato", "Yo",
          "Bhairav", "Todi", "Kafi", "Kalyan", "Purvi", "Marwa", "Pelog", "Prometheus", "Man Gong", "Rock")

# Position -> cases par corde (Mi, La, Ré, Sol), La mineur pentatonique, basse 4 cordes
PENTA_MIN = {1: ((5, 8), (5, 7), (5, 7), (5, 7)), 2: ((8, 10), (7, 10), (7, 10), (7, 9)),
             3: ((10, 12), (10, 12), (10, 12), (9, 12)), 4: ((12, 15), (12, 15), (12, 14), (12, 14)),
             5: ((15, 17), (15, 17), (14, 17), (14, 17))}
OPEN = (28, 33, 38, 43)

def penta_min_positions():
    """Les 5 positions de la pentatonique mineure (page basse FR) : tableau, tablatures et sons calculés."""
    cordes, rows, tabs = ("Mi", "La", "Ré", "Sol"), "", ""
    for p, shape in PENTA_MIN.items():
        midi = [o + f for o, fr in zip(OPEN, shape) for f in fr]
        assert all(m % 12 in (9, 0, 2, 4, 7) for m in midi) and midi == sorted(midi)
        roots = ", ".join(f"{c} case {f}" for c, o, fr in zip(cordes, OPEN, shape) for f in fr if (o + f) % 12 == 9)
        rows += (f'<tr><th scope="row"><a href="#position-{p}">{p}</a></th>'
                 + "".join(f"<td>{a} - {b}</td>" for a, b in shape) + f"<td>{roots}</td></tr>\n")
        lines = ["", "", "", ""]
        for i, fr in enumerate(shape):
            for f in fr:
                for j in range(4):
                    lines[j] += "-" + (str(f) if i == j else "-" * len(str(f)))
        tab = "\n".join(f"{n}|{lines[j]}-|" for n, j in (("G", 3), ("D", 2), ("A", 1), ("E", 0)))
        tabs += (f'<h3 id="position-{p}">Position {p}</h3>\n<pre class="tab">{tab}</pre>\n'
                 f'<button class="play sm" type="button" data-play="{",".join(map(str, midi))}" data-inst="bass">▶ Écouter la position {p}</button>\n')
    src = (g.REPO_ROOT / "_generator" / "extras" / "penta-min-positions.html").read_text(encoding="utf-8")
    return src.replace("{{ROWS}}", rows).replace("{{TABS}}", tabs)

def noun(scale, lang):
    """« gamme majeure », « mode dorien », « gamme Hijaz » / « major scale », « Dorian mode »."""
    if lang == "fr":
        lab = scale["label"]
        kind = "mode" if lab.startswith(MODE_WORDS) else "gamme"
        if not lab.startswith(PROPER):
            lab = lab[0].lower() + lab[1:]
        lab = lab.replace("super Locrien", "super locrien").replace("nigmatique", "nigmatique").replace("enigmatique", "énigmatique")
        if lab.startswith("demi-dim"):
            lab = "demi-diminuée"
        return kind, f"{kind} {lab}"
    lab = scale.get("label_en", scale["label"])
    return "scale", f"{lab} scale"

def ctx(scale, lang, inst):
    fr, bass = lang == "fr", inst == "bass"
    sec = sb.SECTION[(inst, lang)][0]
    base = f"{BASE}/{sec}"
    slug = g.scale_slug(scale["id"])
    ex = EXAMPLE.get(scale["id"], "A" if scale["fam"] == "min" else "C")
    root = next(r for r in g.ROOTS if r["name"] == ex)
    raw = g.build_scale(ex, scale["ls"], scale["iv"])
    label = g._label(scale, lang)
    kind, name = noun(scale, lang)
    N, n = name[0].upper() + name[1:], len(scale["iv"])
    show = lambda x: g.fr_note(x) if fr else g.pretty(x)
    exs, notes = show(ex), " – ".join(show(x) for x in raw)
    X = sb.scale_extras(root, scale, lang, inst, raw, label)
    f = " ".join(X["formula"])
    al = g.scale_aliases(scale, lang)
    la, une, elle = ("le", "un", "il") if kind == "mode" else ("la", "une", "elle")
    La = la.capitalize()
    where = ("à la basse" if bass else "à la guitare") if fr else ("on bass" if bass else "on guitar")
    keys = [{"name": g.fr_note(r["name"]) if fr else g.pretty(r["name"]),
             "href": f"{base}/{r['slug'] if fr else r['slug_en']}/{slug}/",
             "notes": " – ".join(show(x) for x in g.build_scale(r["name"], scale["ls"], scale["iv"]))} for r in g.ROOTS]
    same = [r for r in g.related_scales(scale, lang) if r["same_notes"]]
    rel = g.related_scales(scale, lang)
    ivs = g.interval_str(scale["iv"])
    tonic = X["tonic_name"]
    desc = scale_notes.corrected_desc(scale["id"], lang) or \
        (g.SCALE_DESCS if fr else g.SCALE_DESCS_EN).get(scale["id"]) or \
        (g.GROUP_DESCS if fr else g.GROUP_DESCS_EN).get(scale["group"], "")
    if fr:
        title = f"{N} {where} : notes, manche et tab"
        answer = f"{La} {name} a {n} notes. Sa formule est {f}. En {exs}, cela donne : {notes}."
        faq = [(f"Quelles sont les notes {'du' if kind == 'mode' else 'de la'} {name} ?",
                f"Cela dépend de la tonique. En {exs} : {notes}. Pour les autres tonalités, applique la même formule ({f}) ou regarde le tableau ci-dessus."),
               (f"Sur quel accord jouer {la} {name} ?",
                f"Le point de départ est l'accord construit sur la tonique. En {exs}, c'est {tonic}. Commence et termine tes phrases sur une note de cet accord."),
               (f"Comment changer de tonalité {where} ?",
                "Déplace la même forme pour que la première note tombe sur la nouvelle tonique. Une case vers l'aigu monte tout d'un demi-ton.")]
        if same:
            s = ", ".join(r["label"] for r in same)
            faq.append((f"{La} {name} a-t-{elle} d'autres noms ?",
                        f"Oui, les mêmes intervalles portent aussi {'ce nom' if len(same) == 1 else 'ces noms'} : {s}. Les notes sont identiques ; c'est le contexte musical et la façon de jouer qui changent."))
        meta = f"{N} {where} : formule {f}, notes dans les 12 tonalités, manche, tablature et écoute. En {exs} : {notes}."
        if len(meta) > 160: meta = f"{N} {where} : formule {f}, notes dans les 12 tonalités, manche, tablature et écoute audio. Gratuit."
    else:
        title = f"{N} for {'Bass' if bass else 'Guitar'}: Notes in All 12 Keys, Tab & Audio".replace(" scale ", " Scale ")
        if len(title) > 65: title = f"{N} for {'Bass' if bass else 'Guitar'}: Notes in All Keys".replace(" scale ", " Scale ")
        answer = f"The {name} has {n} notes. Its formula is {f}. In {exs}, that gives: {notes}."
        faq = [(f"What are the notes of the {name}?",
                f"It depends on the root. In {exs}: {notes}. For any other key, apply the same formula ({f}) or use the table above."),
               (f"Which chord fits the {name}?",
                f"Start with the chord built on the root. In {exs}, that is {tonic}. Start and end your phrases on a note of that chord."),
               (f"How do I change key {where}?",
                "Move the same shape so that its first note lands on the new root. One fret up raises everything by a semitone.")]
        if same:
            s = ", ".join(r["label"] for r in same)
            faq.append((f"Does the {name} have other names?",
                        f"Yes, the same intervals are also called {s}. The notes are identical; the musical context and the phrasing are what change."))
        meta = f"{N} {where}: formula {f}, notes in all 12 keys, fretboard, tab and audio. In {exs}: {notes}."
        if len(meta) > 160: meta = f"{N} {where}: formula {f}, notes in all 12 keys, fretboard, tab and audio playback. Free."
    url = f"{base}/{slug}/"
    alt = {l: f"{BASE}/{sb.SECTION[(inst, l)][0]}/{slug}/" for l in ("fr", "en")}
    hub = {("bass", "fr"): "Gammes de basse", ("bass", "en"): "Bass scales",
           ("guitar", "fr"): "Gammes de guitare", ("guitar", "en"): "Guitar scales"}[(inst, lang)]
    oi = "guitar" if bass else "bass"
    c = dict(X)
    c.update(sb.site_nav(lang, inst))
    c.update(lang=lang, instrument=inst, root=root, scale=scale, label=label, BASE_URL=BASE, nav_base=base, hub_name=hub,
        page_url=url, canonical_url=url, alt_url_fr=alt["fr"], alt_url_en=alt["en"], ui_title=title, ui_meta_desc=meta,
        ui_og_title=title, ui_og_desc=meta, ui_schema_head=f"{N} {where}", ui_schema_desc=meta,
        breadcrumb_ld=sb.breadcrumb_ld([("ScalaBass", BASE + "/"), (hub, base + "/"), (label, url)]),
        ui_h1=f"{N} {where}", aliases=al, answer=answer, keys=keys, faq=faq, related=rel, desc=desc,
        ui_aka="Autres noms" if fr else "Also called", ui_root="Tonique" if fr else "Root",
        ui_keys_title=(f"Notes dans les 12 tonalités" if fr else "Notes in all 12 keys"),
        ui_keys_hint=("Clique sur une tonique pour voir sa fiche complète : positions, accords et conseils de travail." if fr
                      else "Click a root to open its full page: positions, chords and practice tips."),
        ui_about="À propos" if fr else "About this scale", ui_faq="Questions fréquentes" if fr else "FAQ",
        ui_same_notes="mêmes notes" if fr else "same notes", ui_related="Voir aussi" if fr else "Related scales",
        ui_cta_text=("Change de tonique, de nombre de cordes et d'accordage dans l'appli interactive." if fr
                     else "Change the root, number of strings and tuning in the interactive app."),
        ui_cta_btn="Ouvrir dans l'appli →" if fr else "Open in the app →",
        app_link=f"{BASE}/{'gammes' if bass else 'gammes-guitare'}.html#root={ex.replace('#', '%23')}&scale={scale['id']}",
        other_href=f"{BASE}/{sb.SECTION[(oi, lang)][0]}/{slug}/",
        other_text=(f"{N} {'à la guitare' if bass else 'à la basse'}" if fr else f"{N} {'on guitar' if bass else 'on bass'}"))
    if (scale["id"], inst, lang) == ("penta_min", "bass", "fr"):
        t = "Gamme pentatonique mineure à la basse : les 5 positions"
        m = "Les 5 positions de la gamme pentatonique mineure à la basse : cases, tablatures à écouter, fondamentales et exercice. Exemple en La, puis dans les 12 tonalités."
        c.update(ui_title=t, ui_og_title=t, ui_h1=t, ui_schema_head=t, ui_meta_desc=m, ui_og_desc=m, ui_schema_desc=m,
            answer="La gamme pentatonique mineure se joue en cinq positions qui couvrent tout le manche. En La, ses notes sont "
                   "La, Do, Ré, Mi et Sol. Commence par la position 1, cases 5 à 8 : sa première note est la fondamentale, La, sur la corde de Mi.",
            positions_html=penta_min_positions(),
            faq=faq + [
                ("Faut-il connaître les cinq positions pour débuter ?",
                 "Non. La position 1 suffit pour commencer ; ajoute la 2 quand tu joues la première sans regarder."),
                ("Quelle différence avec la gamme blues ?",
                 "La gamme blues mineure ajoute une note, la quinte diminuée : Mi♭ en La, par exemple case 6 de la corde de La."),
                ("La numérotation des positions est-elle toujours la même ?",
                 "Non, elle peut varier selon les méthodes. Ici, la position 1 commence sur la fondamentale.")])
    return sec, slug, url, c

def main(only=None):
    env = Environment(loader=FileSystemLoader(str(g.TMPL_DIR)), autoescape=True)
    tpl = env.get_template("scale_type.html.jinja2")
    urls = []
    for inst in ("bass", "guitar"):
        for scale in g.SCALE_DEFS:
            slug = g.scale_slug(scale["id"])
            if only and slug not in only:
                continue
            for lang in ("fr", "en"):
                sec, slug, url, c = ctx(scale, lang, inst)
                out = g.REPO_ROOT / sec / slug
                out.mkdir(parents=True, exist_ok=True)
                (out / "index.html").write_text(tpl.render(**c), encoding="utf-8")
                urls.append(url)
    sm = g.REPO_ROOT / "sitemap.xml"
    s = sm.read_text(encoding="utf-8")
    today = datetime.date.today().isoformat()
    drop = set(urls)
    s = "\n".join(l for l in s.split("\n") if (re.findall(r"<loc>(.*?)</loc>", l) or [""])[0] not in drop)
    s = s.replace("</urlset>", "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>")
    sm.write_text(s, encoding="utf-8")
    print(len(urls), "pages par gamme")

if __name__ == "__main__":
    main(set(sys.argv[1:]))
    import sitemap_dates; sitemap_dates.refresh()
