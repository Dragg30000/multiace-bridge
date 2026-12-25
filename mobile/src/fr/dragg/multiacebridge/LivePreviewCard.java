package fr.dragg.multiacebridge;

import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Handler;
import android.os.Looper;
import android.view.View;
import android.widget.LinearLayout;
import android.widget.TextView;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;

/**
 * Vue 3D de l'impression en cours, sur l'accueil : le G-code en cours
 * est lu une fois sur la U1 (Moonraker), puis l'aperçu suit la couche
 * de l'imprimante. Couches faites en couleur, couche en cours vive, le
 * reste en hologramme. En dessous : le prochain changement de tête.
 * Glisser = tourner, pincement = zoom, double-tap = recentrer.
 * Le titre plie / déplie la vue (choix gardé).
 */
final class LivePreviewCard extends LinearLayout {

    private static final int COLOR_CARD = Color.rgb(38, 40, 44);
    private static final int COLOR_TEXT = Color.rgb(233, 234, 236);
    private static final int COLOR_MUTED = Color.rgb(154, 158, 166);
    private static final long MAX_BYTES = 200L * 1024 * 1024;
    private static final String PREFS = "live_preview";

    private final Handler handler = new Handler(Looper.getMainLooper());
    private final TextView title;
    private final LinearLayout body;
    private final GcodePreviewView previewView;
    private final TextView layerText;
    private final TextView changeText;
    private String serverUrl = "";
    private String loadedFile = "";
    private String loadingFile = "";
    private GcodePreviewLogic.Preview preview;
    private boolean expanded;
    private int generation;
    private long retryAtMillis;

    LivePreviewCard(Context context) {
        super(context);
        setOrientation(VERTICAL);
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(COLOR_CARD);
        bg.setCornerRadius(dp(16));
        setBackground(bg);
        setPadding(dp(16), dp(14), dp(16), dp(14));
        expanded = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
                .getBoolean("expanded", true);

        title = new TextView(context);
        title.setTextColor(COLOR_TEXT);
        title.setTextSize(16);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        title.setClickable(true);
        title.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                expanded = !expanded;
                SharedPreferences.Editor e = getContext()
                        .getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit();
                e.putBoolean("expanded", expanded).apply();
                applyExpanded();
            }
        });
        addView(title);

        body = new LinearLayout(context);
        body.setOrientation(VERTICAL);
        previewView = new GcodePreviewView(context);
        previewView.setLive(true);
        LayoutParams pp = new LayoutParams(LayoutParams.MATCH_PARENT,
                LayoutParams.WRAP_CONTENT);
        pp.topMargin = dp(10);
        body.addView(previewView, pp);
        layerText = new TextView(context);
        layerText.setTextColor(COLOR_TEXT);
        layerText.setTextSize(14);
        layerText.setPadding(0, dp(8), 0, 0);
        body.addView(layerText);
        changeText = new TextView(context);
        changeText.setTextColor(COLOR_MUTED);
        changeText.setTextSize(13);
        changeText.setPadding(0, dp(2), 0, 0);
        body.addView(changeText);
        TextView hint = new TextView(context);
        hint.setText(I18n.t("Glisse pour tourner, pince pour zoomer, double-tap pour recentrer."));
        hint.setTextColor(COLOR_MUTED);
        hint.setTextSize(12);
        hint.setPadding(0, dp(4), 0, 0);
        body.addView(hint);
        addView(body);
        applyExpanded();
        setVisibility(GONE);
    }

    void setServerUrl(String url) {
        String value = url == null ? "" : url;
        if (!value.equals(serverUrl)) {
            serverUrl = value;
            loadedFile = "";
            loadingFile = "";
            preview = null;
            generation++;
            previewView.setPreview(null);
        }
    }

    private void applyExpanded() {
        title.setText((expanded ? "▾  " : "▸  ") + I18n.t("Vue 3D en direct"));
        body.setVisibility(expanded ? VISIBLE : GONE);
    }

    /** Appelé à chaque état reçu (thread UI). */
    void update(PrinterStatus s) {
        boolean active = s != null && s.isActiveJob() && !s.filename.isEmpty()
                && !serverUrl.isEmpty();
        setVisibility(active ? VISIBLE : GONE);
        if (!active) {
            return;
        }
        if (!s.filename.equals(loadedFile) && !s.filename.equals(loadingFile)
                && System.currentTimeMillis() >= retryAtMillis) {
            load(s.filename);
        }
        if (preview == null || !s.filename.equals(loadedFile)) {
            layerText.setText(loadingFile.isEmpty()
                    ? I18n.t("G-code injoignable pour l’instant, nouvel essai bientôt.")
                    : I18n.t("Lecture du G-code en cours sur la U1…"));
            changeText.setText("");
            return;
        }
        if (!preview.ok) {
            layerText.setText(I18n.t("Aperçu non lisible dans ce G-code."));
            changeText.setText("");
            return;
        }
        int index = GcodePreviewLogic.liveLayerIndex(preview, s.currentLayer,
                s.totalLayer);
        if (index < 0) {
            index = 0;
        }
        if (index != previewView.layerIndex()) {
            previewView.setLayerIndex(index);
        }
        int total = s.totalLayer > 0 ? s.totalLayer : preview.layerCount();
        layerText.setText(s.currentLayer > 0
                ? I18n.t("Couche ") + s.currentLayer + " / " + total
                : I18n.t("Préparation de l’impression…"));
        int[] next = GcodePreviewLogic.nextToolChange(preview, index,
                s.activeToolhead);
        changeText.setText(changeLabel(next, index, s));
    }

    private String changeLabel(int[] next, int index, PrinterStatus s) {
        if (next == null) {
            return I18n.t("Plus de changement de tête jusqu’à la fin.");
        }
        int count = preview.layerCount();
        int total = s.totalLayer > 0 ? s.totalLayer : count;
        int layerNumber = total == count ? next[0] + 1
                : (int) Math.round(next[0] * (double) (total - 1)
                        / Math.max(1, count - 1)) + 1;
        StringBuilder sb = new StringBuilder(I18n.t("Prochain changement : "));
        sb.append("T").append(next[1] + 1).append(" · ")
                .append(I18n.t("couche ")).append(layerNumber);
        if (next[0] <= index) {
            sb.append(" · ").append(I18n.t("dans cette couche"));
        } else {
            double eta = GcodePreviewLogic.secondsUntilLayer(preview, index,
                    next[0], s.remainingSeconds());
            if (eta > 0) {
                sb.append(" · ").append(I18n.t("dans ~"))
                        .append(PrinterStatus.formatDuration(Math.max(60, eta)));
            }
        }
        return sb.toString();
    }

    private void load(final String filename) {
        loadingFile = filename;
        final int gen = ++generation;
        final String url = ServerConfig.originOf(serverUrl) + "/server/files/gcodes/"
                + Uri.encode(filename, "/");
        final File file = new File(getContext().getCacheDir(), "live_preview.gcode");
        new Thread(new Runnable() {
            @Override public void run() {
                GcodePreviewLogic.Preview result = null;
                try {
                    download(url, file);
                    InputStream in = new FileInputStream(file);
                    try {
                        result = GcodePreviewLogic.parse(in);
                    } finally {
                        in.close();
                    }
                } catch (Throwable ignored) {
                    result = null;
                } finally {
                    file.delete();
                }
                final GcodePreviewLogic.Preview parsed = result;
                handler.post(new Runnable() {
                    @Override public void run() {
                        if (gen != generation) {
                            return;
                        }
                        loadingFile = "";
                        if (parsed == null) {
                            // Échec réseau : nouvel essai dans 30 s.
                            retryAtMillis = System.currentTimeMillis() + 30000;
                            layerText.setText(I18n.t("G-code injoignable pour l’instant, nouvel essai bientôt."));
                            return;
                        }
                        loadedFile = filename;
                        preview = parsed;
                        previewView.setPreview(parsed);
                    }
                });
            }
        }, "live-preview").start();
    }

    private static void download(String url, File target) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        try {
            c.setConnectTimeout(5000);
            c.setReadTimeout(20000);
            c.setRequestProperty("User-Agent", "U1Home-Android/7.9");
            int code = c.getResponseCode();
            if (code < 200 || code >= 300) {
                throw new IllegalStateException("HTTP " + code);
            }
            InputStream in = c.getInputStream();
            OutputStream out = new FileOutputStream(target);
            try {
                byte[] buf = new byte[65536];
                long total = 0;
                int n;
                while ((n = in.read(buf)) != -1) {
                    total += n;
                    if (total > MAX_BYTES) {
                        throw new IllegalStateException("trop gros");
                    }
                    out.write(buf, 0, n);
                }
            } finally {
                out.close();
                in.close();
            }
        } finally {
            c.disconnect();
        }
    }

    private int dp(int v) {
        return Math.round(v * getResources().getDisplayMetrics().density);
    }
}
