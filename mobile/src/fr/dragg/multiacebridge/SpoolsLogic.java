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
                put(out, "MMU " + (a + base), l);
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
            put(out, I18n.t("En stock"), stock);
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
            sb.append("MMU ").append(sp.aceIndex + base).append(I18n.t(" · voie ")).append(sp.slotIndex + base);
        } else if (sp.feederHead >= 0) {
            sb.append(I18n.t("chargeur U1 → T")).append(sp.feederHead + 1);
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

    // ------------------------------------ Bobine qui ne suffit pas (lancement)

    /** Grammes restants de la bobine qui alimente cette tête ; NaN si inconnus. */
    static double headRemainingGrams(AceStateParser.State st, int head) {
        if (st == null) {
            return Double.NaN;
        }
        AceStateParser.Toolhead th = st.toolheadAt(head);
        if (th == null || th.sourceAce < 0 || th.sourceSlot < 0) {
            return Double.NaN;
        }
        for (AceStateParser.AceUnit ace : st.aces) {
            for (AceStateParser.Slot sl : ace.slots) {
                if (sl.aceIndex != th.sourceAce || sl.slotIndex != th.sourceSlot) {
                    continue;
                }
                if (!Double.isNaN(sl.remainingGrams)) {
                    return sl.remainingGrams;
                }
                if (st.spools != null && !sl.spoolId.isEmpty()) {
                    for (AceStateParser.Spool sp : st.spools) {
                        if (sp.id.equals(sl.spoolId)) {
                            return sp.weightGrams;
                        }
                    }
                }
            }
        }
        return Double.NaN;
    }

    /**
     * Têtes dont la bobine ne suffit pas pour ce G-code (idée de la carte
     * Home Assistant Ironoxx/ha-snapmaker-u1-card, MIT), avec une bobine de
     * rechange proposée dans « Mes bobines ». La consommation, elle, est
     * déjà comptée par multiACE (et poussée vers Spoolman s'il est lié).
     */
    static List<String> shortages(AceStateParser.State st, int[] wantedHeads, List<Double> grams) {
        List<String> out = new ArrayList<>();
        if (st == null || grams == null || grams.isEmpty()) {
            return out;
        }
        double[] need = new double[4];
        String[] material = {"", "", "", ""};
        for (int f = 0; f < grams.size(); f++) {
            Double g = grams.get(f);
            if (g == null || g <= 0) {
                continue;
            }
            int h = wantedHeads != null && f < wantedHeads.length ? wantedHeads[f] : f;
            if (h < 0 || h > 3) {
                continue;
            }
            need[h] += g;
        }
        for (int h = 0; h < 4; h++) {
            if (need[h] <= 0) {
                continue;
            }
            double left = headRemainingGrams(st, h);
            if (Double.isNaN(left) || left >= need[h]) {
                continue;
            }
            AceStateParser.Toolhead th = st.toolheadAt(h);
            if (th != null) {
                material[h] = th.material;
            }
            StringBuilder line = new StringBuilder("T").append(h + 1)
                    .append(I18n.t(" : il faut ")).append(Math.round(need[h]))
                    .append(I18n.t(" g, la bobine n'en a plus que ")).append(Math.round(Math.max(0, left))).append(" g.");
            AceStateParser.Spool spare = spareSpool(st, th, need[h]);
            if (spare != null) {
                line.append(I18n.t(" Rechange : ")).append(spoolTitle(spare))
                        .append(" (").append(placeText(spare)).append(", ")
                        .append(Math.round(spare.weightGrams)).append(" g).");
            }
            out.add(line.toString());
        }
        return out;
    }

    private static AceStateParser.Spool spareSpool(AceStateParser.State st, AceStateParser.Toolhead th, double need) {
        if (st.spools == null || th == null) {
            return null;
        }
        AceStateParser.Spool best = null;
        double bestScore = Double.MAX_VALUE;
        for (AceStateParser.Spool sp : st.spools) {
            if (Double.isNaN(sp.weightGrams) || sp.weightGrams < need) {
                continue;
            }
            if (sp.inAce() && sp.aceIndex == th.sourceAce && sp.slotIndex == th.sourceSlot) {
                continue;
            }
            if (!th.material.isEmpty() && !ColorAssignmentLogic.materialsMatch(th.material, sp.material)) {
                continue;
            }
            List<String> c = new ArrayList<>();
            c.add(sp.color);
            List<String> m = new ArrayList<>();
            m.add(sp.material);
            double score = MakerWorldLogic.nearestSpoolIndex(th.color, th.material, c, m) == 0
                    ? colorDistance(th.color, sp.color) : Double.MAX_VALUE / 2;
            if (score < bestScore) {
                bestScore = score;
                best = sp;
            }
        }
        return best;
    }

    private static double colorDistance(String a, String b) {
        try {
            int x = Integer.parseInt(a.replace("#", ""), 16);
            int y = Integer.parseInt(b.replace("#", ""), 16);
            int dr = ((x >> 16) & 255) - ((y >> 16) & 255);
            int dg = ((x >> 8) & 255) - ((y >> 8) & 255);
            int db = (x & 255) - (y & 255);
            return Math.sqrt(dr * dr + dg * dg + db * db);
        } catch (Exception e) {
            return 1000;
        }
    }

    private static String spoolTitle(AceStateParser.Spool sp) {
        String t = (sp.material + " " + sp.vendor).trim();
        if (!sp.name.isEmpty()) {
            t = sp.name;
        }
        return t.isEmpty() ? "#" + sp.id : t;
    }

    /** Où est la bobine : « ACE 2, slot 1 », « chargeur T3 » ou « en stock ». */
    static String placeText(AceStateParser.Spool sp) {
        if (sp.inAce()) {
            return "MMU " + (sp.aceIndex + 1) + ", slot " + (sp.slotIndex + 1);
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
                throw new IllegalArgumentException(I18n.t("Cette bobine est dans") + " MMU " + (sp.aceIndex + 1)
                        + ", slot " + (sp.slotIndex + 1)
                        + I18n.t(", et ce slot n'est pas vide. Retire-la d'abord de ce slot."));
            }
            out.add(assignJson(sp.aceIndex, sp.slotIndex, null));
        }
        out.add(assignJson(ace, slot, sid));
        return out;
    }

    // ------------------------------------------------ Recherche intelligente

    /** Mots de couleur (toutes langues de l'appli) → famille GROUPS. */
    private static final String[][] COLOR_WORDS = {
            {"0", "noir", "black", "schwarz", "negro", "nero", "gris", "grey", "gray", "grau", "grigio", "argent", "silver", "anthracite", "黑", "灰", "黒", "グレー"},
            {"1", "blanc", "white", "weiss", "blanco", "bianco", "beige", "creme", "cream", "ivoire", "ivory", "白", "ホワイト"},
            {"2", "rouge", "red", "rot", "rojo", "rosso", "rose", "pink", "rosa", "bordeaux", "magenta", "fuchsia", "红", "赤", "ピンク"},
            {"3", "orange", "naranja", "arancione", "jaune", "yellow", "gelb", "amarillo", "giallo", "or", "gold", "dore", "黄", "橙", "オレンジ"},
            {"4", "vert", "green", "grun", "gruen", "verde", "olive", "kaki", "khaki", "绿", "緑"},
            {"5", "bleu", "blue", "blau", "azul", "blu", "violet", "purple", "lila", "viola", "morado", "cyan", "turquoise", "marine", "navy", "蓝", "紫", "青"},
            {"6", "marron", "brown", "braun", "marron", "brun", "chocolat", "bois", "wood", "棕", "茶"},
    };

    static String norm(String text) {
        if (text == null) {
            return "";
        }
        String d = java.text.Normalizer.normalize(text.trim(), java.text.Normalizer.Form.NFD);
        return d.replaceAll("\\p{Mn}+", "").toLowerCase(Locale.ROOT);
    }

    /** Famille de couleur nommée par ce mot, ou -1. */
    static int colorWord(String token) {
        for (String[] row : COLOR_WORDS) {
            for (int k = 1; k < row.length; k++) {
                if (row[k].equals(token) || (token.length() >= 4 && row[k].startsWith(token))) {
                    return Integer.parseInt(row[0]);
                }
            }
        }
        return -1;
    }

    /** Une faute de frappe au plus (insertion, suppression, substitution). */
    static boolean closeEnough(String a, String b) {
        if (Math.abs(a.length() - b.length()) > 1) {
            return false;
        }
        int i = 0;
        int j = 0;
        int edits = 0;
        while (i < a.length() && j < b.length()) {
            if (a.charAt(i) == b.charAt(j)) {
                i++;
                j++;
                continue;
            }
            if (++edits > 1) {
                return false;
            }
            if (a.length() > b.length()) {
                i++;
            } else if (a.length() < b.length()) {
                j++;
            } else {
                i++;
                j++;
            }
        }
        return edits + (a.length() - i) + (b.length() - j) <= 1;
    }

    /** Texte cherchable d'une bobine : nom, couleur, matière, marque, sous-type, n°, emplacement. */
    static String haystack(AceStateParser.Spool sp) {
        return norm(sp.name + " " + BridgeColors.name(sp.color) + " " + sp.material + " " + sp.vendor
                + " " + sp.subtype + " #" + sp.id + " " + placeText(sp) + " " + sp.color);
    }

    /** Vrai si un mot du texte commence par le jeton, ou lui ressemble (1 faute, jeton de 4+ lettres). */
    private static boolean wordMatch(String hay, String token) {
        if (hay.contains(token)) {
            return true;
        }
        if (token.length() < 4) {
            return false;
        }
        for (String w : hay.split("[^\\p{L}\\p{N}+]+")) {
            if (w.length() >= 3 && (closeEnough(w, token)
                    || (w.length() > token.length() && closeEnough(w.substring(0, token.length()), token)))) {
                return true;
            }
        }
        return false;
    }

    /**
     * Un jeton de recherche correspond-il à la bobine ?
     * « rouge », « red » : famille de couleur ; « >500 », « <100g », « 750g » (±15 %) : poids ;
     * « vide », « plein » ; « stock », « ace2 » ; « #12 » : numéro ; sinon texte, fautes tolérées.
     */
    static boolean tokenMatches(AceStateParser.Spool sp, String token) {
        String t = token;
        double g = sp.weightGrams;
        java.util.regex.Matcher m = java.util.regex.Pattern
                .compile("([<>]=?)?\\s*(\\d+(?:[.,]\\d+)?)\\s*(kg|g)").matcher(t);
        java.util.regex.Matcher cmp = java.util.regex.Pattern
                .compile("([<>]=?)\\s*(\\d+(?:[.,]\\d+)?)\\s*(kg|g)?").matcher(t);
        if (cmp.matches() || m.matches()) {
            java.util.regex.Matcher mm = cmp.matches() ? cmp : m;
            double v = Double.parseDouble(mm.group(2).replace(',', '.'));
            if ("kg".equals(mm.group(3))) {
                v *= 1000;
            }
            if (Double.isNaN(g)) {
                return false;
            }
            String op = mm.group(1);
            if (op == null) {
                return Math.abs(g - v) <= Math.max(25, v * 0.15);
            }
            return op.startsWith(">") ? (op.length() == 2 ? g >= v : g > v) : (op.length() == 2 ? g <= v : g < v);
        }
        if (t.equals("vide") || t.equals("vides") || t.equals("empty") || t.equals("low") || t.equals("leer")) {
            return isLow(sp);
        }
        if (t.equals("plein") || t.equals("pleine") || t.equals("full") || t.equals("neuve") || t.equals("new")) {
            return fraction(sp) >= 0.9f;
        }
        if (t.equals("stock") || t.equals("libre") || t.equals("free")) {
            return !sp.inAce() && sp.feederHead < 0;
        }
        java.util.regex.Matcher ace = java.util.regex.Pattern.compile("(?:ace|mmu)(\\d)?").matcher(t);
        if (ace.matches()) {
            return sp.inAce() && (ace.group(1) == null || sp.aceIndex + 1 == Integer.parseInt(ace.group(1)));
        }
        if (t.matches("#\\d+")) {
            return sp.id.equals(t.substring(1));
        }
        int fam = colorWord(t);
        if (fam >= 0 && group(sp.color) == fam) {
            return true;
        }
        return wordMatch(haystack(sp), t);
    }

    /** Recherche : tous les mots doivent correspondre (« pla rouge >300 », « elegoo noir », « petg stock »). */
    static List<AceStateParser.Spool> search(List<AceStateParser.Spool> spools, String query) {
        List<AceStateParser.Spool> out = new ArrayList<>();
        if (spools == null) {
            return out;
        }
        String q = norm(query).replaceAll("([<>]=?)\\s+(\\d)", "$1$2").replaceAll("(\\d)\\s+(kg|g)\\b", "$1$2");
        String[] tokens = q.isEmpty() ? new String[0] : q.split("\\s+");
        for (AceStateParser.Spool sp : spools) {
            boolean ok = true;
            for (String t : tokens) {
                if (!t.isEmpty() && !tokenMatches(sp, t)) {
                    ok = false;
                    break;
                }
            }
            if (ok) {
                out.add(sp);
            }
        }
        return out;
    }
}
