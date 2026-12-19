package fr.dragg.multiacebridge;

import java.util.List;
import java.util.Map;

/**
 * Appli Android 1.1 : pastilles « ✓ Calibrée / ✗ Pas calibrée » du débit
 * (PA), comme le panneau de Bridge 0.69.7. Logique pure, testable hors ligne.
 *
 * Une bobine est « calibrée » quand multiACE a mémorisé un PA sur elle
 * (pa_matrix) pour la buse de la tête qu'elle alimente. La clé de buse est
 * faite comme multiACE (_nozzle_key_for_head) : diamètre puis type de buse,
 * « standard » si la U1 n'en donne pas : « 0.4_standard », « 0.4_high_flow ».
 */
final class PaLogic {

    private PaLogic() {
    }

    static final String[] EXTRUDERS = {"extruder", "extruder1", "extruder2", "extruder3"};

    /** Objets Moonraker à demander pour connaître les buses des 4 têtes. */
    static String nozzleQuery() {
        StringBuilder sb = new StringBuilder("/printer/objects/query?");
        for (int i = 0; i < EXTRUDERS.length; i++) {
            if (i > 0) {
                sb.append('&');
            }
            sb.append(EXTRUDERS[i]).append("=nozzle_diameter,nozzle_volume_type");
        }
        return sb.toString();
    }

    /** Clé de buse de chaque tête (null si inconnue), lue dans la réponse de /printer/objects/query. */
    static String[] parseHeadKeys(String json) {
        String[] out = new String[4];
        Map<String, Object> status;
        try {
            Map<String, Object> root = AceStateParser.asMap(MiniJson.parse(json));
            Map<String, Object> result = root == null ? null : AceStateParser.asMap(root.get("result"));
            status = result == null ? null : AceStateParser.asMap(result.get("status"));
        } catch (RuntimeException e) {
            return out;
        }
        if (status == null) {
            return out;
        }
        for (int h = 0; h < 4; h++) {
            Map<String, Object> ex = AceStateParser.asMap(status.get(EXTRUDERS[h]));
            if (ex == null) {
                continue;
            }
            Object d = ex.get("nozzle_diameter");
            if (!(d instanceof Number) || d instanceof Boolean) {
                continue;
            }
            double dia = ((Number) d).doubleValue();
            if (dia < 0.1 || dia > 2) {
                continue;
            }
            Object t = ex.get("nozzle_volume_type");
            String type = t instanceof String && !((String) t).isEmpty() ? (String) t : "standard";
            out[h] = formatDiameter(dia) + "_" + type;
        }
        return out;
    }

    /** Comme « %g » de Python pour un diamètre : 0.4 → « 0.4 », 1.0 → « 1 ». */
    static String formatDiameter(double d) {
        double r = Math.round(d * 1000) / 1000.0;
        if (r == Math.rint(r)) {
            return String.valueOf((long) r);
        }
        String s = String.valueOf(r);
        while (s.endsWith("0")) {
            s = s.substring(0, s.length() - 1);
        }
        return s;
    }

    /**
     * Clé de buse de la tête : celle lue sur la U1, sinon la seule clé connue de
     * multiACE quand il n'y en a qu'une (comme Bridge), sinon null.
     */
    static String keyForHead(int head, String[] headKeys, List<String> nozzleKeys) {
        if (headKeys != null && head >= 0 && head < headKeys.length && headKeys[head] != null) {
            return headKeys[head];
        }
        if (nozzleKeys != null && nozzleKeys.size() == 1) {
            return nozzleKeys.get(0);
        }
        return null;
    }

    /** PA mémorisé pour cette buse, ou null (pas calibrée, ou buse inconnue). */
    static Double paFor(Map<String, Double> paMatrix, String key) {
        if (paMatrix == null || key == null) {
            return null;
        }
        return paMatrix.get(key);
    }

    /** Texte court de la pastille. */
    static String badge(Double pa) {
        return pa != null ? I18n.t("✓ Calibrée") : I18n.t("✗ Pas calibrée");
    }

    /** Phrase d'explication (titre de la pastille dans Bridge). */
    static String detail(Double pa, boolean spoolBound) {
        if (pa != null) {
            return I18n.t("Déjà calibrée pour cette buse : PA ") + String.format(java.util.Locale.ROOT, "%.4f", pa) + ".";
        }
        if (!spoolBound) {
            return I18n.t("Pas encore calibrée : aucune bobine de « Mes bobines » n'est liée à cette voie, le PA mesuré ne sera pas gardé.");
        }
        return I18n.t("Pas encore calibrée pour cette buse.");
    }
}
