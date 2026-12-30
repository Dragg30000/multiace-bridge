# multiACE Bridge

**OrcaSlicer 2.5 plugin: an interface for [multiACE](https://github.com/decay71/multiACE) on the Snapmaker U1.**

> **multiACE is decay71's project.** His code does all the real work; this plugin only brings it into OrcaSlicer. All credit goes to decay71 and the multiACE contributors.
> **multiACE est le projet de decay71.** C'est son code qui fait tout le travail ; ce plugin n'en est qu'une interface dans OrcaSlicer.

> ⚠ **Requires multiACE (by decay71) installed on your Snapmaker U1** for the MMUs, the spools and the U1 Preflight window: the plugin is only an interface to it. multiACE **1.27b or newer** for the “U1 Preflight” window (older versions: export goes to multiACE's own Preflight). Since 0.69, without multiACE Bridge still shows the print, the camera and your recent prints, loads and unloads the heads, and prints from its own window.

<p align="center"><img src="presentation/banner.png" alt="multiACE Bridge" width="820"></p>

<p align="center"><a href="https://cdn.jsdelivr.net/gh/Dragg30000/multiace-bridge@main/presentation/multiACE_Bridge_demo.mp4"><img src="presentation/multiACE_Bridge_demo.gif" alt="multiACE Bridge demo: from Guided or Advanced to the print" width="760"></a><br><sub>▶️ <a href="https://cdn.jsdelivr.net/gh/Dragg30000/multiace-bridge@main/presentation/multiACE_Bridge_demo.mp4">Full-quality video (MP4)</a> / <a href="https://cdn.jsdelivr.net/gh/Dragg30000/multiace-bridge@main/presentation/multiACE_Bridge_demo_FR.mp4">Vidéo en français (MP4)</a></sub></p>

<p align="center"><a href="https://ko-fi.com/dragg"><img src="https://img.shields.io/badge/Ko--fi-Support%20Dragg-ff5e5b?logo=ko-fi&logoColor=white" alt="Support Dragg on Ko-fi"></a></p>
<p align="center"><sub>The plugin is free. If it helps you, a tip on Ko-fi is welcome — and please support <a href="https://github.com/decay71/multiACE">multiACE by decay71</a> too, it does all the real work.<br>Le plugin est gratuit. S'il vous rend service, un pourboire sur Ko-fi fait plaisir — et pensez aussi à soutenir multiACE de decay71.</sub></p>

## New in 0.69: one interface, simple and complete / Nouveau en 0.69 : une seule interface, simple et complète

<p align="center"><a href="https://cdn.jsdelivr.net/gh/Dragg30000/multiace-bridge@main/presentation/0.69/multiACE_Bridge_0.69_tour_EN.mp4"><img src="presentation/0.69/tour_poster_EN.jpg" alt="Watch the 0.69 tour (1 min 15)" width="760"></a><br><sub>▶️ <a href="https://cdn.jsdelivr.net/gh/Dragg30000/multiace-bridge@main/presentation/0.69/multiACE_Bridge_0.69_tour_EN.mp4">The tour (MP4, English)</a> / <a href="https://cdn.jsdelivr.net/gh/Dragg30000/multiace-bridge@main/presentation/0.69/multiACE_Bridge_0.69_tour_FR.mp4">La visite (MP4, français)</a></sub></p>

<p align="center"><img src="presentation/0.69/01_unified_en.jpg" alt="One interface: the panel and the print window" width="820"></p>

- **Panel**: the filament left on each spool **in colour**, the **slot number**, **“T2” on the spool that is in a head**, and **six tiles** (Bed, Camera, Spools, History, Drying, Errors). Head mode: one column per head with its source.
- **Click a spool to edit it**: colour in one click, material and type as buttons, a **“Filament left” slider**, and a **smart search** in your spool table (colour in English or French, brand, #43, “mmu 1 slot 2”, “stock”, “more than 500 g”).
- **Print window**: **“Now | Proposed by the U1”** on the same map, the plan the U1 picked, **“Compare the plans”**; drag a filament onto a spool to force it.
- **U1 without multiACE**: load / unload a head, and Bridge's print window (head of each filament, calibrations, time-lapse, unload at the end).
- **0.69.2**: drag a filament onto a spool **with the mouse** (works in OrcaSlicer's window), a lighter spool card (colour first, “More options” for the rest), and when no plan is possible the filaments to place and the missing material are shown above the map.
- **0.72.2**: **unlock a spool** (issue #73): for a spool that is locked against eject in multiACE (padlock), click it in the panel, then **Unlock**. The spool does not move. Tested in simulation only so far.
- **0.72.1**: **start at a chosen time** (up to 24 h: the U1 waits with the heaters off, the PC can be turned off once the file is sent); **“My spools” with Spoolman** (the source is shown, your whole Spoolman stock with numbers and weights, old local spools hidden, never deleted); **weight left and cost from Spoolman** in the print window (read only, address taken from multiACE); **fill “Prepare”** with the U1's spools (your profile stays when the material is the same; OrcaSlicer 2.5 doesn't let a plugin change a filament's colour, so Bridge lists the colours to set by hand). Tested in simulation only so far: feedback welcome.
- **0.71.3**: **the right spool at the start** (issue #66): before sending, Bridge checks that the file loads the spool shown in the plan, fixes it when only one spool is possible, and otherwise refuses to send.
- **0.71.2**: the **▴ button** turns the panel into a **small floating window** (U1 status and progress): the column closes and the 3D view gets the room back; ▾ or the window's ✕ puts it back. When the panel is hidden or closed, the **“Show” notice comes back** on every export and at the end of every print.
- **0.71.0**: **head maintenance**: a **Maintenance** button in the panel shows the head changes counted by the U1 (per head, since the last maintenance, against the U1's threshold of 25,100), the head changes of each print (also in the end-of-print summary), and a **reminder** at 90 % and 100 %. **Maintenance done** (two clicks, never during a print) resets the U1's maintenance counters. Bridge only reads the counters otherwise.
- **0.70.5**: **several OrcaSlicer windows open at once** (e.g. the ORCA_PLUS plugin, or the public and private copies together): sounds, alerts, end-of-print notifications, the safeguard and long drying now run **once**, from one window; another takes over if it closes.
- **0.70.4**: **no G-code left on your PC** after a successful upload (Bridge's work files are always deleted; new option **“Delete the G-code from the PC after sending”** for its kept copy too; nothing is deleted if the upload fails or is cancelled). **“Print plate” right after “Export G-code” no longer goes straight to the U1**: OrcaSlicer's own upload is always stopped and Bridge's window opens. OrcaSlicer's **“Orca Slicer error” box** for that normal stop now **closes by itself** (Windows).
- **0.70.3**: "Before slicing" and "Recent prints" unfold again when the panel is in the reduced view (setting kept from before 0.69.0).
- **0.70.2**: **compressed upload, 3 to 4 times faster** over the U1's 2.4 GHz Wi-Fi: the file goes zipped (.ufp) and the U1's Moonraker unpacks it before printing; if it can't, Bridge sends the normal file (Options › Print preparation › "Compressed upload"); upload speed and time left in the bar, upload time at the end ("Upload time and speed").
- **0.70.1**: **funny sounds by default** (an 8-bit fanfare when a print ends, a sad trombone on a pause or an error, plus “Ta-da!” and “Boing boing”), made by Bridge's own code; for each line you can still pick Windows' sound, your own WAV / MP3, or **no sound** (Options › Alerts).
- **0.70.0**: an **alert window on top** of everything when a U1 pauses or stops on an error (name, U1 message, camera photo, progress), **sounds** (your own WAV / MP3), **progress on OrcaSlicer's taskbar button**, every U1 watched, **U1 badges in the “U1” and “multiACE” tabs** to switch printer, cameras paused while a file is sent, and a **drying restart that is checked** (retried while the dryer cools down).
- **0.69.8**: a **“✕ Cancel” button** while the file is prepared and sent to the U1; the panel no longer asks for the address when the U1 is just **slow to answer** (weak Wi-Fi), and pauses its polling while a file is being sent.
- **0.69.7**: print window, “Flow (PA) at start”: a **green “✓ Calibrated”** or **red “✗ Not calibrated”** badge next to each head, also shown as a row of badges (● T1 ✓ / ● T2 ✗) when the list is folded.
- **0.69.6**: head mode, a print on the **side feeders** with **Pickup-Cleaning** on is no longer refused (“no multiACE mark”) ([#53](https://github.com/Dragg30000/multiace-bridge/issues/53)).
- **0.69.5**: “Calibrate flow” is **green** when the spool already has a PA for its head's nozzle, **red** when not.
- **0.69.4**: icon-only buttons in the spool and head cards (hover for the text), **right-click** a spool or head for its actions, **double-click** a spool for its main action (still confirmed), and **name your spools** in their card. 0.69.3: language and screen size read without direct Windows calls.
- Also: the optional **“U1” tab** (big camera with the 4 heads, end-of-print summary), a **Windows notification** when the print ends, **top cover fans** (multiACE 1.99), **MMU / slot** everywhere, **Spanish, Italian, Japanese**, multiACE **1.99** supported.

<p align="center"><img src="presentation/0.69/02_spool_editor_en.jpg" alt="Click a spool to edit it" width="820"></p>
<p align="center"><img src="presentation/0.69/multiACE_Bridge_0.69_crunch_EN.gif" alt="When the print starts, the U1 eats the G-code" width="620"></p>

**User guide (PDF) / Guide d'utilisation** — the **Guide** button in the panel opens it in your language: [English](docs/multiACE_Bridge_Guide_EN.pdf) · [Français](docs/multiACE_Bridge_Guide_FR.pdf) · [Deutsch](docs/multiACE_Bridge_Guide_DE.pdf) · [中文](docs/multiACE_Bridge_Guide_ZH.pdf) · [Español](docs/multiACE_Bridge_Guide_ES.pdf) · [Italiano](docs/multiACE_Bridge_Guide_IT.pdf) · [日本語](docs/multiACE_Bridge_Guide_JA.pdf)

**En français :** un seul panneau et une seule fenêtre : le reste de chaque bobine en couleur, le numéro du slot, « T2 » sur la bobine qui est dans une tête, six tuiles ; **un clic sur une bobine pour la modifier** (couleur, matière, type, reste, recherche intelligente) ; fenêtre **« Maintenant | Proposée par la U1 »** et « Comparer les plans » ; **U1 sans multiACE** : charger / décharger une tête et imprimer depuis Bridge ; onglet « U1 », notification Windows, ventilateurs du capot, MMU / slot, espagnol, italien, japonais, multiACE 1.99. Images : [interface](presentation/0.69/01_unified_fr.jpg), [fiche bobine](presentation/0.69/02_spool_editor_fr.jpg), [la U1 croque le G-code](presentation/0.69/multiACE_Bridge_0.69_crunch_FR.gif).

## 📱 Android app / Appli Android

**Bridge Android**, your U1 and multiACE on your phone in Bridge's look (live 3D view of the print, MakerWorld / Printables / Thingiverse / Cults3D / Snapmaker Space → U1 in 3 steps, all MMUs and their spools, head maintenance), now lives in its own repository: **[Dragg30000/bridge-android](https://github.com/Dragg30000/bridge-android)**. It is **based on Fabrice's [U1 Home](https://github.com/fustvmax-png/u1-home)** (AGPL-3.0). It is **not** the plugin and never goes to Orca Cloud.

**En français :** **Bridge Android**, ta U1 et multiACE sur ton téléphone au style de Bridge, a maintenant son propre dépôt : **[Dragg30000/bridge-android](https://github.com/Dragg30000/bridge-android)** (APK, nouveautés, tickets). **Basée sur [U1 Home](https://github.com/fustvmax-png/u1-home) de Fabrice** (AGPL-3.0). Ce n'est pas le plugin. L'appli déjà installée passe toute seule sur le nouveau dépôt.

## Features / Fonctions

New interface in 0.42: one lanes map for 1 to 4 ACEs, a print window that shows the U1's plans side by side, and warnings when a colour will not print as in your project. / Nouvelle interface en 0.42 : une carte des voies pour 1 à 4 ACE, une fenêtre qui montre les plans de la U1 côte à côte, et un avertissement quand une couleur ne sortira pas comme dans le projet.

**New in 0.67.10:** an **“Auto-refill: other colours allowed”** box under “U1 auto-refill” in the print window (the U1 option “Allow auto-refill with different colors”: when a spool runs out and no head has the same colour, the U1 takes a head with the same brand and material, closest colour); and with multiACE's latest 1.99 pre-release (6 December), files prepared by Bridge carry the restore marks again, at almost no extra time. / **Nouveau en 0.67.10 :** une case **« Auto-refill : autre couleur permise »** sous « Auto-refill de la U1 » dans la fenêtre d'impression (l'option de la U1 « Autoriser l'auto-refill avec d'autres couleurs » : bobine finie et aucune tête de la même couleur, la U1 prend une tête de même marque et même matière, de la couleur la plus proche) ; et avec la dernière pré-version 1.99 de multiACE (6 décembre), les fichiers préparés par Bridge portent de nouveau les marques de restauration, presque sans temps en plus.

**New in 0.67.8 (fixes):** a head shown as “unknown” or impossible to load after a spool ran out is read from its sensor now; load, swap or unload a head while the U1 is paused; a **“Reset”** button in a head's sheet (unload all, check the heads are empty, clear multiACE's head → slot memory); the G-code sent to the U1 carries the date and time. / **Nouveau en 0.67.8 (corrections) :** une tête « inconnu » ou impossible à charger après une fin de bobine est lue par son capteur ; charger, échanger, décharger une tête pendant une pause ; un bouton **« Remise à zéro »** dans la fiche d'une tête (tout décharger, vérifier les têtes vides, effacer la mémoire tête → voie de multiACE) ; le G-code envoyé porte la date et l'heure.

**New in 0.66: the camera, full size.** Click ⤢ on the panel's camera (or the picture itself): a large “U1 camera” window opens with the print progress bar (Pause / Stop), the temperatures, the light, and on the side the **top cover** (exhaust, inner fan, stop; shown when a cover is attached), **live settings** (speed, flow, part fan) and the **Z babystep** (0.05 mm steps). Everything goes through multiACE's own print controls (multiACE 1.90 and later, top cover 1.91), with its safety limits. / **Nouveau en 0.66 : la caméra en grand.** Clic sur ⤢ sur la caméra du panneau (ou sur l'image) : une grande fenêtre « Caméra de la U1 » s'ouvre avec la barre de progression (Pause / Arrêter), les températures, la lumière et, sur le côté, le **capot** (extraction, ventilateur intérieur, arrêt ; affiché si un capot est branché), les **réglages en direct** (vitesse, débit, ventilateur de pièce) et le **babystep Z** (pas de 0,05 mm). Tout passe par les commandes d'impression de multiACE (1.90 et plus, capot depuis 1.91), avec ses garde-fous.

<p align="center"><img src="presentation/readme/bigcam_0.66.jpg" alt="The U1 camera, full size, with the progress bar, the top cover, live settings and Z babystep" width="760"></p>

**New in 0.65.2 (fix):** in head mode, a print whose colours are all on the side feeders no longer fails with “Sending cancelled: the prepared file lacks the multiACE mark” (multiACE adds no mark when no head loads from an ACE; the file is fine and is now sent). / **Nouveau en 0.65.2 (correction) :** en mode tête, une impression dont toutes les couleurs sont sur les chargeurs latéraux n'est plus refusée avec « le fichier préparé n'a pas la marque multiACE » (multiACE n'ajoute pas de marque quand aucune tête ne se charge depuis un ACE ; le fichier est bon et part maintenant).

**New in 0.65.1: ready for multiACE 1.99.** Files prepared by Bridge carry multiACE's restore marks (comments only, the print doesn't change), so the U1 can turn them back into the OrcaSlicer export and prepare them again later; an already prepared file with these marks is no longer skipped. Option **“Restorable files (multiACE 1.99 and later)”** in Options → Print preparation, on by default (with the first 1.99 pre-release, preparing takes about twice as long; almost no extra time with the later ones and Bridge 0.67.10). Nothing changes before multiACE 1.99. / **Nouveau en 0.65.1 : prêt pour multiACE 1.99.** Les fichiers préparés par Bridge portent les marques de restauration de multiACE (des commentaires, l'impression ne change pas) : la U1 peut les remettre comme à la sortie d'OrcaSlicer et les préparer à nouveau plus tard ; un fichier déjà préparé qui les porte n'est plus ignoré. Option **« Fichiers restaurables (multiACE 1.99 et plus) »** dans Options → Préparation de l'impression, cochée par défaut (avec la première pré-version 1.99, la préparation prend environ deux fois plus de temps ; presque rien de plus avec les suivantes et Bridge 0.67.10). Rien ne change avant multiACE 1.99.

**New in 0.65:** an **emergency stop** button at the bottom of the panel (two clicks, then "Restart the firmware"), a **"U1 errors"** screen with the latest error lines of the U1's console, and **"Delete"** for a G-code in the "See all" window. / **Nouveau en 0.65 :** un bouton **« Arrêt d'urgence »** en bas du panneau (deux clics, puis « Redémarrer le firmware »), un écran **« Erreurs de la U1 »** avec les dernières erreurs de sa console, et **« Supprimer »** un G-code dans la fenêtre « Tout voir ».

<p align="center"><img src="presentation/readme/safety_0.65.jpg" alt="Emergency stop, U1 errors, and Delete a G-code" width="620"></p>

**New in 0.64.1:** the camera comes back by itself when OrcaSlicer started before the U1 (retry every 5 seconds, "Restart the camera" button, also in Simple mode); the "Spool" list of a lane is sorted by colour like "My spools", with "+ New spool" at the top. / **Nouveau en 0.64.1 :** la caméra revient toute seule quand OrcaSlicer a démarré avant la U1 (nouvel essai toutes les 5 secondes, bouton « Relancer la caméra », aussi en mode Simple) ; la liste « Bobine » d'une voie est rangée par couleur comme « Mes bobines », avec « + Nouvelle bobine » en haut.

**New in 0.64: "My spools".** A new button in the panel header (and a line in Simple mode) shows your whole stock, read from multiACE's spool table: **sorted by colour** (Black and grey, White and beige, Red and pink, Orange and yellow, Green, Blue and violet, Brown), by location or by weight left, with filters (material, "In the ACEs", "Almost empty") and warnings ("almost empty", "no name", "same name as #31"). Click a spool to rename it, correct its weight after weighing, or put it on a lane; "+ Add" creates a new spool in stock. The plugin never deletes a spool. / **Nouveau en 0.64 : « Mes bobines ».** Un nouveau bouton dans l'en-tête du panneau (et une ligne en mode Simple) montre tout ton stock, lu dans la table des bobines de multiACE : **rangé par couleur** (Noir et gris, Blanc et beige, Rouge et rose, Orange et jaune, Vert, Bleu et violet, Marron), par emplacement ou par poids restant, avec des filtres (matière, « Dans les ACE », « Presque vides ») et des alertes (« presque vide », « sans nom », « même nom que #31 »). Un clic sur une bobine pour changer son nom, corriger son poids après une pesée ou la poser sur une voie ; « + Ajouter » crée une bobine en stock. Le plugin ne supprime jamais de bobine.

<p align="center"><img src="presentation/readme/spools_0.64.jpg" alt="My spools: the stock sorted by colour, and a spool's card with name, weight and lane" width="620"></p>

**New in 0.63: Simple or Full, your choice.** On the first start after an update, a **Welcome** screen shows both modes with a short animation and you pick one (shown once per version; “Simple | Full” at the top of the panel or “Simple mode / Full mode” in the print window switch at any time, and the choice is remembered for the panel and the print window). In the print window you can now **click the map**: a **head** to choose its spool, a **spool** to load or unload it, an **ACE** to start or stop drying. Under the map, **“Layout proposed by the U1”** shows the U1's Optimized plan with all lanes, its number of swaps and the moves to make, with “Choose this layout”. When a colour will print differently and the right colour is already in a lane of the same head, a button **“Use Brown (ACE 2, lane 1)”** fixes it in one click, nothing to move. The **guided mode** is now an option (off by default). / **Nouveau en 0.63 : Simple ou Complet, à toi de choisir.** Au premier lancement après une mise à jour, un écran **Bienvenue** montre les deux modes avec une petite animation et tu choisis (une fois par version ; « Simple | Complet » en haut du panneau ou « Mode simple / Mode complet » dans la fenêtre d'impression pour changer à tout moment, le choix est gardé pour le panneau et la fenêtre). Dans la fenêtre d'impression, **la carte se clique** : une **tête** pour choisir sa bobine, une **bobine** pour la charger ou la décharger, un **ACE** pour lancer ou arrêter le séchage. Sous la carte, **« Disposition proposée par la U1 »** montre le plan Optimisé de la U1 avec toutes les voies, son nombre d'échanges et les gestes à faire, avec « Choisir cette disposition ». Quand une couleur sortira différente et que la bonne couleur est déjà dans une voie de la même tête, un bouton **« Utiliser Marron (ACE 2, voie 1) »** corrige en un clic, rien à déplacer. Le **mode guidé** devient une option (désactivé par défaut).

<p align="center"><img src="presentation/readme/welcome_0.63.jpg" alt="Welcome screen: Simple or Full, and the panel in both modes" width="760"></p>
<p align="center"><img src="presentation/readme/window_simple_0.63.jpg" alt="Print window in Simple mode: spools, plan, options, and the layout proposed by the U1" width="760"></p>
<p align="center"><img src="presentation/readme/clicks_0.63.jpg" alt="Click a head, a spool or an ACE on the map" width="760"></p>
<p align="center"><img src="presentation/readme/use_colour_0.63.jpg" alt="Different colour: use the right spool already in a lane of the same head" width="620"></p>

| | **Simple** | **Full / Complet** |
|---|---|---|
| Panel / Panneau | ACE map and three lines: Bed, Camera and screen, Settings. / Carte des ACE et trois lignes : Plateau, Caméra et écran, Réglages. | Every icon and block: progress, camera, screen, bed calibration, queue… / Toutes les icônes et tous les blocs : progression, caméra, écran, calibration, file… |
| Print window / Fenêtre d'impression | 3 steps side by side: Spools, Plan, Options. The U1's best plan first, the others folded under “Other plans”. / 3 étapes côte à côte : Bobines, Plan, Options. Le meilleur plan de la U1 d'abord, les autres repliés sous « Autres plans ». | All the plans side by side with their swap bars, PA per head, scope and every detail. / Tous les plans côte à côte avec leurs barres d'échanges, le PA par tête, la portée et tous les détails. |
| Clicks on the map / Clics sur la carte | Yes / Oui | Yes / Oui |
| For / Pour | Printing fast, fewer buttons, less to read. / Imprimer vite, moins de boutons, moins à lire. | Seeing and tuning everything. / Tout voir et tout régler. |
| Drawback / Inconvénient | Fewer details on screen (one click away). / Moins de détails à l'écran (à un clic). | Busier, more to read. / Plus chargé, plus à lire. |

Both modes send exactly the same thing to the U1: only the display changes. / Les deux modes envoient exactement la même chose à la U1 : seul l'affichage change.

**“Guided mode” option (Options → Guided mode) / Option « Mode guidé » (Options → Mode guidé):**
- **disabled (default) / désactivé (par défaut)**: the print window opens straight in your mode, Simple or Full; no “Guided mode” button. / la fenêtre d'impression s'ouvre directement dans ton mode, Simple ou Complet ; pas de bouton « Mode guidé ».
- **enabled / activé**: the window opens in guided mode, one question at a time (plan, spools, placing them, options), and a “Guided mode” button stays in the bar to come back to it. / la fenêtre s'ouvre en mode guidé, une question à la fois (le plan, les bobines, leur placement, les options), et un bouton « Mode guidé » reste dans la barre pour y revenir.

**New in 0.59:** with **multiACE 1.97** (pre-release), locked spools show a padlock and can stay where they are (“Don't move locked spools”), a warning when the chosen spool's sub-type differs from your filament profile (Silk, Matte…), the “At start” choices kept on the U1 and shared with multiACE's web Preflight, and lanes “not set” when their material is unknown; nothing changes with older versions. The **PA measured at start is saved on the spool** of each head's lane when multiACE didn't do it (keep OrcaSlicer open until the first layer). The progress bar shows the **elapsed time, the time left from the start and the end time**. Placing step by step gives **each colour its closest spool** (a gold spool no longer goes to the yellow filament); the print window uses **one name per filament** (the U1's own name in brackets when it means another colour: that is the name the U1 compares with the spools), says “unknown filament” for a head whose filament the U1 doesn't know, and in head mode switches to the “As loaded” plan when you choose a spool yourself. **“Bed empty?”**: confirm the bed calibration on a photo from the U1 camera. / **Nouveau en 0.59 :** avec **multiACE 1.97** (pré-version), un cadenas sur les bobines verrouillées et la case « Ne pas déplacer les bobines verrouillées », une alerte quand le sous-type de la bobine choisie n'est pas celui du profil de filament (Silk, Matte…), les cases « Au départ » gardées sur la U1 et partagées avec le Preflight web de multiACE, et « non définie » pour une voie dont la matière n'est pas connue ; rien ne change avec une version plus ancienne. Le **PA mesuré au départ est gardé sur la bobine** de la voie de chaque tête si multiACE ne l'a pas fait (OrcaSlicer ouvert jusqu'à la première couche). La barre de progression donne **le temps écoulé, le temps restant dès le début et l'heure de fin**. Le placement pas à pas donne **à chaque couleur la bobine la plus proche** (une bobine or ne part plus sur le filament jaune) ; la fenêtre d'impression garde **un seul nom par filament** (celui de la U1 entre parenthèses quand il désigne une autre couleur : c'est ce nom qu'elle compare aux bobines), dit « filament inconnu » pour une tête dont la U1 ne connaît pas le filament, et en mode tête passe sur « Comme chargé » quand tu choisis une bobine toi-même. **« Plateau vide ? »** : la calibration du plateau se confirme sur une photo de la caméra de la U1.

**New in 0.60:** an **“All heads”** box next to “Unload” at the end of the print, besides T1–T4; “Before slicing” now finds a spool with **the same colour name** (no more “Brown is in no ACE” with a brown spool loaded); a clear message when the U1 no longer recognises the filament in a head (“probably this spool”, unload then reload the head). / **Nouveau en 0.60 :** une case **« Toutes les têtes »** à côté de « Décharger » à la fin de l'impression, en plus de T1 à T4 ; « Avant de trancher » trouve une bobine **du même nom de couleur** (plus de « Marron n'est dans aucun ACE » avec une bobine marron chargée) ; un message clair quand la U1 ne reconnaît plus le filament d'une tête (« sans doute cette bobine », décharger puis recharger la tête).

<p align="center"><img src="presentation/readme/window_0.59.jpg" alt="Print window with multiACE 1.97: sub-type warning, locked spool, lane not set, what happens to each head's PA" width="760"></p>
<p align="center"><img src="presentation/readme/panel_0.59.jpg" alt="Progress with the end time, and Bed clear? with a photo of the bed" width="560"></p>

**New in 0.57:** **Recent prints** in the panel: the last G-codes on the U1 with their thumbnail, date, state and colours. **Reprint** sends the file that is already on the U1, as it is (no re-export, no Preflight), after checking that the spools are in the same lanes as for its last print; if not, it says which spools to put back, where, and where they are now. **See all** opens every G-code on the U1, with multiACE's favorites, filters and search. An orange reminder on what runs from your PC (ACE guard, drying over 10 h, the panel's queue): the PC must stay on, not asleep, with OrcaSlicer open. And the tab icon now follows plugin updates (restart OrcaSlicer once). / **Nouveau en 0.57 :** **Dernières impressions** dans le panneau : les derniers G-code de la U1 avec leur vignette, leur date, leur état et leurs couleurs. **Réimprimer** relance le fichier déjà sur la U1, tel qu'il est (sans réexporter, sans Preflight), après avoir vérifié que les bobines sont dans les mêmes voies qu'à sa dernière impression ; sinon, il dit quelles bobines remettre en place, où, et où elles sont maintenant. **Tout voir** ouvre tous les G-code de la U1, avec les favoris de multiACE, des filtres et une recherche. Un rappel en orange sur ce qui part du PC (garde-fou, séchage de plus de 10 h, file du panneau) : le PC doit rester allumé (pas en veille) avec OrcaSlicer ouvert. Et l'icône de l'onglet suit maintenant les mises à jour (redémarre OrcaSlicer une fois).

<p align="center"><img src="presentation/readme/gcode_list_0.57.jpg" alt="Print it again, no re-export" width="760"></p>
<p align="center"><img src="presentation/readme/gcode_window_0.57.jpg" alt="Every file on your U1" width="760"></p>

**New in 0.55:** in the guided window, the “Place” step plays the moves on the map one after another before you start (the arrow draws itself, the spool slides to its lane, the one to take out leaves along the orange arrow), a “Guided mode” button in the bar of the advanced window, “Look at the U1” as a simple eye, a “Lower the bed” button in the panel (by 10 mm, by 50 mm or to the bottom; it never homes on its own), the colour band of the progress bar kept when you restart OrcaSlicer, and the new logo on the OrcaSlicer tab. / **Nouveau en 0.55 :** dans la fenêtre guidée, l'étape « Placer » joue les gestes sur la carte l'un après l'autre avant de commencer (la flèche se trace, la bobine glisse jusqu'à sa voie, celle à sortir part le long de la flèche orange), un bouton « Mode guidé » dans la barre de la fenêtre avancée, « Regarder la U1 » en simple œil, un bouton « Descendre le plateau » dans le panneau (de 10 mm, de 50 mm ou tout en bas ; jamais de homing tout seul), la bande des couleurs de la barre de progression gardée quand on relance OrcaSlicer, et le nouveau logo sur l'onglet d'OrcaSlicer.

**New in 0.54:** a guided print window (Guided or Advanced at each print, or remembered; one question at a time: the plan, the spools, placing them, the options), an arrow on the map for every move with “Back one move”, the panel's Options in their own window, and one box per head to unload at the end. / **Nouveau en 0.54 :** une fenêtre d'impression guidée (Guidé ou Avancé à chaque impression, ou retenu ; une question à la fois : le plan, les bobines, leur placement, les options), une flèche sur la carte pour chaque geste avec « Revenir en arrière », les options du panneau dans leur fenêtre, et une case par tête pour décharger à la fin.

<p align="center"><img src="presentation/readme/guided_0.54.jpg" alt="A guided print window" width="760"></p>
<p align="center"><img src="presentation/readme/place_0.54.jpg" alt="One move at a time, with arrows" width="760"></p>
<p align="center"><img src="presentation/readme/options_0.54.jpg" alt="Options in their own window" width="760"></p>

**New in 0.52:** several U1s in one panel (a chip per U1, a progress card for each other U1 that prints, its camera one click away), the U1 to print on chosen in the print window, and a setup window at start for your U1s, the language and every option. / **Nouveau en 0.52 :** plusieurs U1 dans un seul panneau (une puce par U1, une carte d'avancement pour chaque autre U1 qui imprime, sa caméra à un clic), la U1 choisie dans la fenêtre d'impression, et une fenêtre de réglages au départ pour tes U1, la langue et toutes les options.

<p align="center"><img src="presentation/readme/several_u1_0.52.jpg" alt="Two U1s in one panel" width="760"></p>
<p align="center"><img src="presentation/readme/print_on_0.52.jpg" alt="Choose the U1 when you print" width="760"></p>
<p align="center"><img src="presentation/readme/setup_0.52.jpg" alt="Setup window" width="760"></p>

**New in 0.51:** a progress bar of the print in the panel (your plan's colours, every spool swap, the time left, Pause and Stop), a loading bar while the file goes to the U1, and the interface in German and Chinese. / **Nouveau en 0.51 :** une barre de progression de l'impression dans le panneau (couleurs du plan, chaque échange de bobine, temps restant, Pause et Arrêter), une barre de chargement pendant l'envoi à la U1, et l'interface en allemand et en chinois.

<p align="center"><img src="presentation/readme/progress_0.51.jpg" alt="Print progress in the panel" width="760"></p>
<p align="center"><img src="presentation/readme/sending_0.51.jpg" alt="Loading bar while sending to the U1" width="760"></p>
<p align="center"><img src="presentation/readme/languages_0.51.jpg" alt="Français, English, Deutsch, 中文" width="760"></p>

**New in 0.43:** head mode (one ACE per head) and multi mode with colour copies, a hand-fed head or background swaps, right in the print window; several spools of the same colour. / **Nouveau en 0.43 :** le mode tête (un ACE par tête) et le mode multi avec copies de couleur, tête à la main ou arrière-plan, dans la fenêtre ; plusieurs bobines pareilles.

**New in 0.44:** drying for up to 7 days, in 10 h cycles that the plugin restarts while OrcaSlicer is open. / **Nouveau en 0.44 :** séchage jusqu'à 7 jours, par cycles de 10 h que le plugin relance tant qu'OrcaSlicer est ouvert.

**New in 0.45:** the print window repaints the thumbnail in your spool colours, warns when a spool runs short, and has the printer settings (camera detections and their sensitivity, auto-refill, Quad Replenish). / **Nouveau en 0.45 :** la fenêtre d'impression repeint la vignette aux couleurs de tes bobines, prévient quand une bobine va manquer et règle l'imprimante (détections de la caméra et leur sensibilité, auto-refill, Quad Replenish).

**New in 0.46:** auto-dry by humidity with an ACE 2 Pro (an ACE Pro can follow it), and unloading the heads at the end of the print. / **Nouveau en 0.46 :** séchage auto selon l'humidité avec un ACE 2 Pro (un ACE Pro peut le suivre), et déchargement des têtes à la fin de l'impression.

**New in 0.49:** the print window's header stays in view when you scroll, each spool on the map shows its material (PLA, PETG…), and choosing the spools yourself only offers spools of the filament's material, like multiACE's web Preflight. / **Nouveau en 0.49 :** l'en-tête de la fenêtre d'impression reste en vue quand tu fais défiler, chaque bobine de la carte affiche sa matière (PLA, PETG…), et le choix manuel des bobines ne propose que celles de la matière du filament, comme le Preflight web de multiACE.

**New in 0.48:** with multiACE 1.94, the print window offers multiACE's choice between plans on the loaded spools and plans over all lanes. / **Nouveau en 0.48 :** avec multiACE 1.94, la fenêtre d'impression propose le choix de multiACE entre plans sur les bobines chargées et plans sur toutes les voies.

**New in 0.47:** the print window follows the U1 (spools read again when they change), shows the grams with the purge, per colour and per spool, lets you look at the U1 (touchscreen, cameras, light, multiACE panel) and warns when two filaments share a colour. / **Nouveau en 0.47 :** la fenêtre d'impression suit la U1 (bobines relues quand elles changent), affiche les grammes purge comprise, par couleur et par bobine, permet de regarder la U1 (écran tactile, caméras, lumière, panneau multiACE) et prévient quand deux filaments ont la même couleur.

<table>
<tr>
<td width="38%" valign="top"><img src="presentation/readme/panel_map.png" width="300"><br><b>Live panel: lanes map</b><br>The 4 heads on top, one row per ACE. Solid line: spool loaded in the head. Dotted line: load queued. Orange diamond: path not calibrated in multiACE. Humidity, temperature and drying per ACE.</td>
<td width="62%" valign="top"><img src="presentation/readme/panel_spool.png" width="300"><br><b>Click a spool or a head</b><br>Load, swap, unload, calibrate the flow (PA), edit colour and material (works without RFID, linked to the multiACE spool table). Actions run one after another in a queue, with auto homing.</td>
</tr>
</table>

### Recent prints: print a G-code again without re-exporting

- **Recent prints**, a card of the panel under Lower the bed: the 4 latest files on the U1, each with its thumbnail (the one multiACE keeps in its history), name, date, time, state (finished, cancelled, error, interrupted, never printed), how many times it was printed and the colours of its last print.
- **Spools checked**: the lanes and colours multiACE noted at the last print are compared with the spools in the ACEs now (a close shade is accepted, like for placing). **✓ Spools in place**, or **2 spools to put back** with the details: “Yellow → ACE 2, lane 3”, what is in that lane now, and the lane where the spool is. **Spools cannot be checked** when multiACE noted nothing (never printed, or printed without multiACE).
- **Reprint**: two clicks, then the panel's queue. The file already on the U1 runs as it is, through multiACE (its history reprint): nothing to export again, no Preflight, nothing rewritten. Right before it goes, the plugin reads the U1 again: a file that is gone, or spools that moved, are refused, and the button becomes **Reprint anyway**. Refused during a print or a pause. **Print** for a file never printed; **No longer on the U1**, greyed out, for a print whose file was deleted.
- **★**: multiACE's favorites, kept on the U1 (the same as in its web interface).
- **See all** opens **Prints on the U1**: every G-code on the U1, even the ones never printed, one per line with its last print; filters All / Favorites / Already printed / Never printed, search, a button to read the list again, the same check and the same buttons. No delete button.
- Read again at most every 45 s, and right after a reprint, a star or a refresh. With a multiACE version that doesn't give its history, the panel says so.

### Print window: your spool colours, filament left, printer settings, unload at the end, a live look at the U1

<p align="center"><img src="presentation/readme/print_preview.png" width="760"></p>

- **Preview in your spool colours**: the G-code thumbnail (now larger) is repainted with the colours of the spools of the plan shown, a bit more vivid than Orca's thumbnail, and follows the plan you pick and the spools you force. Click it to see the project colours again. It's an approximation: each pixel goes to the project colour that explains it best, shading included, then takes its spool's colour; black, grey and white are measured on the image (Orca's black isn't a shadow). The file doesn't change.
- **Loaded spools / All lanes** (multiACE 1.94+): like multiACE's web Preflight, the Optimized, Per layer and Less mixing plans either keep the spools where they are (the default; the closest colour when needed) or propose where to put them. Printing uses the same choice.
- **Same colour twice**: when two filaments of the project share a colour, a **!** on the preview says so: the repainted preview can't tell them apart. The file isn't touched.
- **Filament left, purge included**: for the plan shown, the grams of each spool are compared with the weight left in the multiACE spool table: "Not enough filament", or "Filament is tight" under 10 % margin. Nothing when the weight is unknown. With the U1's estimate (multiACE 1.90+), the grams include the purge: each colour shows what it needs (hover: print + purge), and on the map each spool used shows what it needs and what it has left ("23 g / 500 g"), in red when it isn't enough.

<p align="center"><img src="presentation/readme/printer_settings.png" width="420"></p>

- **Printer settings**, under "At start", read from the U1 and saved on it in one click, like on its screen: Air-Print Detection and Quad Replenish (multiACE 1.90+), U1 auto-refill (and “other colours allowed”), light off when done, spaghetti and bed-object detection by the U1 camera with their sensitivity (low or high). A setting the U1 doesn't know isn't shown.

<p align="center"><img src="presentation/readme/unload_at_end.png" width="560"></p>

- **Unload at the end**: one box per head; tick the heads to unload (none by default), one, two or all. Only the heads of the plan shown that are fed by an ACE are offered. Right after the file's `PRINT_END`, the plugin adds multiACE's unload (`ACE_UNLOAD_HEAD`, like the **Unload** button in the panel): XY homing if needed, heating, filament sent back to the ACE, heater off. A head that is already empty is skipped, and the send message says which heads will be unloaded. (The U1's own "unload at the end" setting does nothing for a print started by multiACE: the U1 only learns which heads a print uses from its own start screen.)

- **The window follows the U1**: while it is open, the plugin reads the spools again every 3 s. When one is placed, removed or changed on the U1, the U1 code recomputes the window, which says so. Your choices that still apply stay: plan, ticks, forced spools still in place. Not while sending or placing step by step; it stops once the print is started or the window closed.
- **Look at the U1**, a button in the window (also while placing step by step): the U1 touchscreen (click to touch, drag to scroll; Extended firmware with “Remote Screen”), its camera, or one tab per camera when multiACE lists several (multiACE 1.90+), with the light switch, and a button that opens the multiACE panel in its own window. Esc or a click outside closes it.

### Drying for up to 7 days

<p align="center"><img src="presentation/readme/long_drying.png" width="380"></p>

Pick from 1 h to 7 days in the ACE row (**Dry**). One drying command lasts 10 h at most (the maximum in multiACE's web interface), so for longer the ACE dries in 10 h cycles: when a cycle ends, the plugin starts the next one with the same command, also during a print, **as long as the PC stays on (not asleep) with OrcaSlicer open**. If Orca is closed, the ACE finishes its cycle and stops; when Orca opens again, drying resumes if time is left.

- The ACE row shows the **total time left** and a bar over the whole drying. **Stop** stops everything, including the next cycles.
- A drying stopped from the U1 or multiACE's web interface is **not restarted on its own**: the panel asks (**Restart**).
- An ACE that drops its USB link and comes back gets its next cycle by itself. This works even with the ACE guard option off.

### Auto-dry with an ACE 2 Pro

<p align="center"><img src="presentation/readme/auto_dry.png" width="400"></p>

Shown only when an **ACE 2 Pro** is connected: it's the only ACE that measures its humidity. Otherwise nothing changes. **Auto** under **Dry** opens each ACE's settings:

- **ACE 2 Pro**: starts drying above one humidity level, stops below another, at the temperature you pick. Crossed thresholds aren't offered.
- **ACE Pro**: it has no humidity sensor, so it **follows** the ACE 2 Pro you pick, at its own temperature, and **runs on** for 0 min to 4 h after it (it's less airtight).

multiACE does the drying (its `ACE_SET_AUTO_DRY`, already in 1.90), on the U1 itself, even with OrcaSlicer closed; by default not during a print. Each change is sent at once. A cycle started by auto-dry shows **Auto** in the ACE row. *Not tried yet with a real ACE 2 Pro: feedback welcome.*

### Export with your U1's own Preflight

<p align="center"><img src="presentation/readme/window_plans.png" width="760"></p>

On export, the plugin runs **the Preflight code served by your U1** (your multiACE version) inside Orca, after checks: the U1 decides, the plugin shows, applies your choices and checks. If anything doesn't match, nothing is run and the original G-code goes to multiACE's Preflight instead. The plugin has no assignment logic of its own and never changes your export.

- **Guided or Advanced**: each print starts with this question, unless you tick “Remember this choice” (also in Options → Print window). Guided asks one question at a time, in plain words: your spools (loaded spools or all lanes), the plan, the spools of the plan, placing them, the options; every step is clickable and “Advanced mode” is one click away. Advanced is the full window described here.
- **U1 plans side by side** (as sliced / optimized / per layer): time, swaps, purge, and one bar per head along the print, where each colour change is a spool swap.
- **Optimized plan with spools to move**: the U1 code proposes a layout. Follow it **step by step**, one move at a time with a **“Done”** button (colour, material and spool entry follow the spool). The map shows the move in progress with arrows: the spool that goes in (from its lane, from a side feeder, or a new spool), and in orange the spool to take out. **“Back one move”** undoes the last “Done”: the U1 gets the slot's label and spool table entry back. If the spool feeds a loaded head, an **“Unload Tn”** button is right there. Printing waits until everything is in place. The U1's layout is also asked for when a head has no spool of the right material in its lane.

<p align="center"><img src="presentation/readme/placement.png" width="760"></p>

- **Colours that differ from your project**: the window says which filament will print in which colour, on each plan, on the map and next to the print button. Nothing is blocked. When the optimized plan gives the right colours, one click switches to it; otherwise the window tells you what to fetch and where to put it.

<p align="center"><img src="presentation/readme/colour_warning.png" width="760"></p>
<p align="center"><img src="presentation/readme/what_to_place.png" width="620"></p>

- **Materials**: each spool on the map shows its material. Choosing the spools yourself only offers spools of the filament's material, like multiACE's web Preflight (the others are listed greyed out). A chosen spool that changes material on the U1 blocks the print with a red alert: multiACE would refuse it anyway.

- **Empty head at start**: the U1's own start sequence can stop on an empty head (error 523) before multiACE loads it, so the window offers **“Load Tn from ACE x, lane y”**.

<p align="center"><img src="presentation/readme/empty_head.png" width="420"></p>

- **Head mode** (one ACE per head with a 4-to-1 combiner, side feeders) and multi mode with **colour copies**, a **hand-fed head** or **background swaps** (ace2k): the U1 answers with its head-mode report, and the window shows it. One column per head with its ACE lanes or its side feeder; the U1's plans *As loaded*, *Optimized*, *Per layer* and *Less mixing*, with how many swaps run **in the background** while another head prints; the moves to place the spools for a proposed plan (printing waits until they are in place); your own spool choices, recomputed by the U1 code. The file is rewritten by the U1 code in its head mode, byte-identical to multiACE's web Preflight for the same choice. *New, not tried yet on a real U1 wired in head mode: if something looks wrong, use “Open in multiACE Preflight” (⋯ menu).*

<p align="center"><img src="presentation/readme/head_mode.png" width="760"></p>

- **High flow / Standard nozzle warning**: with multiACE the slot decides the head, so a colour can land on another nozzle type; the window tells you.
- **Force a spool** per filament, passed as is to the U1 code (same as a manual edit in multiACE's web Preflight).
- **Several spools of the same colour**: in the spool editor, pick a spool that already sits in another lane, and a matching new spool entry is created for this lane (brand, material, colour, name and stored PA). The first one doesn't move.

<p align="center"><img src="presentation/readme/spool_copy.png" width="320"></p>

- **Print start**: bed mesh limited to the printed area, flow (PA) calibration per head, stored PA per spool with “Calibrate before” (the PA measured at start is saved on the spool of each head's lane, while OrcaSlicer stays open until the first layer), soft travel to the purge line, time-lapse; “Bed empty?” shows a photo of the bed from the U1 camera before the bed calibration. With multiACE 1.90.2 and newer, bed and flow calibration and time-lapse are sent to the U1 right before the print starts, like multiACE's own Preflight.
- **U1 time estimate** (multiACE 1.90), **put in the multiACE queue** (multiACE 1.90 Print Hub), **send to the U1 without printing**. **Print** sends the prepared file straight to the U1's Moonraker, like multiACE's own web Preflight.
- **Filaments 5 and up** (multiACE 1.90 virtual tools): the “Before slicing” card shows multiACE's *Slicer filament → MMU / Slot* table and whether each slot holds the right colour.
- Also in the panel: **before slicing** (nozzles fitted on the U1 and what to set in Orca), **ACE guard** (restarts drying and feed after an ACE USB dropout, as long as the PC stays on, not asleep, with OrcaSlicer open), **U1 camera and screen**, **compact mode**, **Options** in their own window (your U1s, the language and every option, also shown as the **setup window** at first launch), and the **pipeline step added to your U1 process preset** automatically (save the preset to keep it).

Full presentation (before the 0.42 interface): [EN slides](presentation/multiACE_Bridge_slides_EN.pdf), [diaporama FR](presentation/multiACE_Bridge_diaporama_FR.pdf), guides in [docs/](docs/). French screenshots: [presentation/images](presentation/images) (20 to 27 for 0.42, 28 to 31 for 0.43, 32 for 0.44).
Interface in French, English, German or Chinese (⚙ Options → Language; Auto follows Windows). / Interface en français, anglais, allemand ou chinois.

## Install / Installation

**Orca Cloud:** [plugin page](https://cloud.orcaslicer.com/app/plugins/shared-plugins/3e04fba9-887d-4edf-b77a-e38a4bd4fc3d), or in OrcaSlicer: File → Plugins → Browse plugins → *multiACE Bridge* → Subscribe → Activate.

**Manual:** download `multiace_bridge_any.py`, then Orca → File → Plugins → *Install local plugin* → restart Orca → allow network access to your U1s.

Requirements: OrcaSlicer 2.5, Snapmaker U1 with **multiACE 1.27b or newer** installed (tested on 1.27b, multiACE+ 1.90, 1.91, 1.94 and 1.97 pre-release with the paxx12 Extended firmware; the remote screen needs Extended with “Remote Screen” enabled). Tested with 2 ACE Pro on a USB hub; feedback welcome with an ACE 2 Pro (auto-dry).

## Bugs & feedback

Open an [issue](../../issues/new/choose) with your plugin, Orca and multiACE versions, number of ACEs and nozzle types. Ouvrez une *issue*, en français ou en anglais.

## Privacy

The plugin only talks to the U1 addresses you enter, on your local network. The only code it runs is the Preflight served by your own U1, checked before running; it never changes your export.

## ⚠️ Disclaimer / Avertissement

Beta software provided **as is, without any warranty** (GPL-3.0). **Use at your own risk**: the author cannot be held liable for any damage to the printer, ACEs, spools or prints.
Bêta fournie **telle quelle, sans garantie**. **À vos risques et périls.**

## Credits

- **decay71** and the multiACE contributors: [decay71/multiACE](https://github.com/decay71/multiACE) (GPL-3.0). The export runs the Preflight code served by multiACE, as its author asked (issue #243), and falls back to “Send to multiACE”.
- The **OrcaSlicer** team for the plugin system, and **paxx** for the firmware.
- **Fabrice** ([fustvmax-png/u1-home](https://github.com/fustvmax-png/u1-home), AGPL-3.0) for U1 Home, the base of the Android app.
- Fonts: modified versions of **Hubot Sans** and **Mona Sans** by GitHub (SIL Open Font License 1.1), subset and renamed “MB Display” and “MB Text”, embedded in the plugin. See [OFL.txt](OFL.txt).

License: GPL-3.0 (fonts: SIL OFL 1.1, see OFL.txt). — Dragg with his friend Claude
