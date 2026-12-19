package fr.dragg.multiacebridge;

import android.content.Context;
import android.content.SharedPreferences;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

/**
 * Appli Android 1.1 : les 7 langues de Bridge (français, anglais, allemand,
 * chinois, espagnol, italien, japonais), comme le plugin : le texte français
 * sert de clé, sa traduction est lue dans assets/i18n/&lt;langue&gt;.json ; un
 * texte sans traduction reste en français. « Automatique » suit la langue du
 * téléphone (anglais si elle n'est pas l'une des 7).
 */
final class I18n {

    private I18n() {
    }

    // Langues prêtes (fichier complet dans assets/i18n). Les autres
    // (de, zh, es, it, ja) arrivent ensuite : pas d'appli à moitié traduite.
    static final String[] LANGS = {"auto", "fr", "en"};
    static final String[] LANG_NAMES = {"Automatique (langue du téléphone)", "Français", "English"};
    private static final String PREFS = "bridge_lang";
    private static final String KEY = "lang";

    private static volatile String lang = "fr";
    private static volatile Map<String, String> table = new HashMap<>();

    /** Traduction du texte français, ou le texte tel quel. */
    static String t(String fr) {
        if (fr == null || "fr".equals(lang)) {
            return fr;
        }
        String v = table.get(fr);
        if (v != null) {
            return v;
        }
        // espaces autour (fragments concaténés) : traduire le cœur, garder les bords
        String core = fr.trim();
        if (!core.isEmpty() && core.length() != fr.length()) {
            String tc = table.get(core);
            if (tc != null) {
                int start = fr.indexOf(core);
                return fr.substring(0, start) + tc + fr.substring(start + core.length());
            }
        }
        return fr;
    }

    /** Comme String.format, avec le gabarit traduit. */
    static String f(String frPattern, Object... args) {
        return String.format(Locale.ROOT, t(frPattern), args);
    }

    static String current() {
        return lang;
    }

    static String saved(Context c) {
        return c.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString(KEY, "auto");
    }

    static void save(Context c, String code) {
        c.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putString(KEY, code).apply();
        init(c);
    }

    /** Langue effective : réglage, ou langue du téléphone pour « auto ». */
    static String resolve(String setting, String systemLanguage) {
        if (setting != null && !"auto".equals(setting)) {
            for (String l : LANGS) {
                if (l.equals(setting)) {
                    return l;
                }
            }
        }
        String sys = systemLanguage == null ? "" : systemLanguage.toLowerCase(Locale.ROOT);
        for (String l : LANGS) {
            if (sys.startsWith(l)) {
                return l;
            }
        }
        return "en";
    }

    /** À appeler au démarrage (Application, activité, service, widget). */
    static synchronized void init(Context c) {
        SharedPreferences p = c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
        String want = resolve(p.getString(KEY, "auto"), Locale.getDefault().getLanguage());
        if (want.equals(lang) && (!table.isEmpty() || "fr".equals(want))) {
            return;
        }
        Map<String, String> m = new HashMap<>();
        if (!"fr".equals(want)) {
            try {
                InputStream in = c.getAssets().open("i18n/" + want + ".json");
                ByteArrayOutputStream out = new ByteArrayOutputStream();
                byte[] buf = new byte[16384];
                int n;
                while ((n = in.read(buf)) > 0) {
                    out.write(buf, 0, n);
                }
                in.close();
                m = load(out.toString("UTF-8"));
            } catch (Exception ignored) {
                // pas de fichier : français
            }
        }
        table = m;
        lang = want;
    }

    /** Pour les tests : charge directement une table. */
    static void use(String code, Map<String, String> t) {
        table = t == null ? new HashMap<String, String>() : t;
        lang = code;
    }

    static Map<String, String> load(String json) {
        Map<String, String> m = new HashMap<>();
        Object o = MiniJson.parse(json);
        if (o instanceof Map) {
            for (Map.Entry<?, ?> e : ((Map<?, ?>) o).entrySet()) {
                if (e.getKey() instanceof String && e.getValue() instanceof String
                        && !((String) e.getValue()).isEmpty()) {
                    m.put((String) e.getKey(), (String) e.getValue());
                }
            }
        }
        return m;
    }
}
