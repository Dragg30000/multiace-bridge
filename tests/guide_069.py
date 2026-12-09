"""0.69.0 : guide d'utilisation PDF (0.69.1 : dans les 7 langues du plugin, textes des 5 autres dans guide_069_langs.py), A4, avec les captures de test/images_069.py.
Sortie : test/shots/guide_069/multiACE_Bridge_Guide_FR.pdf et _EN.pdf (le bouton « Guide » du plugin ouvre ceux du
dépôt GitHub, docs/)."""
import base64, os, sys, tempfile
sys.path.insert(0, "/home/claude/prive")
import importlib.util, types
S0 = tempfile.mkdtemp()
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0)))
sp = importlib.util.spec_from_file_location("mb", "/home/claude/prive/multiace_bridge_any.py"); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
from playwright.sync_api import sync_playwright
IM = "/home/claude/prive/test/shots/images_069"
OUT = "/home/claude/prive/test/shots/guide_069"; os.makedirs(OUT, exist_ok=True)

def img(name, lang, w="100%", cap=""):
    p = os.path.join(IM, name % lang)
    ext = "jpeg" if p.endswith(".jpg") else "png"
    return ('<figure style="width:%s"><img src="data:image/%s;base64,%s">%s</figure>'
            % (w, ext, base64.b64encode(open(p, "rb").read()).decode(), ("<figcaption>%s</figcaption>" % cap) if cap else ""))

G = {}
G["fr"] = [
 ("cover", None),
 ("1. Installer et brancher", """
<p>multiACE Bridge est un plugin d’OrcaSlicer 2.5 pour la Snapmaker U1. Avec <b>multiACE</b> (le projet de decay71) installé sur la U1, il gère tes MMU (tes ACE), tes bobines et l’impression. Sans multiACE, il montre l’impression, la caméra et l’historique, charge et décharge les têtes et imprime quand même.</p>
<ol><li>Dans OrcaSlicer : <b>Plugins › Orca Cloud</b>, abonne-toi à <b>multiACE Bridge</b>, puis <b>coche-le</b> dans Plugins.</li>
<li><b>Réglages de départ</b> (au premier lancement) : la langue, <b>tes U1</b> (nom et adresse, bouton <b>Tester</b>), et les options.</li>
<li>Première connexion : OrcaSlicer demande l’accès réseau à ta U1. Réponds <b>Oui</b>, une fois.</li>
<li>Le plugin ajoute l’étape <b>« multiACE : envoyer au Preflight »</b> à tes profils de traitement de la U1 : <b>enregistre le profil</b> pour la garder.</li>
<li>Perdu ? Le bouton <b>Guide</b> en bas du panneau ouvre ce guide.</li></ol>
<p class="note">Le plugin ne fait jamais rien tout seul sur la U1 : chaque action part d’un clic. Les actions s’enchaînent dans une file d’attente, avec un homing automatique si besoin (option).</p>"""),
 ("2. Le panneau", """
<p>Le panneau est à droite d’OrcaSlicer. En haut : le nom de la U1 et son état, puis <b>Masquer</b>, <b>Options</b> et <b>Actualiser</b>.</p>
<div class="two">%(panel)s<div>
<h3>Impression en cours</h3><p>L’état, le pourcentage, <b>Pause</b> / <b>Arrêter</b> (deux clics pour arrêter) et la <b>caméra en grand</b> sur une ligne. Dessous : la bande des couleurs du plan avec chaque échange, la couche, le temps restant et l’heure de fin.</p>
<h3>La carte des bobines</h3><p>Les 4 têtes en haut, une ligne par MMU. Un trait plein relie la tête à la bobine chargée, un pointillé une bobine en file.</p>
<ul><li><b>Le reste en couleur</b> : la partie utilisée de la bobine est grisée, la couleur reste visible.</li>
<li>Le <b>numéro du slot</b> en haut à droite, <b>« T2 »</b> en haut à gauche sur la bobine qui est dans une tête.</li>
<li>À gauche de chaque MMU : humidité, température et <b>Sécher</b>.</li></ul>
<h3>Plusieurs U1</h3><p>Jusqu’à 8 : une pastille par U1, et une carte (Pause, Arrêter, caméra) pour chaque autre U1 qui imprime.</p></div></div>"""),
 ("3. Modifier une bobine", """
<div class="two">%(editor)s<div>
<p><b>Clique sur une bobine</b> : sa fiche s’ouvre avec l’éditeur, sans autre bouton.</p>
<ul><li>Les actions : <b>Charger dans T1</b>, <b>Échanger</b>, <b>Décharger</b>, <b>Calibrer le débit</b> (PA mémorisé sur la bobine).</li>
<li><b>Couleur</b> : une pastille, ou clique sur le cercle de la fiche pour choisir n’importe quelle couleur.</li>
<li><b>Matière</b> et <b>Type</b> en boutons (PLA, PETG, ABS, ASA, TPU, Autre matière ; Basic, Matte, Silk, HF, CF), <b>Marque</b>.</li>
<li><b>Reste</b> : un curseur, ou le poids en grammes ; <b>Bobine neuve</b> remet le poids de départ.</li>
<li><b>Bobine</b> : la bobine de la table multiACE liée à ce slot (poids, PA). La <b>recherche</b> comprend : une couleur en français ou en anglais (« jaune », « gold »), une marque, <b>#43</b>, <b>mmu 1 slot 2</b>, <b>stock</b>, <b>plus de 500 g</b>, <b>600</b> (500 à 700 g), dans n’importe quel ordre, avec ou sans accents.</li>
<li><b>Enregistrer</b> ; <b>Revenir au RFID</b> efface la saisie à la main.</li></ul>
<p class="note">La fiche ne bouge pas pendant que tu tapes, même si la U1 envoie un nouvel état.</p></div></div>"""),
 ("4. Les tuiles", """
<div class="two">%(tiles)s<div>
<p>Six tuiles sous la carte. Un clic ouvre la tuile, un autre la referme.</p>
<ul><li><b>Plateau</b> : calibration du plateau (température au choix, confirmée en regardant la photo du plateau) et descente du plateau.</li>
<li><b>Caméra</b> : caméra et écran de la U1 en haut ou en bas du panneau, relancer la caméra, <b>Caméra en grand</b> (progression, capot, réglages en direct, babystep Z).</li>
<li><b>Bobines</b> : « Mes bobines », tout ton stock rangé par couleur, par emplacement ou par poids, avec filtres et alertes.</li>
<li><b>Historique</b> : tes dernières impressions avec vignette ; <b>Réimprimer</b> une fois les bobines vérifiées.</li>
<li><b>Séchage</b> : un MMU, sa température et sa durée (1 h à 7 jours ; au-delà de 10 h, le PC reste allumé avec OrcaSlicer ouvert).</li>
<li><b>Erreurs</b> : les dernières erreurs de la console de la U1.</li></ul></div></div>"""),
 ("5. Imprimer", """
%(window)s
<p>Tranche dans OrcaSlicer puis <b>Exporter</b> ou <b>Imprimer</b> : la fenêtre d’impression s’ouvre. Bridge fait tourner <b>le Preflight de ta U1</b> (le code multiACE de ta version) : c’est la U1 qui décide, Bridge le montre et applique tes choix.</p>
<ul><li>En haut : le fichier, ses filaments et ses grammes ; <b>une seule alerte</b> si quelque chose ne va pas (couleur différente du projet, bobine presque vide, buse).</li>
<li>À gauche, <b>Bobines</b> : <b>Maintenant</b> (tes bobines) ou <b>Proposée par la U1</b> (sa disposition, avec le nombre d’échanges), sur la même carte. <b>Glisse la pastille</b> d’un filament sur une bobine pour l’imposer.</li>
<li><b>Choisir cette disposition</b> puis <b>Placer pas à pas</b> : un geste à la fois, <b>Fait</b>, <b>Revenir d’un geste</b>.</li></ul>"""),
 ("6. Le plan, le départ et la fin", """
%(window_u1)s
<ul><li>À droite, <b>le plan choisi</b> par la U1 avec une barre par tête (chaque changement de couleur est un échange). <b>Comparer les plans</b> : durée, échanges, purge, et la portée (bobines chargées ou toutes les voies).</li>
<li><b>Au départ</b> : calibration du plateau (sur la zone imprimée), débit (PA) par tête, trajet doux vers la purge, timelapse, ventilateurs du capot. Le détail ne s’affiche que pour une case cochée.</li>
<li><b>À la fin</b> : décharger des têtes. <b>Réglages de l’imprimante</b> (repliés, avec un résumé) : auto-refill, lumière, détections.</li>
<li>En bas : l’œil (aperçu), <b>Lancer l’impression</b>, et ⋯ : Envoyer sans lancer, Mettre en file multiACE, Imprimer sur une autre U1, Mode guidé.</li></ul>
<p class="note">Au lancement, la U1 croque le G-code. Bon appétit !</p>"""),
 ("7. Mode tête", """
<div class="two">%(head)s<div>
<p>En mode tête, chaque MMU alimente une tête ; les autres têtes ont un <b>chargeur latéral</b>. Le panneau montre <b>une colonne par tête</b> avec sa source : le MMU et ses slots, ou le chargeur latéral. Un clic sur une bobine ouvre sa fiche, comme en mode multi.</p>
<p>Dans la fenêtre, la U1 propose aussi ses plans (Comme chargé, Optimisé, Par couche, Moins de mélange). Seul « Comme chargé » utilise les bobines que tu imposes.</p></div></div>"""),
 ("8. U1 sans multiACE", """
%(noma)s
<ul><li><b>Panneau</b> : l’impression en cours, la caméra, l’écran, l’historique, et les 4 têtes. <b>Décharger</b> / <b>Charger</b> (deux clics) : la commande de la U1 (FEED_AUTO). Pour charger, engage d’abord le filament dans le chargeur de la tête. Pas pendant une impression.</li>
<li><b>Fenêtre d’impression de Bridge</b> : la tête qui imprime chaque filament et ce que la U1 a dedans (même couleur, autre couleur, autre matière, tête vide), calibration du plateau et du débit, timelapse, décharger à la fin, réglages de l’imprimante, <b>Lancer</b> ou <b>Envoyer sans lancer</b>.</li>
<li>Option <b>« Fenêtre d’impression de Bridge aussi sans multiACE »</b> : décochée, OrcaSlicer envoie comme d’habitude.</li></ul>"""),
 ("9. Onglet U1, notifications, options", """
<ul><li><b>Onglet « U1 »</b> (option, au prochain démarrage d’OrcaSlicer) : la caméra en grand avec une étiquette par tête, l’avancement, et le résumé de fin d’impression avec une photo.</li>
<li><b>Me prévenir à la fin de l’impression</b> : notification de Windows et d’OrcaSlicer (le PC reste allumé avec OrcaSlicer ouvert).</li>
<li><b>Options</b> : tes U1, la langue (7 langues), la préparation de l’impression, le garde-fou des MMU, le homing automatique, le panneau, le mode guidé.</li></ul>
<h3>En cas de souci</h3>
<ul><li><b>Erreurs</b> (tuile) : les dernières erreurs de la U1.</li>
<li><b>Arrêt d’urgence</b> en bas du panneau (deux clics), puis <b>Redémarrer le firmware</b>.</li>
<li><b>Remise à zéro</b> dans la fiche d’une tête : tout décharger et effacer la mémoire tête → slot de multiACE.</li>
<li><b>Proposer une évolution</b> : une page GitHub pré-remplie, envoyée par toi.</li></ul>
<h3>Merci</h3><p><b>multiACE est le projet de decay71</b> : son code fait tout le vrai travail. Merci à lui et aux contributeurs de multiACE, à l’équipe d’OrcaSlicer et à paxx. Plugin gratuit (GPL-3.0), fourni tel quel, sans garantie. github.com/Dragg30000/multiace-bridge · ko-fi.com/dragg</p>
<p class="sig">Dragg avec son ami Claude</p>"""),
]
G["en"] = [
 ("cover", None),
 ("1. Install and connect", """
<p>multiACE Bridge is an OrcaSlicer 2.5 plugin for the Snapmaker U1. With <b>multiACE</b> (decay71's project) installed on the U1, it manages your MMUs (your ACE units), your spools and the print. Without multiACE, it shows the print, the camera and the history, loads and unloads the heads, and still prints.</p>
<ol><li>In OrcaSlicer: <b>Plugins › Orca Cloud</b>, subscribe to <b>multiACE Bridge</b>, then <b>tick it</b> in Plugins.</li>
<li><b>Setup</b> (first launch): the language, <b>your U1s</b> (name and address, <b>Test</b> button), and the options.</li>
<li>First connection: OrcaSlicer asks for network access to your U1. Answer <b>Yes</b>, once.</li>
<li>The plugin adds the step <b>"multiACE : envoyer au Preflight"</b> to your U1 process profiles: <b>save the profile</b> to keep it.</li>
<li>Lost? The <b>Guide</b> button at the bottom of the panel opens this guide.</li></ol>
<p class="note">The plugin never does anything on the U1 by itself: every action starts with a click. Actions queue up, with automatic homing when needed (option).</p>"""),
 ("2. The panel", """
<p>The panel sits on the right of OrcaSlicer. At the top: the U1's name and state, then <b>Hide</b>, <b>Options</b> and <b>Refresh</b>.</p>
<div class="two">%(panel)s<div>
<h3>Print in progress</h3><p>State, percentage, <b>Pause</b> / <b>Stop</b> (two clicks to stop) and the <b>big camera</b> on one line. Below: your plan's colour strip with every swap, the layer, the time left and the end time.</p>
<h3>The spool map</h3><p>The 4 heads at the top, one row per MMU. A solid line links a head to the loaded spool, a dotted line a queued spool.</p>
<ul><li><b>Filament left in colour</b>: the used part of the spool is greyed, the colour stays visible.</li>
<li>The <b>slot number</b> top right, <b>"T2"</b> top left on the spool that is in a head.</li>
<li>Left of each MMU: humidity, temperature and <b>Dry</b>.</li></ul>
<h3>Several U1s</h3><p>Up to 8: a chip per U1, and a card (Pause, Stop, camera) for each other U1 that prints.</p></div></div>"""),
 ("3. Edit a spool", """
<div class="two">%(editor)s<div>
<p><b>Click a spool</b>: its card opens with the editor, no other button.</p>
<ul><li>Actions: <b>Load into T1</b>, <b>Swap into T1</b>, <b>Unload</b>, <b>Calibrate flow</b> (PA saved on the spool).</li>
<li><b>Colour</b>: a swatch, or click the card's circle to pick any colour.</li>
<li><b>Material</b> and <b>Type</b> as buttons (PLA, PETG, ABS, ASA, TPU, Other material; Basic, Matte, Silk, HF, CF), <b>Brand</b>.</li>
<li><b>Filament left</b>: a slider, or the weight in grams; <b>New spool</b> sets the full weight back.</li>
<li><b>Spool</b>: the multiACE spool table entry linked to this slot (weight, PA). The <b>search</b> understands: a colour in English or French ("yellow", "jaune", "gold"), a brand, <b>#43</b>, <b>mmu 1 slot 2</b>, <b>stock</b>, <b>more than 500 g</b>, <b>600</b> (500 to 700 g), in any order, with or without accents.</li>
<li><b>Save</b>; <b>Back to RFID</b> clears what you typed.</li></ul>
<p class="note">The card stays as it is while you type, even when the U1 sends a new state.</p></div></div>"""),
 ("4. The tiles", """
<div class="two">%(tiles)s<div>
<p>Six tiles under the map. One click opens a tile, another closes it.</p>
<ul><li><b>Bed</b>: bed calibration (temperature of your choice, confirmed by looking at the bed photo) and lowering the bed.</li>
<li><b>Camera</b>: the U1's camera and screen at the top or bottom of the panel, restart the camera, <b>Big camera</b> (progress, top cover, live settings, Z babystep).</li>
<li><b>Spools</b>: "My spools", your whole stock sorted by colour, location or weight, with filters and warnings.</li>
<li><b>History</b>: your recent prints with thumbnail; <b>Reprint</b> once the spools are checked.</li>
<li><b>Drying</b>: an MMU, its temperature and time (1 h to 7 days; beyond 10 h the PC stays on with OrcaSlicer open).</li>
<li><b>Errors</b>: the latest errors of the U1's console.</li></ul></div></div>"""),
 ("5. Print", """
%(window)s
<p>Slice in OrcaSlicer, then <b>Export</b> or <b>Print</b>: the print window opens. Bridge runs <b>your U1's Preflight</b> (the multiACE code of your version): the U1 decides, Bridge shows it and applies your choices.</p>
<ul><li>At the top: the file, its filaments and grams; <b>one single alert</b> when something is off (colour different from the project, spool almost empty, nozzle).</li>
<li>On the left, <b>Spools</b>: <b>Now</b> (your spools) or <b>Proposed by the U1</b> (its layout, with the number of swaps), on the same map. <b>Drag a filament's chip</b> onto a spool to force it.</li>
<li><b>Choose this layout</b>, then <b>Place step by step</b>: one move at a time, <b>Done</b>, back one move.</li></ul>"""),
 ("6. Plan, start and end", """
%(window_u1)s
<ul><li>On the right, <b>the plan the U1 picked</b>, one bar per head (every colour change is a swap). <b>Compare the plans</b>: time, swaps, purge, and the scope (Loaded spools or All lanes).</li>
<li><b>Print start</b>: bed calibration (on the printed area), flow (PA) per head, soft travel to the purge, time-lapse, enclosure fans. Details only show for a ticked box.</li>
<li><b>At the end</b>: unload heads. <b>Printer settings</b> (folded, with a summary): auto-refill, light, detections.</li>
<li>At the bottom: the eye (preview), <b>Start the print</b>, and ⋯: Send without starting, Put in the multiACE queue, Print on another U1, Guided mode.</li></ul>
<p class="note">When the print starts, the U1 eats the G-code. Bon appétit!</p>"""),
 ("7. Head mode", """
<div class="two">%(head)s<div>
<p>In head mode, each MMU feeds one head; the other heads have a <b>side feeder</b>. The panel shows <b>one column per head</b> with its source: the MMU and its slots, or the side feeder. Click a spool to open its card, as in multi mode.</p>
<p>In the window, the U1 proposes its plans too (As loaded, Optimized, Per layer, Less mixing). Only "As loaded" uses the spools you force.</p></div></div>"""),
 ("8. U1 without multiACE", """
%(noma)s
<ul><li><b>Panel</b>: the print in progress, the camera, the screen, the history, and the 4 heads. <b>Unload</b> / <b>Load</b> (two clicks): the U1's own command (FEED_AUTO). To load, first push the filament into the head's feeder. Not during a print.</li>
<li><b>Bridge's print window</b>: the head printing each filament and what the U1 has in it (same colour, other colour, other material, empty head), bed and flow calibration, time-lapse, unload at the end, printer settings, <b>Start</b> or <b>Send without starting</b>.</li>
<li>Option <b>"Bridge's print window without multiACE too"</b>: unticked, OrcaSlicer sends as usual.</li></ul>"""),
 ("9. U1 tab, notifications, options", """
<ul><li><b>"U1" tab</b> (option, at the next OrcaSlicer start): the big camera with a label per head, the progress, and the end-of-print summary with a photo.</li>
<li><b>Tell me when the print ends</b>: Windows and OrcaSlicer notification (the PC stays on with OrcaSlicer open).</li>
<li><b>Options</b>: your U1s, the language (7 languages), print preparation, the MMU guard, automatic homing, the panel, guided mode.</li></ul>
<h3>If something goes wrong</h3>
<ul><li><b>Errors</b> (tile): the U1's latest errors.</li>
<li><b>Emergency stop</b> at the bottom of the panel (two clicks), then <b>Restart the firmware</b>.</li>
<li><b>Reset</b> in a head's card: unload everything and clear multiACE's head → slot memory.</li>
<li><b>Suggest an improvement</b>: a prefilled GitHub page, sent by you.</li></ul>
<h3>Thanks</h3><p><b>multiACE is decay71's project</b>: his code does all the real work. Thanks to him and the multiACE contributors, the OrcaSlicer team and paxx. Free plugin (GPL-3.0), provided as is, without any warranty. github.com/Dragg30000/multiace-bridge · ko-fi.com/dragg</p>
<p class="sig">Dragg with his friend Claude</p>"""),
]
TITLE = {"fr": ("Guide d’utilisation", "Plugin OrcaSlicer 2.5 pour la Snapmaker U1 et multiACE de decay71"),
         "en": ("User guide", "OrcaSlicer 2.5 plugin for the Snapmaker U1 and decay71's multiACE")}
_gl = {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "guide_069_langs.py"), encoding="utf-8").read(), _gl)   # 0.69.1 : 5 langues de plus
G.update(_gl["G"]); TITLE.update(_gl["TITLE"])
CSS = mb.FONT_CSS + """
html[lang=zh] body,html[lang=zh] h1,html[lang=zh] h2,html[lang=zh] h3,html[lang=zh] .t{font-family:'MB Text','Noto Sans CJK SC',sans-serif}
html[lang=ja] body,html[lang=ja] h1,html[lang=ja] h2,html[lang=ja] h3,html[lang=ja] .t{font-family:'MB Text','Noto Sans CJK JP',sans-serif}
@page{size:A4;margin:16mm 15mm 16mm 15mm}
body{font-family:'MB Text',sans-serif;color:#1C1D20;font-size:10.6pt;line-height:1.48}
h2{font:700 19pt/1.15 'MB Display',sans-serif;margin:0 0 10px;color:#0E5E57;page-break-after:avoid}
h3{font:700 11.5pt 'MB Display',sans-serif;margin:12px 0 4px}
section{margin-top:9mm}
section.first{margin-top:0}
figure,.two,ul,ol,.note{page-break-inside:avoid}
h2,h3{break-after:avoid}
figure{margin:6px auto 12px;text-align:center}figure img{max-width:100%;max-height:118mm;border-radius:8px;box-shadow:0 2px 10px rgba(0,0,0,.25)}
.two{display:grid;grid-template-columns:62mm 1fr;gap:8mm;align-items:start}.two figure img{max-height:205mm}
ul,ol{padding-left:18px;margin:6px 0}li{margin:3px 0}
.note{background:#E8F6F4;border-left:3px solid #22B3A5;padding:6px 10px;border-radius:4px}
.cover{height:250mm;display:flex;flex-direction:column;justify-content:center;gap:10px;page-break-after:always}
.cover h1{font:800 34pt/1.05 'MB Display',sans-serif;margin:0}.cover h1 b{color:#22B3A5}
.cover .t{font:700 20pt 'MB Display'}.cover p{color:#555;font-size:12pt;margin:0}
.sig{text-align:right;color:#555;font-style:italic}
"""
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in (sys.argv[1:] or ["fr", "en", "de", "zh", "es", "it", "ja"]):
        L = lang
        parts = {"panel": img("panel_%s.png", L), "editor": img("panel_editor_%s.png", L), "tiles": img("panel_tiles_%s.png", L),
                 "window": img("window_%s.png", L), "window_u1": img("window_u1_%s.png", L),
                 "head": img("panel_head_%s.png", L), "noma": img("window_noma_%s.png", L, "92%")}
        body = ""
        for i, (title, html) in enumerate(G[lang]):
            if title == "cover":
                body += ('<div class="cover"><h1>multiACE <b>Bridge</b> 0.69</h1><div class="t">%s</div><p>%s</p>%s</div>'
                         % (TITLE[lang][0], TITLE[lang][1], img("01_unified_%s.jpg", L)))
                continue
            body += '<section class="%s"><h2>%s</h2>%s</section>' % ("first" if i == 1 else "", title, html % parts)
        html = "<!doctype html><html lang='%s'><head><meta charset='utf-8'><style>%s</style></head><body>%s</body></html>" % (lang, CSS, body)
        fn = os.path.join(OUT, "guide_%s.html" % lang); open(fn, "w").write(html)
        pg = br.new_page(); pg.goto("file://" + fn); pg.wait_for_timeout(500)
        out = os.path.join(OUT, "multiACE_Bridge_Guide_%s.pdf" % lang.upper())
        pg.pdf(path=out, format="A4", print_background=True, margin={"top": "14mm", "bottom": "14mm", "left": "14mm", "right": "14mm"},
               display_header_footer=True, header_template="<span></span>",
               footer_template="<div style='font-size:8px;color:#888;width:100%;text-align:center'>multiACE Bridge 0.69 · <span class='pageNumber'></span>/<span class='totalPages'></span></div>")
        pg.close()
        print(out, os.path.getsize(out) // 1024, "Ko")
