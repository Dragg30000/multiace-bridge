## multiACE Bridge (Snapmaker U1)

> **multiACE is decay71's project**: his code does all the real work. This plugin is only an interface to it inside OrcaSlicer. All credit goes to him and the multiACE contributors.
> **multiACE est le projet de decay71** : c'est son code qui fait tout le travail. Ce plugin n'en est qu'une interface dans OrcaSlicer.

> ⚠ **Requires multiACE (by decay71) installed on your Snapmaker U1**: the plugin is only an interface, it does nothing without it. Tested on **multiACE 1.27b, multiACE+ 1.90, 1.91 and 1.94** (older versions: export goes to multiACE's own Preflight).

Control a **Snapmaker U1 running multiACE** (1 to 4 ACE Pro) from one panel inside OrcaSlicer: no more juggling between Orca, Fluidd and the multiACE web UI. New in 0.55: the guided window plays the moves on the map before you start, and a Lower the bed button. In 0.54: a guided print window, an arrow on the map for every move with "Back one move", Options in their own window, and one box per head to unload at the end.

![01_cover.jpg](https://api.orcaslicer.com/api/v1/bundles/media/3ba1bb60-5a5b-45b8-a5f8-0be1c533b7f9/content){align=center}

### Live panel: the lanes map

- **The same map for 1 to 4 ACEs**: the 4 heads on top, one row per ACE. A solid line is the spool loaded in the head, a dotted line a queued load, an orange diamond a path not calibrated in multiACE.
- **Several U1s** (up to 8): a chip per U1 switches the U1 shown; every other U1 that prints gets its own card with Pause, Stop and its camera.
- **Print progress**: your plan's colours, a mark for every spool swap, the next swap and the time left, with Pause and Stop (Stop asks twice). One click hides it.
- **Click a spool or a head** to load, swap, unload, calibrate the flow (PA) or edit it. Actions run one after another in a queue, with auto homing when needed.
- **Spool editor**, even without RFID, linked to the multiACE spool table; PA stored per spool.
- **Several spools of the same colour**: a spool in another lane can be picked again, with its stored PA.
- **💧 Humidity, 🌡 temperature and drying** in each ACE's row, **from 1 h to 7 days**: beyond 10 h, in 10 h cycles that the plugin restarts while OrcaSlicer is open.
- **Auto-dry with an ACE 2 Pro**: it dries by itself above one humidity level and stops below another; an ACE Pro can follow it. multiACE does it on the U1, even with OrcaSlicer closed.

![28_several_u1.jpg](https://api.orcaslicer.com/api/v1/bundles/media/3e4420db-6fb7-4d28-a03d-2d1b0e276df8/content){align=center}

![26_progress.jpg](https://api.orcaslicer.com/api/v1/bundles/media/3da59405-d689-4591-aa44-188151f03ced/content){align=center}

![13_lanes_map.jpg](https://api.orcaslicer.com/api/v1/bundles/media/32029c2b-a703-487d-b6d3-18fb976b92c9/content){align=center}

![20_spool_copy.jpg](https://api.orcaslicer.com/api/v1/bundles/media/3f29128e-ed84-433b-9884-19b448e30db7/content){align=center}

![21_long_drying.jpg](https://api.orcaslicer.com/api/v1/bundles/media/31484b16-2755-4d18-8c12-b62f3d1ecce1/content){align=center}

![24_auto_dry.jpg](https://api.orcaslicer.com/api/v1/bundles/media/3a92d0b6-91e6-4275-a370-c5304a79c033/content){align=center}

### Export with your U1's own multiACE Preflight

On export, the plugin runs **the Preflight code served by your U1** (your multiACE version). The U1 decides, the plugin shows it and applies your choices: no assignment logic of its own, your export is never modified.

- **Guided or Advanced**: each print starts with this question, or remembers your choice. Guided asks one question at a time, in plain words: the plan, its spools, placing them (the map plays the moves first), the options. Advanced is the full window.

![30_guided.jpg](https://api.orcaslicer.com/api/v1/bundles/media/3ed13103-4a26-4587-a65c-3a4a27597815/content){align=center}

- **The U1's plans side by side** (as sliced / optimized / per layer): time, swaps, purge, and one bar per head along the print, where each colour change is a spool swap.

![14_print_window.jpg](https://api.orcaslicer.com/api/v1/bundles/media/3c9ca2ac-f69c-4ed8-8c2b-0349630e4530/content){align=center}

- **Preview in your spool colours**: the G-code thumbnail repainted with the spools of the plan shown (an approximation). Click it for the project colours.
- **Filament left, purge included**: grams per colour and per spool ("23 g / 500 g"), and a warning when a spool runs short, from the weight in the multiACE spool table.

![22_preview_filament.jpg](https://api.orcaslicer.com/api/v1/bundles/media/391c1c0d-549e-48e5-9a2b-10373b9e8f77/content){align=center}

- **Printer settings**, read from the U1 and saved on it in one click: Air-Print Detection and Quad Replenish (multiACE), U1 auto-refill, light off when done, spaghetti and bed-object detection (low/high sensitivity).

![23_printer_settings.jpg](https://api.orcaslicer.com/api/v1/bundles/media/33be29d8-1a10-4968-9c3f-063831d87128/content){align=center}

- **Unload at the end**: one box per head fed by an ACE, tick the ones you want, for this print only. Right after the print, multiACE unloads them like the panel's Unload button.

- **Print on**: the U1 of the printer selected in Orca, or another one in one click (plans computed again with its spools).
- **The window follows the U1**: spools changed on the U1 are picked up and the plans recomputed.
- **Look at the U1** (the eye in the bar) from the window: touchscreen, cameras with the light switch, multiACE panel.
- **Loading bar** after Start the print: the U1's code preparing the file, then the upload in MB.

- **Place step by step**: one move at a time with a **"Done"** button; arrows on the map show the spool that goes in and, in orange, the one to take out. **"Back one move"** undoes the last one. If the spool feeds a loaded head, **"Unload Tn"** is right there.

![31_place.jpg](https://api.orcaslicer.com/api/v1/bundles/media/35ece011-21b2-4d3d-86b4-dd4d701bd9a0/content){align=center}

- **Colours that differ from your project**: the window tells you which filament will print in which colour, on each plan and on the map. Nothing is blocked: one click to the optimized plan when it gives the right colours, otherwise what to fetch and where to put it.

![16_colour_warning.jpg](https://api.orcaslicer.com/api/v1/bundles/media/352bd423-94c3-4eb6-91f2-a0ee6de6dc08/content){align=center}

- **Empty head at start**: the window offers **"Load Tn from ACE x, lane y"**, so the U1 doesn't stop on error 523.

![18_empty_head.jpg](https://api.orcaslicer.com/api/v1/bundles/media/3a1a0ee9-2aa4-4b22-9385-44c086831908/content){align=center}

- **Head mode** (one ACE per head, side feeders) and multi mode with colour copies, a hand-fed head or background swaps: one column per head, the U1's plans *As loaded*, *Optimized*, *Per layer* and *Less mixing*, with the moves to make. The file is rewritten by the U1 code, like multiACE's web Preflight.

![19_head_mode.jpg](https://api.orcaslicer.com/api/v1/bundles/media/3f3ed336-0757-4302-8906-85b7c2dad295/content){align=center}

- **Nozzle warning** (High flow / Standard), **force a spool** per filament, **print start options** (bed mesh on the printed area, PA per head, time-lapse), **U1 time estimate**, **multiACE queue**, **send without printing**.
- **Launch animation**: Munch-3MF eats your G-code when the print starts.

![12_lancement.jpg](https://api.orcaslicer.com/api/v1/bundles/media/33c4e595-1f66-4ded-9b84-3c7648090b79/content){align=center}

### Also in the panel

- **"Before slicing" assistant**: the nozzles fitted on the U1 and what to set in Orca; with 5 filaments or more, where each one goes and whether the right colour is loaded.
- **ACE guard**: if an ACE drops its USB link, drying and filament feed are restarted.
- **U1 camera and touchscreen** in the panel, **compact mode** and the **pipeline step added to your U1 process preset** automatically (save the preset to keep it).
- **Options in their own window**: your U1s with a connection test, the language, every option and how the print window opens. At first launch it opens by itself.

![32_options.jpg](https://api.orcaslicer.com/api/v1/bundles/media/3b8bd532-99f8-4bd1-b7b3-582ceaad37ad/content){align=center}

- **Interface in English, French, German or Chinese** (Options → Language; Auto follows Windows).

![27_languages.jpg](https://api.orcaslicer.com/api/v1/bundles/media/361b0185-f23c-4af9-9c8d-06e44e5551d4/content){align=center}

### Requirements

- OrcaSlicer **2.5**
- Snapmaker **U1** + **multiACE 1.27b or newer** (tested on 1.27b, multiACE+ 1.90, 1.91 and 1.94 with the paxx12 Extended firmware; the remote screen needs Extended with "Remote Screen" enabled)
- Tested with 2 ACE Pro on a USB hub. Feedback welcome with 3–4 ACEs, an ACE 2 Pro (auto-dry), head mode or other nozzle setups.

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
