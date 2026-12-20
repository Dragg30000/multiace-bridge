package fr.dragg.multiacebridge;

/**
 * Tests hors ligne des ajouts de l'appli Android 1.1 (pastilles PA,
 * « Mes bobines »…).
 */
public final class AndroidAppTest {

    private static int checks = 0;
    private static int failures = 0;

    static void check(boolean ok, String label) {
        checks++;
        if (!ok) {
            failures++;
            System.out.println("ÉCHEC : " + label);
        }
    }

    public static void main(String[] args) {
        pa();
        spoolTable();
        spoolsLogic();
        bigCam();
        alerts();
        pickSpool();
        printPrefs();
        toolChanges();
        launchMapping();
        spoolShortage();
        headMaintenance();
        smartSearch();
        slicerLinks();
        System.out.println(checks + " vérifications, " + failures + " échec(s)");
        if (failures > 0) {
            System.exit(1);
        }
    }

    static final String STATE = "{\"aces\":[{\"idx\":0,\"slots\":["
            + "{\"slot\":0,\"status\":\"ready\",\"material\":\"PLA\",\"color\":\"#FF0000\"},"
            + "{\"slot\":1,\"status\":\"ready\",\"material\":\"PETG\",\"color\":\"#00FF00\"},"
            + "{\"slot\":2,\"status\":\"empty\"}]}],"
            + "\"spool_binding\":{\"0_0\":\"3\",\"0_1\":4},"
            + "\"spools\":{\"3\":{\"name\":\"Rouge Elegoo\",\"material\":\"PLA\",\"color\":\"#ff0000\",\"weight_g\":812.5,"
            + "\"pa_matrix\":{\"0.4_standard\":0.035,\"0.6_high_flow\":0.02}},"
            + "\"4\":{\"name\":\"Vert\",\"material\":\"PETG\",\"color\":\"#00ff00\",\"weight_g\":95},"
            + "\"7\":{\"name\":\"Noir stock\",\"material\":\"PLA\",\"color\":\"#000000\",\"weight_g\":1000,"
            + "\"pa_matrix\":{\"0.4_standard\":\"x\",\"0.4_high_flow\":9}}},"
            + "\"nozzle_keys\":[\"0.4_standard\"]}";

    static void pa() {
        AceStateParser.State st = AceStateParser.parse(STATE);
        AceStateParser.Slot s0 = AceStateParser.findSlot(st, 0, 0);
        AceStateParser.Slot s1 = AceStateParser.findSlot(st, 0, 1);
        check(s0 != null && s0.paMatrix.size() == 2, "pa_matrix lue sur la bobine liée");
        String q = "{\"result\":{\"status\":{\"extruder\":{\"nozzle_diameter\":0.4,\"nozzle_volume_type\":\"standard\"},"
                + "\"extruder1\":{\"nozzle_diameter\":0.6,\"nozzle_volume_type\":\"high_flow\"},"
                + "\"extruder2\":{\"nozzle_diameter\":1.0},\"extruder3\":{\"nozzle_diameter\":true}}}}";
        String[] keys = PaLogic.parseHeadKeys(q);
        check("0.4_standard".equals(keys[0]) && "0.6_high_flow".equals(keys[1]) && "1_standard".equals(keys[2])
                && keys[3] == null, "clés de buse comme multiACE : " + java.util.Arrays.toString(keys));
        check(PaLogic.paFor(s0.paMatrix, PaLogic.keyForHead(0, keys, st.nozzleKeys)) == 0.035, "T1 0.4 standard : calibrée");
        check(PaLogic.paFor(s1.paMatrix, PaLogic.keyForHead(1, keys, st.nozzleKeys)) == null, "T2 : pas calibrée");
        check("0.4_standard".equals(PaLogic.keyForHead(3, new String[4], st.nozzleKeys)), "repli : clé unique de multiACE");
        check(PaLogic.keyForHead(3, new String[4], java.util.Arrays.asList("a", "b")) == null, "deux clés : inconnue");
        check(PaLogic.parseHeadKeys("pas du json")[0] == null, "réponse illisible : rien");
        check(PaLogic.badge(0.03).startsWith("✓") && PaLogic.badge(null).startsWith("✗"), "textes des pastilles");
        check(PaLogic.detail(0.035, true).contains("0.0350"), "PA affiché à 4 décimales");
        check(PaLogic.formatDiameter(0.25).equals("0.25") && PaLogic.formatDiameter(0.4).equals("0.4"), "%g");
    }

    static void spoolsLogic() {
        check(SpoolsLogic.group("#000000") == 0 && SpoolsLogic.group("#FFFFFF") == 1 && SpoolsLogic.group("#E53935") == 2
                && SpoolsLogic.group("#FDD835") == 3 && SpoolsLogic.group("#43A047") == 4 && SpoolsLogic.group("#1E88E5") == 5
                && SpoolsLogic.group("#6D4C41") == 6 && SpoolsLogic.group("") == 7, "familles de couleur comme Bridge");
        AceStateParser.State st = AceStateParser.parse(STATE);
        java.util.Map<String, java.util.List<AceStateParser.Spool>> b =
                SpoolsLogic.blocks(st.spools, SpoolsLogic.SORT_COLOR, 1, 1);
        check(b.keySet().toString().equals("[Noir et gris, Rouge et rose, Vert]"), "blocs par couleur : " + b.keySet());
        b = SpoolsLogic.blocks(st.spools, SpoolsLogic.SORT_PLACE, 1, 1);
        check(b.keySet().toString().equals("[MMU 1, En stock]") && b.get("MMU 1").size() == 2, "blocs par emplacement : " + b.keySet());
        b = SpoolsLogic.blocks(st.spools, SpoolsLogic.SORT_WEIGHT, 1, 1);
        check(b.get("Du plus vide au plus plein").get(0).id.equals("4"), "du plus vide au plus plein");
        check(SpoolsLogic.filter(st.spools, SpoolsLogic.FILTER_LOW).size() == 0
                && SpoolsLogic.filter(st.spools, SpoolsLogic.FILTER_IN).size() == 2
                && SpoolsLogic.filter(st.spools, "m:PETG").size() == 1, "filtres");
        check(SpoolsLogic.materials(st.spools).toString().equals("[PETG, PLA]"), "puces matières");
        String add = SpoolsLogic.addJson("#ff0000", "pla", "Sun\"lu;", "PLA #10", 1000);
        check(add.equals("{\"name\":\"ACE_SPOOL_ADD\",\"args\":{\"MATERIAL\":\"PLA\",\"COLOR\":\"FF0000\",\"VENDOR\":\"Sunlu\",\"LABEL\":\"PLA 10\",\"WEIGHT\":1000}}"),
                "ACE_SPOOL_ADD nettoyé : " + add);
        check(SpoolsLogic.setJson("3", null, 500).equals("{\"name\":\"ACE_SPOOL_SET\",\"args\":{\"ID\":\"3\",\"WEIGHT\":500}}"),
                "ACE_SPOOL_SET poids");
        check(SpoolsLogic.setJson("3", null, null) == null, "rien à changer");
        boolean refused = false;
        try {
            SpoolsLogic.setJson("3", "  ", null);
        } catch (IllegalArgumentException e) {
            refused = true;
        }
        check(refused, "nom vide refusé");
        AceStateParser.Spool rouge = null;
        for (AceStateParser.Spool sp : st.spools) {
            if (sp.id.equals("3")) {
                rouge = sp;
            }
        }
        check(rouge != null && SpoolsLogic.paSummary(rouge).contains("0.4 mm standard = 0.0350"), "PA lisible");
        check(rouge != null && rouge.name.equals("Rouge Elegoo"), "nom de la bobine");
    }

    static void alerts() {
        check("done".equals(AlertSounds.kindOf(NotificationTransitions.Type.COMPLETED))
                && "err".equals(AlertSounds.kindOf(NotificationTransitions.Type.PAUSED))
                && "err".equals(AlertSounds.kindOf(NotificationTransitions.Type.FILAMENT_MESSAGE))
                && AlertSounds.kindOf(NotificationTransitions.Type.UNREACHABLE) == null, "classes d'événements");
        check(AlertSounds.valid("windows", "fanfare").equals("fanfare") && AlertSounds.valid("boing", "x").equals("boing"),
                "son inconnu : son par défaut");
        check(AlertSounds.label("trombone").equals("Trombone triste"), "nom des sons");
    }

    static void bigCam() {
        String pc = "{\"state\":\"printing\",\"nozzle\":{\"temp\":219.6,\"target\":220},\"bed\":{\"temp\":60,\"target\":60},"
                + "\"light\":100,\"detection\":true,\"speed_factor\":100,\"extrude_factor\":98,\"fan\":40,"
                + "\"enclosure\":{\"attached\":true,\"mode\":2,\"temp\":38.2,\"desired_temp\":45,\"exhaust\":0,\"inner\":30}}";
        BigCamLogic.Control c = BigCamLogic.parseControl(pc);
        check(c.ok && c.printing() && c.lightLocked() && !c.enclosureLocked(), "état print-control");
        check(BigCamLogic.temps(c).equals("Buse : 220 / 220 °C · Plateau : 60 / 60 °C · Chambre : 38 °C"), "températures : " + BigCamLogic.temps(c));
        check(BigCamLogic.modeText(c).equals("Préchauffer la chambre · 45 °C"), "mode du capot");
        BigCamLogic.Control idle = BigCamLogic.parseControl("{\"state\":\"standby\",\"enclosure\":{\"attached\":true,\"mode\":1}}");
        check(idle.enclosureLocked() && Double.isNaN(idle.light), "capot en mode hors impression : verrouillé");
        check(!BigCamLogic.parseControl("pas du json").ok, "réponse illisible");
        // Plein écran paysage : ligne d'avancement par-dessus l'image.
        PrinterStatus ps = PrinterStatus.fromMoonrakerJson("{\"result\":{\"status\":{"
                + "\"print_stats\":{\"state\":\"printing\",\"filename\":\"dossier/benchy.gcode\",\"print_duration\":600,"
                + "\"info\":{\"current_layer\":12,\"total_layer\":120}},\"display_status\":{\"progress\":0.37}}}}");
        String line = BigCamLogic.progressLine(ps, 0);
        check(line != null && line.startsWith("37 % · couche 12 / 120") && line.endsWith("benchy.gcode"),
                "ligne d'avancement : " + line);
        check(BigCamLogic.progressLine(PrinterStatus.fromMoonrakerJson("{\"result\":{\"status\":{\"print_stats\":{\"state\":\"standby\"}}}}"), 0) == null,
                "pas d'impression : pas de ligne");
        check(BigCamLogic.progressLine(null, 0) == null, "sans état : pas de ligne");
        // Cartes T1-T4 du plein écran (comme l'onglet U1 de Bridge).
        PrinterStatus hs = PrinterStatus.fromMoonrakerJson("{\"result\":{\"status\":{"
                + "\"toolhead\":{\"extruder\":\"extruder\"},"
                + "\"extruder\":{\"temperature\":21.2},\"extruder1\":{\"temperature\":21}}}}");
        String aceJson = "{\"aces\":[{\"index\":0,\"slots\":["
                + "{\"index\":0,\"state\":\"ready\",\"material\":\"PLA\",\"brand\":\"Anycubic\","
                + "\"color\":\"#FFA500\",\"remaining_g\":341,\"remaining_percent\":34}]}],"
                + "\"toolheads\":[{\"index\":0,\"ace\":0,\"slot\":0}]}";
        hs.mergeAceStateJson(aceJson);
        java.util.List<BigCamLogic.HeadCard> cards = BigCamLogic.headCards(hs, AceStateParser.parse(aceJson));
        BigCamLogic.HeadCard t1 = cards.get(0);
        check(cards.size() == 4 && "T1".equals(t1.title) && "21 °C".equals(t1.temp), "carte T1 : " + t1.title + " " + t1.temp);
        check(t1.name.endsWith("PLA") && t1.source.equals("Anycubic · MMU 1 · slot 1"), "carte T1 : " + t1.name + " / " + t1.source);
        check(t1.spool.equals("341 g restants") && Math.abs(t1.fraction - 0.34) < 1e-9 && t1.active, "carte T1 bobine : " + t1.spool);
        check(BigCamLogic.headCards(null, null).size() == 4, "cartes sans données");
        // Compteur de l'icône : événements et alertes, pas la surveillance discrète.
        check(AppBadge.countsInBadge(PrintMonitorService.CHANNEL_EVENTS)
                && AppBadge.countsInBadge(PrintMonitorService.CHANNEL_ALERTS)
                && !AppBadge.countsInBadge(PrintMonitorService.CHANNEL_MONITOR), "canaux du badge");
        BigCamLogic.Limits l = BigCamLogic.parseLimits("{\"ranges\":{\"speed\":{\"min\":20,\"max\":250}},\"babystep\":{\"used\":-0.1}}");
        check(l.speed[0] == 20 && l.speed[1] == 250 && l.flow[0] == 50 && l.babystepUsed == -0.1, "limites");
        check(BigCamLogic.body("babystep", 0.5).equals("{\"verb\":\"babystep\",\"value\":0.0500}"), "babystep borné à 0,05");
        check(BigCamLogic.body("enclosure_off", 0).equals("{\"verb\":\"enclosure_off\"}"), "arrêt du capot");
        boolean refused = false;
        try {
            BigCamLogic.body("G28", 1);
        } catch (IllegalArgumentException e) {
            refused = true;
        }
        check(refused, "verbe hors liste refusé");
        check(BigCamLogic.refusal("{\"ok\":false,\"detail\":\"pas d'impression\"}").equals("pas d'impression")
                && BigCamLogic.refusal("{\"ok\":true}") == null && BigCamLogic.queued("{\"queued\":true}"), "réponses");
        check(BigCamLogic.zText(-0.1).equals("−0,10 mm") && BigCamLogic.zText(0).equals("0,00 mm"), "texte du babystep");
    }

    static void spoolTable() {
        AceStateParser.State st = AceStateParser.parse(STATE);
        check(st.spools != null && st.spools.size() == 3, "3 bobines dans la table");
        AceStateParser.Spool noir = null;
        AceStateParser.Spool vert = null;
        for (AceStateParser.Spool sp : st.spools) {
            if (sp.id.equals("7")) {
                noir = sp;
            }
            if (sp.id.equals("4")) {
                vert = sp;
            }
        }
        check(noir != null && !noir.inAce() && noir.paMatrix.isEmpty(), "bobine en stock, PA invalides ignorés");
        check(vert != null && vert.aceIndex == 0 && vert.slotIndex == 1 && vert.weightGrams == 95, "bobine sur ACE 1 voie 2");
        check(AceStateParser.parse("{\"aces\":[]}").spools == null, "pas de table : null");
    }

    static void headMaintenance() {
        String json = "{\"result\":{\"status\":{\"extruder\":{\"switch_count\":23000,\"last_maintenance_count\":0,\"retry_count\":2,\"error_count\":0},\"extruder1\":{\"switch_count\":30000,\"last_maintenance_count\":4000},\"extruder2\":{\"switch_count\":10},\"extruder3\":{\"switch_count\":0}}}}";
        HeadMaintenanceLogic.Stats st = HeadMaintenanceLogic.parse(json);
        check(st.known() && st.sinceMaintenance(1) == 26000 && st.totalSinceMaintenance() == 49010, "depuis l'entretien");
        check(HeadMaintenanceLogic.levelOf(st.sinceMaintenance(0), 25100) == HeadMaintenanceLogic.LEVEL_SOON, "orange à 90 %");
        check(st.level() == HeadMaintenanceLogic.LEVEL_NOW, "rouge à 100 % (T2)");
        HeadMaintenanceLogic.applyThresholds(st, "{\"result\":{\"status\":{\"configfile\":{\"settings\":{\"extruder\":{\"individual_maintenance_threshold\":50000,\"total_maintenance_threshold\":200000}}}}}}");
        check(st.headThreshold == 50000 && st.level() == HeadMaintenanceLogic.LEVEL_OK, "seuils de la config");
        HeadMaintenanceLogic.Stats back = HeadMaintenanceLogic.deserialize(HeadMaintenanceLogic.serialize(st));
        check(back != null && back.sinceMaintenance(1) == 26000 && back.headThreshold == 50000, "mémoire");
        check(HeadMaintenanceLogic.changesLabel(0).equals("aucun changement de tête") && HeadMaintenanceLogic.changesLabel(1).equals("1 changement de tête") && HeadMaintenanceLogic.changesLabel(7).equals("7 changements de tête"), "libellés");
    }

    static void spoolShortage() {
        MakerWorldLogic.GcodeSummary g = MakerWorldLogic.analyzeGcode("; filament used [g] = 12.5, 0, 140.2\n");
        check(g.gramsPerFilament.size() == 3 && Math.abs(g.gramsPerFilament.get(2) - 140.2) < 0.01, "grammes par filament");
        check(SpoolsLogic.shortages(null, null, g.gramsPerFilament).isEmpty(), "sans état : pas d'alerte");
    }

    static void launchMapping() {
        ColorAssignmentLogic.HeadSpool[] heads = new ColorAssignmentLogic.HeadSpool[4];
        String[][] loaded = {{"#FFFFFF", "PLA"}, {"#FF0000", "PLA"}, {"#0000FF", "PETG"}, {"", ""}};
        for (int i = 0; i < 4; i++) {
            heads[i] = new ColorAssignmentLogic.HeadSpool();
            heads[i].head = i;
            heads[i].present = !loaded[i][0].isEmpty();
            heads[i].color = loaded[i][0];
            heads[i].material = loaded[i][1];
        }
        int[] m = ColorAssignmentLogic.proposeHeads(java.util.Arrays.asList("#EE1111", "#FAFAFA"), java.util.Arrays.asList("PLA", "PLA"), heads);
        check(m.length == 2 && m[0] == 1 && m[1] == 0, "rouge sur T2, blanc sur T1 : " + java.util.Arrays.toString(m));
        check(ColorAssignmentLogic.taskParametersCommand(new int[]{1, 0}, true, false, false)
                .equals("SET_PRINT_TASK_PARAMETERS MAP_TABLE=[[0,1],[1,0]] BED_LEVEL=1 FLOW_CALIBRATE=0 TIME_LAPSE_CAMERA=0"), "commande MAP_TABLE");
    }

    static void toolChanges() {
        String json = "{\"result\":{\"status\":{\"extruder\":{\"switch_count\":10},\"extruder1\":{\"switch_count\":5},\"extruder2\":{\"switch_count\":0},\"extruder3\":{}}}}";
        int[] c = ToolChangeLogic.parseCounts(json);
        check(c != null && c[0] == 10 && c[1] == 5 && c[3] == -1 && ToolChangeLogic.total(c) == 15, "compteurs switch_count");
        check(ToolChangeLogic.parseCounts("{\"result\":{\"status\":{\"extruder\":{}}}}") == null, "ancien firmware : rien");
        check(ToolChangeLogic.diff(new int[]{10, 5, 0, 0}, new int[]{14, 7, 0, 0}) == 6, "écart par impression");
        String g = "G28\nT0\nG1 X1\nT1 ; change\nT1\nT0\nTIMELAPSE_TAKE_FRAME\nT3\n";
        try {
            check(ToolChangeLogic.countInGcode(new java.io.ByteArrayInputStream(g.getBytes("UTF-8"))) == 3, "changements prévus dans le G-code");
        } catch (Exception e) {
            check(false, "lecture G-code");
        }
        java.util.List<ToolChangeLogic.Record> rs = ToolChangeLogic.parseRecords("1000000|7|a.gcode\n5000000|3|b.gcode\n");
        check(ToolChangeLogic.match(rs, "dossier/a.gcode", 1000000 + 60000) != null && ToolChangeLogic.match(rs, "a.gcode", 1000000 + 3600000) == null, "rapprochement avec l'historique");
    }

    static void printPrefs() {
        check(PrintPrefs.prefsLine(true, false, true).equals("SET_PRINT_PREFERENCES BED_LEVEL=1 FLOW_CALIBRATE=0 TIME_LAPSE_CAMERA=1 FORCE=1"), "ligne des options");
        check(PrintPrefs.transformLine("  set_print_preferences BED_LEVEL=0").startsWith("; Bridge disabled:"), "ancienne préférence neutralisée");
        check(PrintPrefs.transformLine("G1 X10").equals("G1 X10"), "autres lignes intactes");
    }

    static void pickSpool() {
        AceStateParser.State st = AceStateParser.parse(STATE);
        java.util.List<AceStateParser.Spool> order = SpoolsLogic.pickOrder(st.spools);
        check(order.size() == 3 && order.get(0).id.equals("7"), "liste des bobines enregistrées, par couleur");
        java.util.List<String> steps = SpoolsLogic.assignSteps(st, "7", 0, 2);
        check(steps.size() == 1 && steps.get(0).equals("{\"name\":\"ACE_SPOOL_ASSIGN\",\"args\":{\"ACE\":0,\"SLOT\":2,\"ID\":\"7\"}}"),
                "bobine du stock posée : " + steps);
        check(SpoolsLogic.assignSteps(st, "3", 0, 0).isEmpty(), "déjà dans ce slot : rien");
        boolean refused = false;
        try {
            SpoolsLogic.assignSteps(st, "3", 0, 2);
        } catch (IllegalArgumentException e) {
            refused = e.getMessage().contains("MMU 1, slot 1");
        }
        check(refused, "bobine dans un slot plein ailleurs : refus expliqué");
        check(SpoolsLogic.assignJson(0, 1, null).equals("{\"name\":\"ACE_SPOOL_ASSIGN\",\"args\":{\"ACE\":0,\"SLOT\":1}}"),
                "retirer du slot");
        check(SpoolsLogic.placeText(order.get(0)).equals("en stock"), "en stock");
        java.util.List<AcePhotoLogic.PanelAction> acts = AcePhotoLogic.panelActions(false, -1, false, true, true, true);
        check(acts.size() == 7 && acts.get(5).kind == AcePhotoLogic.PANEL_PICK
                && acts.get(6).kind == AcePhotoLogic.PANEL_DETACH, "boutons du panneau slot");
        check(AcePhotoLogic.panelActions(false, -1, false, true, true).size() == 5, "sans table : inchangé");
    }

    static java.util.List<String> ids(java.util.List<AceStateParser.Spool> l) {
        java.util.List<String> out = new java.util.ArrayList<>();
        for (AceStateParser.Spool sp : l) {
            out.add(sp.id);
        }
        java.util.Collections.sort(out);
        return out;
    }

    static void smartSearch() {
        AceStateParser.State st = AceStateParser.parse(STATE);
        java.util.List<AceStateParser.Spool> sp = st.spools;
        check(ids(SpoolsLogic.search(sp, "")).toString().equals("[3, 4, 7]"), "vide : tout");
        check(ids(SpoolsLogic.search(sp, "rouge")).toString().equals("[3]"), "couleur fr");
        check(ids(SpoolsLogic.search(sp, "red")).toString().equals("[3]"), "couleur en");
        check(ids(SpoolsLogic.search(sp, "NOIR pla")).toString().equals("[7]"), "noir + pla");
        check(ids(SpoolsLogic.search(sp, "petg")).toString().equals("[4]"), "matière");
        check(ids(SpoolsLogic.search(sp, "elegoo")).toString().equals("[3]"), "marque dans le nom");
        check(ids(SpoolsLogic.search(sp, "elego")).toString().equals("[3]"), "début de mot");
        check(ids(SpoolsLogic.search(sp, "elgoo")).toString().equals("[3]"), "faute de frappe");
        check(ids(SpoolsLogic.search(sp, ">500")).toString().equals("[3, 7]"), "> 500 g");
        check(ids(SpoolsLogic.search(sp, "< 100 g")).toString().equals("[4]"), "< 100 g avec espaces");
        check(ids(SpoolsLogic.search(sp, "1kg")).toString().equals("[7]"), "1 kg ≈");
        check(ids(SpoolsLogic.search(sp, "stock")).toString().equals("[7]"), "en stock");
        check(ids(SpoolsLogic.search(sp, "ace1")).toString().equals("[3, 4]"), "dans ACE 1");
        check(ids(SpoolsLogic.search(sp, "#4")).toString().equals("[4]"), "numéro");
        check(SpoolsLogic.search(sp, "bleu").isEmpty(), "aucun bleu");
        check(SpoolsLogic.closeEnough("anycubic", "anycubik") && !SpoolsLogic.closeEnough("pla", "abs"), "distance 1");
    }

    static void slicerLinks() {
        check(MakerWorldLogic.isSlicerScheme("crealityprintlink") && MakerWorldLogic.isSlicerScheme("elegooslicer") && MakerWorldLogic.isSlicerScheme("qidistudio"), "autres slicers");
        check(MakerWorldLogic.isMakerWorldModelPage("https://www.printables.com/model/12345-vase")
                && MakerWorldLogic.isMakerWorldModelPage("https://www.printables.com/fr/model/12345-vase")
                && MakerWorldLogic.isMakerWorldModelPage("https://www.thingiverse.com/thing:4242")
                && MakerWorldLogic.isMakerWorldModelPage("https://cults3d.com/fr/modele-3d/maison/vase"), "pages Printables, Thingiverse, Cults3D");
        check(MakerWorldLogic.isMakerWorldModelPage("https://space.snapmaker.com/en/model/5205-snapmaker-u1-maintenance-toolbox-remixed")
                && "https://space.snapmaker.com/en/model/13708-x".equals(MakerWorldLogic.sharedModelLink("Regarde https://space.snapmaker.com/en/model/13708-x !")), "page Snapmaker Space");
        BigCamLogic.Control bc = new BigCamLogic.Control();
        bc.nozzleTemp = 220; bc.nozzleTarget = 220;
        check(BigCamLogic.temps(bc, 1).startsWith("Buse T2 : 220"), "numéro de buse dans les commandes");
        check("https://www.printables.com/model/1-a".equals(MakerWorldLogic.sharedModelLink("Regarde https://www.printables.com/model/1-a !")), "lien Printables partagé");
        check(!MakerWorldLogic.isMakerWorldModelPage("https://evil.com/printables.com/model/1"), "autre site refusé");
        String f = "https://makerworld.bblmw.com/makerworld/model/x/a%20b.3mf?e=1";
        String enc = "https%3A%2F%2Fmakerworld.bblmw.com%2Fmakerworld%2Fmodel%2Fx%2Fa%2520b.3mf%3Fe%3D1";
        check(f.equals(MakerWorldLogic.slicerLinkFileUrl("bambustudio://open?file=" + enc)), "bambustudio://open?file=");
        check(f.equals(MakerWorldLogic.slicerLinkFileUrl("orcaslicer://open?file=" + enc)), "orcaslicer://");
        check(f.equals(MakerWorldLogic.slicerLinkFileUrl("bambustudioopen://" + enc)), "bambustudioopen://");
        check("https://files.printables.com/m.3mf".equals(
                MakerWorldLogic.slicerLinkFileUrl("prusaslicer://open?file=https%3A%2F%2Ffiles.printables.com%2Fm.3mf")), "prusaslicer");
        check(MakerWorldLogic.slicerLinkFileUrl("bambustudio://open?file=http%3A%2F%2Fx.com%2Fa.3mf") == null, "http refusé");
        check(MakerWorldLogic.slicerLinkFileUrl("bambustudio://open?file=file%3A%2F%2F%2Fsdcard%2Fa") == null, "file refusé");
        check(MakerWorldLogic.slicerLinkFileUrl("https://makerworld.com/a.3mf") == null, "pas un schéma de slicer");
        check(MakerWorldLogic.isMakerWorldModelPage("https://makerworld.com/fr/models/123456-truc")
                && !MakerWorldLogic.isMakerWorldModelPage("https://makerworld.com/fr/"), "page de modèle MakerWorld");
        check("https://makerworld.com/fr/models/123-truc".equals(MakerWorldLogic.sharedModelLink(
                "Regarde ce modèle sur MakerWorld : https://makerworld.com/fr/models/123-truc.")), "lien partagé par Handy");
        check(MakerWorldLogic.sharedModelLink("bonjour https://example.com/a") == null, "pas de lien MakerWorld");
    }
}
