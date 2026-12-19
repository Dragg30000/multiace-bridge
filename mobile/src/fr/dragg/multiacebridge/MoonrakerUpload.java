package fr.dragg.multiacebridge;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;
import java.io.FileOutputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.Proxy;
import java.net.URL;
import java.net.URLEncoder;
import java.util.HashMap;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.zip.Deflater;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

/**
 * Envoi G-code Moonraker (v9.2) : POST /server/files/upload.
 *
 * Correctif 9.2 : la 9.1 envoyait le corps en « chunked » sans
 * Content-Length (setChunkedStreamingMode). Le proxy/Moonraker de
 * la U1 refuse ce format pour un gros fichier (réponse HTTP
 * d'erreur, avalée par l'ancien code : « Envoi refusé par
 * l'imprimante » sans détail). Ici : longueur fixe annoncée
 * (setFixedLengthStreamingMode), champs root/print avant le
 * fichier, progression, et erreur HTTP détaillée en français
 * avec le message du serveur, sans adresse IP dans le diagnostic.
 */
final class MoonrakerUpload {

    interface Progress {
        void onProgress(int percent, long sentBytes, long totalBytes);

        /**
         * multiACE Bridge Mobile : étape en cours, texte prêt à
         * afficher (« Compression du fichier », « Envoi compressé
         * (98 → 29 Mo) », « Envoi à l’imprimante »).
         */
        default void onStage(String label) {
        }
    }

    static final class Result {
        boolean ok;
        int httpCode;
        String serverMessage = "";
        String errorFr = "";
        String diagnostic = "";
        /** Nom du G-code sur l'imprimante (à lancer ensuite). */
        String remoteName = "";
        /** Envoi compressé : taille du .ufp envoyé, sinon 0. */
        long compressedBytes;
    }

    // ------------------------------------------------------------------
    // multiACE Bridge Mobile : envoi compressé (.ufp), comme Bridge 0.70.2.
    // La U1 n'a que le Wi-Fi 2,4 GHz : un gros G-code met plusieurs
    // minutes à arriver. Le Moonraker de la U1 accepte un zip « .ufp »
    // dans gcodes, en sort « /3D/model.gcode » (metadata.py,
    // extract_ufp) sous le nom <nom>.gcode et ne répond qu'une fois le
    // fichier prêt. Mesuré sur un export de 100 Mo : 29 Mo envoyés.
    // Si la U1 refuse le .ufp ou ne le dézippe pas en entier, le fichier
    // normal part tout de suite (et normalement pendant 1 h vers elle).

    static final long UFP_MIN_BYTES = 2L << 20;
    static final String UFP_MODEL = "/3D/model.gcode";
    static final long UFP_BAD_MS = 60L * 60 * 1000;
    private static final Map<String, Long> UFP_BAD = new HashMap<>();

    /** « Pièce.gcode » → « Pièce » (.gcode, .gco, .g). */
    static String stem(String name) {
        String base = safeFilename(name);
        return base.replaceFirst("(?i)\\.(gcode|gco|g)$", "");
    }

    static synchronized boolean ufpWanted(String origin, long size,
            boolean enabled, long now) {
        if (!enabled || size < UFP_MIN_BYTES) {
            return false;
        }
        Long bad = UFP_BAD.get(origin);
        return bad == null || now - bad >= UFP_BAD_MS;
    }

    static synchronized void markUfpBad(String origin, long now) {
        UFP_BAD.put(origin, now);
    }

    /**
     * G-code → .ufp (zip deflate, une seule entrée « /3D/model.gcode »),
     * en flux par morceaux de 1 Mo. Rend la taille du .ufp.
     */
    static long makeUfp(File gcode, File ufp, Progress progress)
            throws Exception {
        long size = gcode.length();
        long done = 0;
        int last = -1;
        ZipOutputStream zip = new ZipOutputStream(new FileOutputStream(ufp));
        try {
            zip.setLevel(Deflater.DEFAULT_COMPRESSION);
            ZipEntry entry = new ZipEntry(UFP_MODEL);
            entry.setTime(System.currentTimeMillis());
            zip.putNextEntry(entry);
            InputStream in = new FileInputStream(gcode);
            try {
                byte[] buffer = new byte[1 << 20];
                int read;
                while ((read = in.read(buffer)) != -1) {
                    zip.write(buffer, 0, read);
                    done += read;
                    int percent = size > 0 ? (int) (done * 100 / size) : 100;
                    if (progress != null && percent != last) {
                        last = percent;
                        progress.onProgress(percent, done, size);
                    }
                }
            } finally {
                in.close();
            }
            zip.closeEntry();
        } finally {
            zip.close();
        }
        return ufp.length();
    }

    static String megabytes(long bytes) {
        return String.valueOf(Math.max(1, Math.round(bytes / 1e6)));
    }

    /**
     * Envoi à Moonraker : compressé quand c'est utile (dès 2 Mo,
     * réglage « Envoi compressé »), sinon comme avant. Le .ufp est
     * fabriqué dans {@code workDir} et effacé après l'envoi.
     */
    static Result uploadAuto(String origin, File file, File workDir,
            boolean compress, Progress progress) throws Exception {
        long size = file.length();
        if (!ufpWanted(origin, size, compress, System.currentTimeMillis())) {
            stage(progress, "Envoi à l’imprimante");
            return upload(origin, file, file.getName(), progress);
        }
        String stem = stem(file.getName());
        File ufp = new File(workDir, "envoi-" + System.nanoTime() + ".ufp");
        try {
            long zsize;
            try {
                stage(progress, "Compression du fichier");
                zsize = makeUfp(file, ufp, progress);
            } catch (Exception e) {       // place, mémoire… : envoi normal
                stage(progress, "Envoi à l’imprimante");
                return upload(origin, file, file.getName(), progress);
            }
            if (zsize > size * 0.9) {     // presque rien à gagner
                stage(progress, "Envoi à l’imprimante");
                return upload(origin, file, file.getName(), progress);
            }
            stage(progress, "Envoi compressé (" + megabytes(size) + " → "
                    + megabytes(zsize) + " Mo)");
            Result zipped = upload(origin, ufp, stem + ".ufp", progress);
            if (!zipped.ok) {
                if (zipped.httpCode <= 0) {
                    return zipped;        // imprimante injoignable
                }
                markUfpBad(origin, System.currentTimeMillis());
                stage(progress, "Envoi à l’imprimante");
                return upload(origin, file, file.getName(), progress);
            }
            Long remote = remoteSize(origin, stem + ".gcode");
            if (remote != null && remote == size) {
                zipped.remoteName = stem + ".gcode";
                zipped.compressedBytes = zsize;
                return zipped;
            }
            // pas dézippé, ou pas en entier : envoi normal
            markUfpBad(origin, System.currentTimeMillis());
            stage(progress, "Envoi à l’imprimante");
            return upload(origin, file, file.getName(), progress);
        } finally {
            if (ufp.exists() && !ufp.delete()) {
                ufp.deleteOnExit();
            }
        }
    }

    private static void stage(Progress progress, String label) {
        if (progress != null) {
            progress.onStage(label);
        }
    }

    /** Taille d'un G-code sur l'imprimante (métadonnées Moonraker). */
    static Long remoteSize(String origin, String name) {
        try {
            HttpURLConnection connection = (HttpURLConnection) new URL(
                    origin + "/server/files/metadata?filename="
                            + URLEncoder.encode(name, "UTF-8")
                                    .replace("+", "%20"))
                    .openConnection(Proxy.NO_PROXY);
            connection.setConnectTimeout(10000);
            connection.setReadTimeout(30000);
            int code = connection.getResponseCode();
            String body = readBody(connection, code);
            connection.disconnect();
            if (code < 200 || code >= 300) {
                return null;
            }
            Object parsed = MiniJson.parse(body);
            Object result = parsed instanceof Map
                    ? ((Map<?, ?>) parsed).get("result") : null;
            Object size = result instanceof Map
                    ? ((Map<?, ?>) result).get("size") : null;
            return size instanceof Number
                    ? Long.valueOf(((Number) size).longValue()) : null;
        } catch (Exception e) {
            return null;
        }
    }

    // ------------------------------------------------------------------
    // multiACE Bridge Mobile : envoi au Preflight de multiACE (boîte
    // d'arrivée « Send to multiACE »). La page web de multiACE reprend
    // le fichier et fait la préparation (couleurs, échanges) ; l'appli
    // ouvre ensuite cette page. Toujours le fichier d'origine, jamais
    // un fichier déjà préparé par multiACE (refusé : HTTP 409).

    static final String INBOX_PATH = "/multiace/api/preflight/inbox";

    static byte[] inboxHead(String boundary, String filename)
            throws Exception {
        return ("--" + boundary + "\r\n"
                + "Content-Disposition: form-data; name=\"file\"; filename=\""
                + safeFilename(filename) + "\"\r\n"
                + "Content-Type: application/octet-stream\r\n\r\n")
                .getBytes("UTF-8");
    }

    /** Message clair pour les refus de la boîte d'arrivée de multiACE. */
    static String inboxErrorFr(int code, String serverMessage) {
        if (code == 409) {
            return "multiACE refuse ce fichier : il est déjà préparé par "
                    + "multiACE. Envoie le G-code d’origine du tranchage.";
        }
        if (code == 413) {
            return "Fichier trop gros pour la boîte d’arrivée de multiACE "
                    + "(réglable dans ace.cfg : inbox_max_mb).";
        }
        if (code == 404) {
            return "La page multiACE de la U1 ne connaît pas l’envoi "
                    + "direct (« Send to multiACE ») : mets multiACE à jour.";
        }
        return errorFr(code, serverMessage);
    }

    static Result uploadToInbox(String origin, File file, Progress progress)
            throws Exception {
        Result result = new Result();
        String boundary = "----BridgeMobile"
                + Long.toHexString(System.nanoTime());
        byte[] head = inboxHead(boundary, file.getName());
        byte[] tail = multipartTail(boundary);
        long total = head.length + file.length() + tail.length;
        stage(progress, "Envoi au Preflight de multiACE");
        HttpURLConnection connection = (HttpURLConnection) new URL(
                origin + INBOX_PATH).openConnection(Proxy.NO_PROXY);
        connection.setConnectTimeout(10000);
        connection.setReadTimeout(300000);
        connection.setRequestMethod("POST");
        connection.setDoOutput(true);
        connection.setUseCaches(false);
        connection.setFixedLengthStreamingMode(total);
        connection.setRequestProperty("Content-Type",
                "multipart/form-data; boundary=" + boundary);
        OutputStream out = connection.getOutputStream();
        try {
            writeMultipartBody(out, head, tail, file, total, progress);
            out.close();
        } catch (java.io.IOException e) {
            throw new java.io.IOException(e.getMessage()
                    + " [total=" + total + " octets]", e);
        }
        int code = connection.getResponseCode();
        result.httpCode = code;
        String body = readBody(connection, code);
        connection.disconnect();
        result.serverMessage = serverMessage(body);
        result.ok = code >= 200 && code < 300;
        result.remoteName = file.getName();
        if (!result.ok) {
            result.errorFr = inboxErrorFr(code, result.serverMessage);
            result.diagnostic = diagnostic(file.getName(), file.length(),
                    code, result.serverMessage, "");
        }
        return result;
    }

    private MoonrakerUpload() {
    }

    /** Nom sûr pour l'en-tête multipart : espaces gardés. */
    static String safeFilename(String name) {
        if (name == null) {
            return "modele.gcode";
        }
        String base = name.replace('\\', '/');
        int slash = base.lastIndexOf('/');
        if (slash >= 0) {
            base = base.substring(slash + 1);
        }
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < base.length(); i++) {
            char c = base.charAt(i);
            if (c == '"' || c == '\r' || c == '\n' || c < 0x20) {
                continue;
            }
            sb.append(c);
        }
        String cleaned = sb.toString().trim();
        return cleaned.isEmpty() ? "modele.gcode" : cleaned;
    }

    static byte[] multipartHead(String boundary, String filename)
            throws Exception {
        String head = "--" + boundary + "\r\n"
                + "Content-Disposition: form-data; name=\"root\"\r\n\r\n"
                + "gcodes\r\n"
                + "--" + boundary + "\r\n"
                + "Content-Disposition: form-data; name=\"print\"\r\n\r\n"
                + "false\r\n"
                + "--" + boundary + "\r\n"
                + "Content-Disposition: form-data; name=\"file\"; filename=\""
                + safeFilename(filename) + "\"\r\n"
                + "Content-Type: application/octet-stream\r\n\r\n";
        return head.getBytes("UTF-8");
    }

    static byte[] multipartTail(String boundary) throws Exception {
        return ("\r\n--" + boundary + "--\r\n").getBytes("UTF-8");
    }

    static long totalLength(String boundary, String filename, long fileBytes)
            throws Exception {
        return multipartHead(boundary, filename).length + fileBytes
                + multipartTail(boundary).length;
    }

    /** Message serveur Moonraker : {"error":{"message":"..."}} ou texte. */
    static String serverMessage(String body) {
        if (body == null) {
            return "";
        }
        Matcher m = Pattern.compile(
                "\"message\"\\s*:\\s*\"((?:[^\"\\\\]|\\\\.)*)\"")
                .matcher(body);
        if (m.find()) {
            return m.group(1).replace("\\\"", "\"")
                    .replace("\\\\", "\\").trim();
        }
        String text = body.replaceAll("<[^>]+>", " ")
                .replaceAll("\\s+", " ").trim();
        return text.length() > 200 ? text.substring(0, 200) : text;
    }

    /** Explication simple en français selon le code HTTP. */
    static String errorFr(int code, String serverMessage) {
        String base;
        if (code == 401 || code == 403) {
            base = "Envoi refusé : l’imprimante demande une "
                    + "autorisation (HTTP " + code + ").";
        } else if (code == 404) {
            base = "Envoi refusé : service d’envoi introuvable sur "
                    + "l’imprimante (HTTP 404).";
        } else if (code == 411) {
            base = "Envoi refusé : taille du fichier non annoncée "
                    + "(HTTP 411). Réessaie avec cette version.";
        } else if (code == 413) {
            base = "Envoi refusé : fichier trop gros pour "
                    + "l’imprimante (HTTP 413).";
        } else if (code == 507) {
            base = "Envoi refusé : plus de place sur l’imprimante "
                    + "(HTTP 507). Supprime de vieux fichiers.";
        } else if (code >= 500) {
            base = "Envoi refusé : erreur de l’imprimante (HTTP "
                    + code + ").";
        } else if (code > 0) {
            base = "Envoi refusé par l’imprimante (HTTP " + code + ").";
        } else {
            base = "Envoi impossible : pas de réponse de l’imprimante.";
        }
        if (serverMessage != null && !serverMessage.isEmpty()) {
            base += " Message de l’imprimante : " + serverMessage;
        }
        return base;
    }

    /** Diagnostic copiable, sans IP ni URL. */
    static String diagnostic(String filename, long fileBytes, int code,
            String serverMessage, String exception) {
        StringBuilder sb = new StringBuilder();
        sb.append("Diagnostic envoi G-code Bridge Android 9.2\n");
        sb.append("Fichier : ").append(safeFilename(filename))
                .append(" (").append(fileBytes).append(" octets)\n");
        sb.append("HTTP : ").append(code).append('\n');
        if (serverMessage != null && !serverMessage.isEmpty()) {
            sb.append("Message serveur : ")
                    .append(stripAddresses(serverMessage)).append('\n');
        }
        if (exception != null && !exception.isEmpty()) {
            sb.append("Erreur : ").append(stripAddresses(exception))
                    .append('\n');
        }
        return sb.toString();
    }

    static String stripAddresses(String text) {
        if (text == null) {
            return "";
        }
        return text
                .replaceAll("https?://\\S+", "[adresse]")
                .replaceAll("\\b\\d{1,3}(\\.\\d{1,3}){3}(:\\d+)?\\b",
                        "[adresse]");
    }

    static Result upload(String origin, File file, Progress progress)
            throws Exception {
        return upload(origin, file, file.getName(), progress);
    }

    static Result upload(String origin, File file, String remoteName,
            Progress progress) throws Exception {
        Result result = new Result();
        result.remoteName = safeFilename(remoteName);
        String boundary = "----U1Home"
                + Long.toHexString(System.nanoTime());
        byte[] head = multipartHead(boundary, remoteName);
        byte[] tail = multipartTail(boundary);
        long total = head.length + file.length() + tail.length;
        // Direct, jamais via un proxy : l'imprimante est en local
        // ou sur Tailscale.
        HttpURLConnection connection = (HttpURLConnection) new URL(
                origin + "/server/files/upload")
                .openConnection(Proxy.NO_PROXY);
        connection.setConnectTimeout(10000);
        // Réponse seulement après réception + analyse du fichier :
        // large marge pour un G-code de plusieurs dizaines de Mo.
        connection.setReadTimeout(300000);
        connection.setRequestMethod("POST");
        connection.setDoOutput(true);
        connection.setUseCaches(false);
        // Longueur fixe : pas de chunked (cause probable du refus 9.1).
        connection.setFixedLengthStreamingMode(total);
        connection.setRequestProperty("Content-Type",
                "multipart/form-data; boundary=" + boundary);
        OutputStream out = connection.getOutputStream();
        try {
            writeMultipartBody(out, head, tail, file, total, progress);
            out.close();
        } catch (java.io.IOException e) {
            throw new java.io.IOException(e.getMessage()
                    + " [total=" + total + " octets]", e);
        }
        int code = connection.getResponseCode();
        result.httpCode = code;
        String body = readBody(connection, code);
        connection.disconnect();
        result.serverMessage = serverMessage(body);
        result.ok = code >= 200 && code < 300;
        if (!result.ok) {
            result.errorFr = errorFr(code, result.serverMessage);
            result.diagnostic = diagnostic(file.getName(), file.length(),
                    code, result.serverMessage, "");
        }
        if (progress != null && result.ok) {
            progress.onProgress(100, total, total);
        }
        return result;
    }

    /**
     * Écrit le corps multipart en streaming (jamais tout en mémoire),
     * avec progression. Séparé pour être testable hors ligne.
     */
    static long writeMultipartBody(OutputStream out, byte[] head,
            byte[] tail, File file, long total, Progress progress)
            throws Exception {
        long sent = 0;
        int lastPercent = -1;
        out.write(head);
        sent += head.length;
        InputStream in = new FileInputStream(file);
        try {
            byte[] buffer = new byte[64 * 1024];
            int read;
            while ((read = in.read(buffer)) != -1) {
                out.write(buffer, 0, read);
                sent += read;
                if (progress != null && total > 0) {
                    int percent = (int) (sent * 100 / total);
                    if (percent != lastPercent) {
                        lastPercent = percent;
                        progress.onProgress(percent, sent, total);
                    }
                }
            }
        } finally {
            in.close();
        }
        if (sent != head.length + file.length()) {
            throw new java.io.IOException(
                    "Fichier modifié pendant l’envoi (" + sent + "/"
                            + total + " octets).");
        }
        out.write(tail);
        sent += tail.length;
        out.flush();
        return sent;
    }

    private static String readBody(HttpURLConnection connection, int code) {
        try {
            InputStream in = code >= 200 && code < 300
                    ? connection.getInputStream()
                    : connection.getErrorStream();
            if (in == null) {
                return "";
            }
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buffer = new byte[8192];
            int read;
            while ((read = in.read(buffer)) != -1
                    && out.size() < 64 * 1024) {
                out.write(buffer, 0, read);
            }
            in.close();
            return out.toString("UTF-8");
        } catch (Exception e) {
            return "";
        }
    }
}
