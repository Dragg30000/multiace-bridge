package fr.dragg.multiacebridge;

import android.app.AlertDialog;
import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.TextView;
import android.widget.Toast;

import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.HashMap;
import java.util.Map;

/**
 * Appli Android 1.1 : « Caméra en grand », comme la fenêtre de Bridge 0.66 :
 * la caméra de la U1 (image rafraîchie toutes les 0,7 s), les températures,
 * la lumière, le capot (mode, extraction, ventilateur intérieur, arrêt), les
 * réglages en direct (vitesse, débit, ventilateur de pièce), le babystep Z
 * par pas de 0,05 mm et pause / reprise / arrêt. Les commandes passent par
 * multiACE 1.90+ (/multiace/api/print-control), comme Bridge.
 */
final class BigCamView extends ScrollView {

    private static final int COLOR_BG = Color.rgb(28, 29, 32);
    private static final int COLOR_CARD = Color.rgb(38, 40, 44);
    private static final int COLOR_TEXT = Color.rgb(233, 234, 236);
    private static final int COLOR_MUTED = Color.rgb(154, 158, 166);
    private static final int TEAL = Color.rgb(34, 179, 165);
    private static final int AMBER = Color.rgb(240, 167, 60);
    private static final int RED = Color.rgb(232, 105, 94);

    private final Handler handler = new Handler(Looper.getMainLooper());
    private final ImageView image;
    private final TextView camError;
    private final TextView chip;
    private final TextView temps;
    private final Button light;
    private final LinearLayout enclosureCard;
    private final TextView enclosureMode;
    private final TextView enclosureHint;
    private final Button enclosureOff;
    private final LinearLayout liveCard;
    private final TextView noControl;
    private final TextView zText;
    private final Button pauseBtn;
    private final Button cancelBtn;
    private final LinearLayout controls;
    private final Map<String, SeekBar> sliders = new HashMap<>();
    private final Map<String, TextView> values = new HashMap<>();
    private final Map<String, double[]> ranges = new HashMap<>();
    private final Map<String, Long> busyUntil = new HashMap<>();
    private String serverUrl;
    private BigCamLogic.Control control;
    private BigCamLogic.Limits limits;
    private long limitsAt;
    private double z;
    private boolean running;
    private boolean shotInFlight;
    private long cancelArmedUntil;
    private int generation;
    private Bitmap lastBitmap;
    // Plein écran paysage (comme la fenêtre caméra de Bridge).
    private BigCamFullscreen fullscreen;
    private PrinterStatus lastProgress;
    private String metadataFile;
    private double metadataEstimate = -1;
    private boolean progressInFlight;
    private LinearLayout controlsParent;
    /** Appelé à la fermeture du plein écran (retour à l'écran d'où il a été ouvert). */
    Runnable onFullscreenClosed;
    private int controlsIndex;
    private String lastAceJson;
    private long aceAt;

    private final Runnable shotTick = new Runnable() {
        @Override public void run() {
            if (running) {
                nextShot();
                handler.postDelayed(this, 700);
            }
        }
    };

    private final Runnable dataTick = new Runnable() {
        @Override public void run() {
            if (running) {
                fetchControl();
                if (fullscreen != null && fullscreen.isOpen()) {
                    fetchProgress();
                }
                handler.postDelayed(this, 2000);
            }
        }
    };

    BigCamView(Context context) {
        super(context);
        setFillViewport(true);
        setBackgroundColor(COLOR_BG);
        LinearLayout content = new LinearLayout(context);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(dp(12), dp(10), dp(12), dp(24));
        addView(content, new LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT));

        LinearLayout head = new LinearLayout(context);
        head.setGravity(Gravity.CENTER_VERTICAL);
        TextView title = new TextView(context);
        title.setText(I18n.t("Caméra de la U1"));
        title.setTextColor(COLOR_TEXT);
        title.setTextSize(20);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        head.addView(title, new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f));
        chip = new TextView(context);
        chip.setTextSize(12);
        chip.setPadding(dp(10), dp(4), dp(10), dp(4));
        head.addView(chip);
        content.addView(head);

        image = new ImageView(context);
        image.setAdjustViewBounds(true);
        image.setScaleType(ImageView.ScaleType.FIT_CENTER);
        image.setBackgroundColor(Color.BLACK);
        image.setMinimumHeight(dp(200));
        LinearLayout.LayoutParams ip = new LinearLayout.LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT);
        ip.topMargin = dp(8);
        content.addView(image, ip);
        camError = small("", AMBER);
        content.addView(camError);

        // Plein écran paysage, infos par-dessus, ✕ pour revenir.
        Button full = button(I18n.t("⛶ Plein écran (paysage)"), true);
        content.addView(full, fullWidth(8));
        OnClickListener openFull = new OnClickListener() {
            @Override public void onClick(View v) { openFullscreen(); }
        };
        full.setOnClickListener(openFull);
        image.setOnClickListener(openFull);

        temps = small("", COLOR_MUTED);
        temps.setTextSize(13);
        content.addView(temps);

        Button toggle = button(I18n.t("Masquer les commandes"), false);
        content.addView(toggle, fullWidth(8));

        controls = new LinearLayout(context);
        controls.setOrientation(LinearLayout.VERTICAL);
        content.addView(controls);
        toggle.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                boolean show = controls.getVisibility() != VISIBLE;
                controls.setVisibility(show ? VISIBLE : GONE);
                ((Button) v).setText(show ? I18n.t("Masquer les commandes") : I18n.t("Commandes"));
            }
        });

        // impression
        LinearLayout printRow = new LinearLayout(context);
        pauseBtn = button(I18n.t("Pause"), false);
        cancelBtn = button(I18n.t("Arrêter"), false);
        printRow.addView(pauseBtn, new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f));
        LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f);
        cp.leftMargin = dp(8);
        printRow.addView(cancelBtn, cp);
        controls.addView(printRow, fullWidth(10));
        pauseBtn.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                boolean paused = control != null && "paused".equals(control.state);
                printControl(paused ? "resume" : "pause");
            }
        });
        cancelBtn.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) { onCancel(); }
        });

        light = button(I18n.t("Lumière éteinte"), false);
        controls.addView(light, fullWidth(8));
        light.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                if (control != null && !Double.isNaN(control.light)) {
                    send("light", control.light > 0 ? 0 : 100);
                }
            }
        });

        noControl = small(I18n.t("Ces réglages demandent multiACE 1.90 ou plus récent sur la U1 : ici, la caméra et l’avancement seulement."), COLOR_MUTED);
        noControl.setVisibility(GONE);
        controls.addView(noControl);

        enclosureCard = card();
        enclosureCard.addView(sectionTitle(I18n.t("Capot")));
        enclosureMode = small("", TEAL);
        enclosureCard.addView(enclosureMode);
        slider(enclosureCard, "exhaust", I18n.t("Extraction"), 0, 100);
        slider(enclosureCard, "inner", I18n.t("Ventilateur intérieur"), 0, 100);
        enclosureHint = small("", AMBER);
        enclosureCard.addView(enclosureHint);
        enclosureOff = button(I18n.t("Arrêter le capot"), false);
        enclosureCard.addView(enclosureOff, fullWidth(8));
        enclosureOff.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) { send("enclosure_off", 0); }
        });
        enclosureCard.setVisibility(GONE);
        controls.addView(enclosureCard, fullWidth(10));

        liveCard = card();
        liveCard.addView(sectionTitle(I18n.t("Réglages en direct")));
        slider(liveCard, "speed", I18n.t("Vitesse"), 10, 300);
        slider(liveCard, "flow", I18n.t("Débit"), 50, 150);
        slider(liveCard, "fan", I18n.t("Ventilateur de pièce"), 0, 100);
        liveCard.addView(sectionTitle("Babystep Z"));
        LinearLayout zRow = new LinearLayout(context);
        zRow.setGravity(Gravity.CENTER_VERTICAL);
        Button down = button(I18n.t("− 0,05 mm\nbuse plus bas"), false);
        Button up = button(I18n.t("+ 0,05 mm\nbuse plus haut"), false);
        zText = new TextView(context);
        zText.setTextColor(COLOR_TEXT);
        zText.setTextSize(15);
        zText.setGravity(Gravity.CENTER);
        zRow.addView(down, new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f));
        zRow.addView(zText, new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f));
        zRow.addView(up, new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f));
        liveCard.addView(zRow);
        liveCard.addView(small(I18n.t("Pas de 0,05 mm, ±0,5 mm au plus par impression (limite de multiACE)."), COLOR_MUTED));
        down.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) { send("babystep", -BigCamLogic.BABYSTEP); }
        });
        up.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) { send("babystep", BigCamLogic.BABYSTEP); }
        });
        liveCard.setVisibility(GONE);
        controls.addView(liveCard, fullWidth(10));
        render();
    }

    void setServerUrl(String url) {
        if (url == null ? serverUrl != null : !url.equals(serverUrl)) {
            serverUrl = url;
            control = null;
            limits = null;
            generation++;
            image.setImageDrawable(null);
            render();
        }
    }

    void start() {
        if (!running) {
            running = true;
            handler.post(shotTick);
            handler.post(dataTick);
        }
    }

    /** Bouton ↻ : image et données relues tout de suite. */
    void refresh() {
        stop();
        start();
    }

    void stop() {
        running = false;
        handler.removeCallbacks(shotTick);
        handler.removeCallbacks(dataTick);
    }

    private String api(String path) {
        return ServerConfig.originOf(serverUrl) + "/multiace/api" + path;
    }

    private void nextShot() {
        final String url = serverUrl;
        if (url == null || shotInFlight) {
            return;
        }
        shotInFlight = true;
        final int gen = generation;
        new Thread(new Runnable() {
            @Override public void run() {
                Bitmap bmp = null;
                try {
                    HttpURLConnection c = (HttpURLConnection) new URL(ServerConfig.snapshotUrl(url)).openConnection();
                    c.setConnectTimeout(3000);
                    c.setReadTimeout(5000);
                    c.setUseCaches(false);
                    try {
                        if (c.getResponseCode() == 200) {
                            InputStream in = c.getInputStream();
                            bmp = BitmapFactory.decodeStream(in);
                            in.close();
                        }
                    } finally {
                        c.disconnect();
                    }
                } catch (Exception ignored) {
                    bmp = null;
                }
                final Bitmap result = bmp;
                handler.post(new Runnable() {
                    @Override public void run() {
                        shotInFlight = false;
                        if (gen != generation) {
                            return;
                        }
                        if (result != null) {
                            lastBitmap = result;
                            image.setImageBitmap(result);
                            camError.setText("");
                            if (fullscreen != null) {
                                fullscreen.setImage(result);
                            }
                        } else {
                            camError.setText(I18n.t("Caméra indisponible pour le moment. Nouvel essai automatique."));
                            if (fullscreen != null) {
                                fullscreen.setCameraError(I18n.t("Caméra indisponible pour le moment. Nouvel essai automatique."));
                            }
                        }
                    }
                });
            }
        }, "bigcam-shot").start();
    }

    private void fetchControl() {
        final String url = serverUrl;
        if (url == null) {
            return;
        }
        final int gen = generation;
        final boolean wantLimits = limits == null || System.currentTimeMillis() - limitsAt > 20000;
        new Thread(new Runnable() {
            @Override public void run() {
                BigCamLogic.Control c = null;
                BigCamLogic.Limits l = null;
                boolean missing = false;
                try {
                    c = BigCamLogic.parseControl(SpoolsView.httpGet(api("/print-control")));
                    if (wantLimits && c.ok) {
                        try {
                            l = BigCamLogic.parseLimits(SpoolsView.httpGet(api("/print-control/limits")));
                        } catch (Exception ignored) {
                            l = null;
                        }
                    }
                } catch (Exception e) {
                    missing = String.valueOf(e.getMessage()).contains("404")
                            || String.valueOf(e.getMessage()).contains("405");
                }
                final BigCamLogic.Control rc = c;
                final BigCamLogic.Limits rl = l;
                final boolean nopc = missing;
                handler.post(new Runnable() {
                    @Override public void run() {
                        if (gen != generation) {
                            return;
                        }
                        control = rc != null && rc.ok ? rc : null;
                        if (rl != null) {
                            limits = rl;
                            limitsAt = System.currentTimeMillis();
                            if (!Double.isNaN(rl.babystepUsed)) {
                                z = rl.babystepUsed;
                            }
                        }
                        noControl.setVisibility(nopc ? VISIBLE : GONE);
                        render();
                    }
                });
            }
        }, "bigcam-data").start();
    }

    private void render() {
        BigCamLogic.Control c = control;
        boolean printing = c != null && c.printing();
        if (c == null) {
            chip.setText(serverUrl == null ? I18n.t("Pas d'imprimante") : I18n.t("Connexion à la U1…"));
            chip.setBackground(rounded(COLOR_CARD, 10));
            chip.setTextColor(COLOR_MUTED);
        } else if (printing) {
            boolean paused = "paused".equals(c.state);
            chip.setText(paused ? I18n.t("En pause") : I18n.t("Impression en cours"));
            chip.setBackground(rounded(paused ? AMBER : TEAL, 10));
            chip.setTextColor(Color.rgb(6, 32, 29));
        } else {
            chip.setText(I18n.t("Pas d’impression en cours."));
            chip.setBackground(rounded(COLOR_CARD, 10));
            chip.setTextColor(COLOR_MUTED);
        }
        temps.setText(c == null ? "" : BigCamLogic.temps(c, lastProgress == null ? -1 : lastProgress.activeToolhead));
        pauseBtn.setEnabled(printing);
        cancelBtn.setEnabled(printing);
        pauseBtn.setText(c != null && "paused".equals(c.state) ? I18n.t("Reprendre") : I18n.t("Pause"));
        cancelBtn.setText(cancelArmedUntil > System.currentTimeMillis() ? I18n.t("Confirmer l'arrêt") : I18n.t("Arrêter"));

        boolean hasLight = c != null && !Double.isNaN(c.light);
        light.setVisibility(hasLight ? VISIBLE : GONE);
        if (hasLight) {
            light.setText(c.light > 0 ? I18n.t("💡 Lumière allumée") : I18n.t("Lumière éteinte"));
            light.setEnabled(!c.lightLocked() && !busy("light"));
            if (c.lightLocked()) {
                light.setText(I18n.t("💡 Lumière allumée (la détection IA de la U1 a besoin de la caméra)"));
            }
        }
        enclosureCard.setVisibility(c != null && c.enclosure ? VISIBLE : GONE);
        if (c != null && c.enclosure) {
            enclosureMode.setText(BigCamLogic.modeText(c));
            setSlider("exhaust", c.exhaust, c.enclosureLocked());
            setSlider("inner", c.inner, c.enclosureLocked());
            String h = c.enclosureLocked()
                    ? I18n.t("Le capot tourne dans un mode et règle ses ventilateurs lui-même : arrête-le d’abord.")
                    : printing && c.enclosureMode > 0
                            ? I18n.t("Pendant l’impression, le mode du capot peut reprendre la main sur l’extraction.") : "";
            enclosureHint.setText(h);
            enclosureHint.setVisibility(h.isEmpty() ? GONE : VISIBLE);
            enclosureOff.setEnabled(!busy("enclosure_off")
                    && !((Double.isNaN(c.exhaust) || c.exhaust == 0) && (Double.isNaN(c.inner) || c.inner == 0)
                            && c.enclosureMode <= 0));
        }
        liveCard.setVisibility(c != null ? VISIBLE : GONE);
        if (c != null) {
            if (limits != null) {
                ranges.put("speed", limits.speed);
                ranges.put("flow", limits.flow);
                ranges.put("fan", limits.fan);
            }
            setSlider("speed", c.speed, false);
            setSlider("flow", c.flow, false);
            setSlider("fan", c.fan, false);
            zText.setText(I18n.t("décalage total\n") + BigCamLogic.zText(z));
        }
        renderFullscreen();
    }

    private void renderFullscreen() {
        if (fullscreen == null || !fullscreen.isOpen()) {
            return;
        }
        BigCamLogic.Control c = control;
        boolean printing = c != null && c.printing();
        boolean paused = c != null && "paused".equals(c.state);
        boolean hasLight = c != null && !Double.isNaN(c.light);
        fullscreen.setControl(chip.getText().toString(), paused ? AMBER : TEAL, printing,
                c == null ? "" : BigCamLogic.temps(c, lastProgress == null ? -1 : lastProgress.activeToolhead),
                hasLight, hasLight && c.light > 0,
                hasLight && !c.lightLocked() && !busy("light"));
        fullscreen.setProgress(lastProgress);
    }

    /** Ouvre la caméra en plein écran paysage. */
    void openFullscreen() {
        if (!(getContext() instanceof android.app.Activity)) {
            return;
        }
        if (fullscreen == null) {
            fullscreen = new BigCamFullscreen((android.app.Activity) getContext(),
                    new BigCamFullscreen.Listener() {
                        @Override public void onLightToggle() {
                            if (control != null && !Double.isNaN(control.light)
                                    && !control.lightLocked() && !busy("light")) {
                                send("light", control.light > 0 ? 0 : 100);
                            }
                        }
                        @Override public void onClosed(View panel) {
                            // Commandes rendues à la caméra en grand, à leur place.
                            if (panel != null && panel.getParent() == null && controlsParent != null) {
                                controlsParent.addView(panel, Math.min(controlsIndex, controlsParent.getChildCount()));
                            }
                            if (onFullscreenClosed != null) {
                                onFullscreenClosed.run();
                            }
                        }
                    });
        }
        // Commandes de la caméra en grand prêtées au panneau de droite.
        controlsParent = (LinearLayout) controls.getParent();
        View panel = null;
        if (controlsParent != null) {
            controlsIndex = controlsParent.indexOfChild(controls);
            controlsParent.removeView(controls);
            controls.setVisibility(VISIBLE);
            panel = controls;
        }
        fullscreen.open(lastBitmap, panel);
        renderFullscreen();
        fetchProgress();
    }

    /** Retour Android : ferme le plein écran s'il est ouvert. */
    boolean closeFullscreen() {
        return fullscreen != null && fullscreen.close();
    }

    /**
     * Avancement pour le plein écran (Moonraker, comme l'Accueil) :
     * progression, couches, restant ancré sur l'estimation du slicer
     * (métadonnées lues une fois par fichier).
     */
    private void fetchProgress() {
        final String url = serverUrl;
        if (url == null || progressInFlight) {
            return;
        }
        progressInFlight = true;
        final int gen = generation;
        final PrinterStatus previous = lastProgress;
        final String knownFile = metadataFile;
        final double knownEstimate = metadataEstimate;
        final String knownAce = lastAceJson;
        final long knownAceAt = aceAt;
        new Thread(new Runnable() {
            @Override public void run() {
                PrinterStatus st = null;
                String aceJson = knownAce;
                long aceFetchedAt = knownAceAt;
                String file = knownFile;
                double estimate = knownEstimate;
                try {
                    st = PrinterStatus.fromMoonrakerJson(SpoolsView.httpGet(
                            ServerConfig.originOf(url) + "/printer/objects/query?"
                                    + "print_stats=state,filename,print_duration,total_duration,info"
                                    + "&display_status=progress&virtual_sdcard=progress"
                                    + "&toolhead=extruder"
                                    + "&extruder=temperature,target&extruder1=temperature,target"
                                    + "&extruder2=temperature,target&extruder3=temperature,target"
                                    + "&print_task_config=filament_exist,filament_type,filament_sub_type,"
                                    + "filament_vendor,filament_color_rgba,filament_official"));
                    long now = System.currentTimeMillis();
                    // État multiACE (têtes, MMU, grammes) relu toutes les 5 s.
                    if (aceJson == null || now - aceFetchedAt >= 5000) {
                        try {
                            String fresh = SpoolsView.httpGet(AceStateParser.cacheBusted(
                                    ServerConfig.multiaceStateUrl(url), now));
                            if (AceStateParser.parse(fresh).hasData()) {
                                aceJson = fresh;
                            }
                        } catch (Exception ignored) {
                            // Pas de multiACE : cartes depuis l'écran de la U1 seul.
                        }
                        aceFetchedAt = now;
                    }
                    if (aceJson != null) {
                        st.mergeAceStateJson(aceJson);
                    }
                    st.receivedAtMillis = now;
                    if (st.isActiveJob() && !st.filename.isEmpty()) {
                        if (!st.filename.equals(file)) {
                            file = st.filename;
                            try {
                                estimate = PrinterStatus.parseEstimatedTimeJson(SpoolsView.httpGet(
                                        ServerConfig.fileMetadataUrl(url, st.filename)));
                            } catch (Exception ignored) {
                                estimate = -1;
                            }
                        }
                        st.estimatedTimeSeconds = estimate;
                    }
                    st.anchorRemainingFrom(previous, now);
                } catch (Exception ignored) {
                    st = null;
                }
                final PrinterStatus result = st;
                final String rf = file;
                final double re = estimate;
                final String ra = aceJson;
                final long raAt = aceFetchedAt;
                final AceStateParser.State aceState = aceJson == null ? null : AceStateParser.parse(aceJson);
                final java.util.List<BigCamLogic.HeadCard> cards = BigCamLogic.headCards(st, aceState);
                handler.post(new Runnable() {
                    @Override public void run() {
                        progressInFlight = false;
                        if (gen != generation) {
                            return;
                        }
                        if (result != null) {
                            lastProgress = result;
                            metadataFile = rf;
                            metadataEstimate = re;
                        }
                        lastAceJson = ra;
                        aceAt = raAt;
                        if (fullscreen != null) {
                            fullscreen.setHeads(cards);
                        }
                        renderFullscreen();
                    }
                });
            }
        }, "bigcam-progress").start();
    }

    private boolean busy(String verb) {
        Long t = busyUntil.get(verb);
        return t != null && t > System.currentTimeMillis();
    }

    private void slider(LinearLayout parent, final String verb, String label, double min, double max) {
        ranges.put(verb, new double[]{min, max});
        LinearLayout row = new LinearLayout(getContext());
        row.setGravity(Gravity.CENTER_VERTICAL);
        TextView l = small(label, COLOR_TEXT);
        row.addView(l, new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f));
        TextView v = small("–", TEAL);
        v.setTypeface(Typeface.DEFAULT_BOLD);
        row.addView(v);
        values.put(verb, v);
        parent.addView(row, fullWidth(8));
        final SeekBar bar = new SeekBar(getContext());
        bar.setMax(1000);
        sliders.put(verb, bar);
        bar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(SeekBar s, int p, boolean fromUser) {
                if (fromUser) {
                    values.get(verb).setText(BigCamLogic.pct(valueOf(verb, p)));
                }
            }
            @Override public void onStartTrackingTouch(SeekBar s) {
                busyUntil.put(verb, Long.MAX_VALUE);
            }
            @Override public void onStopTrackingTouch(SeekBar s) {
                send(verb, Math.round(valueOf(verb, s.getProgress())));
            }
        });
        parent.addView(bar, fullWidth(0));
    }

    private double valueOf(String verb, int progress) {
        double[] r = ranges.get(verb);
        return r[0] + (r[1] - r[0]) * progress / 1000.0;
    }

    private void setSlider(String verb, double v, boolean locked) {
        SeekBar bar = sliders.get(verb);
        if (bar == null) {
            return;
        }
        boolean isBusy = busy(verb);
        bar.setEnabled(!locked && !isBusy);
        if (isBusy || Double.isNaN(v)) {
            if (Double.isNaN(v)) {
                values.get(verb).setText("–");
            }
            return;
        }
        double[] r = ranges.get(verb);
        int p = (int) Math.round((v - r[0]) / (r[1] - r[0]) * 1000);
        bar.setProgress(Math.max(0, Math.min(1000, p)));
        values.get(verb).setText(BigCamLogic.pct(v));
    }

    private void send(final String verb, final double value) {
        final String url = serverUrl;
        if (url == null) {
            return;
        }
        final String body;
        try {
            body = BigCamLogic.body(verb, value);
        } catch (IllegalArgumentException e) {
            toast(e.getMessage());
            return;
        }
        busyUntil.put(verb, System.currentTimeMillis() + 60000);
        render();
        new Thread(new Runnable() {
            @Override public void run() {
                String msg;
                boolean ok = false;
                try {
                    String resp = postJson(api("/print-control"), body);
                    String refused = BigCamLogic.refusal(resp);
                    if (refused == null) {
                        ok = true;
                        msg = BigCamLogic.queued(resp)
                                ? I18n.t("La U1 finit d’abord l’échange de bobine en cours, puis applique.")
                                : I18n.t("Envoyé à la U1.");
                    } else {
                        msg = I18n.t("Refusé par la U1 : ") + refused;
                    }
                } catch (Exception e) {
                    msg = I18n.t("Refusé par la U1 : ") + e.getMessage();
                }
                final String m = msg;
                final boolean success = ok;
                handler.post(new Runnable() {
                    @Override public void run() {
                        // garde la valeur voulue 4 s, le temps que la U1 la renvoie
                        busyUntil.put(verb, success ? System.currentTimeMillis() + 4000 : 0L);
                        if (success && "babystep".equals(verb)) {
                            limits = null;
                        }
                        toast(m);
                        fetchControl();
                    }
                });
            }
        }, "bigcam-send").start();
    }

    private void printControl(final String verb) {
        final String url = serverUrl;
        if (url == null) {
            return;
        }
        final String label = "pause".equals(verb) ? I18n.t("Pause demandée") : "resume".equals(verb)
                ? I18n.t("Reprise demandée") : I18n.t("Arrêt demandé");
        toast(label + "…");
        new Thread(new Runnable() {
            @Override public void run() {
                String msg;
                try {
                    String resp;
                    try {
                        resp = postJson(api("/print-control"), "{\"verb\":\"" + verb + "\"}");
                    } catch (Exception e) {
                        if (!String.valueOf(e.getMessage()).matches(".*HTTP 40[45].*")) {
                            throw e;
                        }
                        resp = postJson(ServerConfig.commandUrl(url, verb), "");   // multiACE ancien : Moonraker
                    }
                    msg = label + (BigCamLogic.queued(resp)
                            ? I18n.t(" : la U1 finit d'abord l'échange de bobine en cours.") : ".");
                } catch (Exception e) {
                    msg = label + I18n.t(" : échec (") + e.getMessage() + ").";
                }
                final String m = msg;
                handler.post(new Runnable() {
                    @Override public void run() {
                        toast(m);
                        fetchControl();
                    }
                });
            }
        }, "bigcam-print").start();
    }

    private void onCancel() {
        if (cancelArmedUntil > System.currentTimeMillis()) {
            cancelArmedUntil = 0;
            new AlertDialog.Builder(getContext())
                    .setTitle(I18n.t("Arrêter l'impression ?"))
                    .setMessage(I18n.t("L'impression en cours sera annulée."))
                    .setNegativeButton(I18n.t("Non"), null)
                    .setPositiveButton(I18n.t("Arrêter"), new android.content.DialogInterface.OnClickListener() {
                        @Override public void onClick(android.content.DialogInterface d, int w) {
                            printControl("cancel");
                        }
                    }).show();
            render();
            return;
        }
        cancelArmedUntil = System.currentTimeMillis() + 4000;
        render();
        handler.postDelayed(new Runnable() {
            @Override public void run() { render(); }
        }, 4100);
    }

    static String postJson(String url, String json) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        try {
            c.setConnectTimeout(4000);
            c.setReadTimeout(45000);
            c.setRequestMethod("POST");
            c.setDoOutput(true);
            c.setRequestProperty("Content-Type", "application/json");
            java.io.OutputStream o = c.getOutputStream();
            o.write(json.getBytes("UTF-8"));
            o.close();
            int code = c.getResponseCode();
            if (code < 200 || code >= 300) {
                String detail = AceStateParser.errorMessage(SpoolsView.read(c.getErrorStream()));
                throw new Exception("HTTP " + code + (detail.isEmpty() ? "" : " — " + detail));
            }
            return SpoolsView.read(c.getInputStream());
        } finally {
            c.disconnect();
        }
    }

    private LinearLayout card() {
        LinearLayout c = new LinearLayout(getContext());
        c.setOrientation(LinearLayout.VERTICAL);
        c.setPadding(dp(14), dp(12), dp(14), dp(12));
        c.setBackground(rounded(COLOR_CARD, 14));
        return c;
    }

    private TextView sectionTitle(String t) {
        TextView v = new TextView(getContext());
        v.setText(t);
        v.setTextColor(COLOR_TEXT);
        v.setTextSize(15);
        v.setTypeface(Typeface.DEFAULT_BOLD);
        v.setPadding(0, dp(6), 0, dp(2));
        return v;
    }

    private TextView small(String t, int color) {
        TextView v = new TextView(getContext());
        v.setText(t);
        v.setTextColor(color);
        v.setTextSize(12);
        v.setPadding(0, dp(4), 0, 0);
        return v;
    }

    private Button button(String t, boolean primary) {
        Button b = new Button(getContext());
        b.setText(t);
        b.setAllCaps(false);
        b.setTextColor(primary ? Color.rgb(6, 32, 29) : COLOR_TEXT);
        b.setTextSize(14);
        b.setBackground(rounded(primary ? TEAL : Color.rgb(53, 56, 61), 12));
        return b;
    }

    private LinearLayout.LayoutParams fullWidth(int topDp) {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT);
        p.topMargin = dp(topDp);
        return p;
    }

    private GradientDrawable rounded(int color, int r) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(r));
        return g;
    }

    private void toast(String t) {
        Toast.makeText(getContext(), t, Toast.LENGTH_SHORT).show();
    }

    private int dp(int v) {
        return Math.round(v * getResources().getDisplayMetrics().density);
    }
}
