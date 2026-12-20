package fr.dragg.multiacebridge;

import java.util.Map;

/**
 * Entretien des têtes, comme Bridge 0.71 : compteurs du firmware de la U1
 * (extruder…extruder3 : switch_count, retry_count, error_count,
 * last_maintenance_count). Depuis l'entretien = switch_count -
 * last_maintenance_count. Seuils 25 100 par tête et 100 000 au total,
 * ou ceux de configfile.settings.extruder s'ils sont réglés.
 * Barre verte, orange à 90 %, rouge à 100 %.
 */
final class HeadMaintenanceLogic {
    static final String QUERY = "/printer/objects/query?"
            + "extruder=switch_count,retry_count,error_count,last_maintenance_count"
            + "&extruder1=switch_count,retry_count,error_count,last_maintenance_count"
            + "&extruder2=switch_count,retry_count,error_count,last_maintenance_count"
            + "&extruder3=switch_count,retry_count,error_count,last_maintenance_count";
    static final String CONFIG_QUERY = "/printer/objects/query?configfile=settings";
    static final int DEFAULT_HEAD_THRESHOLD = 25100;
    static final int DEFAULT_TOTAL_THRESHOLD = 100000;
    static final String RESET_COMMAND = "RESET_EXTRUDER_MAINTENANCE_COUNT";
    private static final String[] OBJECTS = {"extruder", "extruder1", "extruder2", "extruder3"};

    static final int LEVEL_OK = 0;
    static final int LEVEL_SOON = 1;
    static final int LEVEL_NOW = 2;

    static final class Stats {
        final int[] switchCount = {-1, -1, -1, -1};
        final int[] retryCount = {-1, -1, -1, -1};
        final int[] errorCount = {-1, -1, -1, -1};
        final int[] lastMaintenance = {0, 0, 0, 0};
        int headThreshold = DEFAULT_HEAD_THRESHOLD;
        int totalThreshold = DEFAULT_TOTAL_THRESHOLD;

        int sinceMaintenance(int head) {
            return switchCount[head] < 0 ? -1 : Math.max(0, switchCount[head] - lastMaintenance[head]);
        }

        int totalSinceMaintenance() {
            int t = 0;
            for (int i = 0; i < 4; i++) {
                t += Math.max(0, sinceMaintenance(i));
            }
            return t;
        }

        boolean known() {
            for (int c : switchCount) {
                if (c >= 0) {
                    return true;
                }
            }
            return false;
        }

        /** Pire palier : une tête ou le total. */
        int level() {
            int worst = levelOf(totalSinceMaintenance(), totalThreshold);
            for (int i = 0; i < 4; i++) {
                if (switchCount[i] >= 0) {
                    worst = Math.max(worst, levelOf(sinceMaintenance(i), headThreshold));
                }
            }
            return worst;
        }
    }

    private HeadMaintenanceLogic() { }

    static int levelOf(int count, int threshold) {
        if (threshold <= 0 || count < 0) {
            return LEVEL_OK;
        }
        if (count >= threshold) {
            return LEVEL_NOW;
        }
        return count * 10L >= threshold * 9L ? LEVEL_SOON : LEVEL_OK;
    }

    static String statusText(int level) {
        if (level == LEVEL_NOW) {
            return I18n.t("Entretien conseillé maintenant.");
        }
        if (level == LEVEL_SOON) {
            return I18n.t("Entretien bientôt.");
        }
        return I18n.t("Rien à faire pour l'instant.");
    }

    /** « aucun changement de tête », « 1 changement de tête », « N changements de tête ». */
    static String changesLabel(int n) {
        if (n <= 0) {
            return I18n.t("aucun changement de tête");
        }
        if (n == 1) {
            return I18n.t("1 changement de tête");
        }
        return n + I18n.t(" changements de tête");
    }

    static Stats parse(String json) {
        Stats st = new Stats();
        Map<String, Object> status = statusOf(json);
        if (status == null) {
            return st;
        }
        for (int i = 0; i < 4; i++) {
            Map<String, Object> ex = PrinterStatus.asMap(status.get(OBJECTS[i]));
            if (ex == null) {
                continue;
            }
            st.switchCount[i] = intOf(ex.get("switch_count"), -1);
            st.retryCount[i] = intOf(ex.get("retry_count"), -1);
            st.errorCount[i] = intOf(ex.get("error_count"), -1);
            st.lastMaintenance[i] = Math.max(0, intOf(ex.get("last_maintenance_count"), 0));
        }
        return st;
    }

    /** Seuils réglés dans la configuration de la U1 (sinon ceux par défaut). */
    static void applyThresholds(Stats st, String configJson) {
        Map<String, Object> status = statusOf(configJson);
        Map<String, Object> cfg = status == null ? null : PrinterStatus.asMap(status.get("configfile"));
        Map<String, Object> settings = cfg == null ? null : PrinterStatus.asMap(cfg.get("settings"));
        Map<String, Object> ex = settings == null ? null : PrinterStatus.asMap(settings.get("extruder"));
        if (ex == null) {
            return;
        }
        int head = intOf(ex.get("individual_maintenance_threshold"), -1);
        int total = intOf(ex.get("total_maintenance_threshold"), -1);
        if (head > 0) {
            st.headThreshold = head;
        }
        if (total > 0) {
            st.totalThreshold = total;
        }
    }

    private static Map<String, Object> statusOf(String json) {
        try {
            Map<String, Object> root = PrinterStatus.asMap(MiniJson.parse(json));
            Map<String, Object> result = PrinterStatus.asMap(root == null ? null : root.get("result"));
            return PrinterStatus.asMap(result == null ? null : result.get("status"));
        } catch (Exception e) {
            return null;
        }
    }

    private static int intOf(Object v, int fallback) {
        if (v instanceof Number) {
            return ((Number) v).intValue();
        }
        if (v instanceof String) {
            try {
                return (int) Math.round(Double.parseDouble(((String) v).trim()));
            } catch (NumberFormatException ignored) {
                return fallback;
            }
        }
        return fallback;
    }

    static String serialize(Stats st) {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < 4; i++) {
            b.append(st.switchCount[i]).append(',').append(st.retryCount[i]).append(',')
                    .append(st.errorCount[i]).append(',').append(st.lastMaintenance[i]).append(';');
        }
        b.append(st.headThreshold).append(',').append(st.totalThreshold);
        return b.toString();
    }

    static Stats deserialize(String text) {
        if (text == null || text.isEmpty()) {
            return null;
        }
        try {
            String[] parts = text.split(";");
            if (parts.length != 5) {
                return null;
            }
            Stats st = new Stats();
            for (int i = 0; i < 4; i++) {
                String[] v = parts[i].split(",");
                st.switchCount[i] = Integer.parseInt(v[0]);
                st.retryCount[i] = Integer.parseInt(v[1]);
                st.errorCount[i] = Integer.parseInt(v[2]);
                st.lastMaintenance[i] = Integer.parseInt(v[3]);
            }
            String[] t = parts[4].split(",");
            st.headThreshold = Integer.parseInt(t[0]);
            st.totalThreshold = Integer.parseInt(t[1]);
            return st;
        } catch (Exception e) {
            return null;
        }
    }
}
