"""chord_alt.py — contenu dédié aux pages d'accords altérés (7alt), 12 toniques, FR/EN.

Appelé par generate_chords_guitar.py après chord_extras(). Tout est calculé depuis la tonique ;
chaque position est vérifiée (fondamentale ou version sans fondamentale, tierce, septième, tensions altérées)."""
import sb_common as sb

OPEN = sb.GUITAR_OPEN
ROLE = {0: "1", 1: "♭9", 3: "♯9", 4: "3", 6: "♭5", 8: "♯5", 10: "♭7"}

def _code(fa):
    sep = "-" if any(f is not None and f >= 10 for f in fa) else ""
    return sep.join("x" if f is None else str(f) for f in fa)

def _shapes(rpc):
    f = (rpc - OPEN[0]) % 12                 # fondamentale corde de Mi grave
    a = (rpc - OPEN[1]) % 12 or 12           # fondamentale corde de La
    e = [f, None, f, f + 1, f + 1, f + 1]
    return [("root6", e, [2, None, 1, 3, 3, 3]),
            ("rootless", [None, None] + e[2:], [None, None, 1, 2, 2, 2]),
            ("root5", [None, a, a - 1, a, a + 1, a + 1], [None, 2, 1, 3, 4, 4])]

def alt_extras(root, chord, lang, ctx):
    fr = lang == "fr"
    rn, rpc = sb.root_ascii(root), root["pc"]
    n = lambda step, semi: sb.show(sb.spell(rn, step, semi), lang)
    R, third, sev = sb.show(rn, lang), n(2, 4), n(6, 10)
    b9, s9, b5, s5 = n(1, 1), n(1, 3), n(4, 6), n(4, 8)
    names = {rpc: R, (rpc + 4) % 12: third, (rpc + 10) % 12: sev, (rpc + 1) % 12: b9,
             (rpc + 3) % 12: s9, (rpc + 6) % 12: b5, (rpc + 8) % 12: s5}
    sym = f"{R}7alt"
    target = n(3, 5)                                   # accord de résolution
    # substitution tritonique : même tierce et septième, inversées
    tri = sb.show(next(r[0] for r in sb.ROOT_SLUGS if sb.pc_of(r[0]) == (rpc + 6) % 12), lang)
    diags = []
    for kind, fa, fingers in _shapes(rpc):
        ivs = {(OPEN[s] + f - rpc) % 12 for s, f in enumerate(fa) if f is not None}
        assert {4, 10} <= ivs and ivs <= set(ROLE) and ivs & {1, 3} and ivs & {6, 8}, (rn, fa)
        assert (0 in ivs) == (kind != "rootless")
        code = _code(fa)
        roles = " ".join(ROLE[(OPEN[s] + f - rpc) % 12] for s, f in enumerate(fa) if f is not None)
        label = {"root6": ("La plus simple avec fondamentale", "Easiest with the root"),
                 "rootless": ("Sans fondamentale (avec un bassiste)", "Rootless (with a bass player)"),
                 "root5": ("Fondamentale sur la corde de La", "Root on the A string")}[kind][0 if fr else 1]
        diags.append({"svg": sb.chord_svg({"frets": fa, "fingers": fingers}, rpc, names,
                        f"{'Accord ' if fr else ''}{sym}{'' if fr else ' guitar chord'} ({code})"),
                      "kind": label, "code": code, "roles": roles,
                      "midi": ",".join(str(OPEN[s] + f) for s, f in enumerate(fa) if f is not None)})
    easy, rootless = diags[0]["code"], diags[1]["code"]
    slug = root["slug"] if fr else root["slug_en"]
    slug = root.get("canonical_slug" if fr else "canonical_slug_en", slug)
    alt_url = f"{sb.BASE_URL}/{'fr/gammes-guitare' if fr else 'en/scales-guitar'}/{slug}/altered/"
    alt_bass = f"{sb.BASE_URL}/{'fr/gammes' if fr else 'en/scales'}/{slug}/altered/"
    mel = n(1, 1)
    sc = " – ".join(sb.show(x, lang) for x in ctx["alt_scale_notes"])
    if fr:
        out = {
            "ui_title": f"Accord {sym} à la guitare : position facile ({easy})",
            "ui_meta_desc": f"{sym} facile : {easy}. Notes {R}, {third}, {sev} plus les tensions ♭9, ♯9, ♭5, ♯5. 3 positions avec le son, la gamme à jouer et la résolution.",
            "ui_h1": f"Accord {sym} à la guitare",
            "answer": f"La position la plus simple de {sym} est {easy}, de la corde grave à la corde aiguë. « Alt » veut dire que la quinte et la neuvième sont altérées : on garde {R}, {third} et {sev}, puis on ajoute une ou plusieurs tensions parmi {b9}, {s9}, {b5} et {s5}.",
            "ui_diag_title": f"3 positions de {sym}, de la plus simple à la plus riche",
            "ui_choice": f"Quelles notes choisir dans {sym} ?",
            "th": ("Rôle", "Note", "Effet"),
            "rows": [("Obligatoires : 3 et ♭7", f"{third} et {sev}", "Elles définissent l'accord de dominante."),
                     ("♭9", b9, "Sombre, tendue. La plus courante avec ♯5."),
                     ("♯9", s9, "Mordante, couleur blues."),
                     ("♭5", b5, "Instable, proche de la substitution tritonique."),
                     ("♯5", s5, f"Reste en place quand on résout sur {target}m."),
                     ("À éviter : quinte et neuvième justes", f"{n(4, 7)} et {n(1, 2)}", "Elles annulent la couleur altérée.")],
            "faq": [(f"Sur quel accord {sym} se résout-il ?",
                     f"Sur {target}m le plus souvent, ou sur {target} majeur. Essaie {easy}, puis {target}m : {b9} descend sur {n(4, 7)}, {third} monte sur {target}. C'est ce mouvement qu'on entend comme une résolution."),
                    (f"Quelle gamme jouer sur {sym} ?",
                     f"La gamme altérée de {R} : {sc}. Ce sont les mêmes notes que {mel} mineur mélodique."),
                    (f"{sym} et {tri}9, c'est la même chose ?",
                     f"Presque. La version sans fondamentale {rootless} contient les mêmes notes que {tri}9 sans sa fondamentale. C'est la substitution tritonique : le bassiste joue {R} ou {tri}, et la même position marche."),
                    (f"Que joue la basse sur {sym} ?",
                     f"La fondamentale {R}, puis {third} et {sev}. Évite la quinte juste {n(4, 7)}, qui frotte avec les quintes altérées de la guitare.")],
            "links": [(alt_url, f"Gamme altérée de {R} à la guitare"), (alt_bass, f"Gamme altérée de {R} à la basse")],
            "ui_faq": "Bon à savoir"}
    else:
        out = {
            "ui_title": f"{sym} Guitar Chord: Easy Shape ({easy}), Notes & Scale",
            "ui_meta_desc": f"{sym} made easy: play {easy}. Notes {R}, {third}, {sev} plus altered tensions ♭9, ♯9, ♭5, ♯5. 3 shapes with audio, the scale to use and how to resolve it.",
            "ui_h1": f"{sym} guitar chord",
            "answer": f"The easiest way to play {sym} is {easy}, from the low E string to the high E string. “Alt” means the fifth and the ninth are altered: keep {R}, {third} and {sev}, then add one or more tensions from {b9}, {s9}, {b5} and {s5}.",
            "ui_diag_title": f"3 {sym} shapes, from easiest to richest",
            "ui_choice": f"Which notes can you use in {sym}?",
            "th": ("Role", "Note", "Effect"),
            "rows": [("Required: 3 and ♭7", f"{third} and {sev}", "They define the dominant chord."),
                     ("♭9", b9, "Dark and tense. The most common partner for ♯5."),
                     ("♯9", s9, "Biting, bluesy colour."),
                     ("♭5", b5, "Unstable, close to the tritone substitution."),
                     ("♯5", s5, f"Stays in place when you resolve to {target}m."),
                     ("Avoid: natural 5th and 9th", f"{n(4, 7)} and {n(1, 2)}", "They cancel the altered colour.")],
            "faq": [(f"What chord does {sym} resolve to?",
                     f"Usually {target}m, or {target} major. Play {easy}, then {target}m: {b9} falls to {n(4, 7)} and {third} rises to {target}. That movement is what you hear as a resolution."),
                    (f"What scale do you play over {sym}?",
                     f"The {R} altered scale: {sc}. It has the same notes as {mel} melodic minor."),
                    (f"Is {sym} the same as {tri}9?",
                     f"Almost. The rootless shape {rootless} has the same notes as {tri}9 without its root. This is the tritone substitution: the bass can play {R} or {tri}, and the same shape works."),
                    (f"What should the bass play on {sym}?",
                     f"The root {R}, then {third} and {sev}. Avoid the natural fifth {n(4, 7)}: it clashes with the altered fifths on the guitar.")],
            "links": [(alt_url, f"{R} altered scale on guitar"), (alt_bass, f"{R} altered scale on bass")],
            "ui_faq": "Good to know"}
    out["diagrams"] = diags
    out["special"] = True
    out["ui_og_title"] = out["ui_schema_head"] = out["ui_title"]
    out["ui_og_desc"] = out["ui_schema_desc"] = out["ui_meta_desc"]
    return out
