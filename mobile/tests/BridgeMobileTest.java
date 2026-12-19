package fr.dragg.multiacebridge;

import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpHandler;
import com.sun.net.httpserver.HttpServer;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

/**
 * Tests hors ligne de multiACE Bridge Mobile : envoi compressé (.ufp)
 * vers une fausse U1 locale, envoi au Preflight de multiACE, releases
 * « mobile-v… » du dépôt de Bridge.
 */
public final class BridgeMobileTest {

    private static int checks = 0;
    private static int failures = 0;

    private static void check(boolean ok, String what) {
        checks++;
        if (!ok) {
            failures++;
            System.out.println("ÉCHEC : " + what);
        }
    }

    /** Fausse U1 : Moonraker (upload, .ufp dézippé, métadonnées) et boîte d'arrivée de multiACE. */
    static final class FakeU1 implements HttpHandler {
        final Map<String, byte[]> gcodes = new HashMap<>();
        final List<String> uploads = new ArrayList<>();
        byte[] inbox;
        String inboxName;
        boolean refuseUfp;
        boolean keepUfpZipped;
        int inboxCode = 200;

        @Override public void handle(HttpExchange ex) {
            try {
                String path = ex.getRequestURI().getPath();
                byte[] body = readAll(ex.getRequestBody());
                if (path.equals("/server/files/upload")) {
                    Part part = filePart(ex, body);
                    uploads.add(part.name);
                    if (part.name.endsWith(".ufp")) {
                        if (refuseUfp) {
                            reply(ex, 400, "{\"error\":{\"message\":\"Invalid file\"}}");
                            return;
                        }
                        String stem = part.name.substring(0, part.name.length() - 4);
                        if (keepUfpZipped) {
                            gcodes.put(stem + ".gcode", new byte[3]);
                        } else {
                            gcodes.put(stem + ".gcode", unzipModel(part.data));
                        }
                        reply(ex, 201, "{\"result\":{\"item\":{\"path\":\"" + stem + ".gcode\"}}}");
                        return;
                    }
                    gcodes.put(part.name, part.data);
                    reply(ex, 201, "{\"result\":{\"item\":{\"path\":\"" + part.name + "\"}}}");
                    return;
                }
                if (path.equals("/server/files/metadata")) {
                    String q = java.net.URLDecoder.decode(ex.getRequestURI().getRawQuery()
                            .replaceFirst("^filename=", ""), "UTF-8");
                    byte[] g = gcodes.get(q);
                    if (g == null) {
                        reply(ex, 404, "{\"error\":{\"message\":\"not found\"}}");
                        return;
                    }
                    reply(ex, 200, "{\"result\":{\"thumbnails\":[{\"size\":12}],\"size\":" + g.length
                            + ",\"filename\":\"" + q + "\"}}");
                    return;
                }
                if (path.equals("/multiace/api/preflight/inbox")) {
                    Part part = filePart(ex, body);
                    if (inboxCode != 200) {
                        reply(ex, inboxCode, "{\"detail\":\"refusé\"}");
                        return;
                    }
                    inbox = part.data;
                    inboxName = part.name;
                    reply(ex, 200, "{\"ok\":true,\"name\":\"" + part.name + "\",\"size\":" + part.data.length + "}");
                    return;
                }
                reply(ex, 404, "{}");
            } catch (Exception e) {
                try {
                    reply(ex, 500, "{\"error\":{\"message\":\"" + e + "\"}}");
                } catch (Exception ignored) {
                }
            }
        }
    }

    static final class Part {
        String name = "";
        byte[] data = new byte[0];
    }

    static Part filePart(HttpExchange ex, byte[] body) throws Exception {
        String type = ex.getRequestHeaders().getFirst("Content-Type");
        String boundary = "--" + type.substring(type.indexOf("boundary=") + 9);
        String text = new String(body, "ISO-8859-1");
        int at = text.indexOf("name=\"file\"; filename=\"");
        Part part = new Part();
        int nameStart = at + "name=\"file\"; filename=\"".length();
        part.name = new String(text.substring(nameStart, text.indexOf('"', nameStart)).getBytes("ISO-8859-1"), "UTF-8");
        int dataStart = text.indexOf("\r\n\r\n", at) + 4;
        int dataEnd = text.indexOf("\r\n" + boundary, dataStart);
        part.data = java.util.Arrays.copyOfRange(body, dataStart, dataEnd);
        return part;
    }

    static byte[] unzipModel(byte[] zip) throws Exception {
        ZipInputStream in = new ZipInputStream(new java.io.ByteArrayInputStream(zip));
        ZipEntry e;
        while ((e = in.getNextEntry()) != null) {
            if (e.getName().equals("/3D/model.gcode")) {
                return readAll(in);
            }
        }
        throw new IllegalStateException("pas de /3D/model.gcode");
    }

    static byte[] readAll(InputStream in) throws Exception {
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        byte[] b = new byte[65536];
        int n;
        while ((n = in.read(b)) != -1) {
            out.write(b, 0, n);
        }
        return out.toByteArray();
    }

    static void reply(HttpExchange ex, int code, String json) throws Exception {
        byte[] b = json.getBytes("UTF-8");
        ex.getResponseHeaders().add("Content-Type", "application/json");
        ex.sendResponseHeaders(code, b.length);
        OutputStream o = ex.getResponseBody();
        o.write(b);
        o.close();
    }

    /** G-code réaliste (lignes répétitives : se compresse comme un vrai export). */
    static File gcode(File dir, String name, int lines) throws Exception {
        File f = new File(dir, name);
        Random r = new Random(7);
        OutputStream out = new FileOutputStream(f);
        StringBuilder sb = new StringBuilder("; generated by OrcaSlicer\n");
        for (int i = 0; i < lines; i++) {
            sb.append("G1 X").append(100 + r.nextInt(100)).append('.').append(r.nextInt(1000))
                    .append(" Y").append(100 + r.nextInt(100)).append('.').append(r.nextInt(1000))
                    .append(" E").append(r.nextInt(5)).append('.').append(r.nextInt(100000)).append('\n');
            if (sb.length() > 1 << 16) {
                out.write(sb.toString().getBytes("UTF-8"));
                sb.setLength(0);
            }
        }
        out.write(sb.toString().getBytes("UTF-8"));
        out.close();
        return f;
    }

    static byte[] bytes(File f) throws Exception {
        InputStream in = new FileInputStream(f);
        try {
            return readAll(in);
        } finally {
            in.close();
        }
    }

    public static void main(String[] args) throws Exception {
        File dir = java.nio.file.Files.createTempDirectory("bridge-mobile").toFile();
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        FakeU1 u1 = new FakeU1();
        server.createContext("/", u1);
        server.start();
        String origin = "http://127.0.0.1:" + server.getAddress().getPort();
        try {
            ufp(dir, origin, u1);
            inbox(dir, origin, u1);
            releases();
            colors();
        } finally {
            server.stop(0);
        }
        System.out.println(checks + " vérifications, " + failures + " échec(s)");
        if (failures > 0) {
            System.exit(1);
        }
    }

    static void ufp(File dir, String origin, FakeU1 u1) throws Exception {
        check(MoonrakerUpload.stem("Dragon V3.gcode").equals("Dragon V3")
                && MoonrakerUpload.stem("a.GCO").equals("a") && MoonrakerUpload.stem("b.g").equals("b"),
                "stem enlève .gcode / .gco / .g");
        long now = 1000000L;
        check(!MoonrakerUpload.ufpWanted("http://x", 1 << 20, true, now), "moins de 2 Mo : envoi normal");
        check(!MoonrakerUpload.ufpWanted("http://x", 5 << 20, false, now), "réglage coupé : envoi normal");
        check(MoonrakerUpload.ufpWanted("http://x", 5 << 20, true, now), "5 Mo : envoi compressé");

        File g = gcode(dir, "Dragon V3.gcode", 160000);
        File z = new File(dir, "t.ufp");
        long zs = MoonrakerUpload.makeUfp(g, z, null);
        check(zs < g.length() / 2, "le .ufp est au moins 2 fois plus petit (" + g.length() + " → " + zs + ")");
        check(java.util.Arrays.equals(unzipModel(bytes(z)), bytes(g)), "le .ufp contient exactement le G-code, sous /3D/model.gcode");

        final List<String> stages = new ArrayList<>();
        final int[] last = {-1};
        MoonrakerUpload.Progress p = new MoonrakerUpload.Progress() {
            @Override public void onProgress(int percent, long sent, long total) {
                last[0] = percent;
            }

            @Override public void onStage(String label) {
                stages.add(label);
            }
        };
        MoonrakerUpload.Result r = MoonrakerUpload.uploadAuto(origin, g, dir, true, p);
        check(r.ok && r.compressedBytes > 0 && r.compressedBytes < g.length() / 2,
                "envoi compressé réussi (" + r.compressedBytes + " octets envoyés)");
        check(u1.uploads.size() == 1 && u1.uploads.get(0).equals("Dragon V3.ufp"), "un seul envoi, le .ufp : " + u1.uploads);
        check(java.util.Arrays.equals(u1.gcodes.get("Dragon V3.gcode"), bytes(g)), "sur la U1 : exactement le même G-code");
        check(r.remoteName.equals("Dragon V3.gcode"), "nom à lancer : " + r.remoteName);
        check(stages.size() == 2 && stages.get(0).equals("Compression du fichier")
                && stages.get(1).startsWith("Envoi compressé (") && stages.get(1).endsWith(" Mo)"),
                "étapes affichées : " + stages);
        check(last[0] == 100, "avancement jusqu'à 100 %");
        File[] left = dir.listFiles((d, n) -> n.endsWith(".ufp") && !n.equals("t.ufp"));
        check(left != null && left.length == 0, "le .ufp de travail est effacé après l'envoi");

        // la U1 refuse le .ufp : envoi normal tout de suite, puis normal pendant 1 h
        u1.uploads.clear();
        u1.gcodes.clear();
        u1.refuseUfp = true;
        MoonrakerUpload.Result r2 = MoonrakerUpload.uploadAuto(origin.replace("127.0.0.1", "localhost"), g, dir, true, null);
        check(r2.ok && r2.compressedBytes == 0 && u1.uploads.equals(java.util.Arrays.asList("Dragon V3.ufp", "Dragon V3.gcode"))
                && java.util.Arrays.equals(u1.gcodes.get("Dragon V3.gcode"), bytes(g)),
                "U1 qui refuse le .ufp : fichier normal envoyé aussitôt " + u1.uploads);
        check(!MoonrakerUpload.ufpWanted(origin.replace("127.0.0.1", "localhost"), g.length(), true, System.currentTimeMillis()),
                "ensuite, envoi normal vers cette U1 pendant 1 h");
        check(MoonrakerUpload.ufpWanted(origin.replace("127.0.0.1", "localhost"), g.length(), true,
                System.currentTimeMillis() + MoonrakerUpload.UFP_BAD_MS + 1), "… et compressé de nouveau après 1 h");
        u1.refuseUfp = false;

        // .ufp accepté mais pas dézippé (ou pas en entier) : envoi normal
        u1.uploads.clear();
        u1.gcodes.clear();
        u1.keepUfpZipped = true;
        MoonrakerUpload.Result r3 = MoonrakerUpload.uploadAuto(origin, g, dir, true, null);
        check(r3.ok && r3.compressedBytes == 0 && java.util.Arrays.equals(u1.gcodes.get("Dragon V3.gcode"), bytes(g))
                && u1.uploads.equals(java.util.Arrays.asList("Dragon V3.ufp", "Dragon V3.gcode")),
                "taille différente après dézippage : fichier normal renvoyé " + u1.uploads);
        u1.keepUfpZipped = false;

        // petit fichier : envoi normal
        u1.uploads.clear();
        File small = gcode(dir, "Petit.gcode", 1000);
        MoonrakerUpload.Result r4 = MoonrakerUpload.uploadAuto(origin, small, dir, true, null);
        check(r4.ok && u1.uploads.equals(java.util.Arrays.asList("Petit.gcode")) && r4.remoteName.equals("Petit.gcode"),
                "petit fichier : envoi normal " + u1.uploads);
        // réglage coupé
        u1.uploads.clear();
        MoonrakerUpload.Result r5 = MoonrakerUpload.uploadAuto(origin, g, dir, false, null);
        check(r5.ok && u1.uploads.equals(java.util.Arrays.asList("Dragon V3.gcode")), "réglage coupé : envoi normal " + u1.uploads);
        // U1 injoignable : une seule tentative, erreur remontée, pas de « mauvais .ufp » retenu
        boolean threw = false;
        try {
            MoonrakerUpload.uploadAuto("http://127.0.0.1:9", g, dir, true, null);
        } catch (Exception e) {
            threw = true;
        }
        check(threw && MoonrakerUpload.ufpWanted("http://127.0.0.1:9", g.length(), true, System.currentTimeMillis()),
                "U1 injoignable : erreur, et l'envoi compressé reste permis vers elle");
    }

    static void inbox(File dir, String origin, FakeU1 u1) throws Exception {
        File g = gcode(dir, "Pièce 4 couleurs.gcode", 2000);
        MoonrakerUpload.Result r = MoonrakerUpload.uploadToInbox(origin, g, null);
        check(r.ok && "Pièce 4 couleurs.gcode".equals(u1.inboxName) && java.util.Arrays.equals(u1.inbox, bytes(g)),
                "Preflight de multiACE : le G-code d'origine arrive tel quel dans la boîte d'arrivée (" + u1.inboxName + ")");
        u1.inboxCode = 409;
        MoonrakerUpload.Result r2 = MoonrakerUpload.uploadToInbox(origin, g, null);
        check(!r2.ok && r2.errorFr.contains("déjà préparé par multiACE"), "fichier déjà préparé : " + r2.errorFr);
        u1.inboxCode = 413;
        MoonrakerUpload.Result r3 = MoonrakerUpload.uploadToInbox(origin, g, null);
        check(!r3.ok && r3.errorFr.contains("inbox_max_mb"), "trop gros : " + r3.errorFr);
        u1.inboxCode = 404;
        MoonrakerUpload.Result r4 = MoonrakerUpload.uploadToInbox(origin, g, null);
        check(!r4.ok && r4.errorFr.contains("mets multiACE à jour"), "multiACE trop ancien : " + r4.errorFr);
        u1.inboxCode = 200;
    }

    static void releases() {
        String json = "["
                + rel("v0.70.4", "multiace_bridge_any.py", false, false) + ","
                + rel("mobile-v1.0.0", "multiACE-Bridge-Mobile-1.0.0.apk", false, false) + ","
                + rel("mobile-v1.2.0", "multiACE-Bridge-Mobile-1.2.0.apk", false, true) + ","
                + rel("mobile-v1.1.0", "multiACE-Bridge-Mobile-1.1.0.apk", false, false) + ","
                + rel("mobile-v1.3.0", "multiACE-Bridge-Mobile-1.3.0.apk", true, false) + ","
                + rel("v0.71.0", "multiace_bridge_any.py", false, false) + "]";
        AppUpdateLogic.Release r = AppUpdateLogic.parseLatestMobile(json);
        check(r != null && r.tag.equals("mobile-v1.1.0"), "dernière release de l'appli (ni brouillon ni pré-version) : "
                + (r == null ? null : r.tag));
        check(r != null && r.versionLabel().equals("1.1.0") && r.apkName.equals("multiACE-Bridge-Mobile-1.1.0.apk")
                && r.apkUrl.startsWith("https://github.com/Dragg30000/"), "version 1.1.0 et son APK");
        check(AppUpdateLogic.isNewer("mobile-v1.1.0", "1.0.0") && !AppUpdateLogic.isNewer("mobile-v1.0.0", "1.0.0"),
                "comparaison « mobile-v1.1.0 » / « 1.0.0 »");
        check(AppUpdateLogic.parseLatestMobile("[" + rel("v0.70.4", "x.py", false, false) + "]") == null,
                "seulement des releases du plugin : rien à proposer");
        check(AppUpdateLogic.parseLatestMobile("{\"message\":\"Not Found\"}") == null, "réponse inattendue : rien");
        // versions d'essai : pré-versions « mobile-v1.0.2.N » acceptées par une appli d'essai seulement
        String essais = "[" + rel("mobile-v1.0.2.4", "multiACE-Bridge-Mobile-1.0.2.4.apk", false, true) + ","
                + rel("mobile-v1.0.2.6", "multiACE-Bridge-Mobile-1.0.2.6.apk", false, true) + ","
                + rel("mobile-v1.0.2.5", "multiACE-Bridge-Mobile-1.0.2.5.apk", false, true) + ","
                + rel("v0.70.4", "multiace_bridge_any.py", false, false) + "]";
        check(AppUpdateLogic.isTestBuild("1.0.2.5") && !AppUpdateLogic.isTestBuild("1.0.2") && !AppUpdateLogic.isTestBuild("x"),
                "version d'essai = 4 parties");
        AppUpdateLogic.Release e = AppUpdateLogic.parseLatestMobile(essais, true);
        check(e != null && e.tag.equals("mobile-v1.0.2.6") && AppUpdateLogic.isNewer(e.tag, "1.0.2.5")
                && !AppUpdateLogic.isNewer(e.tag, "1.0.2.6"), "appli d'essai : dernière pré-version proposée");
        check(AppUpdateLogic.parseLatestMobile(essais, false) == null, "vraie version : les pré-versions d'essai sont ignorées");
        // 1.1 : nouveaux tags « android-v… », les anciens « mobile-v… » restent lus
        String mixte = "[" + rel("mobile-v1.0.2.6", "multiACE-Bridge-Mobile-1.0.2.6.apk", false, true) + ","
                + rel("android-v1.1.0.7", "multiACE-Bridge-Android-1.1.0.7.apk", false, true) + ","
                + rel("v0.71.0", "multiace_bridge_any.py", false, false) + "]";
        AppUpdateLogic.Release m = AppUpdateLogic.parseLatestMobile(mixte, true);
        check(m != null && m.tag.equals("android-v1.1.0.7") && m.versionLabel().equals("1.1.0.7")
                && AppUpdateLogic.isNewer(m.tag, "1.0.2.6"), "« android-v1.1.0.7 » remplace l'essai 1.0.2.6");
        check(AppUpdateLogic.stripAppPrefix("v0.71.0") == null, "un tag du plugin n'est jamais une version de l'appli");
        check(!AppUpdateLogic.isNewer("mobile-v1.0.2", "1.0.2.6") && AppUpdateLogic.isNewer("mobile-v1.1.0", "1.0.2.6"),
                "une vraie 1.0.2 ne remplace pas l'essai 1.0.2.6 ; une 1.1.0, si");
        check(AppUpdateLogic.LATEST_RELEASE_URL.equals(
                "https://api.github.com/repos/Dragg30000/multiace-bridge/releases?per_page=30"), "adresse des releases");
    }

    /** Noms de couleur : même calcul que multiACE Bridge ; la palette du choix de couleur porte ces noms. */
    static void colors() {
        String[][] bridge = {{"#FB8C00", "Orange"}, {"#C8A2F0", "Lavande"}, {"#3A3D42", "Gris foncé"},
                {"#E53935", "Rouge"}, {"#6D4C41", "Marron"}, {"#1E88E5", "Bleu"}, {"#FFFFFF", "Blanc"},
                {"#000000", "Noir"}, {"#22B3A5", "Turquoise"}, {"#FDD835", "Jaune"}};
        for (String[] c : bridge) {
            check(BridgeColors.name(c[0]).equals(c[1]), c[0] + " → " + BridgeColors.name(c[0]) + " (attendu " + c[1] + ")");
        }
        check(BridgeColors.name("").isEmpty() && BridgeColors.name("rouge").isEmpty() && BridgeColors.name(null).isEmpty(),
                "couleur illisible : pas de nom");
        int named = 0;
        for (String[] choice : AcePhotoLogic.COLOR_CHOICES) {
            if (choice[0].equals("Transparent") || choice[0].equals("Argent")) {
                continue;
            }
            check(BridgeColors.name(choice[1]).equals(choice[0]),
                    "palette : " + choice[0] + " " + choice[1] + " porte le nom de Bridge (" + BridgeColors.name(choice[1]) + ")");
            named++;
        }
        check(named >= 27 && AcePhotoLogic.COLOR_CHOICES.length >= 29, "palette de " + AcePhotoLogic.COLOR_CHOICES.length + " couleurs");
        check(BridgeColors.remainingFraction(Double.NaN) == 1f && BridgeColors.remainingFraction(50) == 0.5f
                && BridgeColors.remainingFraction(0) > 0f && BridgeColors.remainingFraction(150) == 1f,
                "part colorée de l'anneau selon le reste");
    }

    static String rel(String tag, String asset, boolean draft, boolean pre) {
        return "{\"tag_name\":\"" + tag + "\",\"name\":\"" + tag + "\",\"body\":\"notes\","
                + "\"html_url\":\"https://github.com/Dragg30000/multiace-bridge/releases/tag/" + tag + "\","
                + "\"draft\":" + draft + ",\"prerelease\":" + pre + ",\"assets\":[{\"name\":\"" + asset
                + "\",\"size\":123,\"browser_download_url\":\"https://github.com/Dragg30000/multiace-bridge/releases/download/"
                + tag + "/" + asset + "\"}]}";
    }
}
