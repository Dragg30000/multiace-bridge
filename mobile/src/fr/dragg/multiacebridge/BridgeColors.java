package fr.dragg.multiacebridge;

/**
 * multiACE Bridge Mobile : nom de couleur affiché, même calcul que le
 * plugin multiACE Bridge (_fr_colour_name / cname() de ses pages) :
 * « Orange », « Lavande », « Gris foncé »… Sans dépendance Android.
 */
final class BridgeColors {

    private BridgeColors() {
    }

    /** Nom français de la couleur « #RRGGBB », ou "" si illisible. */
    static String name(String hex) {
        int rgb = parse(hex);
        if (rgb < 0) {
            return "";
        }
        double r = ((rgb >> 16) & 0xFF) / 255.0;
        double g = ((rgb >> 8) & 0xFF) / 255.0;
        double b = (rgb & 0xFF) / 255.0;
        double mx = Math.max(r, Math.max(g, b));
        double mn = Math.min(r, Math.min(g, b));
        double l = (mx + mn) / 2;
        double d = mx - mn;
        double s = 0;
        double hu = 0;
        if (d > 0) {
            s = d / (1 - Math.abs(2 * l - 1));
            if (mx == r) {
                hu = ((g - b) / d) % 6;
            } else if (mx == g) {
                hu = (b - r) / d + 2;
            } else {
                hu = (r - g) / d + 4;
            }
            hu = (hu * 60 + 360) % 360;
        }
        if (l > 0.9) {
            return I18n.t("Blanc");
        }
        if (l < 0.1) {
            return I18n.t("Noir");
        }
        if (s < 0.15) {
            return l > 0.7 ? I18n.t("Gris clair") : (l < 0.32 ? I18n.t("Gris foncé") : I18n.t("Gris"));
        }
        if (hu < 12 || hu >= 345) {
            return l < 0.3 ? I18n.t("Bordeaux") : (l > 0.75 ? I18n.t("Rose") : I18n.t("Rouge"));
        }
        if (hu >= 38 && hu < 56 && l >= 0.3 && l < 0.7 && s >= 0.35 && s < 0.9) {
            return I18n.t("Doré");
        }
        if (hu < 42) {
            if (l < 0.45 || s < 0.45) {
                return l > 0.6 ? I18n.t("Beige") : I18n.t("Marron");
            }
            return l > 0.75 ? I18n.t("Pêche") : I18n.t("Orange");
        }
        if (hu < 66) {
            return l < 0.35 ? I18n.t("Kaki") : (s < 0.5 && l > 0.7 ? I18n.t("Crème") : I18n.t("Jaune"));
        }
        if (hu < 160) {
            return l < 0.28 ? I18n.t("Vert foncé") : (l > 0.7 ? I18n.t("Vert clair") : I18n.t("Vert"));
        }
        if (hu < 195) {
            return l > 0.7 ? I18n.t("Cyan clair") : I18n.t("Turquoise");
        }
        if (hu < 250) {
            return l < 0.3 ? I18n.t("Bleu foncé") : (l > 0.7 ? I18n.t("Bleu clair") : I18n.t("Bleu"));
        }
        if (hu < 290) {
            return l > 0.7 ? I18n.t("Lavande") : I18n.t("Violet");
        }
        return s > 0.6 && l < 0.55 ? I18n.t("Magenta") : I18n.t("Rose");
    }

    /** « #RRGGBB » → 0xRRGGBB, -1 si illisible. */
    static int parse(String hex) {
        if (hex == null) {
            return -1;
        }
        String h = hex.trim();
        if (h.startsWith("#")) {
            h = h.substring(1);
        }
        if (h.length() == 8) {          // #AARRGGBB ou #RRGGBBAA : on garde RRGGBB
            h = h.substring(2);
        }
        if (h.length() != 6) {
            return -1;
        }
        try {
            return Integer.parseInt(h, 16);
        } catch (NumberFormatException e) {
            return -1;
        }
    }

    /** Fraction de la bobine à dessiner en couleur (0..1) : le reste en %, bobine pleine si inconnu. */
    static float remainingFraction(double remainingPercent) {
        if (Double.isNaN(remainingPercent)) {
            return 1f;
        }
        return (float) Math.max(0.04, Math.min(1.0, remainingPercent / 100.0));
    }
}
