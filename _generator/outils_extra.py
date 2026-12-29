"""outils_extra.py — textes de référence sous les outils (réponse directe, tableaux, questions).

extra(outil, langue) renvoie une carte HTML, insérée par build_outils_en.py entre
<!-- sb-extra --> et <!-- /sb-extra --> dans les pages FR et EN. Les tableaux sont calculés.
"""
B = "https://scalabass.com"
EN = ["C", "C♯/D♭", "D", "D♯/E♭", "E", "F", "F♯/G♭", "G", "G♯/A♭", "A", "A♯/B♭", "B"]
FR = ["Do", "Do♯/Ré♭", "Ré", "Ré♯/Mi♭", "Mi", "Fa", "Fa♯/Sol♭", "Sol", "Sol♯/La♭", "La", "La♯/Si♭", "Si"]
NAT = (0, 2, 4, 5, 7, 9, 11)


def table(head, rows):
    h = "".join(f'<th scope="col">{c}</th>' for c in head)
    r = "".join("<tr>" + f'<th scope="row">{x[0]}</th>' + "".join(f"<td>{c}</td>" for c in x[1:]) + "</tr>\n" for x in rows)
    return f'<div class="tbl"><table>\n<thead><tr>{h}</tr></thead>\n<tbody>\n{r}</tbody></table></div>'


def faq(items):
    return "\n".join(f"<h3>{q}</h3>\n<p>{a}</p>" for q, a in items)


def notes_manche(fr):
    N = FR if fr else EN
    strings = [(28, "4", "6"), (33, "3", "5"), (38, "2", "4"), (43, "1", "3"), (59, "–", "2"), (64, "–", "1")]
    rows = []
    for m, b, gt in strings:
        cells = " · ".join(f"<b>{N[(m + f) % 12]}</b>&nbsp;{f}" for f in range(13) if (m + f) % 12 in NAT)
        rows.append((N[m % 12] + ((" aigu" if fr else " (high)") if m == 64 else ""), b, gt, cells))
    if fr:
        return f"""<h2>Toutes les notes naturelles, corde par corde</h2>
<p>Le chiffre après chaque note est le numéro de la case, de 0 (corde à vide) à 12. Les dièses et bémols sont sur les cases qui manquent.</p>
{table(("Corde", "N° basse", "N° guitare", "Notes et cases"), rows)}
<p>Les quatre cordes de la basse portent les mêmes noms que les quatre cordes graves de la guitare, une octave plus bas : apprends-les une fois, elles servent sur les deux instruments.</p>
<h2>Un programme sur quatre semaines</h2>
{table(("Semaine", "Réglage de l'entraîneur", "Objectif"), [
    ("1", "Trouver la note, cases 0 à 5, naturelles, corde de Mi puis de La", "Répondre sans compter les cases"),
    ("2", "Même réglage, cordes de Ré et de Sol, puis toutes", "Changer de corde sans hésiter"),
    ("3", "Cases 0 à 12, naturelles, en alternant Trouver et Nommer", "Utiliser la case 12 comme repère"),
    ("4", "Les 12 notes, cases 0 à 12, séances de 60 secondes", "Battre ton record")])}
<h2>Questions fréquentes</h2>
{faq([
    ("Cet entraîneur est-il gratuit ?", "Oui, entièrement : pas de compte, pas d'application à installer. Il fonctionne dans le navigateur, sur ordinateur, tablette et téléphone."),
    ("Marche-t-il pour la basse et pour la guitare ?", "Oui. Le bouton Basse / Guitare en haut de la page change d'instrument : basse 4 cordes ou guitare 6 cordes, en accordage standard."),
    ("Combien de temps faut-il pour connaître le manche ?", "Cela dépend de toi et de ta régularité. Quelques minutes par jour, une corde à la fois, donnent de meilleurs résultats qu'une longue séance isolée."),
    ("Vaut-il mieux trouver la note ou la nommer ?", "Les deux. Trouver une note sert quand tu lis une grille ; nommer une position sert quand tu veux comprendre ce que tu joues."),
    ("Mes erreurs sont-elles prises en compte ?", "Pendant la séance, l'outil affiche les notes que tu rates le plus, pour savoir quoi retravailler. Ton record de 60 secondes reste dans ton navigateur.")])}
<h2>Pour continuer</h2>
<p><a href="/index.html">Le manche interactif</a> montre toutes les positions d'une note. Ensuite, passe aux <a href="/fr/guides/gammes-basse-debutant/">premières gammes à apprendre</a> ou aux <a href="/fr/arpeges-basse/">arpèges de basse</a>.</p>"""
    return f"""<h2>Every natural note, string by string</h2>
<p>The number after each note is the fret, from 0 (open string) to 12. Sharps and flats sit on the frets that are missing.</p>
{table(("String", "Bass string", "Guitar string", "Notes and frets"), rows)}
<p>The four bass strings have the same names as the four lowest guitar strings, one octave lower: learn them once and they work on both instruments.</p>
<h2>A four-week plan</h2>
{table(("Week", "Trainer settings", "Goal"), [
    ("1", "Find the note, frets 0–5, naturals, E string then A string", "Answer without counting frets"),
    ("2", "Same settings, D and G strings, then all strings", "Change strings without hesitating"),
    ("3", "Frets 0–12, naturals, switching between Find and Name", "Use fret 12 as a landmark"),
    ("4", "All 12 notes, frets 0–12, 60-second sessions", "Beat your best score")])}
<h2>FAQ</h2>
{faq([
    ("Is this fretboard trainer free?", "Yes, completely: no account and no app to install. It runs in the browser on a computer, tablet or phone."),
    ("Does it work for both bass and guitar?", "Yes. The Bass / Guitar switch at the top of the page changes the instrument: 4-string bass or 6-string guitar, in standard tuning."),
    ("How long does it take to learn the fretboard?", "It depends on you and on how regularly you practise. A few minutes a day, one string at a time, works better than one long session."),
    ("Should I find notes or name them?", "Both. Finding a note helps when you read a chord chart; naming a position helps when you want to understand what you are playing."),
    ("Does it track my mistakes?", "During a session, it lists the notes you miss most, so you know what to review. Your 60-second best score stays in your browser."),
    ("What about a 5-string bass?", 'The trainer covers the E, A, D and G strings. For the low B string, see <a href="/en/guides/5-string-bass-fretboard-notes/">the full 5-string bass note chart</a>.')])}
<h2>Where to go next</h2>
<p>The <a href="/en/">interactive fretboard</a> shows every position of a note. After that, move on to <a href="/en/guides/bass-scales-for-beginners/">the first bass scales to learn</a> or to <a href="/en/arpeggios-bass/">bass arpeggios</a>.</p>"""


def metronome(fr):
    tempos = [(50, "Largo"), (70, "Adagio"), (90, "Andante"), (112, "Moderato"), (130, "Allegro"), (165, "Vivace"), (190, "Presto")]
    rows = [(b, n, f"{60000 / b:.0f} ms", f"{30000 / b:.0f} ms", f"{15000 / b:.0f} ms") for b, n in tempos]
    if fr:
        return f"""<h2>Tempos : noms et durées</h2>
<p>Un tempo en BPM est un nombre de battements par minute : à 60 BPM, un temps dure une seconde. Pour trouver la durée d'un temps en millisecondes, divise 60 000 par le tempo.</p>
{table(("BPM", "Nom", "Noire", "Croche", "Double-croche"), rows)}
<h2>Quel réglage pour quel travail ?</h2>
{table(("Tu veux", "Réglage"), [
    ("Monter un passage difficile", "Entraîneur de tempo : + 4 BPM toutes les 4 mesures, en partant d'un tempo où tu joues sans faute"),
    ("Vérifier que tu tiens le tempo", "Mesures muettes : 3 mesures avec clic, 1 mesure en silence"),
    ("Travailler le ternaire", "Swing, ou subdivision en triolets"),
    ("Jouer avec une batterie", "Onglet Groove : rock, pop, funk, disco, reggae ou blues shuffle")])}
<h2>Questions fréquentes</h2>
{faq([
    ("Ce métronome est-il gratuit ?", "Oui, sans compte ni installation. Il fonctionne dans le navigateur, de 20 à 300 BPM."),
    ("Quelles mesures sont disponibles ?", "2/4, 3/4, 4/4, 5/4, 6/4, 7/4, 3/8, 5/8, 6/8, 7/8, 9/8 et 12/8. Tu peux régler l'accent de chaque temps."),
    ("À quel tempo commencer ?", "Au tempo où tu joues le passage sans faute et sans tension, même s'il paraît très lent. Augmente ensuite par petites étapes."),
    ("Comment travailler le groove à la basse ?", "Mets le clic sur les temps 2 et 4 seulement, en coupant l'accent des autres temps, ou joue avec la batterie de l'onglet Groove. Cherche à tomber avec la grosse caisse.")])}
<h2>Pour continuer</h2>
<p>Travaille avec le métronome <a href="/fr/guides/gamme-majeure-basse/">la gamme majeure</a>, <a href="/fr/gammes/penta-min/">la pentatonique mineure</a> ou <a href="/fr/arpeges-basse/">les arpèges de basse</a>.</p>"""
    return f"""<h2>Tempo names and note lengths</h2>
<p>A tempo in BPM is a number of beats per minute: at 60 BPM, one beat lasts one second. To get the length of a beat in milliseconds, divide 60,000 by the tempo.</p>
{table(("BPM", "Name", "Quarter note", "Eighth note", "Sixteenth note"), rows)}
<h2>Which setting for which practice?</h2>
{table(("You want to", "Setting"), [
    ("Build up a difficult passage", "Speed trainer: + 4 BPM every 4 bars, starting from a tempo you can play cleanly"),
    ("Check that you hold the tempo", "Silent bars: 3 bars with the click, 1 bar without"),
    ("Practise a triplet feel", "Swing, or triplet subdivision"),
    ("Play along with drums", "Groove tab: rock, pop, funk, disco, reggae or blues shuffle")])}
<h2>FAQ</h2>
{faq([
    ("Is this metronome free?", "Yes, with no account and nothing to install. It runs in the browser, from 20 to 300 BPM."),
    ("Which time signatures are available?", "2/4, 3/4, 4/4, 5/4, 6/4, 7/4, 3/8, 5/8, 6/8, 7/8, 9/8 and 12/8. You can set the accent of each beat."),
    ("What tempo should I start at?", "The tempo at which you play the passage cleanly and without tension, even if it feels very slow. Then go up in small steps."),
    ("How do bass players practise groove with a metronome?", "Keep the click on beats 2 and 4 only by muting the other beats, or play along with the drums in the Groove tab. Aim to land with the kick drum.")])}
<h2>Where to go next</h2>
<p>Use the metronome with <a href="/en/guides/major-scale-bass/">the major scale on bass</a>, <a href="/en/scales/penta-min/">the minor pentatonic</a> or <a href="/en/arpeggios-bass/">bass arpeggios</a>.</p>"""


def accordeur(fr):
    PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

    def line(s):
        out = []
        for x in s.split():
            base, octv = x[:-1], int(x[-1])
            pc = PC[base[0]] + (base[1:] == "#") - (base[1:] == "b")
            hz = 440 * 2 ** (((octv + 1) * 12 + pc - 69) / 12)
            i = "CDEFGAB".index(base[0])
            nm = (["Do", "Ré", "Mi", "Fa", "Sol", "La", "Si"][i] if fr else base[0]) + base[1:].replace("#", "♯").replace("b", "♭")
            out.append(f"<b>{nm}</b>&nbsp;{hz:.1f}".replace(".", "," if fr else "."))
        return " · ".join(out)
    bass, git = ("Basse", "Guitare") if fr else ("Bass", "Guitar")
    s = (lambda n: f"{n} cordes") if fr else (lambda n: f"{n}-string")
    rows = [(f"{bass} {s(4)}" if fr else f"{s(4)} bass", "Standard", line("E1 A1 D2 G2")),
            (f"{bass} {s(4)}" if fr else f"{s(4)} bass", "Drop D", line("D1 A1 D2 G2")),
            (f"{bass} {s(5)}" if fr else f"{s(5)} bass", "Standard", line("B0 E1 A1 D2 G2")),
            (f"{bass} {s(6)}" if fr else f"{s(6)} bass", "Standard", line("B0 E1 A1 D2 G2 C3")),
            (git, "Standard", line("E2 A2 D3 G3 B3 E4")), (git, "Drop D", line("D2 A2 D3 G3 B3 E4")),
            (git, "DADGAD", line("D2 A2 D3 G3 A3 D4")), (git, "Open G", line("D2 G2 D3 G3 B3 D4"))]
    if fr:
        return f"""<h2>Notes et fréquences des accordages courants</h2>
<p>De la corde la plus grave à la plus aiguë, en hertz, pour un La de référence à 440 Hz.</p>
{table(("Instrument", "Accordage", "Notes et fréquences (Hz)"), rows)}
<p>L'accordeur propose aussi, entre autres, un demi-ton ou un ton plus bas, Drop C, Drop A, Open D, Open E et Open A.</p>
<h2>Questions fréquentes</h2>
{faq([
    ("Comment accorder une basse 4 cordes ?", "De la plus grave à la plus aiguë : Mi, La, Ré, Sol. Joue une corde à vide, regarde l'aiguille et tourne la mécanique jusqu'à ce qu'elle soit verte. Refais un tour à la fin, car tendre une corde peut faire bouger les autres."),
    ("Comment accorder une basse 5 cordes ?", "Si, Mi, La, Ré, Sol. Seule la corde de Si grave s'ajoute. Si le micro l'entend mal, joue l'harmonique naturelle à la 12ᵉ case : c'est la même note, une octave plus haut."),
    ("L'accordeur n'entend pas ma basse, que faire ?", "Vérifie que le navigateur a accès au micro, puis rapproche-toi de l'ampli ou de l'instrument. Les petits micros de téléphone captent mal les graves : l'harmonique de la 12ᵉ case aide."),
    ("Mon son est-il enregistré ?", "Non. L'analyse se fait sur ton appareil, rien n'est envoyé.")])}
<h2>Pour continuer</h2>
<p>Une fois accordé, apprends <a href="/notes-manche.html">les notes du manche</a> ou commence par <a href="/fr/guides/gammes-basse-debutant/">les premières gammes de basse</a>.</p>"""
    return f"""<h2>Notes and frequencies of common tunings</h2>
<p>From the lowest string to the highest, in hertz, with the reference A at 440 Hz.</p>
{table(("Instrument", "Tuning", "Notes and frequencies (Hz)"), rows)}
<p>The tuner also offers, among others, half-step and whole-step down, Drop C, Drop A, Open D, Open E and Open A.</p>
<h2>FAQ</h2>
{faq([
    ("How do you tune a 4-string bass?", "From lowest to highest: E, A, D, G. Play one open string, watch the needle and turn the tuning peg until it turns green. Go round once more at the end, because tightening one string can shift the others."),
    ("How do you tune a 5-string bass?", "B, E, A, D, G. Only the low B string is added. If the microphone struggles with it, play the natural harmonic at the 12th fret: it is the same note, one octave higher."),
    ("Why can't the tuner hear my bass?", "Check that the browser is allowed to use the microphone, then move closer to the amp or the instrument. Small phone microphones pick up low notes poorly: the 12th-fret harmonic helps."),
    ("Is my sound recorded?", "No. The analysis runs on your device and nothing is sent.")])}
<h2>Where to go next</h2>
<p>Once you are in tune, learn <a href="/en/fretboard-trainer/">the notes on the fretboard</a>, see <a href="/en/guides/5-string-bass-fretboard-notes/">the 5-string bass note chart</a>, or start with <a href="/en/guides/bass-scales-for-beginners/">the first bass scales</a>.</p>"""


def oreille(fr):
    names = [("Seconde mineure", "Minor 2nd"), ("Seconde majeure", "Major 2nd"), ("Tierce mineure", "Minor 3rd"), ("Tierce majeure", "Major 3rd"),
             ("Quarte juste", "Perfect 4th"), ("Triton", "Tritone"), ("Quinte juste", "Perfect 5th"), ("Sixte mineure", "Minor 6th"),
             ("Sixte majeure", "Major 6th"), ("Septième mineure", "Minor 7th"), ("Septième majeure", "Major 7th"), ("Octave", "Octave")]
    N, rows = FR if fr else EN, []
    for n, (f_, e_) in enumerate(names, 1):
        s = 0 if n <= 2 else 1 if n <= 8 else 2
        d = n - 5 * s
        if fr:
            st = ("même corde", "corde suivante", "deux cordes plus haut")[s]
            fr_ = "même case" if d == 0 else f"{abs(d)} case{'s' if abs(d) > 1 else ''} plus {'haut' if d > 0 else 'bas'}"
        else:
            st = ("same string", "next string", "two strings up")[s]
            fr_ = "same fret" if d == 0 else f"{abs(d)} fret{'s' if abs(d) > 1 else ''} {'higher' if d > 0 else 'lower'}"
        note = N[n % 12] if n == 6 else N[n % 12].split("/")[-1]   # Do – Mi♭, pas Do – Ré♯
        rows.append((f_ if fr else e_, n, note, f"{st}, {fr_}"))
    if fr:
        return f"""<h2>Les 12 intervalles et leur place sur le manche</h2>
<p>Un intervalle est la distance entre deux notes, comptée en demi-tons : une case = un demi-ton. Les formes ci-dessous valent sur toute la basse 4 cordes, et sur les quatre cordes graves de la guitare.</p>
{table(("Intervalle", "Demi-tons", "Depuis Do", "Position par rapport à la première note"), rows)}
<h2>Un ordre pour apprendre</h2>
<ol>
<li><strong>Octave et quinte juste</strong>, les plus stables.</li>
<li><strong>Tierce majeure et tierce mineure</strong> : elles distinguent un accord majeur d'un accord mineur.</li>
<li><strong>Quarte juste</strong>, en la comparant à la quinte.</li>
<li><strong>Secondes, puis sixtes et septièmes</strong>, une paire à la fois.</li>
<li><strong>Triton</strong>, puis les intervalles descendants et joués ensemble.</li>
</ol>
<h2>Questions fréquentes</h2>
{faq([
    ("Peut-on travailler l'oreille sans l'oreille absolue ?", "Oui. L'oreille relative, c'est-à-dire la reconnaissance des distances entre les notes, se travaille à tout âge. C'est elle que cet outil entraîne."),
    ("Combien de temps par jour ?", "Cinq à dix minutes suffisent, si c'est régulier. Arrête quand l'attention baisse."),
    ("Que peut-on travailler ici ?", "Les 12 intervalles, 9 types d'accords et 10 gammes. Tu choisis lesquels activer, et une explication suit chaque réponse."),
    ("Comment appliquer cela à la basse ?", "Chante l'intervalle, trouve-le sur le manche, puis cherche-le dans une ligne de basse que tu connais.")])}
<h2>Pour continuer</h2>
<p>Vois les intervalles <a href="/intervalles.html">sur le manche de basse</a> ou <a href="/intervalles-guitare.html">de guitare</a>, puis écoute-les dans <a href="/fr/arpeges-basse/">les arpèges</a>.</p>"""
    return f"""<h2>The 12 intervals and where they are on the neck</h2>
<p>An interval is the distance between two notes, counted in semitones: one fret = one semitone. The shapes below work everywhere on a 4-string bass, and on the four lowest guitar strings.</p>
{table(("Interval", "Semitones", "From C", "Position relative to the first note"), rows)}
<h2>An order to learn them</h2>
<ol>
<li><strong>Octave and perfect fifth</strong>, the most stable.</li>
<li><strong>Major third and minor third</strong>: they tell a major chord from a minor one.</li>
<li><strong>Perfect fourth</strong>, by comparing it with the fifth.</li>
<li><strong>Seconds, then sixths and sevenths</strong>, one pair at a time.</li>
<li><strong>Tritone</strong>, then descending intervals and notes played together.</li>
</ol>
<h2>FAQ</h2>
{faq([
    ("Can you train your ear without perfect pitch?", "Yes. Relative pitch, meaning recognising the distance between notes, can be trained at any age. That is what this tool works on."),
    ("How long should I practise each day?", "Five to ten minutes is enough if you do it regularly. Stop when your attention drops."),
    ("What can I practise here?", "All 12 intervals, 9 chord types and 10 scales. You choose which ones to switch on, and an explanation follows every answer."),
    ("How do I apply this to the bass?", "Sing the interval, find it on the neck, then look for it in a bass line you know.")])}
<h2>Where to go next</h2>
<p>Learn <a href="/en/fretboard-trainer/">where the notes are on the fretboard</a>, then hear the intervals inside <a href="/en/arpeggios-bass/">bass arpeggios</a> and <a href="/en/scales/">bass scales</a>.</p>"""


def grilles(fr):
    if fr:
        return f"""<h2>Lire et écrire une grille : les signes utiles</h2>
{table(("Tu écris", "Ce que cela veut dire"), [
    ("<kbd>C</kbd> &nbsp;<kbd>Cm7</kbd> &nbsp;<kbd>G7</kbd>", "Un accord par mesure : Do majeur, Do mineur 7, Sol 7"),
    ("<kbd>C Bb</kbd>", "Deux accords dans la même mesure"),
    ("<kbd>C/E</kbd>", "Do majeur avec Mi à la basse"),
    ("<kbd>%</kbd>", "On rejoue la mesure précédente"),
    ("Début et fin de reprise", "Le passage se joue plusieurs fois"),
    ("Case 1 et case 2", "Fin différente au premier et au deuxième passage")])}
<h2>Exemple : un blues de 12 mesures en La</h2>
{table(("Mesures", "1", "2", "3", "4"), [("1 à 4", "A7", "D7", "A7", "A7"), ("5 à 8", "D7", "D7", "A7", "A7"), ("9 à 12", "E7", "D7", "A7", "E7")])}
<p>C'est une version courante, avec un passage rapide au IV en mesure 2 et un retour au V en mesure 12.</p>
<h2>Questions fréquentes</h2>
{faq([
    ("Cet éditeur de grilles est-il gratuit ?", "Oui, export PDF compris, sans compte ni installation."),
    ("Quelle différence entre une grille et une partition ?", "La grille donne les accords et la forme du morceau, mesure par mesure. Elle ne donne ni la mélodie ni la ligne exacte : à toi de construire ton accompagnement."),
    ("Que joue un bassiste sur une grille ?", "Au début, la fondamentale de chaque accord sur le premier temps. Ajoute ensuite la quinte, l'octave, puis les autres notes de l'arpège."),
    ("Où sont enregistrés mes morceaux ?", "Dans ton navigateur, sur ton appareil. Pour les retrouver ailleurs, enregistre un fichier .grille ou copie le lien de partage.")])}
<h2>Pour continuer</h2>
<p>Pour jouer sur ta grille : <a href="/fr/arpeges-basse/">les arpèges de basse</a>, <a href="/fr/accords-guitare/">les accords de guitare</a> et <a href="/metronome.html">le métronome avec batterie</a>.</p>"""
    return f"""<h2>Reading and writing a chord chart: the symbols</h2>
{table(("You write", "What it means"), [
    ("<kbd>C</kbd> &nbsp;<kbd>Cm7</kbd> &nbsp;<kbd>G7</kbd>", "One chord per bar: C major, C minor 7, G7"),
    ("<kbd>C Bb</kbd>", "Two chords in the same bar"),
    ("<kbd>C/E</kbd>", "C major with E in the bass"),
    ("<kbd>%</kbd>", "Play the previous bar again"),
    ("Repeat start and end", "The passage is played several times"),
    ("1st and 2nd endings", "A different ending the first and second time")])}
<h2>Example: a 12-bar blues in A</h2>
{table(("Bars", "1", "2", "3", "4"), [("1–4", "A7", "D7", "A7", "A7"), ("5–8", "D7", "D7", "A7", "A7"), ("9–12", "E7", "D7", "A7", "E7")])}
<p>This is a common version, with a quick change to the IV chord in bar 2 and a return to the V chord in bar 12.</p>
<h2>FAQ</h2>
{faq([
    ("Is this chord chart maker free?", "Yes, PDF export included, with no account and nothing to install."),
    ("What is the difference between a chord chart and sheet music?", "A chord chart gives the chords and the form of the song, bar by bar. It does not give the melody or the exact part: you build your own accompaniment."),
    ("What does a bass player play from a chord chart?", "To begin with, the root of each chord on beat one. Then add the fifth, the octave and the other notes of the arpeggio."),
    ("Where are my songs saved?", "In your browser, on your device. To use them elsewhere, save a .grille file or copy the share link.")])}
<h2>Where to go next</h2>
<p>To play over your chart: <a href="/en/arpeggios-bass/">bass arpeggios</a>, <a href="/en/chords-guitar/">guitar chords</a> and <a href="/en/metronome/">the metronome with drums</a>.</p>"""


PAGES = {"notes-manche.html": notes_manche, "metronome.html": metronome, "accordeur.html": accordeur,
         "oreille.html": oreille, "grilles.html": grilles}


def extra(page, lang):
    return ('<!-- sb-extra -->\n<section class="card"><div class="prose extra">\n' + PAGES[page](lang == "fr")
            + "\n</div></section>\n<!-- /sb-extra -->\n")
