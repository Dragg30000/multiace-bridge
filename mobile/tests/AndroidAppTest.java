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
}
