package fr.dragg.multiacebridge;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Appli Android 1.1 : « Mes bobines », la table des bobines de multiACE
 * rangée comme dans Bridge 0.64 (par couleur, par emplacement ou par poids
 * restant), avec les mêmes familles de couleur et le même seuil « presque
 * vide ». Logique pure, testable hors ligne.
 */
final class SpoolsLogic {

    private SpoolsLogic() {
    }

    static final int LOW_GRAMS = 60;

    static final String[] GROUPS = {I18n.t("Noir et gris"), I18n.t("Blanc et beige"), I18n.t("Rouge et rose"),
            I18n.t("Orange et jaune"), I18n.t("Vert"), I18n.t("Bleu et violet"), I18n.t("Marron"), I18n.t("Couleur inconnue")};

    static final String SORT_COLOR = "color";
    static final String SORT_PLACE = "place";
    static final String SORT_WEIGHT = "weight";

    static final String FILTER_ALL = "all";
    static final String FILTER_IN = "in";
    static final String FILTER_LOW = "low";
    static final String FILTER_MATERIAL = "m:";

    /** Teinte, saturation, luminosité (0..360, 0..1, 0..1), ou null. */
    static double[] hsl(String hex) {
        int rgb = BridgeColors.parse(hex);
        if (rgb < 0) {
            return null;
        }
        double r = ((rgb >> 16) & 255) / 255.0;
        double g = ((rgb >> 8) & 255) / 255.0;
        double b = (rgb & 255) / 255.0;
        double mx = Math.max(r, Math.max(g, b));
        double mn = Math.min(r, Math.min(g, b));
        double l = (mx + mn) / 2;
        double d = mx - mn;
        double s = d == 0 ? 0 : d / (1 - Math.abs(2 * l - 1));
        double h = 0;
        if (d != 0) {
            if (mx == r) {
                h = ((g - b) / d) % 6;
            } else if (mx == g) {
                h = (b - r) / d + 2;
            } else {
                h = (r - g) / d + 4;
            }
            h *= 60;
            if (h < 0) {
                h += 360;
            }
        }
        return new double[]{h, s, l};
    }

    /** Famille de couleur (indice dans GROUPS), comme bobGroup de Bridge. */
    static int group(String hex) {
        double[] c = hsl(hex);
        if (c == null) {
            return 7;
        }
        double h = c[0];
        double s = c[1];
        double l = c[2];
        if (l > 0.82 && s < 0.6) {
            return 1;
        }
        if (s < 0.35 && l > 0.7 && h >= 25 && h <= 75) {
            return 1;
        }
        if (s < 0.12 || l < 0.1) {
            return l > 0.82 ? 1 : 0;
        }
        if (h >= 10 && h < 45 && l < 0.5) {
            return 6;
        }
        if (h < 15 || h >= 290) {
            return 2;
        }
        if (h < 70) {
            return 3;
        }
        if (h < 170) {
            return 4;
        }
        return 5;
    }

    static boolean isLow(AceStateParser.Spool sp) {
        return !Double.isNaN(sp.weightGrams) && sp.weightGrams < LOW_GRAMS;
    }

    /** Part restante pour la barre (0..1) : poids / poids de départ, sinon pleine. */
    static float fraction(AceStateParser.Spool sp) {
        if (Double.isNaN(sp.weightGrams)) {
            return 0f;
        }
        if (Double.isNaN(sp.initialGrams) || sp.initialGrams <= 0) {
            return 1f;
        }
        return (float) Math.max(0, Math.min(1, sp.weightGrams / sp.initialGrams));
    }

    /** Matières présentes, en majuscules, triées (puces de filtre). */
    static List<String> materials(List<AceStateParser.Spool> spools) {
        List<String> out = new ArrayList<>();
        for (AceStateParser.Spool sp : spools) {
            String m = sp.material.toUpperCase(Locale.ROOT);
            if (!m.isEmpty() && !out.contains(m)) {
                out.add(m);
            }
        }
        Collections.sort(out);
        return out;
    }

    static List<AceStateParser.Spool> filter(List<AceStateParser.Spool> spools, String filter) {
        List<AceStateParser.Spool> out = new ArrayList<>();
        for (AceStateParser.Spool sp : spools) {
            boolean keep = FILTER_ALL.equals(filter)
                    || (FILTER_IN.equals(filter) && sp.inAce())
                    || (FILTER_LOW.equals(filter) && isLow(sp))
                    || (filter != null && filter.startsWith(FILTER_MATERIAL)
                            && sp.material.toUpperCase(Locale.ROOT).equals(filter.substring(2)));
            if (keep) {
                out.add(sp);
            }
        }
        return out;
    }

    static int idNum(AceStateParser.Spool sp) {
        try {
            return Integer.parseInt(sp.id);
        } catch (NumberFormatException e) {
            return Integer.MAX_VALUE;
        }
    }

    private static final Comparator<AceStateParser.Spool> BY_HUE = new Comparator<AceStateParser.Spool>() {
        @Override public int compare(AceStateParser.Spool a, AceStateParser.Spool b) {
            double[] ha = hsl(a.color);
            double[] hb = hsl(b.color);
            ha = ha == null ? new double[3] : ha;
            hb = hb == null ? new double[3] : hb;
            int c = Double.compare(ha[0], hb[0]);
            if (c == 0) {
                c = Double.compare(hb[2], ha[2]);
            }
            return c != 0 ? c : Integer.compare(idNum(a), idNum(b));
        }
    };

    private static final Comparator<AceStateParser.Spool> BY_LIGHTNESS = new Comparator<AceStateParser.Spool>() {
        @Override public int compare(AceStateParser.Spool a, AceStateParser.Spool b) {
            double[] ha = hsl(a.color);
            double[] hb = hsl(b.color);
            int c = Double.compare(ha == null ? 0 : ha[2], hb == null ? 0 : hb[2]);
            return c != 0 ? c : Integer.compare(idNum(a), idNum(b));
        }
    };

    /**
     * Blocs à afficher (titre → bobines), dans l'ordre, sans bloc vide.
     * aceCount : nombre d'ACE (tri par emplacement) ; base : 0 ou 1 pour les numéros.
     */
    static Map<String, List<AceStateParser.Spool>> blocks(List<AceStateParser.Spool> spools, String sort,
                                                          int aceCount, int base) {
        Map<String, List<AceStateParser.Spool>> out = new LinkedHashMap<>();
        if (SORT_PLACE.equals(sort)) {
            for (int a = 0; a < aceCount; a++) {
                List<AceStateParser.Spool> l = new ArrayList<>();
                for (AceStateParser.Spool sp : spools) {
                    if (sp.aceIndex == a && sp.slotIndex >= 0) {
                        l.add(sp);
                    }
                }
                Collections.sort(l, new Comparator<AceStateParser.Spool>() {
                    @Override public int compare(AceStateParser.Spool x, AceStateParser.Spool y) {
                        return Integer.compare(x.slotIndex, y.slotIndex);
                    }
                });
                put(out, "ACE " + (a + base), l);
            }
            List<AceStateParser.Spool> feeders = new ArrayList<>();
            List<AceStateParser.Spool> stock = new ArrayList<>();
            for (AceStateParser.Spool sp : spools) {
                if (sp.feederHead >= 0 && !sp.inAce()) {
                    feeders.add(sp);
                } else if (!sp.inAce() && (sp.aceIndex < 0 || sp.aceIndex >= aceCount)) {
                    stock.add(sp);
                }
            }
            put(out, I18n.t("Sur les chargeurs de la U1"), feeders);
            Collections.sort(stock, new Comparator<AceStateParser.Spool>() {
                @Override public int compare(AceStateParser.Spool a, AceStateParser.Spool b) {
                    int c = Integer.compare(group(a.color), group(b.color));
                    return c != 0 ? c : BY_HUE.compare(a, b);
                }
            });
            put(out, "En stock", stock);
        } else if (SORT_WEIGHT.equals(sort)) {
            List<AceStateParser.Spool> l = new ArrayList<>(spools);
            Collections.sort(l, new Comparator<AceStateParser.Spool>() {
                @Override public int compare(AceStateParser.Spool a, AceStateParser.Spool b) {
                    double ga = Double.isNaN(a.weightGrams) ? 1e9 : a.weightGrams;
                    double gb = Double.isNaN(b.weightGrams) ? 1e9 : b.weightGrams;
                    int c = Double.compare(ga, gb);
                    return c != 0 ? c : Integer.compare(idNum(a), idNum(b));
                }
            });
            put(out, I18n.t("Du plus vide au plus plein"), l);
        } else {
            for (int i = 0; i < GROUPS.length; i++) {
                List<AceStateParser.Spool> l = new ArrayList<>();
                for (AceStateParser.Spool sp : spools) {
                    if (group(sp.color) == i) {
                        l.add(sp);
                    }
                }
                Collections.sort(l, i < 2 ? BY_LIGHTNESS : BY_HUE);
                put(out, GROUPS[i], l);
            }
        }
        return out;
    }

    private static void put(Map<String, List<AceStateParser.Spool>> out, String title,
                            List<AceStateParser.Spool> l) {
        if (!l.isEmpty()) {
            out.put(title, l);
        }
    }

    /** Ligne de titre : « Rouge · PLA 10 », ou la couleur seule. */
    static String title(AceStateParser.Spool sp) {
        String c = BridgeColors.name(sp.color);
        if (c.isEmpty()) {
            c = I18n.t("Couleur inconnue");
        }
        return sp.name.isEmpty() ? c : c + " · " + sp.name;
    }

    /** Ligne de détail : matière, marque, emplacement. */
    static String detail(AceStateParser.Spool sp, int base) {
        StringBuilder sb = new StringBuilder();
        for (String p : new String[]{sp.material, sp.vendor, sp.subtype}) {
            if (!p.isEmpty()) {
                sb.append(sb.length() > 0 ? " " : "").append(p);
            }
        }
        if (sb.length() == 0) {
            sb.append(I18n.t("matière inconnue"));
        }
        sb.append(" · ");
        if (sp.inAce()) {
            sb.append("ACE ").append(sp.aceIndex + base).append(" · voie ").append(sp.slotIndex + base);
        } else if (sp.feederHead >= 0) {
            sb.append("chargeur U1 → T").append(sp.feederHead + 1);
        } else {
            sb.append(I18n.t("en stock"));
        }
        return sb.toString();
    }

    /** PA mémorisés lisibles : « 0.4 mm standard = 0.0350 ». */
    static String paSummary(AceStateParser.Spool sp) {
        if (sp.paMatrix.isEmpty()) {
            return I18n.t("pas encore de PA mémorisé");
        }
        StringBuilder sb = new StringBuilder(I18n.t("PA mémorisé : "));
        boolean first = true;
        for (Map.Entry<String, Double> e : sp.paMatrix.entrySet()) {
            if (!first) {
                sb.append(", ");
            }
            first = false;
            sb.append(e.getKey().replaceFirst("_", " mm ").replace("high_flow", I18n.t("haut débit")))
                    .append(" = ").append(String.format(Locale.ROOT, "%.4f", e.getValue()));
        }
        return sb.toString();
    }

    /** Valeur libre envoyée à multiACE : sans les caractères qui coupent une ligne Klipper (comme Bridge). */
    static String gcodeSafe(String value, int limit) {
        String v = value == null ? "" : value.replaceAll("[#*;\"'\\\\]", "");
        v = v.replaceAll("[\\x00-\\x1f\\x7f]", " ").trim().replaceAll("\\s+", " ");
        return v.length() > limit ? v.substring(0, limit) : v;
    }

    /** Corps JSON de POST /multiace/api/macro : {"name": …, "args": {…}}. */
    static String macroJson(String name, Map<String, Object> args) {
        StringBuilder sb = new StringBuilder("{\"name\":").append(quote(name)).append(",\"args\":{");
        boolean first = true;
        for (Map.Entry<String, Object> e : args.entrySet()) {
            if (!first) {
                sb.append(',');
            }
            first = false;
            sb.append(quote(e.getKey())).append(':');
            Object v = e.getValue();
            sb.append(v instanceof Number ? String.valueOf(v) : quote(String.valueOf(v)));
        }
        return sb.append("}}").toString();
    }

    static String quote(String s) {
        StringBuilder sb = new StringBuilder("\"");
        for (char c : s.toCharArray()) {
            if (c == '"' || c == '\\') {
                sb.append('\\').append(c);
            } else if (c < 0x20) {
                sb.append(String.format(Locale.ROOT, "\\u%04x", (int) c));
            } else {
                sb.append(c);
            }
        }
        return sb.append('"').toString();
    }

    /** ACE_SPOOL_ADD : nouvelle bobine en stock. Lève IllegalArgumentException si invalide. */
    static String addJson(String colorHex, String material, String brand, String label, Integer grams) {
        String c = colorHex == null ? "" : colorHex.trim();
        if (!c.matches("#[0-9a-fA-F]{6}")) {
            throw new IllegalArgumentException(I18n.t("Couleur invalide."));
        }
        if (grams != null && (grams < 0 || grams > 10000)) {
            throw new IllegalArgumentException(I18n.t("Poids invalide : entre 0 et 10000 g."));
        }
        Map<String, Object> args = new LinkedHashMap<>();
        String m = gcodeSafe(material, 16).toUpperCase(Locale.ROOT);
        args.put("MATERIAL", m.isEmpty() ? "PLA" : m);
        args.put("COLOR", c.substring(1).toUpperCase(Locale.ROOT));
        String b = gcodeSafe(brand, 40);
        if (!b.isEmpty()) {
            args.put("VENDOR", b);
        }
        String l = gcodeSafe(label, 40);
        if (!l.isEmpty()) {
            args.put("LABEL", l);
        }
        if (grams != null) {
            args.put("WEIGHT", grams);
        }
        return macroJson("ACE_SPOOL_ADD", args);
    }

    /** ACE_SPOOL_SET : nom et/ou poids d'une bobine ; null si rien à changer. */
    static String setJson(String id, String label, Integer grams) {
        if (id == null || !id.matches("[0-9]+")) {
            throw new IllegalArgumentException(I18n.t("Bobine inconnue."));
        }
        if (grams != null && (grams < 0 || grams > 10000)) {
            throw new IllegalArgumentException(I18n.t("Poids invalide : entre 0 et 10000 g."));
        }
        Map<String, Object> args = new LinkedHashMap<>();
        args.put("ID", id);
        if (label != null) {
            String l = gcodeSafe(label, 40);
            if (l.isEmpty()) {
                throw new IllegalArgumentException(I18n.t("Donne un nom à la bobine (le nom ne peut pas être vidé)."));
            }
            args.put("LABEL", l);
        }
        if (grams != null) {
            args.put("WEIGHT", grams);
        }
        return args.size() > 1 ? macroJson("ACE_SPOOL_SET", args) : null;
    }

    // ------------------------------------------ Bobines enregistrées → slot

    /** Toutes les bobines de la table, rangées par couleur (ordre « Mes bobines »). */
    static List<AceStateParser.Spool> pickOrder(List<AceStateParser.Spool> spools) {
        List<AceStateParser.Spool> out = new ArrayList<>();
        if (spools == null) {
            return out;
        }
        for (List<AceStateParser.Spool> l : blocks(spools, SORT_COLOR, 0, 1).values()) {
            out.addAll(l);
        }
        return out;
    }

    /** Où est la bobine : « ACE 2, slot 1 », « chargeur T3 » ou « en stock ». */
    static String placeText(AceStateParser.Spool sp) {
        if (sp.inAce()) {
            return "ACE " + (sp.aceIndex + 1) + ", slot " + (sp.slotIndex + 1);
        }
        if (sp.feederHead >= 0) {
            return I18n.t("chargeur") + " T" + (sp.feederHead + 1);
        }
        return I18n.t("en stock");
    }

    static String assignJson(int ace, int slot, String id) {
        Map<String, Object> args = new LinkedHashMap<>();
        args.put("ACE", ace);
        args.put("SLOT", slot);
        if (id != null) {
            args.put("ID", id);
        }
        return macroJson("ACE_SPOOL_ASSIGN", args);
    }

    /**
     * Macros pour poser la bobine sid dans (ace, slot), comme Bridge :
     * détacher la bobine de son ancien slot (refus si ce slot n'est pas vide),
     * puis ACE_SPOOL_ASSIGN. Liste vide si elle y est déjà.
     * Lève IllegalArgumentException avec un message clair si c'est impossible.
     */
    static List<String> assignSteps(AceStateParser.State state, String sid, int ace, int slot) {
        if (sid == null || !sid.matches("[0-9]+")) {
            throw new IllegalArgumentException(I18n.t("Bobine inconnue."));
        }
        AceStateParser.Spool sp = null;
        if (state != null && state.spools != null) {
            for (AceStateParser.Spool s : state.spools) {
                if (sid.equals(s.id)) {
                    sp = s;
                }
            }
        }
        if (sp == null) {
            throw new IllegalArgumentException(I18n.t("Cette bobine n'est plus dans la table de multiACE."));
        }
        List<String> out = new ArrayList<>();
        if (sp.aceIndex == ace && sp.slotIndex == slot) {
            return out;
        }
        if (sp.inAce()) {
            AceStateParser.Slot other = AceStateParser.findSlot(state, sp.aceIndex, sp.slotIndex);
            if (other != null && !other.isEmpty()) {
                throw new IllegalArgumentException(I18n.t("Cette bobine est dans") + " ACE " + (sp.aceIndex + 1)
                        + ", slot " + (sp.slotIndex + 1)
                        + I18n.t(", et ce slot n'est pas vide. Retire-la d'abord de ce slot."));
            }
            out.add(assignJson(sp.aceIndex, sp.slotIndex, null));
        }
        out.add(assignJson(ace, slot, sid));
        return out;
    }
}
