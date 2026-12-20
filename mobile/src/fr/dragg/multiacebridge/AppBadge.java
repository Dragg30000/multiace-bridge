package fr.dragg.multiacebridge;

import android.app.Notification;
import android.app.NotificationManager;
import android.content.Context;
import android.service.notification.StatusBarNotification;

/**
 * Compteur sur l'icône de l'appli (raccourci de l'écran d'accueil).
 *
 * Android n'a pas d'API de « nombre » direct : le lanceur additionne les
 * notifications actives des canaux à badge (événements, alertes ; la
 * surveillance discrète n'en a pas). Chaque notification compte donc pour 1
 * (setNumber), et ouvrir l'appli les marque comme vues : elles sont
 * retirées, le compteur retombe à zéro. Selon le lanceur, Android montre le
 * nombre (Samsung, Xiaomi… : réglage « Afficher le nombre ») ou un point.
 */
final class AppBadge {

    private AppBadge() {
    }

    /** Notification comptée dans le badge de l'icône. */
    static Notification.Builder counted(Notification.Builder builder) {
        return builder.setNumber(1).setBadgeIconType(Notification.BADGE_ICON_SMALL);
    }

    /** Canal dont les notifications comptent dans le badge ? */
    static boolean countsInBadge(String channelId) {
        return PrintMonitorService.CHANNEL_EVENTS.equals(channelId)
                || PrintMonitorService.CHANNEL_ALERTS.equals(channelId);
    }

    /** Appli ouverte : notifications vues retirées, compteur à zéro. Ne lève jamais. */
    static void clear(Context context) {
        try {
            NotificationManager manager = (NotificationManager)
                    context.getSystemService(Context.NOTIFICATION_SERVICE);
            if (manager == null) {
                return;
            }
            for (StatusBarNotification sbn : manager.getActiveNotifications()) {
                Notification n = sbn.getNotification();
                if (n != null && countsInBadge(n.getChannelId())
                        && (n.flags & Notification.FLAG_ONGOING_EVENT) == 0) {
                    manager.cancel(sbn.getTag(), sbn.getId());
                }
            }
        } catch (Exception ignored) {
            // Rien de grave : le badge partira avec les notifications.
        }
    }
}
