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
            return "Blanc";
        }
        if (l < 0.1) {
            return "Noir";
        }
        if (s < 0.15) {
            return l > 0.7 ? "Gris clair" : (l < 0.32 ? "Gris foncé" : "Gris");
        }
        if (hu < 12 || hu >= 345) {
            return l < 0.3 ? "Bordeaux" : (l > 0.75 ? "Rose" : "Rouge");
        }
        if (hu >= 38 && hu < 56 && l >= 0.3 && l < 0.7 && s >= 0.35 && s < 0.9) {
            return "Doré";
        }
        if (hu < 42) {
            if (l < 0.45 || s < 0.45) {
                return l > 0.6 ? "Beige" : "Marron";
            }
            return l > 0.75 ? "Pêche" : "Orange";
        }
        if (hu < 66) {
            return l < 0.35 ? "Kaki" : (s < 0.5 && l > 0.7 ? "Crème" : "Jaune");
        }
        if (hu < 160) {
            return l < 0.28 ? "Vert foncé" : (l > 0.7 ? "Vert clair" : "Vert");
        }
        if (hu < 195) {
            return l > 0.7 ? "Cyan clair" : "Turquoise";
        }
        if (hu < 250) {
            return l < 0.3 ? "Bleu foncé" : (l > 0.7 ? "Bleu clair" : "Bleu");
        }
        if (hu < 290) {
            return l > 0.7 ? "Lavande" : "Violet";
        }
        return s > 0.6 && l < 0.55 ? "Magenta" : "Rose";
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
