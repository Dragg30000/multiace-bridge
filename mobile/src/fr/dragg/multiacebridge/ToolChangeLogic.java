package fr.dragg.multiacebridge;

import android.content.Context;
import android.content.SharedPreferences;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.Charset;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Changements d'outil (idée reprise de la carte Home Assistant
 * Ironoxx/ha-snapmaker-u1-card, MIT) : le firmware de la U1 compte
 * chaque changement de tête réussi dans extruder…extruder3.switch_count
 * (compteur gardé). Totaux par tête, nombre par impression (écart entre
 * le début et la fin) et nombre prévu lu dans le G-code.
 */
final class ToolChangeLogic {
    static final String QUERY = "/printer/objects/query?extruder=switch_count"
            + "&extruder1=switch_count&extruder2=switch_count&extruder3=switch_count";
    private static final String[] OBJECTS = {"extruder", "extruder1", "extruder2", "extruder3"};
    private static final String PREFS = "bridge_tool_changes";
    private static final int MAX_RECORDS = 200;

    private ToolChangeLogic() { }

    /** Compteurs par tête depuis /printer/objects/query ; null si le firmware ne les donne pas. */
    static int[] parseCounts(String json) {
        try {
            Map<String, Object> root = PrinterStatus.asMap(MiniJson.parse(json));
            Map<String, Object> result = PrinterStatus.asMap(root == null ? null : root.get("result"));
            Map<String, Object> status = PrinterStatus.asMap(result == null ? null : result.get("status"));
            if (status == null) {
                return null;
            }
            int[] counts = new int[4];
            boolean any = false;
            for (int i = 0; i < 4; i++) {
                Map<String, Object> ex = PrinterStatus.asMap(status.get(OBJECTS[i]));
                Object v = ex == null ? null : ex.get("switch_count");
                if (v instanceof Number) {
                    counts[i] = ((Number) v).intValue();
                    any = true;
                } else {
                    counts[i] = -1;
                }
            }
            return any ? counts : null;
        } catch (Exception e) {
            return null;
        }
    }

    static int total(int[] counts) {
        if (counts == null) {
            return -1;
        }
        int t = 0;
        for (int c : counts) {
            t += Math.max(0, c);
        }
        return t;
    }

    /** Changements pendant l'impression : écart des totaux (jamais négatif). */
    static int diff(int[] start, int[] end) {
        if (start == null || end == null) {
            return -1;
        }
        return Math.max(0, total(end) - total(start));
    }

    /** Nombre de changements de tête prévus dans un G-code (T0…T3 qui change de tête). */
    static int countInGcode(InputStream in) throws Exception {
        BufferedReader r = new BufferedReader(new InputStreamReader(in, Charset.forName("UTF-8")), 1 << 16);
        try {
            int current = -1;
            int changes = 0;
            String line;
            while ((line = r.readLine()) != null) {
                int tool = toolOf(line);
                if (tool < 0) {
                    continue;
                }
                if (current >= 0 && tool != current) {
                    changes++;
                }
                current = tool;
            }
            return changes;
        } finally {
            r.close();
        }
    }

    /** « T2 » ou « T2 ; commentaire » → 2 ; sinon -1. */
    static int toolOf(String line) {
        int n = line.length();
        int i = 0;
        while (i < n && (line.charAt(i) == ' ' || line.charAt(i) == '\t')) {
            i++;
        }
        if (i + 1 >= n || (line.charAt(i) != 'T' && line.charAt(i) != 't')) {
            return -1;
        }
        char d = line.charAt(i + 1);
        if (d < '0' || d > '3') {
            return -1;
        }
        int j = i + 2;
        if (j < n) {
            char c = line.charAt(j);
            if (c != ' ' && c != '\t' && c != ';' && c != '\r') {
                return -1;
            }
            String rest = line.substring(j).trim();
            if (!rest.isEmpty() && !rest.startsWith(";")) {
                return -1;
            }
        }
        return d - '0';
    }

    static String countsLabel(int[] counts) {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < 4; i++) {
            if (counts[i] < 0) {
                continue;
            }
            b.append(b.length() > 0 ? " · " : "").append("T").append(i + 1).append(" ")
                    .append(String.format(Locale.FRANCE, "%,d", counts[i]));
        }
        return b.toString();
    }

    // ------------------------------------------------ mémoire (téléphone)

    static final class Record {
        String filename = "";
        long endMillis;
        int changes;
    }

    private static SharedPreferences prefs(Context c) {
        return c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    static void saveTotals(Context c, String profileId, int[] counts) {
        prefs(c).edit().putString("totals_" + profileId, join(counts))
                .putLong("totals_at_" + profileId, System.currentTimeMillis()).apply();
    }

    static int[] loadTotals(Context c, String profileId) {
        return split(prefs(c).getString("totals_" + profileId, ""));
    }

    static void saveStart(Context c, String profileId, String filename, int[] counts) {
        prefs(c).edit().putString("start_" + profileId, filename + "\n" + join(counts)).apply();
    }

    /** Compteurs du début de l'impression de ce fichier (null si inconnus). */
    static int[] loadStart(Context c, String profileId, String filename) {
        String v = prefs(c).getString("start_" + profileId, "");
        int nl = v.indexOf('\n');
        if (nl < 0 || !v.substring(0, nl).equals(filename)) {
            return null;
        }
        return split(v.substring(nl + 1));
    }

    static void clearStart(Context c, String profileId) {
        prefs(c).edit().remove("start_" + profileId).apply();
    }

    static void addRecord(Context c, String profileId, String filename, long endMillis, int changes) {
        String key = "records_" + profileId;
        String old = prefs(c).getString(key, "");
        StringBuilder b = new StringBuilder();
        b.append(endMillis).append('|').append(changes).append('|')
                .append(filename.replace('\n', ' ')).append('\n');
        String[] lines = old.split("\n");
        int kept = 1;
        for (String l : lines) {
            if (l.isEmpty() || kept >= MAX_RECORDS) {
                continue;
            }
            b.append(l).append('\n');
            kept++;
        }
        prefs(c).edit().putString(key, b.toString()).apply();
    }

    static List<Record> records(Context c, String profileId) {
        return parseRecords(prefs(c).getString("records_" + profileId, ""));
    }

    static List<Record> parseRecords(String text) {
        List<Record> out = new ArrayList<>();
        for (String l : text.split("\n")) {
            String[] p = l.split("\\|", 3);
            if (p.length < 3) {
                continue;
            }
            try {
                Record r = new Record();
                r.endMillis = Long.parseLong(p[0]);
                r.changes = Integer.parseInt(p[1]);
                r.filename = p[2];
                out.add(r);
            } catch (NumberFormatException ignored) {
            }
        }
        return out;
    }

    /** Impression de l'historique : même fichier, fin à moins de 15 min. */
    static Record match(List<Record> records, String filename, long endMillis) {
        Record best = null;
        long bestGap = 15 * 60 * 1000L;
        for (Record r : records) {
            if (!baseName(r.filename).equals(baseName(filename))) {
                continue;
            }
            long gap = Math.abs(r.endMillis - endMillis);
            if (gap <= bestGap) {
                best = r;
                bestGap = gap;
            }
        }
        return best;
    }

    private static String baseName(String name) {
        int s = name.lastIndexOf('/');
        return s >= 0 ? name.substring(s + 1) : name;
    }

    private static String join(int[] c) {
        if (c == null) {
            return "";
        }
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < c.length; i++) {
            b.append(i > 0 ? "," : "").append(c[i]);
        }
        return b.toString();
    }

    private static int[] split(String s) {
        if (s == null || s.isEmpty()) {
            return null;
        }
        String[] p = s.split(",");
        if (p.length != 4) {
            return null;
        }
        int[] c = new int[4];
        try {
            for (int i = 0; i < 4; i++) {
                c[i] = Integer.parseInt(p[i].trim());
            }
        } catch (NumberFormatException e) {
            return null;
        }
        return c;
    }
}
