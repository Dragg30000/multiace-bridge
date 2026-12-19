package fr.dragg.multiacebridge;

import android.content.Context;
import android.content.SharedPreferences;
import android.media.AudioAttributes;
import android.media.MediaPlayer;
import android.media.Ringtone;
import android.media.RingtoneManager;

/**
 * Appli Android 1.1 : alertes au premier plan et sons rigolos de Bridge
 * 0.70 (fanfare 8-bit, ta-da, trombone triste, boing boing : les mêmes sons,
 * générés par le code de Bridge et rangés dans res/raw). Réglages et lecture.
 */
final class AlertSounds {

    private AlertSounds() {
    }

    static final String PREFS = "bridge_alerts";
    static final String KEY_FRONT = "front_alert";
    static final String KEY_FRONT_DONE = "front_on_done";
    static final String KEY_SOUND_DONE = "sound_done";
    static final String KEY_SOUND_ERR = "sound_err";
    static final String KEY_REPEAT = "repeat_err";

    /** Identifiants et noms, dans l'ordre du choix (comme Bridge, « Son du téléphone » au lieu de Windows). */
    static final String[][] SOUNDS = {
            {"fanfare", "Fanfare 8-bit"}, {"tada", "Ta-da !"}, {"trombone", I18n.t("Trombone triste")},
            {"boing", I18n.t("Boing boing")}, {"phone", I18n.t("Son du téléphone")}, {"none", I18n.t("Aucun son")}};

    /** Tommy, 14/12 : fanfare à la fin, trombone pour les erreurs. */
    static final String DEFAULT_DONE = "fanfare";
    static final String DEFAULT_ERR = "trombone";

    private static MediaPlayer player;
    private static Ringtone ringtone;

    static SharedPreferences prefs(Context c) {
        return c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    static boolean frontAlert(Context c) {
        return prefs(c).getBoolean(KEY_FRONT, true);
    }

    static boolean frontOnDone(Context c) {
        return prefs(c).getBoolean(KEY_FRONT_DONE, false);
    }

    static boolean repeatErr(Context c) {
        return prefs(c).getBoolean(KEY_REPEAT, false);
    }

    static String soundDone(Context c) {
        return valid(prefs(c).getString(KEY_SOUND_DONE, DEFAULT_DONE), DEFAULT_DONE);
    }

    static String soundErr(Context c) {
        return valid(prefs(c).getString(KEY_SOUND_ERR, DEFAULT_ERR), DEFAULT_ERR);
    }

    static String valid(String id, String fallback) {
        for (String[] s : SOUNDS) {
            if (s[0].equals(id)) {
                return id;
            }
        }
        return fallback;
    }

    static String label(String id) {
        for (String[] s : SOUNDS) {
            if (s[0].equals(id)) {
                return s[1];
            }
        }
        return id;
    }

    static int rawFor(String id) {
        if ("fanfare".equals(id)) {
            return R.raw.son_fanfare;
        }
        if ("tada".equals(id)) {
            return R.raw.son_tada;
        }
        if ("trombone".equals(id)) {
            return R.raw.son_trombone;
        }
        if ("boing".equals(id)) {
            return R.raw.son_boing;
        }
        return 0;
    }

    /** Joue un son (un seul à la fois) ; « none » ne joue rien. */
    static synchronized void play(Context context, String id) {
        stop();
        Context c = context.getApplicationContext();
        int raw = rawFor(id);
        try {
            if (raw != 0) {
                MediaPlayer mp = new MediaPlayer();
                mp.setAudioAttributes(new AudioAttributes.Builder()
                        .setUsage(AudioAttributes.USAGE_NOTIFICATION_EVENT)
                        .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build());
                android.content.res.AssetFileDescriptor fd = c.getResources().openRawResourceFd(raw);
                mp.setDataSource(fd.getFileDescriptor(), fd.getStartOffset(), fd.getLength());
                fd.close();
                mp.setOnCompletionListener(new MediaPlayer.OnCompletionListener() {
                    @Override public void onCompletion(MediaPlayer m) {
                        m.release();
                        synchronized (AlertSounds.class) {
                            if (player == m) {
                                player = null;
                            }
                        }
                    }
                });
                mp.prepare();
                mp.start();
                player = mp;
            } else if ("phone".equals(id)) {
                ringtone = RingtoneManager.getRingtone(c,
                        RingtoneManager.getDefaultUri(RingtoneManager.TYPE_NOTIFICATION));
                if (ringtone != null) {
                    ringtone.play();
                }
            }
        } catch (Exception ignored) {
            // pas de son plutôt qu'un plantage
        }
    }

    static synchronized void stop() {
        if (player != null) {
            try {
                player.stop();
            } catch (Exception ignored) {
                // déjà fini
            }
            player.release();
            player = null;
        }
        if (ringtone != null) {
            ringtone.stop();
            ringtone = null;
        }
    }

    /** Classe d'un événement : "done" (fin), "err" (pause, erreur), ou null (rien à jouer). */
    static String kindOf(NotificationTransitions.Type type) {
        switch (type) {
            case COMPLETED:
            case CANCELLED:
                return "done";
            case PAUSED:
            case ERROR:
            case EXCEPTION:
            case FILAMENT_MESSAGE:
                return "err";
            default:
                return null;
        }
    }
}
