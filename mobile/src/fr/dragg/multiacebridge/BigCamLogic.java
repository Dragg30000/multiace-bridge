package fr.dragg.multiacebridge;

import java.util.Locale;
import java.util.Map;

/**
 * Appli Android 1.1 : « Caméra en grand » de Bridge 0.66 (caméra de la U1 et
 * commandes de multiACE 1.90+ : lumière, capot, vitesse, débit, ventilateur,
 * babystep). Lecture de GET /multiace/api/print-control (+ /limits) et corps
 * des POST. Logique pure, testable hors ligne.
 */
final class BigCamLogic {

    private BigCamLogic() {
    }

    static final String[] VERBS = {"light", "exhaust", "inner", "enclosure_off", "speed", "flow", "fan", "babystep"};
    static final String[] MODES = {I18n.t("Repos"), I18n.t("Refroidir la chambre"), I18n.t("Préchauffer la chambre"), I18n.t("Chambre chaude")};
    static final double BABYSTEP = 0.05;

    static final class Control {
        boolean ok;
        String state = "";
        double nozzleTemp = Double.NaN;
        double nozzleTarget = Double.NaN;
        double bedTemp = Double.NaN;
        double bedTarget = Double.NaN;
        double light = Double.NaN;          // 0..100, NaN : pas de lumière pilotable
        boolean detection;
        double speed = Double.NaN;
        double flow = Double.NaN;
        double fan = Double.NaN;
        boolean enclosure;                  // capot présent
        int enclosureMode = -1;
        double enclosureTemp = Double.NaN;
        double desiredTemp = Double.NaN;
        double exhaust = Double.NaN;
        double inner = Double.NaN;

        boolean printing() {
            return "printing".equals(state) || "paused".equals(state);
        }

        /** Le capot tourne dans un mode hors impression : il règle ses ventilateurs lui-même. */
        boolean enclosureLocked() {
            return !printing() && enclosureMode > 0;
        }

        boolean lightLocked() {
            return light > 0 && detection && printing();
        }
    }

    static final class Limits {
        final double[] speed = {10, 300};
        final double[] flow = {50, 150};
        final double[] fan = {0, 100};
        double babystepUsed = Double.NaN;
    }

    static Control parseControl(String json) {
        Control c = new Control();
        Map<String, Object> root;
        try {
            root = AceStateParser.asMap(MiniJson.parse(json));
        } catch (RuntimeException e) {
            return c;
        }
        if (root == null) {
            return c;
        }
        c.ok = true;
        c.state = str(root.get("state"));
        Map<String, Object> n = AceStateParser.asMap(root.get("nozzle"));
        if (n != null) {
            c.nozzleTemp = num(n.get("temp"));
            c.nozzleTarget = num(n.get("target"));
        }
        Map<String, Object> b = AceStateParser.asMap(root.get("bed"));
        if (b != null) {
            c.bedTemp = num(b.get("temp"));
            c.bedTarget = num(b.get("target"));
        }
        c.light = num(root.get("light"));
        c.detection = Boolean.TRUE.equals(root.get("detection"))
                || (root.get("detection") instanceof Number && ((Number) root.get("detection")).doubleValue() != 0);
        c.speed = num(root.get("speed_factor"));
        c.flow = num(root.get("extrude_factor"));
        c.fan = num(root.get("fan"));
        Map<String, Object> e = AceStateParser.asMap(root.get("enclosure"));
        if (e != null) {
            c.enclosure = Boolean.TRUE.equals(e.get("attached"));
            double m = num(e.get("mode"));
            c.enclosureMode = Double.isNaN(m) ? -1 : (int) m;
            c.enclosureTemp = num(e.get("temp"));
            c.desiredTemp = num(e.get("desired_temp"));
            c.exhaust = num(e.get("exhaust"));
            c.inner = num(e.get("inner"));
        }
        return c;
    }

    static Limits parseLimits(String json) {
        Limits l = new Limits();
        Map<String, Object> root;
        try {
            root = AceStateParser.asMap(MiniJson.parse(json));
        } catch (RuntimeException e) {
            return l;
        }
        if (root == null) {
            return l;
        }
        Map<String, Object> r = AceStateParser.asMap(root.get("ranges"));
        if (r != null) {
            range(r, "speed", l.speed);
            range(r, "flow", l.flow);
            range(r, "fan", l.fan);
        }
        Map<String, Object> bs = AceStateParser.asMap(root.get("babystep"));
        if (bs != null) {
            l.babystepUsed = num(bs.get("used"));
        }
        return l;
    }

    private static void range(Map<String, Object> r, String key, double[] out) {
        Map<String, Object> m = AceStateParser.asMap(r.get(key));
        if (m == null) {
            return;
        }
        double lo = num(m.get("min"));
        double hi = num(m.get("max"));
        if (!Double.isNaN(lo) && !Double.isNaN(hi) && hi > lo) {
            out[0] = lo;
            out[1] = hi;
        }
    }

    /** Corps de POST /print-control ; IllegalArgumentException si verbe ou valeur invalide (comme Bridge). */
    static String body(String verb, double value) {
        boolean known = false;
        for (String v : VERBS) {
            known |= v.equals(verb);
        }
        if (!known) {
            throw new IllegalArgumentException(I18n.t("commande inconnue"));
        }
        if ("enclosure_off".equals(verb)) {
            return "{\"verb\":\"enclosure_off\"}";
        }
        if (Double.isNaN(value) || Double.isInfinite(value) || Math.abs(value) > 1000) {
            throw new IllegalArgumentException(I18n.t("valeur invalide"));
        }
        if ("babystep".equals(verb)) {
            value = Math.max(-BABYSTEP, Math.min(BABYSTEP, value));
        }
        return "{\"verb\":\"" + verb + "\",\"value\":" + String.format(Locale.ROOT, "%.4f", value) + "}";
    }

    /** Réponse d'un POST : null si accepté, sinon le motif du refus. */
    static String refusal(String json) {
        try {
            Map<String, Object> m = AceStateParser.asMap(MiniJson.parse(json));
            if (m != null && Boolean.FALSE.equals(m.get("ok"))) {
                String d = str(m.get("detail"));
                return d.isEmpty() ? I18n.t("refusé") : d;
            }
        } catch (RuntimeException ignored) {
            // réponse vide ou non JSON : acceptée
        }
        return null;
    }

    static boolean queued(String json) {
        try {
            Map<String, Object> m = AceStateParser.asMap(MiniJson.parse(json));
            return m != null && Boolean.TRUE.equals(m.get("queued"));
        } catch (RuntimeException e) {
            return false;
        }
    }

    /** « +0,10 » / « −0,05 » / « 0,00 » comme Bridge. */
    static String zText(double z) {
        String x = String.format(Locale.ROOT, "%.2f", Math.abs(z)).replace('.', ',');
        return (z > 0.0001 ? "+" : z < -0.0001 ? "−" : "") + x + " mm";
    }

    static String pct(double v) {
        return Double.isNaN(v) ? "–" : Math.round(v) + " %";
    }

    static String temps(Control c) {
        return temps(c, -1);
    }

    /** Températures, avec le numéro de la buse active (« Buse T2 : … ») quand on le connaît. */
    static String temps(Control c, int activeHead) {
        StringBuilder sb = new StringBuilder();
        if (!Double.isNaN(c.nozzleTemp)) {
            sb.append(activeHead >= 0 && activeHead < 90
                    ? I18n.t("Buse") + " T" + (activeHead + 1) + " : " : I18n.t("Buse : ")).append(deg(c.nozzleTemp)).append(" / ").append(deg(c.nozzleTarget)).append(" °C");
        }
        if (!Double.isNaN(c.bedTemp)) {
            sb.append(sb.length() > 0 ? " · " : "").append(I18n.t("Plateau : ")).append(deg(c.bedTemp)).append(" / ")
                    .append(deg(c.bedTarget)).append(" °C");
        }
        if (c.enclosure && !Double.isNaN(c.enclosureTemp)) {
            sb.append(sb.length() > 0 ? " · " : "").append(I18n.t("Chambre : ")).append(deg(c.enclosureTemp)).append(" °C");
        }
        return sb.toString();
    }

    static String modeText(Control c) {
        if (c.enclosureMode < 0 || c.enclosureMode >= MODES.length) {
            return "";
        }
        String t = MODES[c.enclosureMode];
        if ((c.enclosureMode == 1 || c.enclosureMode == 2) && !Double.isNaN(c.desiredTemp) && c.desiredTemp > 0) {
            t += " · " + Math.round(c.desiredTemp) + " °C";
        }
        return t;
    }

    /**
     * Ligne d'avancement du plein écran : « 37 % · couche 120 / 300 ·
     * reste 1 h 05 · fin vers 10:42 » (parties absentes omises), ou null
     * sans impression en cours.
     */
    static String progressLine(PrinterStatus s, long nowMillis) {
        if (s == null || !s.isActiveJob()) {
            return null;
        }
        StringBuilder sb = new StringBuilder();
        if (s.isPaused()) {
            sb.append(I18n.t("En pause"));
        }
        double p = s.progressAt(nowMillis);
        if (p >= 0) {
            sb.append(sb.length() > 0 ? " · " : "")
                    .append(Math.round(Math.max(0, Math.min(1, p)) * 100)).append(" %");
        }
        if (s.currentLayer >= 0 && s.totalLayer > 0) {
            sb.append(sb.length() > 0 ? " · " : "").append(I18n.t("couche")).append(' ')
                    .append(s.currentLayer).append(" / ").append(s.totalLayer);
        }
        double rem = s.remainingSecondsAt(nowMillis);
        if (rem >= 0) {
            sb.append(sb.length() > 0 ? " · " : "").append(I18n.t("reste "))
                    .append(PrinterStatus.formatDuration(rem))
                    .append(" · ").append(I18n.t("fin vers ")).append(s.estimatedFinishClock(nowMillis));
        }
        if (!s.filename.isEmpty()) {
            String name = s.filename;
            int slash = name.lastIndexOf('/');
            if (slash >= 0) {
                name = name.substring(slash + 1);
            }
            sb.append(sb.length() > 0 ? " · " : "").append(name);
        }
        return sb.toString();
    }

    /** Une carte de tête du plein écran (comme l'onglet U1 de Bridge). */
    static final class HeadCard {
        String title = "";        // « T1 »
        String temp = "";         // « 21 °C »
        String color = "";        // « #RRGGBB » ou ""
        String name = "";         // « Orange · PLA »
        String source = "";       // « Anycubic · MMU 1 · slot 1 »
        String spool = "";        // « PLA GOLD · 341 g restants »
        double fraction = Double.NaN; // reste de la bobine 0..1, NaN inconnu
        boolean active;
        boolean empty;
    }

    /**
     * Cartes T1-T4 : couleur, matière, marque, MMU/emplacement, bobine et
     * grammes restants (état multiACE), température de la buse (Moonraker).
     * Chaque source peut manquer : on affiche ce qu'on a.
     */
    static java.util.List<HeadCard> headCards(PrinterStatus moon, AceStateParser.State ace) {
        java.util.List<HeadCard> cards = new java.util.ArrayList<>();
        for (int i = 0; i < 4; i++) {
            HeadCard c = new HeadCard();
            c.title = "T" + (i + 1);
            PrinterStatus.Toolhead pt = moon != null && i < moon.toolheads.size()
                    ? moon.toolheads.get(i) : null;
            AceStateParser.Toolhead at = ace != null ? ace.toolheadAt(i) : null;
            if (pt != null) {
                c.temp = Double.isNaN(pt.temperature) ? "" : deg(pt.temperature) + " °C";
                c.color = pt.color;
            }
            c.active = moon != null && moon.activeToolhead == i;
            String material = pt != null ? pt.material : "";
            String brand = pt != null ? pt.vendor : "";
            AceStateParser.Slot slot = null;
            if (at != null) {
                if (!at.color.isEmpty()) {
                    c.color = at.color;
                }
                if (!at.material.isEmpty()) {
                    material = at.material;
                }
                if (!at.brand.isEmpty()) {
                    brand = at.brand;
                }
                slot = AceStateParser.findSlot(ace, at.sourceAce, at.sourceSlot);
            }
            if (slot != null) {
                if (c.color.isEmpty()) {
                    c.color = slot.color;
                }
                if (material.isEmpty()) {
                    material = slot.material;
                }
                if (brand.isEmpty()) {
                    brand = slot.brand;
                }
            }
            if (c.color.isEmpty() && material.isEmpty() && ace != null && i < 4
                    && !ace.manualMaterial[i].isEmpty()) {
                material = ace.manualMaterial[i];
                c.color = ace.manualColor[i];
            }
            String colorName = BridgeColors.name(c.color);
            c.name = join(" · ", colorName, material);
            c.empty = c.name.isEmpty() || (pt != null && pt.loadedKnown && !pt.loaded && !pt.aceFed)
                    || (at != null && at.loadedKnown && !at.loaded);
            if (c.empty && c.name.isEmpty()) {
                c.name = I18n.t("vide");
            }
            String where = "";
            if (at != null && at.sourceAce >= 0 && at.sourceSlot >= 0) {
                where = "MMU " + ace.displayIndex(at.sourceAce) + " · slot " + ace.displayIndex(at.sourceSlot);
            }
            c.source = join(" · ", brand, where);
            String spoolName = "";
            double grams = slot != null ? slot.remainingGrams : Double.NaN;
            double initial = Double.NaN;
            if (slot != null && !slot.spoolId.isEmpty() && ace.spools != null) {
                for (AceStateParser.Spool sp : ace.spools) {
                    if (slot.spoolId.equals(sp.id)) {
                        spoolName = sp.name;
                        if (Double.isNaN(grams)) {
                            grams = sp.weightGrams;
                        }
                        initial = sp.initialGrams;
                        break;
                    }
                }
            }
            c.spool = join(" · ", spoolName,
                    Double.isNaN(grams) ? "" : Math.round(grams) + " " + I18n.t("g restants"));
            if (slot != null && !Double.isNaN(slot.remainingPercent)) {
                c.fraction = Math.max(0, Math.min(1, slot.remainingPercent / 100.0));
            } else if (!Double.isNaN(grams) && !Double.isNaN(initial) && initial > 0) {
                c.fraction = Math.max(0, Math.min(1, grams / initial));
            } else if (!Double.isNaN(grams)) {
                c.fraction = Math.max(0, Math.min(1, grams / 1000.0));
            }
            cards.add(c);
        }
        return cards;
    }

    private static String join(String sep, String a, String b) {
        a = a == null ? "" : a.trim();
        b = b == null ? "" : b.trim();
        if (a.isEmpty()) {
            return b;
        }
        return b.isEmpty() ? a : a + sep + b;
    }

    private static String deg(double v) {
        return Double.isNaN(v) ? "–" : String.valueOf(Math.round(v));
    }

    private static double num(Object o) {
        return o instanceof Number && !(o instanceof Boolean) ? ((Number) o).doubleValue() : Double.NaN;
    }

    private static String str(Object o) {
        return o instanceof String ? (String) o : "";
    }
}
