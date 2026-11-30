## multiACE Bridge for the Snapmaker U1

> **multiACE is decay71's project**: his code does all the real work. This plugin is only an interface to it inside OrcaSlicer. All credit goes to him and the multiACE contributors.

> **Requires multiACE (by decay71) on your Snapmaker U1**: the plugin does nothing without it. Tested on **multiACE 1.27b, multiACE+ 1.90, 1.91 and 1.94** (older versions: export goes to multiACE's own Preflight).

Your whole multiACE **inside OrcaSlicer**: the ACEs and their spools, drying, a guided print window and your recent prints, in one panel. No more juggling between Orca, Fluidd and the multiACE web UI.

![multiACE Bridge](https://api.orcaslicer.com/api/v1/bundles/media/3ba1bb60-5a5b-45b8-a5f8-0be1c533b7f9/content){align=center}

### ▶ The 2-minute tour

https://api.orcaslicer.com/api/v1/bundles/media/3cb22f86-dfd7-4cae-a5ad-af846ded78a4/content

### ✨ New in 0.57: print it again, no re-export

- **Recent prints** in the panel: the last G-codes on your U1, with their thumbnail, date and colours.
- **Reprint** sends the file already on the U1 as it is (no re-export, no Preflight), once the spools are checked against its last print: which ones to put back, where, and where they are now.
- **See all**: every G-code on the U1, multiACE's favorites, filters and search.
- An orange reminder on what runs from your PC (ACE guard, drying over 10 h, the panel's queue): keep it on, not asleep.

![Reprint](https://api.orcaslicer.com/api/v1/bundles/media/3a3cd1a6-f91c-4622-8f89-730d2924a9da/content){align=center}

![See all](https://api.orcaslicer.com/api/v1/bundles/media/36301e65-a4ef-484e-ac4b-1077af191b01/content){align=center}

### 🧭 The live panel

- **One map for 1 to 4 ACEs**: the 4 heads on top, one row per ACE. A solid line is the spool loaded in the head, a dotted line a queued load.
- **Click a spool or a head** to load, swap, unload, calibrate the flow (PA) or edit it. Actions queue up, with auto homing when needed.
- **Spool editor**, even without RFID, linked to the multiACE spool table; PA stored per spool.
- **Print progress**: your plan's colours, every spool swap, the next one and the time left, with Pause and Stop.
- **Several U1s** (up to 8): a chip per U1; every other U1 that prints gets its own card with Pause, Stop and its camera.
- **Lower the bed**, bed calibration, U1 camera and touchscreen, compact mode.

![Lanes map](https://api.orcaslicer.com/api/v1/bundles/media/32029c2b-a703-487d-b6d3-18fb976b92c9/content){align=center}

![Progress](https://api.orcaslicer.com/api/v1/bundles/media/3da59405-d689-4591-aa44-188151f03ced/content){align=center}

![Several U1s](https://api.orcaslicer.com/api/v1/bundles/media/3e4420db-6fb7-4d28-a03d-2d1b0e276df8/content){align=center}

### 💧 Drying

- **Humidity, temperature and drying** in each ACE's row, **from 1 h to 7 days**. Beyond 10 h, the plugin restarts the 10 h cycles: the PC stays on, not asleep, with OrcaSlicer open.
- **Auto-dry with an ACE 2 Pro**: it dries above one humidity level and stops below another; an ACE Pro can follow it. multiACE does it on the U1, even with OrcaSlicer closed.

![Auto-dry](https://api.orcaslicer.com/api/v1/bundles/media/3a92d0b6-91e6-4275-a370-c5304a79c033/content){align=center}

### 🖨 Print with your U1's own Preflight

On export, the plugin runs **the Preflight code served by your U1** (your multiACE version). The U1 decides, the plugin shows it and applies your choices: your export is never modified.

- **Guided or Advanced**: each print starts with this question, or remembers your choice. Guided asks one thing at a time, in plain words: the plan, its spools, placing them, the options.

![Guided](https://api.orcaslicer.com/api/v1/bundles/media/3ed13103-4a26-4587-a65c-3a4a27597815/content){align=center}

- **The U1's plans side by side** (as sliced, optimized, per layer): time, swaps, purge, and one bar per head along the print.

![Print window](https://api.orcaslicer.com/api/v1/bundles/media/3c9ca2ac-f69c-4ed8-8c2b-0349630e4530/content){align=center}

- **Place step by step**: the map plays the moves first, then one move at a time with **Done**. Arrows show the spool that goes in and, in orange, the one that comes out. **Back one move** undoes the last one.

![Place](https://api.orcaslicer.com/api/v1/bundles/media/35ece011-21b2-4d3d-86b4-dd4d701bd9a0/content){align=center}

- **Preview in your spool colours** and **filament left, purge included**, with a warning when a spool runs short.

![Preview and filament](https://api.orcaslicer.com/api/v1/bundles/media/391c1c0d-549e-48e5-9a2b-10373b9e8f77/content){align=center}

- **Colours that differ from your project**: which filament prints in which colour, on each plan and on the map. One click to the plan that gives the right colours, or what to fetch and where to put it.

![Colour warning](https://api.orcaslicer.com/api/v1/bundles/media/352bd423-94c3-4eb6-91f2-a0ee6de6dc08/content){align=center}

- **Empty head at start**: **Load Tn from ACE x, lane y**, so the U1 doesn't stop on error 523.

![Empty head](https://api.orcaslicer.com/api/v1/bundles/media/3a1a0ee9-2aa4-4b22-9385-44c086831908/content){align=center}

- **Head mode** (one ACE per head, side feeders) and multi mode with colour copies, a hand-fed head or background swaps, with the U1's plans and the moves to make.

![Head mode](https://api.orcaslicer.com/api/v1/bundles/media/3f3ed336-0757-4302-8906-85b7c2dad295/content){align=center}

- **Printer settings** read from the U1 and saved on it in one click: Air-Print Detection, Quad Replenish, auto-refill, light off when done, spaghetti and bed-object detection.

![Printer settings](https://api.orcaslicer.com/api/v1/bundles/media/33be29d8-1a10-4968-9c3f-063831d87128/content){align=center}

- **Print start**: bed mesh on the printed area, PA per head, soft travel to the purge, time-lapse.

![Print start](https://api.orcaslicer.com/api/v1/bundles/media/33c4e595-1f66-4ded-9b84-3c7648090b79/content){align=center}

- **Unload at the end** (one box per head), **print on** another U1 in one click, **look at the U1** (touchscreen, cameras, light, multiACE panel), nozzle warning, force a spool, U1 time estimate, multiACE queue, send without printing.
- **Munch-3MF** eats your G-code when the print starts.

### ⚙️ Also in the panel

- **"Before slicing" assistant**: the nozzles fitted on the U1 and what to set in Orca; with 5 filaments or more, where each one goes.
- **ACE guard**: if an ACE drops its USB link, drying and filament feed are restarted (PC on, not asleep, OrcaSlicer open).
- **Options in their own window**: your U1s with a connection test, the language, every option. At first launch it opens by itself.
- **English, French, German or Chinese** (Auto follows Windows).

![Options](https://api.orcaslicer.com/api/v1/bundles/media/3b8bd532-99f8-4bd1-b7b3-582ceaad37ad/content){align=center}

### 🇫🇷 En français

Tout ton multiACE **dans OrcaSlicer** : les ACE et leurs bobines, le séchage, une fenêtre d'impression guidée et tes dernières impressions, dans un seul panneau. **Nouveau en 0.57** : réimprimer un G-code déjà sur la U1 sans réexporter, une fois les bobines vérifiées (lesquelles remettre, où, et où elles sont maintenant), et « Tout voir » avec tous les fichiers de la U1. Interface en français : Options → Langue.

![Réimprimer](https://api.orcaslicer.com/api/v1/bundles/media/34d0eb93-8e3f-4f2b-a908-e847d1827ed0/content){align=center}

![Tout voir](https://api.orcaslicer.com/api/v1/bundles/media/3402faec-691a-4017-bc69-81696a66c358/content){align=center}

### Requirements

- OrcaSlicer **2.5**
- Snapmaker **U1** + **multiACE 1.27b or newer** (tested on 1.27b, multiACE+ 1.90, 1.91 and 1.94 with the paxx12 Extended firmware; the remote screen needs Extended with "Remote Screen" enabled)
- Tested with 2 ACE Pro on a USB hub. Feedback welcome with 3–4 ACEs, an ACE 2 Pro, head mode or other nozzle setups.

### Privacy

Talks **only to your U1s on your local network**. Only runs the Preflight served by your own U1, after checks.

### ⚠️ Disclaimer / Avertissement

Beta, provided **as is, without any warranty** (GPL-3.0). **Use at your own risk**: the author cannot be held liable for any damage to the printer, ACEs, spools or prints. Always check before starting a print.
Bêta fournie **telle quelle, sans garantie**. **À vos risques et périls.**

### Bugs & feedback

GitHub: https://github.com/Dragg30000/multiace-bridge · report a bug: https://github.com/Dragg30000/multiace-bridge/issues

### Thanks

**decay71** and the multiACE contributors, the **OrcaSlicer** team, and **paxx**. Fonts: modified versions of **Hubot Sans** and **Mona Sans** by GitHub (SIL Open Font License 1.1), renamed "MB Display" and "MB Text".

### ☕ Support

The plugin is free. If it helps you, a tip is welcome: **https://ko-fi.com/dragg**
And please support **multiACE by decay71** too, it does all the real work: https://github.com/decay71/multiACE
Le plugin est gratuit : un pourboire sur Ko-fi fait plaisir, et pensez aussi à soutenir multiACE de decay71.

— Dragg with his friend Claude
