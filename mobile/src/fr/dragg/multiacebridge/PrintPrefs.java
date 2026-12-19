package fr.dragg.multiacebridge;

import android.content.Context;
import android.content.SharedPreferences;

import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.nio.charset.Charset;
import java.util.Locale;

/**
 * Options de lancement (comme la fenêtre d'impression de Bridge) :
 * calibration du plateau, calibration du flux (PA), time-lapse de la U1.
 * Elles partent en tête du G-code sous la forme
 * SET_PRINT_PREFERENCES BED_LEVEL=… FLOW_CALIBRATE=… TIME_LAPSE_CAMERA=… FORCE=1 ;
 * une ligne SET_PRINT_PREFERENCES déjà présente est mise en commentaire.
 */
final class PrintPrefs {
    private static final String FILE = "bridge_print_prefs";
    static final String KEY_BED = "bed";
    static final String KEY_FLOW = "flow";
    static final String KEY_CAM = "cam";

    private PrintPrefs() { }

    static boolean get(Context ctx, String key) {
        boolean def = KEY_BED.equals(key);
        return prefs(ctx).getBoolean(key, def);
    }

    static void set(Context ctx, String key, boolean value) {
        prefs(ctx).edit().putBoolean(key, value).apply();
    }

    private static SharedPreferences prefs(Context ctx) {
        return ctx.getSharedPreferences(FILE, Context.MODE_PRIVATE);
    }

    static String prefsLine(boolean bed, boolean flow, boolean cam) {
        return "SET_PRINT_PREFERENCES BED_LEVEL=" + (bed ? 1 : 0)
                + " FLOW_CALIBRATE=" + (flow ? 1 : 0)
                + " TIME_LAPSE_CAMERA=" + (cam ? 1 : 0) + " FORCE=1";
    }

    /** Ligne du G-code d'origine : une ancienne préférence est neutralisée. */
    static String transformLine(String line) {
        String t = line.trim().toUpperCase(Locale.ROOT);
        if (t.startsWith("SET_PRINT_PREFERENCES")) {
            return "; Bridge disabled: " + line.trim();
        }
        return line;
    }

    /** Résumé court pour l'écran Envoi. */
    static String summary(boolean bed, boolean flow, boolean cam) {
        StringBuilder b = new StringBuilder();
        if (bed) {
            b.append(I18n.t("calibration du plateau"));
        }
        if (flow) {
            b.append(b.length() > 0 ? " · " : "").append(I18n.t("calibration du flux (PA)"));
        }
        if (cam) {
            b.append(b.length() > 0 ? " · " : "").append(I18n.t("time-lapse"));
        }
        return b.length() == 0 ? I18n.t("sans calibration") : b.toString();
    }

    /**
     * Copie du G-code avec les options en tête, même nom de fichier,
     * dans un dossier du cache (le nom envoyé à la U1 ne change pas).
     */
    static File withPrefs(File src, File cacheDir, boolean bed, boolean flow, boolean cam)
            throws Exception {
        File dir = new File(cacheDir, "print_prefs");
        if (!dir.isDirectory() && !dir.mkdirs()) {
            throw new Exception("cache");
        }
        File out = new File(dir, src.getName());
        Charset utf8 = Charset.forName("UTF-8");
        BufferedReader in = new BufferedReader(new InputStreamReader(new FileInputStream(src), utf8), 1 << 16);
        BufferedWriter w = new BufferedWriter(new OutputStreamWriter(new FileOutputStream(out), utf8), 1 << 16);
        try {
            w.write("; Bridge Android: print preferences\n");
            w.write(prefsLine(bed, flow, cam));
            w.write("\n");
            String line;
            while ((line = in.readLine()) != null) {
                w.write(transformLine(line));
                w.write("\n");
            }
        } finally {
            try { in.close(); } catch (Exception ignored) { }
            w.close();
        }
        return out;
    }
}
