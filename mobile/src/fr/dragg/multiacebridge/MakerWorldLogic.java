package fr.dragg.multiacebridge;

import java.net.URI;
import java.net.URISyntaxException;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Logique pure associée à l'import MakerWorld : validation d'URL,
 * noms de fichiers sûrs, résumé d'en-tête G-code, garde d'impression,
 * choix de bobine la plus proche et formats d'affichage. Aucun import
 * Android, testable hors ligne.
 */
final class MakerWorldLogic {

    private MakerWorldLogic() {
    }

    // ------------------------------------------------------------------
    // URL MakerWorld
    // ------------------------------------------------------------------

    /** https uniquement, hôte makerworld.com ou *.makerworld.com. */
    static boolean isMakerWorldUrl(String url) {
        if (url == null) {
            return false;
        }
        String trimmed = url.trim();
        if (trimmed.isEmpty() || containsSpace(trimmed)) {
            return false;
        }
        URI uri;
        try {
            uri = new URI(trimmed);
        } catch (URISyntaxException e) {
            return false;
        }
        if (!"https".equalsIgnoreCase(uri.getScheme())) {
            return false;
        }
        if (uri.getUserInfo() != null) {
            return false;
        }
        return isMakerWorldHost(uri.getHost());
    }

    private static boolean isMakerWorldHost(String host) {
        if (host == null) {
            return false;
        }
        String lower = host.toLowerCase(Locale.ROOT);
        return lower.equals("makerworld.com")
                || lower.endsWith(".makerworld.com")
                || lower.equals("printables.com") || lower.endsWith(".printables.com")
                || lower.equals("thingiverse.com") || lower.endsWith(".thingiverse.com")
                || lower.equals("cults3d.com") || lower.endsWith(".cults3d.com")
                || lower.equals("space.snapmaker.com");
    }

    /**
     * Trim, ajoute https:// si domaine makerworld sans schéma (et
     * remonte http:// en https://), null si invalide ou autre hôte.
     */
    static String normalizeMakerWorldUrl(String url) {
        if (url == null) {
            return null;
        }
        String trimmed = url.trim();
        if (trimmed.isEmpty() || containsSpace(trimmed)) {
            return null;
        }
        String lower = trimmed.toLowerCase(Locale.ROOT);
        if (lower.startsWith("http://")) {
            trimmed = "https://" + trimmed.substring(7);
        } else if (!lower.contains("://")) {
            // Domaine sans schéma : makerworld.com/... ou www....
            String hostPart = trimmed;
            int slash = hostPart.indexOf('/');
            if (slash >= 0) {
                hostPart = hostPart.substring(0, slash);
            }
            int query = hostPart.indexOf('?');
            if (query >= 0) {
                hostPart = hostPart.substring(0, query);
            }
            int colon = hostPart.indexOf(':');
            if (colon >= 0) {
                hostPart = hostPart.substring(0, colon);
            }
            if (!isMakerWorldHost(hostPart)) {
                return null;
            }
            trimmed = "https://" + trimmed;
        }
        return isMakerWorldUrl(trimmed) ? trimmed : null;
    }

    private static boolean containsSpace(String s) {
        for (int i = 0; i < s.length(); i++) {
            if (Character.isWhitespace(s.charAt(i))) {
                return true;
            }
        }
        return false;
    }

    // ------------------------------------------------------------------
    // Noms de fichiers
    // ------------------------------------------------------------------

    /**
     * Nom de fichier sûr : pas de chemin, caractères dangereux
     * remplacés par -, extension conservée ou ajoutée depuis
     * fallbackExt (avec ou sans point), longueur bornée à 100.
     */
    static String safeFileName(String raw, String fallbackExt) {
        String ext = normalizeExt(fallbackExt);
        String name = raw == null ? "" : raw.trim();

        // Retirer query/fragment puis tout chemin.
        int cut = name.length();
        int q = name.indexOf('?');
        if (q >= 0) {
            cut = Math.min(cut, q);
        }
        int h = name.indexOf('#');
        if (h >= 0) {
            cut = Math.min(cut, h);
        }
        name = name.substring(0, cut);
        int slash = Math.max(name.lastIndexOf('/'),
                name.lastIndexOf('\\'));
        if (slash >= 0) {
            name = name.substring(slash + 1);
        }
        name = percentDecode(name);

        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < name.length(); i++) {
            char c = name.charAt(i);
            if (c < 0x20 || c == 0x7F || "<>:\"/\\|?*".indexOf(c) >= 0) {
                sb.append('-');
            } else {
                sb.append(c);
            }
        }
        name = sb.toString().trim();
        while (name.endsWith(".") || name.endsWith(" ")) {
            name = name.substring(0, name.length() - 1);
        }

        String base = name;
        String foundExt = "";
        int dot = name.lastIndexOf('.');
        if (dot >= 0 && dot < name.length() - 1) {
            String candidate = name.substring(dot + 1);
            if (candidate.length() <= 10
                    && candidate.matches("[A-Za-z0-9]+")) {
                base = name.substring(0, dot);
                foundExt = candidate;
            }
        }
        while (base.startsWith(".")) {
            base = base.substring(1).trim();
        }
        if (foundExt.isEmpty()) {
            foundExt = ext;
        }
        base = base.trim();
        while (base.endsWith(".") || base.endsWith(" ")
                || base.endsWith("-")) {
            // Ne pas manger un nom fait uniquement de tirets.
            if (base.length() <= 1) {
                break;
            }
            base = base.substring(0, base.length() - 1).trim();
        }
        if (base.isEmpty() || base.replace("-", "").trim().isEmpty()) {
            base = "fichier";
        }
        String upper = base.toUpperCase(Locale.ROOT);
        if (upper.equals("CON") || upper.equals("PRN")
                || upper.equals("AUX") || upper.equals("NUL")
                || upper.matches("(COM|LPT)[1-9]")) {
            base = base + "_";
        }
        String suffix = foundExt.isEmpty() ? "" : "." + foundExt;
        int maxBase = 100 - suffix.length();
        if (base.length() > maxBase) {
            base = base.substring(0, maxBase).trim();
            while (base.endsWith(".") || base.endsWith("-")) {
                base = base.substring(0, base.length() - 1);
            }
            if (base.isEmpty()) {
                base = "fichier";
            }
        }
        return base + suffix;
    }

    private static String normalizeExt(String fallbackExt) {
        if (fallbackExt == null) {
            return "";
        }
        String ext = fallbackExt.trim();
        while (ext.startsWith(".")) {
            ext = ext.substring(1);
        }
        return ext.matches("[A-Za-z0-9]{1,10}") ? ext : "";
    }

    private static String percentDecode(String s) {
        if (s.indexOf('%') < 0) {
            return s;
        }
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '%' && i + 2 < s.length()) {
                try {
                    int value = Integer.parseInt(
                            s.substring(i + 1, i + 3), 16);
                    sb.append((char) value);
                    i += 2;
                    continue;
                } catch (NumberFormatException e) {
                    // % littéral conservé
                }
            }
            sb.append(c);
        }
        return sb.toString();
    }

    /** "nom-U1.3mf", sans doubler un -U1 déjà présent. */
    static String convertedName(String originalName) {
        String safe = safeFileName(originalName, "3mf");
        int dot = safe.lastIndexOf('.');
        String base = dot > 0 ? safe.substring(0, dot) : safe;
        if (base.isEmpty()) {
            base = "modele";
        }
        if (base.toLowerCase(Locale.ROOT).endsWith("-u1")) {
            return base + ".3mf";
        }
        return base + "-U1.3mf";
    }

    // ------------------------------------------------------------------
    // Résumé G-code
    // ------------------------------------------------------------------

    static final class GcodeSummary {
        boolean ok;
        String error = "";
        double estimatedSeconds;
        double filamentMm;
        double filamentGrams;
        int filamentCount;
        /** Grammes par filament (« filament used [g] = a, b, … »), vide si absent. */
        final List<Double> gramsPerFilament = new ArrayList<>();

        String summaryText() {
            if (!ok) {
                return error == null || error.isEmpty()
                        ? I18n.t("Aucune estimation dans le G-code.") : error;
            }
            StringBuilder sb = new StringBuilder();
            if (estimatedSeconds > 0) {
                sb.append(I18n.t("Temps estimé : "))
                        .append(formatDuration(estimatedSeconds));
            }
            if (filamentMm > 0 || filamentGrams > 0) {
                if (sb.length() > 0) {
                    sb.append("\n");
                }
                sb.append(I18n.t("Filament : "));
                if (filamentMm > 0) {
                    sb.append(filamentMm >= 1000
                            ? fmt(filamentMm / 1000.0, 2) + " m"
                            : fmt(filamentMm, 0) + " mm");
                }
                if (filamentGrams > 0) {
                    if (filamentMm > 0) {
                        sb.append(" (");
                    }
                    sb.append(fmt(filamentGrams, 1)).append(" g");
                    if (filamentMm > 0) {
                        sb.append(')');
                    }
                }
            }
            if (filamentCount > 0) {
                if (sb.length() > 0) {
                    sb.append("\n");
                }
                sb.append(I18n.t("Filaments utilisés : "))
                        .append(filamentCount);
            }
            return sb.length() == 0
                    ? I18n.t("Aucune estimation dans le G-code.")
                    : sb.toString();
        }
    }

    private static final Pattern TIME_TOTAL = Pattern.compile(
            I18n.t("total estimated time\\s*[:=]\\s*([^;\\n]+)"),
            Pattern.CASE_INSENSITIVE);
    private static final Pattern TIME_ESTIMATED = Pattern.compile(
            I18n.t("estimated printing time[^=:\\n]*[:=]\\s*([^;\\n]+)"),
            Pattern.CASE_INSENSITIVE);
    private static final Pattern TIME_MODEL = Pattern.compile(
            I18n.t("model printing time\\s*[:=]\\s*([^;\\n]+)"),
            Pattern.CASE_INSENSITIVE);
    private static final Pattern FILAMENT_USED = Pattern.compile(
            I18n.t("filament used \\[(mm|g)\\]\\s*[:=]\\s*([0-9.,\\s]+)"),
            Pattern.CASE_INSENSITIVE);
    private static final Pattern FILAMENT_TOTAL = Pattern.compile(
            I18n.t("total filament (?:used|length|weight) \\[(mm|g)\\]\\s*[:=]\\s*([0-9.]+)"),
            Pattern.CASE_INSENSITIVE);
    private static final Pattern FILAMENT_LIST = Pattern.compile(
            "filament_(?:colour|color|type)\\s*[:=]\\s*([^\\n]+)",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern TOOL_CHANGE = Pattern.compile(
            "(?m)^T(\\d+)\\b");

    /**
     * Parse tolérant des en-têtes/pieds Orca, Bambu et Snapmaker :
     * temps estimé, filament utilisé (mm/g, total ou par extrudeur),
     * nombre de filaments (listes filament_colour/type, valeurs par
     * extrudeur ou changements d'outil T0..Tn).
     */
    static GcodeSummary analyzeGcode(String headText) {
        GcodeSummary summary = new GcodeSummary();
        if (headText == null || headText.trim().isEmpty()) {
            summary.error = I18n.t("G-code vide ou illisible.");
            return summary;
        }
        String text = headText;

        summary.estimatedSeconds = firstTime(text, TIME_TOTAL);
        if (summary.estimatedSeconds <= 0) {
            summary.estimatedSeconds = firstTime(text, TIME_ESTIMATED);
        }
        if (summary.estimatedSeconds <= 0) {
            summary.estimatedSeconds = firstTime(text, TIME_MODEL);
        }

        int countFromUsed = 0;
        Matcher used = FILAMENT_USED.matcher(text);
        while (used.find()) {
            boolean grams = used.group(1).equalsIgnoreCase("g");
            double sum = 0;
            int values = 0;
            for (String part : used.group(2).split(",")) {
                Double value = parseNumber(part);
                if (value != null) {
                    sum += value;
                    if (value > 0) {
                        values++;
                    }
                }
            }
            if (grams) {
                if (summary.filamentGrams <= 0) {
                    summary.filamentGrams = sum;
                }
                if (summary.gramsPerFilament.isEmpty()) {
                    for (String part : used.group(2).split(",")) {
                        Double value = parseNumber(part);
                        summary.gramsPerFilament.add(value == null ? 0.0 : value);
                    }
                }
            } else if (summary.filamentMm <= 0) {
                summary.filamentMm = sum;
            }
            countFromUsed = Math.max(countFromUsed, values);
        }
        Matcher total = FILAMENT_TOTAL.matcher(text);
        while (total.find()) {
            Double value = parseNumber(total.group(2));
            if (value == null) {
                continue;
            }
            if (total.group(1).equalsIgnoreCase("g")) {
                summary.filamentGrams = value;
            } else {
                summary.filamentMm = value;
            }
        }

        int count = countFromUsed;
        Matcher list = FILAMENT_LIST.matcher(text);
        while (list.find()) {
            int entries = 0;
            for (String part : list.group(1).split("[;,]")) {
                if (!part.trim().isEmpty()) {
                    entries++;
                }
            }
            count = Math.max(count, entries);
        }
        Set<Integer> tools = new HashSet<>();
        Matcher tool = TOOL_CHANGE.matcher(text);
        while (tool.find()) {
            try {
                tools.add(Integer.valueOf(tool.group(1)));
            } catch (NumberFormatException e) {
                // ignoré
            }
        }
        count = Math.max(count, tools.size());
        if (count == 0 && (summary.filamentMm > 0
                || summary.filamentGrams > 0)) {
            count = 1;
        }
        summary.filamentCount = count;

        summary.ok = summary.estimatedSeconds > 0
                || summary.filamentMm > 0 || summary.filamentGrams > 0
                || summary.filamentCount > 0;
        if (!summary.ok) {
            summary.error = I18n.t("Aucune estimation trouvée dans l'en-tête du G-code.");
        }
        return summary;
    }

    private static double firstTime(String text, Pattern pattern) {
        Matcher m = pattern.matcher(text);
        while (m.find()) {
            double seconds = parseDurationText(m.group(1));
            if (seconds > 0) {
                return seconds;
            }
        }
        return 0;
    }

    /** "1d 2h 3m 4s", "2h 15m", "1:23:45" ou secondes seules. */
    private static double parseDurationText(String raw) {
        if (raw == null) {
            return 0;
        }
        String s = raw.trim();
        Matcher colon = Pattern.compile(
                "(\\d+):(\\d{1,2})(?::(\\d{1,2}))?").matcher(s);
        if (colon.find() && !s.toLowerCase(Locale.ROOT).contains("h")) {
            double value = Integer.parseInt(colon.group(1)) * 3600
                    + Integer.parseInt(colon.group(2)) * 60;
            if (colon.group(3) != null) {
                value += Integer.parseInt(colon.group(3));
            } else {
                // "12:30" sans heures explicites = 12 min 30 s si le
                // premier nombre est petit... Orca écrit H:MM:SS,
                // on garde donc l'interprétation heures ci-dessus.
            }
            return value;
        }
        double total = 0;
        boolean found = false;
        Matcher parts = Pattern.compile(
                "(\\d+(?:[.,]\\d+)?)\\s*(d|h|m|s)\\b",
                Pattern.CASE_INSENSITIVE).matcher(s);
        while (parts.find()) {
            Double value = parseNumber(parts.group(1));
            if (value == null) {
                continue;
            }
            found = true;
            char unit = Character.toLowerCase(parts.group(2).charAt(0));
            if (unit == 'd') {
                total += value * 86400;
            } else if (unit == 'h') {
                total += value * 3600;
            } else if (unit == 'm') {
                total += value * 60;
            } else {
                total += value;
            }
        }
        if (found) {
            return total;
        }
        Double plain = parseNumber(s.replaceAll("[^0-9.,].*$", ""));
        return plain == null ? 0 : plain;
    }

    private static Double parseNumber(String raw) {
        if (raw == null) {
            return null;
        }
        String s = raw.trim().replace(',', '.');
        if (s.isEmpty()) {
            return null;
        }
        try {
            return Double.valueOf(s);
        } catch (NumberFormatException e) {
            return null;
        }
    }

    // ------------------------------------------------------------------
    // Garde impression / bobine / formats
    // ------------------------------------------------------------------

    static String printGuardDecision(Boolean printerBusy) {
        if (printerBusy == null) {
            return "unknown";
        }
        return printerBusy ? "busy" : "ok";
    }

    /**
     * Bobine la plus proche : même matériau prioritaire, puis plus
     * petite distance couleur RGB. -1 si aucun candidat valide
     * (couleur cible ou bobines illisibles).
     */
    static int nearestSpoolIndex(String colorHex, String material,
            List<String> spoolColors, List<String> spoolMaterials) {
        int[] target = parseColor(colorHex);
        if (target == null || spoolColors == null
                || spoolColors.isEmpty()) {
            return -1;
        }
        String wantedMaterial = normalizeMaterial(material);
        int bestSameMaterial = -1;
        double bestSameDistance = Double.MAX_VALUE;
        int bestAny = -1;
        double bestAnyDistance = Double.MAX_VALUE;
        for (int i = 0; i < spoolColors.size(); i++) {
            int[] rgb = parseColor(spoolColors.get(i));
            if (rgb == null) {
                continue;
            }
            double dr = target[0] - rgb[0];
            double dg = target[1] - rgb[1];
            double db = target[2] - rgb[2];
            double distance = dr * dr + dg * dg + db * db;
            if (distance < bestAnyDistance) {
                bestAnyDistance = distance;
                bestAny = i;
            }
            if (!wantedMaterial.isEmpty() && spoolMaterials != null
                    && i < spoolMaterials.size()
                    && wantedMaterial.equals(normalizeMaterial(
                            spoolMaterials.get(i)))
                    && distance < bestSameDistance) {
                bestSameDistance = distance;
                bestSameMaterial = i;
            }
        }
        return bestSameMaterial >= 0 ? bestSameMaterial : bestAny;
    }

    private static int[] parseColor(String hex) {
        if (hex == null) {
            return null;
        }
        String s = hex.trim();
        if (s.startsWith("#")) {
            s = s.substring(1);
        }
        if (s.length() == 3 && s.matches("[0-9a-fA-F]{3}")) {
            return new int[] {
                    Integer.parseInt(s.substring(0, 1)
                            + s.substring(0, 1), 16),
                    Integer.parseInt(s.substring(1, 2)
                            + s.substring(1, 2), 16),
                    Integer.parseInt(s.substring(2, 3)
                            + s.substring(2, 3), 16)};
        }
        if ((s.length() == 6 || s.length() == 8)
                && s.matches("[0-9a-fA-F]+")) {
            return new int[] {
                    Integer.parseInt(s.substring(0, 2), 16),
                    Integer.parseInt(s.substring(2, 4), 16),
                    Integer.parseInt(s.substring(4, 6), 16)};
        }
        return null;
    }

    private static String normalizeMaterial(String material) {
        if (material == null) {
            return "";
        }
        return material.toUpperCase(Locale.ROOT)
                .replaceAll("[^A-Z0-9]", "");
    }

    static String formatSize(long bytes) {
        if (bytes < 0) {
            bytes = 0;
        }
        if (bytes < 1024) {
            return bytes + " o";
        }
        double value = bytes;
        String[] units = {"Ko", "Mo", "Go", "To"};
        int unit = -1;
        while (value >= 1024 && unit < units.length - 1) {
            value /= 1024;
            unit++;
        }
        return fmt(value, 1) + " " + units[unit];
    }

    static String formatDuration(double seconds) {
        if (seconds <= 0 || Double.isNaN(seconds)) {
            return "0 min";
        }
        if (seconds < 60) {
            return Math.round(seconds) + " s";
        }
        long totalMinutes = Math.round(seconds / 60.0);
        long days = totalMinutes / (24 * 60);
        long hours = (totalMinutes % (24 * 60)) / 60;
        long minutes = totalMinutes % 60;
        if (days > 0) {
            return days + " j " + hours + " h";
        }
        if (hours > 0) {
            return hours + " h "
                    + (minutes < 10 ? "0" : "") + minutes + " min";
        }
        return minutes + " min";
    }

    /** Nombre français, décimales bornées, zéros finaux retirés. */
    private static String fmt(double value, int decimals) {
        String s = String.format(Locale.FRANCE, "%." + decimals + "f",
                value);
        if (s.contains(",")) {
            while (s.endsWith("0")) {
                s = s.substring(0, s.length() - 1);
            }
            if (s.endsWith(",")) {
                s = s.substring(0, s.length() - 1);
            }
        }
        return s;
    }

    // ---------------- « Ouvrir dans Bambu Studio / Orca / Prusa / Cura » → Bridge

    /** Schémas des boutons « Ouvrir dans le slicer » de MakerWorld, Printables, Thingiverse… */
    static final String[] SLICER_SCHEMES = {"bambustudio", "bambustudioopen", "orcaslicer",
            "prusaslicer", "cura", "snapmakerorca", "bambuhandy", "bambulab",
            "crealityprintlink", "elegooslicer", "qidistudio", "superslicer"};

    static boolean isSlicerScheme(String scheme) {
        if (scheme == null) {
            return false;
        }
        for (String s : SLICER_SCHEMES) {
            if (s.equalsIgnoreCase(scheme)) {
                return true;
            }
        }
        return false;
    }

    /**
     * Adresse https du fichier dans un lien « ouvrir dans le slicer » :
     * bambustudio://open?file=URL, orcaslicer://open?file=URL,
     * bambustudioopen://URL-encodée… null si rien d'utilisable (jamais http ni autre schéma).
     */
    static String slicerLinkFileUrl(String link) {
        if (link == null) {
            return null;
        }
        String l = link.trim();
        int colon = l.indexOf(':');
        if (colon <= 0 || !isSlicerScheme(l.substring(0, colon))) {
            return null;
        }
        String rest = l.substring(colon + 1);
        String candidate = null;
        java.util.regex.Matcher m = java.util.regex.Pattern
                .compile("[?&](?:file|url|path)=([^&#]+)").matcher(rest);
        if (m.find()) {
            candidate = m.group(1);
        } else {
            candidate = rest.replaceFirst("^//", "").replaceFirst("^open/?", "");
        }
        try {
            for (int k = 0; k < 3 && candidate.matches("(?i)https?%3a.*"); k++) {
                candidate = java.net.URLDecoder.decode(candidate, "UTF-8");
            }
            if (candidate.matches("(?i)https?%3a.*")) {
                return null;
            }
        } catch (Exception e) {
            return null;
        }
        if (candidate.toLowerCase(Locale.ROOT).startsWith("https://")) {
            java.net.URI u;
            try {
                u = new java.net.URI(candidate.replace(" ", "%20"));
            } catch (Exception e) {
                return null;
            }
            return u.getHost() == null ? null : candidate;
        }
        return null;
    }

    /** Lien de page de modèle MakerWorld (https://makerworld.com/…/models/…). */
    static boolean isMakerWorldModelPage(String url) {
        return url != null && (url.matches("(?i)https://([a-z0-9-]+\\.)?makerworld\\.com(\\.cn)?/.*models/.*")
                || url.matches("(?i)https://([a-z0-9-]+\\.)?printables\\.com/(.*/)?model/.*")
                || url.matches("(?i)https://([a-z0-9-]+\\.)?thingiverse\\.com/thing:.*")
                || url.matches("(?i)https://([a-z0-9-]+\\.)?cults3d\\.com/.*/(3d-model|modele-3d)/.*")
                || url.matches("(?i)https://space\\.snapmaker\\.com/(.*/)?model/.*"));
    }

    /**
     * Lien utile dans un texte partagé (« Regarde ce modèle … https://makerworld.com/… ») :
     * un lien « ouvrir dans le slicer », sinon le premier lien https MakerWorld. null sinon.
     */
    static String sharedModelLink(String text) {
        if (text == null) {
            return null;
        }
        Matcher m = Pattern.compile("(?i)\\b(?:bambustudio|bambustudioopen|orcaslicer|prusaslicer|cura|bambuhandy|bambulab|snapmakerorca|crealityprintlink|elegooslicer|qidistudio|superslicer):[^\\s]+").matcher(text);
        if (m.find() && slicerLinkFileUrl(m.group()) != null) {
            return m.group();
        }
        m = Pattern.compile("(?i)https://[a-z0-9.-]*(?:makerworld\\.com(?:\\.cn)?|printables\\.com|thingiverse\\.com|cults3d\\.com|space\\.snapmaker\\.com)/[^\\s\"'<>]*").matcher(text);
        return m.find() ? m.group().replaceAll("[).,;!?]+$", "") : null;
    }
}
