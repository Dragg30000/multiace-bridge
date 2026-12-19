package fr.dragg.multiacebridge;

import android.content.Context;

/**
 * multiACE Bridge Mobile : réglage « Envoi compressé (plus rapide) »,
 * activé par défaut, comme l'option du même nom dans Bridge (0.70.2).
 */
final class UploadPrefs {

    static final String PREF_COMPRESS = "upload_compressed";

    private UploadPrefs() {
    }

    static boolean compressEnabled(Context context) {
        return context.getSharedPreferences(
                        ServerConfig.PREFS, Context.MODE_PRIVATE)
                .getBoolean(PREF_COMPRESS, true);
    }

    static void setCompressEnabled(Context context, boolean enabled) {
        context.getSharedPreferences(
                        ServerConfig.PREFS, Context.MODE_PRIVATE)
                .edit().putBoolean(PREF_COMPRESS, enabled).apply();
    }
}
