## multiACE Bridge for the Snapmaker U1

> **multiACE is decay71's project**: his code does all the real work. This plugin is only an interface to it inside OrcaSlicer. All credit goes to him and the multiACE contributors.

> **Requires multiACE (by decay71) on your Snapmaker U1** for the MMUs, the spools and the print window. Tested on **multiACE 1.27b to 1.99**. Without multiACE, Bridge still loads and unloads the heads, prints, and shows the camera, the progress and your recent prints.

Your whole multiACE **inside OrcaSlicer**: the MMUs (your ACE units) and their spools, drying, the print window and your recent prints, in one interface. No more juggling between Orca, Fluidd and the multiACE web UI.

### ▶ The tour (1 min 15)

[![Watch the tour](https://raw.githubusercontent.com/Dragg30000/multiace-bridge/main/presentation/0.69/tour_poster_EN.jpg)](https://cdn.jsdelivr.net/gh/Dragg30000/multiace-bridge@main/presentation/0.69/multiACE_Bridge_0.69_tour_EN.mp4)

### 🔧 Setup

1. Subscribe here, then in OrcaSlicer open **Plugins** and **tick multiACE Bridge**. It stays off until it's ticked.
2. **U1 address**: taken from your U1 printer profile, or set it in the panel (Options → U1 address).
3. **First connection**: OrcaSlicer asks to allow network access to your U1. Answer **Yes**, once.
4. **Printing**: the step "multiACE : envoyer au Preflight" is added to your U1 process profiles. Save the profile to keep it.
5. Lost? The **Guide** button at the bottom of the panel opens the user guide (PDF) in your language (7 languages).

Using **decay71's multiACE+ plugin** too? Turn on only one send step per process profile.

### ✨ New in 0.69: one interface, simple and complete

- **No more Simple / Full switch**: one panel and one print window, the essentials at a glance, everything else one click away.
- **Filament left in colour** on every spool (the used part is greyed, you still see the colour), the **slot number**, and **"T2" on the spool that is in a head**.
- **Click a spool to edit it**: colour in one click, material and type as buttons, a **"Filament left" slider**, and a **smart search** in your spool table (colour, brand, #43, "mmu 1 slot 2", "more than 500 g").

![One interface](https://raw.githubusercontent.com/Dragg30000/multiace-bridge/main/presentation/0.69/01_unified_en.jpg){align=center}

- **Six tiles** with icons: Bed, Camera, Spools, History, Drying, Errors. **Head mode**: one column per head with its source.
- **Print window**: **"Now | Proposed by the U1"** on the same map, the plan the U1 picked, **"Compare the plans"** in one click.
- **U1 without multiACE**: **load / unload a head** and **Bridge's print window** (head of each filament, calibrations, time-lapse, unload at the end, printer settings).
- And when you start a print, the U1 eats the G-code. **Bon appétit!**

![Click a spool to edit it](https://raw.githubusercontent.com/Dragg30000/multiace-bridge/main/presentation/0.69/02_spool_editor_en.jpg){align=center}

![The U1 eats the G-code](https://raw.githubusercontent.com/Dragg30000/multiace-bridge/main/presentation/0.69/multiACE_Bridge_0.69_crunch_EN.gif){align=center}

**Since 0.67.10**: drag a filament onto a spool, the **"U1" tab**, Windows notification, top cover fans, MMU / slot, more languages.

![Drag a filament onto the spool you want](https://raw.githubusercontent.com/Dragg30000/multiace-bridge/main/presentation/0.68/drag_en.gif){align=center}

### 🕒 New in 0.72: scheduled start, Spoolman

**Start at a chosen time** (PC off), **Spoolman** stock, weight and cost. 0.71: head **maintenance** reminder, mini panel.

### 📱 New in 0.70.4: an Android app (test)

Your U1 and multiACE **on your phone, in Bridge's look** (heads, MMUs, drying, upload, Preflight). **Based on Fabrice's U1 Home** (AGPL-3.0). **[Download the test APK](https://github.com/Dragg30000/multiace-bridge/releases?q=android)**

![New in 0.70.4](https://raw.githubusercontent.com/Dragg30000/multiace-bridge/main/presentation/0.70/multiACE_Bridge_0.70.4_EN.jpg){align=center}

### 🧭 The live panel

- **One map for 1 to 4 MMUs**: the 4 heads on top, one row per MMU. A solid line is the spool loaded in the head, a dotted line a queued load.
- **Click a spool or a head** to load, swap, unload, calibrate the flow (PA) or edit it, even without RFID. Actions queue up, with auto homing when needed.
- **Print progress**: your plan's colours, every spool swap, the time left and the end time, with Pause and Stop.
- **Several U1s** (up to 8): a chip per U1, and a card with Pause, Stop and camera for each other U1 that prints.
- **Recent prints** with thumbnail and colours: **Reprint** one once the spools are checked; **See all** with multiACE's favorites and search.

![Lanes map](https://api.orcaslicer.com/api/v1/bundles/media/32029c2b-a703-487d-b6d3-18fb976b92c9/content){align=center}

![Progress](https://api.orcaslicer.com/api/v1/bundles/media/3da59405-d689-4591-aa44-188151f03ced/content){align=center}

### 💧 Drying

- **Humidity, temperature and drying** in each MMU's row, **from 1 h to 7 days** (beyond 10 h, the PC stays on with OrcaSlicer open).
- **Auto-dry with an ACE 2 Pro**: it dries above one humidity level and stops below another. multiACE does it on the U1, even with OrcaSlicer closed.

![Auto-dry](https://api.orcaslicer.com/api/v1/bundles/media/3a92d0b6-91e6-4275-a370-c5304a79c033/content){align=center}

### 🖨 Print with your U1's own Preflight

On export, the plugin runs **the Preflight code served by your U1** (your multiACE version). The U1 decides, the plugin shows it and applies your choices: your export is never modified.

- **The U1's plans** (as loaded, optimized, per layer): time, swaps, purge, one bar per head. **Guided mode** as an option.

![Print window](https://api.orcaslicer.com/api/v1/bundles/media/3c9ca2ac-f69c-4ed8-8c2b-0349630e4530/content){align=center}

- **Place step by step**: the map plays the moves, then one at a time with **Done**; **Back one move** undoes the last one.

- **Preview in your spool colours** and **filament left, purge included**, with a warning when a spool runs short.
- **Colours that differ from your project**: which filament prints in which colour, one click to the plan with the right colours.

![Colour warning](https://api.orcaslicer.com/api/v1/bundles/media/352bd423-94c3-4eb6-91f2-a0ee6de6dc08/content){align=center}

- **Empty head at start**: **Load Tn from MMU x, slot y**, so the U1 doesn't stop on error 523.
- **Head mode** (one MMU per head, side feeders) and multi mode with colour copies, a hand-fed head or background swaps.
- **Printer settings** read from the U1 and saved on it in one click: Air-Print Detection, Quad Replenish, auto-refill, light off when done, spaghetti and bed-object detection.

![Printer settings](https://api.orcaslicer.com/api/v1/bundles/media/33be29d8-1a10-4968-9c3f-063831d87128/content){align=center}

- **Print start**: bed mesh on the printed area, PA per head, soft travel to the purge, time-lapse, top cover fans.
- **Unload at the end**, **print on** another U1, nozzle warning, multiACE queue, send without printing.

### ⚙️ Also in the panel

- **"Before slicing" assistant**: the nozzles fitted on the U1 and what to set in Orca; with 5 filaments or more, where each one goes.
- **MMU guard**: if an MMU drops its USB link, drying and filament feed are restarted (PC on with OrcaSlicer open).
- **Options in their own window**: your U1s, the language, every option.
- **7 languages**: English, French, German, Chinese, Spanish, Italian, Japanese (Auto follows Windows).

### 🛡 Why "Medium risk"?

Orca Cloud's scan flags Bridge because it **runs Python code downloaded from your U1** (multiACE's Preflight: the U1's own code, checked first), talks to the **network** (only your U1s on your local network) and calls **Windows** (screen size, language, the notification). Nothing goes to the internet; links (GitHub, Ko-fi) open in your browser. The code is open: see GitHub.

### 🇫🇷 En français

Tout ton multiACE **dans OrcaSlicer**. **Nouveau en 0.69 : une seule interface, simple et complète** : le reste de chaque bobine en couleur, le numéro du slot, « T2 » sur la bobine qui est dans une tête, six tuiles (Plateau, Caméra, Bobines, Historique, Séchage, Erreurs) ; **un clic sur une bobine pour la modifier** (couleur, matière, type, reste, recherche intelligente) ; fenêtre d'impression **« Maintenant | Proposée par la U1 »** ; **U1 sans multiACE** : charger / décharger une tête et imprimer depuis Bridge ; bouton **Guide**. Nouveau en 0.71 : **entretien des têtes**. « Medium risk » : Bridge exécute le Preflight servi par ta U1 et ne parle qu'à tes U1. Langue : Options → Langue.

### Requirements

- OrcaSlicer **2.5**, Snapmaker **U1** + **multiACE 1.27b or newer** (remote screen: paxx12 Extended firmware with "Remote Screen")
- Tested with 2 ACE Pro on a USB hub. Feedback welcome with 3–4 units, an ACE 2 Pro or head mode.

### ⚠️ Disclaimer / Avertissement

Beta, provided **as is, without any warranty** (GPL-3.0). **Use at your own risk**: the author cannot be held liable for any damage to the printer, MMUs, spools or prints. Always check before starting a print.
Bêta fournie **telle quelle, sans garantie**. **À vos risques et périls.**

### Bugs & feedback

GitHub: https://github.com/Dragg30000/multiace-bridge · report a bug: https://github.com/Dragg30000/multiace-bridge/issues

### Thanks

**decay71** and the multiACE contributors, the **OrcaSlicer** team, and **paxx**. Fonts: modified **Hubot Sans** and **Mona Sans** by GitHub (SIL OFL 1.1), renamed "MB Display" and "MB Text".

### ♥ Support

The plugin is free. **A like on this page helps other U1 owners find it.** A tip is welcome too: **https://ko-fi.com/dragg**
And please support **multiACE by decay71**, it does all the real work: https://github.com/decay71/multiACE
Un ♥ sur cette page aide d'autres propriétaires de U1 à trouver Bridge ; un pourboire sur Ko-fi fait plaisir.

— Dragg with his friend Claude
